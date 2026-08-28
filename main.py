
import os
import random
import string

from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import RedirectResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

import models
import schemas
from database import engine, get_db

# Create tables on startup if they don't already exist.
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="URL Shortener API",
    description="A basic URL shortener built with FastAPI and PostgreSQL.",
    version="1.0.0",
)

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

SHORT_CODE_LENGTH = 6
ALPHABET = string.ascii_letters + string.digits


def generate_short_code(length: int = SHORT_CODE_LENGTH) -> str:
    """Generate a random alphanumeric short code."""
    return "".join(random.choices(ALPHABET, k=length))


def create_unique_short_code(db: Session) -> str:
    """
    Generate a short code guaranteed not to collide with an existing one.

    Collisions are extremely unlikely at this code length, but we check
    anyway and regenerate if needed, so correctness never depends on luck.
    """
    for _ in range(5):
        code = generate_short_code()
        exists = (
            db.query(models.URLMapping)
            .filter(models.URLMapping.short_code == code)
            .first()
        )
        if not exists:
            return code
    raise HTTPException(
        status_code=500, detail="Could not generate a unique short code, please retry."
    )


@app.post("/shorten", response_model=schemas.URLShortenResponse)
def shorten_url(request: schemas.URLShortenRequest, db: Session = Depends(get_db)):
    """
    Accept a long URL and return a shortened version of it.

    If the same URL has already been shortened, the existing short
    code is reused instead of creating a duplicate row.
    """
    original_url = str(request.url)

    existing = (
        db.query(models.URLMapping)
        .filter(models.URLMapping.original_url == original_url)
        .first()
    )
    if existing:
        return schemas.URLShortenResponse(
            short_code=existing.short_code,
            short_url=f"{BASE_URL}/{existing.short_code}",
            original_url=existing.original_url,
        )

    short_code = create_unique_short_code(db)
    url_mapping = models.URLMapping(short_code=short_code, original_url=original_url)

    db.add(url_mapping)
    try:
        db.commit()
        db.refresh(url_mapping)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to save the shortened URL.")

    return schemas.URLShortenResponse(
        short_code=url_mapping.short_code,
        short_url=f"{BASE_URL}/{url_mapping.short_code}",
        original_url=url_mapping.original_url,
    )


STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/health")
def health():
    """Simple health-check route, used by the frontend's status indicator."""
    return {
        "status": "ok",
        "docs": "/docs",
        "endpoints": {"shorten": "POST /shorten", "redirect": "GET /{short_code}"},
    }


@app.get("/")
def root():
    """Serve the frontend UI for creating and testing short links."""
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.get("/{short_code}")
def redirect_to_original(short_code: str, db: Session = Depends(get_db)):
    """
    Redirect a short code to its original long URL.

    Returns a 404 if the short code does not exist.
    """
    url_mapping = (
        db.query(models.URLMapping)
        .filter(models.URLMapping.short_code == short_code)
        .first()
    )
    if not url_mapping:
        raise HTTPException(status_code=404, detail="Short URL not found.")

    url_mapping.visit_count += 1
    db.commit()

    return RedirectResponse(url=url_mapping.original_url)
