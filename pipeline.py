"""
pipeline.py - Main orchestration pipeline that wires all layers together.
"""

from parser.pdf_parser import extract_text_from_bytes
from preprocessing.cleaner import clean_text, clean_for_embedding
from segmentation.section_splitter import split_sections
from extraction.skills_extractor import extract_skills
from extraction.experience_extractor import extract_experience
from extraction.role_extractor import extract_roles
from extraction.education_extractor import extract_education
from normalization.normalizer import normalize_skills
from matching.semantic_matcher import compute_semantic_score, compute_skill_gap
from llm.llm_chain import run_ats_analysis


def run_pipeline(
    resume_bytes: bytes,
    resume_filename: str,
    jd_text: str,
    required_experience: float = 0.0,
    llm_provider: str = "groq",
    enable_llm: bool = True,
) -> dict:
    """
    Full end-to-end ATS analysis pipeline.

    Args:
        resume_bytes:        Raw bytes of the uploaded resume file.
        resume_filename:     Original filename (used for extension detection).
        jd_text:             Raw job description text (pasted by user).
        required_experience: Years of experience required (from JD or user input).
        llm_provider:        "groq" (default, free), "openai", or "ollama".
        enable_llm:          Whether to call the LLM for insights.

    Returns a structured result dict.
    """

    # ─── Step 1: Extract Raw Text ──────────────────────────────────────
    raw_resume_text = extract_text_from_bytes(resume_bytes, resume_filename)

    # ─── Step 2: Clean ─────────────────────────────────────────────────
    clean_resume = clean_text(raw_resume_text)
    clean_jd = clean_text(jd_text)

    # ─── Step 3: Section Segmentation ──────────────────────────────────
    resume_sections = split_sections(clean_resume)

    # ─── Step 4: Extract Entities ──────────────────────────────────────
    # Skills: scan skills section + projects + certifications + summary
    # (skills appear throughout a resume, not just the dedicated skills section)
    skills_text_parts = [
        resume_sections.get("skills", ""),
        resume_sections.get("projects", ""),
        resume_sections.get("certifications", ""),
        resume_sections.get("summary", ""),
        resume_sections.get("experience", ""),  # job descriptions often list used tools
    ]
    skills_text = "\n".join(p for p in skills_text_parts if p.strip()) or clean_resume
    resume_skills_raw = extract_skills(skills_text)
    resume_skills = normalize_skills(resume_skills_raw)

    jd_skills_raw = extract_skills(clean_jd)
    jd_skills = normalize_skills(jd_skills_raw)

    # Experience: strictly from experience section to avoid education dates
    # If no experience section found, fall back to full resume (best effort)
    experience_section = resume_sections.get("experience", "").strip()
    experience_years = extract_experience(
        experience_section if experience_section else clean_resume
    )
    roles = extract_roles(clean_resume)
    education = extract_education(resume_sections.get("education", "") or clean_resume)

    # ─── Step 5: Semantic Matching ──────────────────────────────────────
    embed_resume = clean_for_embedding(clean_resume)
    embed_jd = clean_for_embedding(clean_jd)
    # Pass section-level text for chunked embedding (more accurate for long resumes)
    embed_sections = {k: clean_for_embedding(v) for k, v in resume_sections.items() if v.strip()}
    semantic_score = compute_semantic_score(embed_resume, embed_jd, resume_sections=embed_sections)

    # ─── Step 6: Skill Gap Analysis ─────────────────────────────────────
    gap_result = compute_skill_gap(resume_skills, jd_skills)

    # ─── Step 7: Composite ATS Score ────────────────────────────────────
    # Weighted composite: 60% semantic (stronger holistic signal) + 40% skill coverage
    composite_score = round(
        (semantic_score * 0.60) + (gap_result["skill_coverage_pct"] * 0.40), 1
    )

    # ─── Step 8: Determine experience fit ───────────────────────────────
    exp_gap = round(required_experience - experience_years, 1)
    exp_gap_str = f"+{abs(exp_gap)} yrs over requirement" if exp_gap <= 0 else f"-{exp_gap} yrs short"

    # ─── Step 9: LLM Analysis ───────────────────────────────────────────
    job_role = roles[0] if roles else "Not specified"
    llm_analysis = ""
    if enable_llm:
        try:
            llm_analysis = run_ats_analysis(
                job_role=job_role,
                semantic_score=semantic_score,
                skill_coverage=gap_result["skill_coverage_pct"],
                matched_skills=gap_result["matched_skills"],
                missing_skills=gap_result["missing_skills"],
                experience_years=experience_years,
                required_experience=required_experience,
                education=education,
                jd_text=clean_jd,
                provider=llm_provider,
            )
        except Exception as e:
            llm_analysis = f"⚠️ LLM analysis unavailable: {str(e)}"

    # ─── Step 10: Build Final Result ─────────────────────────────────────
    return {
        "composite_score": composite_score,
        "semantic_score": semantic_score,
        "skill_coverage_pct": gap_result["skill_coverage_pct"],
        "matched_skills": gap_result["matched_skills"],
        "missing_skills": gap_result["missing_skills"],
        "extra_skills": gap_result["extra_skills"],
        "resume_skills": resume_skills,
        "jd_skills": jd_skills,
        "experience_years": experience_years,
        "required_experience": required_experience,
        "experience_gap": exp_gap_str,
        "roles": roles,
        "education": education,
        "llm_analysis": llm_analysis,
    }
