"""
db.py - Database connection and session management.
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Base

# SQLite for local dev (zero setup — just works)
# Switch to PostgreSQL for production:
# DATABASE_URL = "postgresql://ats_user:password@localhost/ats_db"
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ats_history.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Create all tables if they don't exist."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency — yields a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
