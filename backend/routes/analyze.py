from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import AnalysisHistory, User
from ..auth.utils import get_current_user_email
from ..pipeline import run_pipeline

router = APIRouter(prefix="/api", tags=["Analysis"])

@router.post("/analyze")
async def analyze_resume(
    resume: UploadFile = File(...),
    jd_text: str = Form(...),
    required_experience: float = Form(0.0),
    db: Session = Depends(get_db),
    current_email: str = Depends(get_current_user_email)
):
    try:
        # Read the file bytes
        resume_bytes = await resume.read()
        filename = resume.filename

        # Run our brand new logic!
        result = run_pipeline(
            resume_bytes=resume_bytes,
            resume_filename=filename,
            jd_text=jd_text,
            required_experience=required_experience
        )

        user = db.query(User).filter(User.email == current_email).first()

        # Save to PostgreSQL
        history_entry = AnalysisHistory(
            user_id=user.id,
            resume_filename=filename,
            jd_snippet=jd_text[:200] + "..." if len(jd_text) > 200 else jd_text,
            final_score=result["final_score"],
            fit_category=result["fit_category"],
            result_json=result
        )
        db.add(history_entry)
        db.commit()
        db.refresh(history_entry)

        return result

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
