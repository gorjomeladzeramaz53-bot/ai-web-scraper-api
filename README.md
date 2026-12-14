# AI Web Scraper & Intelligence API

ინტელექტუალური ვებ-სქრეიპერი და საიტების ანალიტიკური მიკროსერვისი, აგებული Python, FastAPI, BeautifulSoup4, HTTPX და SQLAlchemy-ზე.

## 🚀 ფუნქციონალი:
- **Asynchronous Web Scraping:** საიტების ასინქრონული სკანირება `httpx`-ის გამოყენებით.
- **HTML Parsing:** საიტის სათაურის, ტექსტის, ბმულებისა და სურათების ავტომატური გამოყოფა (`BeautifulSoup4`).
- **Database Integration:** დასქრეიპული ისტორიის ავტომატური შენახვა SQLite მონაცემთა ბაზაში (`SQLAlchemy`).
- **Data Analytics:** საიტის სათაურის, კონტენტის სნიპეტისა და ელემენტების რაოდენობის ანალიზი.

## 🛠 ტექნოლოგიები:
- **Python**
- **FastAPI**
- **SQLAlchemy (SQLite Database)**
- **HTTPX (Async HTTP Client)**
- **BeautifulSoup4**
- **Render (Cloud Deployment)**
- **Docker & Containerization**
## 🔗 Live Demo & Documentation:
- **API Key Security & Rate Limiting (SlowAPI)**


ინტელექტუალური ვებ-სქრეიპერი და საიტების ანალიტიკური მიკროსერვისი, აგებული Python, FastAPI, BeautifulSoup4, HTTPX და SQLAlchemy-ზე.

## 🚀 ფუნქციონალი:
- **Asynchronous Web Scraping:** საიტების ასინქრონული სკანირება `httpx`-ის გამოყენებით.
- **HTML Parsing:** საიტის სათაურის, ტექსტის, ბმულებისა და სურათების ავტომატური გამოყოფა (`BeautifulSoup4`).
- **Database Integration:** დასქრეიპული ისტორიის ავტომატური შენახვა SQLite მონაცემთა ბაზაში (`SQLAlchemy`).
- **Data Analytics:** საიტის სათაურის, კონტენტის სნიპეტისა და ელემენტების რაოდენობის ანალიზი.

## 🔗 Live Demo & Documentation:
👉 [Swagger UI Documentation](https://ai-web-scraper-api-2cwx.onrender.com/docs)

## Configuration

Install dependencies and configure the service before starting it:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
export SCRAPER_API_KEY="use-a-long-random-secret"
export DATABASE_URL="sqlite:///./scraper.db"
uvicorn main:app --host 0.0.0.0 --port 8000
```

The `SCRAPER_API_KEY` must be sent as `x-api-key` when calling scraper endpoints. `DATABASE_URL` defaults to `sqlite:///./scraper.db`.

Run the automated API tests from the project root:

```bash
python -m pytest
```

```bash
curl -H "x-api-key: $SCRAPER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}' \
  http://localhost:8000/scrape

# Browse saved records (page defaults to 1, limit defaults to 20 and is capped at 100)
curl -H "x-api-key: $SCRAPER_API_KEY" \
  "http://localhost:8000/history?page=1&limit=20"

# Retrieve one saved record by its ID
curl -H "x-api-key: $SCRAPER_API_KEY" \
  http://localhost:8000/history/1
```
