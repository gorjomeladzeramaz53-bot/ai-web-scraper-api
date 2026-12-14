# AI Web Scraper & Intelligence API

ინტელექტუალური ვებ-სქრეიპერი და საიტების ანალიტიკური მიკროსერვისი, აგებული **Python**, **FastAPI**, **HTTPX**, **BeautifulSoup4** და **SQLAlchemy**-ზე.

## 🚀 ფუნქციონალი
- **Asynchronous Web Scraping:** ვებგვერდების ასინქრონული წაკითხვა `httpx`-ის გამოყენებით.
- **HTML Parsing & Analytics:** სათაურის, ტექსტური სნიპეტის, ბმულებისა და სურათების რაოდენობის ავტომატური ამოღება `BeautifulSoup4`-ით.
- **Database History & Pagination:** სქრეიბინგის ჩანაწერების შენახვა ბაზაში (`SQLAlchemy`) და ისტორიის წაკითხვა `page` და `limit` პარამეტრებით (`/history`, `/history/{id}`).
- **Security & Rate Limiting:** API გასაღებით (`x-api-key`) ავტორიზაცია, URL-ის უსაფრთხო ვალიდაცია (შიდა/ლოკალური ქსელების დაბლოკვა) და მოთხოვნების შეზღუდვა (`SlowAPI`).
- **Automated Testing:** API სცენარების ავტომატური ტესტირება `pytest`-ით.

## 🛠 ტექნოლოგიები
- Python
- FastAPI
- SQLAlchemy (SQLite / Relational DB)
- HTTPX
- BeautifulSoup4
- SlowAPI
- Pytest
- Docker

## ⚙️ გაშვება და კონფიგურაცია

ვირტუალური გარემოს შექმნა და გააქტიურება:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

გარემოს ცვლადების მითითება და სერვერის გაშვება:
```bash
export SCRAPER_API_KEY="use-a-long-random-secret"
export DATABASE_URL="sqlite:///./scraper.db"
uvicorn main:app --host 0.0.0.0 --port 8000
```

> **შენიშვნა:** დაცულ ენდფოინთებზე მოთხოვნისას აუცილებელია `x-api-key` ჰედერის გაგზავნა. `DATABASE_URL` ნაგულისხმევად იყენებს `sqlite:///./scraper.db`-ს. გაშვების შემდეგ ინტერაქტიული Swagger დოკუმენტაცია ხელმისაწვდომია მისამართზე `/docs`.

## 🧪 ტესტების გაშვება
```bash
python -m pytest
```

## 📌 API მაგალითები

ახალი URL-ის დასქრეიპება:
```bash
curl -H "x-api-key: $SCRAPER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url":"[https://example.com](https://example.com)"}' \
  http://localhost:8000/scrape
```

ისტორიის ნახვა (პაგინაციით):
```bash
curl -H "x-api-key: $SCRAPER_API_KEY" \
  "http://localhost:8000/history?page=1&limit=20"
```

კონკრეტული ჩანაწერის წაკითხვა ID-ით:
```bash
curl -H "x-api-key: $SCRAPER_API_KEY" \
  http://localhost:8000/history/1
```
