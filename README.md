# AI Web Scraper & Intelligence API

High-speed asynchronous web scraping and content analysis microservice built with Python and FastAPI. Designed for automated data extraction, competitor monitoring, and structured content pipelines.

## Key Features
* **Async Data Fetching:** Non-blocking page retrieval with `httpx` for fast concurrent requests.
* **HTML Parsing & Extraction:** Extracts page titles, clean text snippets, link counts, and image metrics via `BeautifulSoup4`.
* **Persistent History:** Stores scrape records in a relational database (`SQLAlchemy`) with paginated history endpoints.
* **Enterprise Security:** Enforces `x-api-key` authentication, blocks local/private network SSRF targets, and applies rate limits via `SlowAPI`.
* **Containerized & Tested:** Ready for cloud deployment with `Docker` and covered by `pytest` integration tests.

## Quick Start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
export SCRAPER_API_KEY="your-secret-key"
uvicorn main:app --host 0.0.0.0 --port 8000
```

Interactive Swagger documentation is available at `/docs` once running.

## API Usage Example

**Extract data from a URL:**
```bash
curl -X POST http://localhost:8000/scrape \
  -H "x-api-key: your-secret-key" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

**Sample JSON Response:**
```json
{
  "id": 1,
  "url": "https://example.com",
  "title": "Example Domain",
  "snippet": "This domain is for use in illustrative examples...",
  "links_count": 1,
  "images_count": 0
}
```

## Running Tests
```bash
python -m pytest
```
