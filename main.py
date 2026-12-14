import ipaddress
import os
import secrets
import socket
from datetime import datetime, timezone
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from fastapi import Depends, FastAPI, HTTPException, Query, Request, Security
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, ConfigDict, HttpUrl
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from sqlalchemy import Column, DateTime, Integer, String, create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker


limiter = Limiter(key_func=get_remote_address)

API_KEY_NAME = "x-api-key"
VALID_API_KEY = os.getenv("SCRAPER_API_KEY", "").strip()
VALID_API_KEY = VALID_API_KEY or None
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)


def verify_api_key(api_key: str = Security(api_key_header)):
    if not VALID_API_KEY:
        raise HTTPException(status_code=503, detail="API authentication is not configured")
    if not api_key or not secrets.compare_digest(
        api_key.encode("utf-8"), VALID_API_KEY.encode("utf-8")
    ):
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return api_key


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./scraper.db").strip()
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL must not be empty")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class ScrapeHistory(Base):
    __tablename__ = "scrape_history"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, index=True)
    title = Column(String)
    links_count = Column(Integer)
    images_count = Column(Integer)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


app = FastAPI(
    title="AI Web Scraper & Intelligence API",
    description="Asynchronous web scraping API with SQLite history, API key authentication, and rate limiting.",
    version="2.2.0",
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


class ScrapeRequest(BaseModel):
    url: HttpUrl


class ScrapeHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    url: str
    title: str | None
    links_count: int | None
    images_count: int | None
    created_at: datetime


MAX_RESPONSE_BYTES = 2 * 1024 * 1024


def validate_public_url(url: str) -> None:
    parsed = urlparse(url)
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
    ):
        raise HTTPException(status_code=400, detail="Only HTTP and HTTPS URLs are allowed")

    try:
        addresses = {
            result[4][0]
            for result in socket.getaddrinfo(
                parsed.hostname,
                parsed.port or (443 if parsed.scheme == "https" else 80),
                type=socket.SOCK_STREAM,
            )
        }
    except OSError as exc:
        raise HTTPException(status_code=400, detail="Unable to resolve the target hostname") from exc

    if not addresses:
        raise HTTPException(status_code=400, detail="Unable to resolve the target hostname")

    for address in addresses:
        try:
            ip = ipaddress.ip_address(address)
        except ValueError:
            continue
        if not ip.is_global:
            raise HTTPException(
                status_code=400,
                detail="Private or non-public target addresses are not allowed",
            )


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Web Scraper API",
        "status": "active",
        "docs": "/docs",
    }


@app.post("/scrape")
@limiter.limit("5/minute")
async def scrape_website(
    request: Request,
    body: ScrapeRequest,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
):
    target_url = str(body.url)
    validate_public_url(target_url)

    try:
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(10.0),
            follow_redirects=False,
            headers={"User-Agent": "AI-Web-Scraper/2.2"},
        ) as client:
            async with client.stream("GET", target_url) as response:
                if not 200 <= response.status_code < 300:
                    raise HTTPException(
                        status_code=502,
                        detail=f"Target returned HTTP status {response.status_code}",
                    )

                content_type = response.headers.get("content-type", "")
                if "text/html" not in content_type.lower():
                    raise HTTPException(status_code=415, detail="Target did not return HTML content")

                chunks = []
                downloaded = 0
                async for chunk in response.aiter_bytes():
                    downloaded += len(chunk)
                    if downloaded > MAX_RESPONSE_BYTES:
                        raise HTTPException(status_code=413, detail="Target response exceeds 2 MB")
                    chunks.append(chunk)

                encoding = response.encoding or "utf-8"

        html = b"".join(chunks).decode(encoding, errors="replace")
        soup = BeautifulSoup(html, "html.parser")

        title = soup.title.string.strip() if soup.title and soup.title.string else "No Title Found"
        links = [a.get("href") for a in soup.find_all("a", href=True)]
        images = [img.get("src") for img in soup.find_all("img", src=True)]
        paragraphs = [p.text.strip() for p in soup.find_all("p") if p.text.strip()]
        snippet = " ".join(paragraphs[:3])[:300] if paragraphs else "No text found"

        history_entry = ScrapeHistory(
            url=target_url,
            title=title,
            links_count=len(links),
            images_count=len(images),
        )
        db.add(history_entry)
        db.commit()
        db.refresh(history_entry)

        return {
            "status": "success",
            "data": {
                "id": history_entry.id,
                "url": target_url,
                "title": title,
                "snippet": snippet,
                "stats": {
                    "links_count": len(links),
                    "images_count": len(images),
                },
                "scraped_at": history_entry.created_at,
            },
        }
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail="Network error occurred while contacting the target",
        ) from exc


@app.get("/history")
@limiter.limit("10/minute")
def get_history(
    request: Request,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
):
    offset = (page - 1) * limit
    history = (
        db.query(ScrapeHistory)
        .order_by(ScrapeHistory.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    total = db.query(ScrapeHistory).count()
    return {
        "status": "success",
        "count": len(history),
        "total": total,
        "page": page,
        "limit": limit,
        "data": [ScrapeHistoryResponse.model_validate(item) for item in history],
    }


@app.get("/history/{history_id}", response_model=ScrapeHistoryResponse)
@limiter.limit("10/minute")
def get_history_entry(
    history_id: int,
    request: Request,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
):
    history_entry = db.query(ScrapeHistory).filter(ScrapeHistory.id == history_id).first()
    if history_entry is None:
        raise HTTPException(status_code=404, detail="Scrape history entry not found")
    return history_entry
