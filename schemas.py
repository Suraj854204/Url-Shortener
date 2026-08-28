"""
Pydantic schemas used to validate requests and shape responses.
"""

from pydantic import BaseModel, HttpUrl, ConfigDict


class URLShortenRequest(BaseModel):
    """Body for POST /shorten."""

    url: HttpUrl


class URLShortenResponse(BaseModel):
    """Response returned after a URL has been shortened."""

    model_config = ConfigDict(from_attributes=True)

    short_code: str
    short_url: str
    original_url: str
