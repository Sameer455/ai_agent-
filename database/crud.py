"""
crud.py - Database operations for users and analysis history.
"""
from sqlalchemy.orm import Session
from database.models import User, AnalysisHistory
from datetime import datetime


def create_analysis(db: Session, user_id: int, result: dict, resume_filename: str, jd_text: str) -> AnalysisHistory:
    """Save a completed analysis to the database."""
    record = AnalysisHistory(
        user_id               = user_id,
        resume_filename       = resume_filename,
        jd_snippet            = jd_text[:300],
        llm_provider          = result.get("llm_provider", "ollama"),
        composite_score       = result.get("composite_score"),
        semantic_score        = result.get("semantic_score"),
        skill_coverage_pct    = result.get("skill_coverage_pct"),
        experience_score      = result.get("experience_score"),
        education_score       = result.get("education_score"),
        fit_category          = result.get("fit_category"),
        risk_level            = result.get("risk_level"),
        experience_gap        = result.get("experience_gap"),
        matched_skills        = result.get("matched_skills", []),
        missing_skills        = result.get("missing_skills", []),
        transferable_skills   = result.get("transferable_skills", []),
        red_flags             = result.get("red_flags", []),
        hiring_recommendation = result.get("hiring_recommendation"),
        explanation           = result.get("explanation"),
        ocr_used              = 1 if result.get("ocr_used") else 0,
        created_at            = datetime.utcnow(),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_user_history(db: Session, user_id: int, limit: int = 20):
    """Get analysis history for a user, newest first."""
    return (
        db.query(AnalysisHistory)
        .filter(AnalysisHistory.user_id == user_id)
        .order_by(AnalysisHistory.created_at.desc())
        .limit(limit)
        .all()
    )


def get_analysis_by_id(db: Session, analysis_id: int, user_id: int):
    """Get a specific analysis — only if it belongs to the requesting user."""
    return (
        db.query(AnalysisHistory)
        .filter(
            AnalysisHistory.id == analysis_id,
            AnalysisHistory.user_id == user_id
        )
        .first()
    )


def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, username: str, email: str, hashed_password: str, full_name: str = ""):
    user = User(
        username=username,
        email=email,
        hashed_password=hashed_password,
        full_name=full_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
