"""
models.py - SQLAlchemy database models for analysis history tracking.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id               = Column(Integer, primary_key=True, index=True)
    username         = Column(String(50), unique=True, nullable=False, index=True)
    email            = Column(String(100), unique=True, nullable=False)
    hashed_password  = Column(String(255), nullable=False)
    full_name        = Column(String(100))
    created_at       = Column(DateTime, default=datetime.utcnow)
    is_active        = Column(Integer, default=1)  # 1=active, 0=disabled

    analyses         = relationship("AnalysisHistory", back_populates="user")


class AnalysisHistory(Base):
    __tablename__ = "analysis_history"

    id                    = Column(Integer, primary_key=True, index=True)
    user_id               = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Input metadata
    resume_filename       = Column(String(255))
    jd_snippet            = Column(Text)           # first 300 chars of JD for display
    llm_provider          = Column(String(50))

    # Scores
    composite_score       = Column(Float)
    semantic_score        = Column(Float)
    skill_coverage_pct    = Column(Float)
    experience_score      = Column(Float)
    education_score       = Column(Float)

    # Verdict
    fit_category          = Column(String(50))
    risk_level            = Column(String(50))
    experience_gap        = Column(String(100))

    # Skills (stored as JSON arrays)
    matched_skills        = Column(JSON)
    missing_skills        = Column(JSON)
    transferable_skills   = Column(JSON)
    red_flags             = Column(JSON)

    # Full LLM output
    hiring_recommendation = Column(Text)
    explanation           = Column(Text)

    # Meta
    created_at            = Column(DateTime, default=datetime.utcnow)
    ocr_used              = Column(Integer, default=0)

    user                  = relationship("User", back_populates="analyses")
