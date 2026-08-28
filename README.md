# URL Shortener API

A basic URL shortener built with **FastAPI** and **PostgreSQL**, created for the
Internshala Python Development internship assessment.

## What it does

- **`POST /shorten`** — accepts a long URL and returns a shortened version of it.
- **`GET /{short_code}`** — redirects the short code to the original long URL.
- **`GET /`** — a small web UI for trying the API without curl or Postman.
- **`GET /health`** — health check used by the UI's status indicator.

If the same long URL is submitted twice, the API reuses the existing short
code instead of creating a duplicate entry. If a short code doesn't exist,
`GET /{short_code}` returns a `404`.

## Web UI

Visiting `http://localhost:8000/` serves a small interface for pasting a
long URL and getting a short one back, with a running list of what you've
shortened in that session and a one-click copy button. It's a thin client
over the same `/shorten` and `/{short_code}` endpoints — it doesn't change
the API's behavior, just makes it easier to demo.

## Project structure

```
url-shortener/
├── main.py             # FastAPI app and route handlers
├── models.py            # SQLAlchemy ORM model (url_mappings table)
├── schemas.py            # Pydantic request/response schemas
├── database.py            # DB engine/session setup
├── static/
│   └── index.html          # Web UI served at GET /
├── requirements.txt
├── .env.example
└── README.md
```

## How it works

1. `POST /shorten` takes a URL, checks if it's already been shortened, and if
   not, generates a random 6-character alphanumeric code (with a collision
   check against existing codes) and saves the mapping to PostgreSQL.
2. `GET /{short_code}` looks up the code in the database, increments a visit
   counter, and issues an HTTP redirect (307) to the original URL.
3. All request/response data is validated with Pydantic, including checking
   that submitted URLs are well-formed.

## Setup and run instructions

### 1. Install dependencies
```bash
pip install -r requirements.txt

### 2. Run the server
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`, and interactive Swagger
docs at `http://localhost:8000/docs`.

Tables are created automatically on startup — no separate migration step is
needed for this basic version.

## Example usage

**Shorten a URL:**
```bash
curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.example.com/some/very/long/path"}'
```
Response:
```json
{
  "short_code": "aB3xY9",
  "short_url": "http://localhost:8000/aB3xY9",
  "original_url": "https://www.example.com/some/very/long/path"
}
```

**Use the short URL:**
```bash
curl -L http://localhost:8000/aB3xY9
```
This redirects to the original URL.

## Design notes

- **Short codes** are 6-character random alphanumeric strings (62^6 ≈ 56
  billion combinations), generated with a uniqueness check against the
  database before saving.
- **Duplicate submissions** of the same long URL return the existing short
  code rather than creating redundant rows.
- **Visit counting** — each redirect increments a `visit_count` column, laying
  groundwork for basic analytics if the project were extended.
- Kept intentionally simple (no auth, no rate limiting, no custom aliases)
  since the assignment scope is a basic shortener; these would be natural
  next steps for a production version.
