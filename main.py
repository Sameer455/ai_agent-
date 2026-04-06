"""
main.py - FastAPI backend for the AI-Based ATS Analysis System.

Replaces the Streamlit frontend; serves the pipeline as a REST API.
"""

import os
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AI ATS Analyzer API",
    description="Semantic Resume-to-Job Matching · Skill Gap Analysis · LLM-Powered Insights",
    version="1.0.0",
)

# ── CORS — allow React dev server ──────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}


@app.post("/api/analyze")
async def analyze_resume(
    resume: UploadFile = File(...),
    jd_text: str = Form(...),
    required_experience: float = Form(2.0),
    llm_provider: str = Form("groq"),
    enable_llm: bool = Form(True),
    groq_api_key: str = Form(""),
    openai_api_key: str = Form(""),
):
    """
    Run the full ATS analysis pipeline.

    Accepts multipart form data with a PDF resume file and configuration fields.
    Returns the structured analysis result as JSON.
    """
    # Override API keys if provided from the frontend
    if groq_api_key:
        os.environ["GROQ_API_KEY"] = groq_api_key
    if openai_api_key:
        os.environ["OPENAI_API_KEY"] = openai_api_key

    from pipeline import run_pipeline

    resume_bytes = await resume.read()

    result = run_pipeline(
        resume_bytes=resume_bytes,
        resume_filename=resume.filename,
        jd_text=jd_text,
        required_experience=required_experience,
        llm_provider=llm_provider,
        enable_llm=enable_llm,
    )

    return result
