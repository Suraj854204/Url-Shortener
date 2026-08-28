"""
SQLAlchemy ORM models for the URL Shortener API.
"""

from sqlalchemy import Column, Integer, String, DateTime, func
from database import Base


class URLMapping(Base):
    """
    Stores a single short_code -> original_url mapping.

    short_code is indexed and unique since it is the lookup key used
    on every redirect request.
    """

    __tablename__ = "url_mappings"

    id = Column(Integer, primary_key=True, index=True)
    short_code = Column(String(10), unique=True, index=True, nullable=False)
    original_url = Column(String(2048), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    visit_count = Column(Integer, default=0, nullable=False)
