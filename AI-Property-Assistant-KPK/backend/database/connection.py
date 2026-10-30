from typing import Generator
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from backend.config import DATABASE_URL

# Declarative base for models
Base = declarative_base()


def get_engine(db_url: str = None):
    """Create and return a SQLAlchemy engine for the given or default DATABASE_URL."""
    url = db_url or DATABASE_URL
    connect_args = {}
    if url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
    return create_engine(url, pool_pre_ping=True, connect_args=connect_args)


# Primary engine and session factory
try:
    engine = get_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
except Exception:
    # Graceful fallback if driver/connection is pending initialization
    engine = None
    SessionLocal = None


def get_db() -> Generator[Session, None, None]:
    """Database session dependency generator."""
    if SessionLocal is None:
        raise RuntimeError("Database connection has not been initialized.")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
