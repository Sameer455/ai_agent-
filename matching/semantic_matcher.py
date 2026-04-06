"""
semantic_matcher.py - Section-level chunked semantic matching.

Instead of embedding the entire resume as a single vector (which dilutes
relevant content with noise for long resumes), this module:
  1. Splits resume into section-level chunks.
  2. Computes per-section cosine similarity against the JD.
  3. Returns a weighted average score based on section importance.
"""

from sentence_transformers import SentenceTransformer, util

# Load once at module level (cached after first load)
_model = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer("all-mpnet-base-v2")
    return _model


def compute_semantic_score(resume_text: str, jd_text: str, resume_sections: dict = None) -> float:
    """
    Computes semantic similarity between resume and JD.

    If resume_sections is provided, uses section-level chunked embedding
    with weighted averaging for more accurate scores on long resumes.
    Falls back to single-vector comparison if sections are not provided.

    Returns a percentage score (0-100).
    """
    model = _get_model()
    jd_emb = model.encode(jd_text, convert_to_tensor=True)

    if resume_sections and any(v.strip() for v in resume_sections.values()):
        return _chunked_score(model, jd_emb, resume_sections)
    else:
        # Fallback: single-vector comparison
        resume_emb = model.encode(resume_text, convert_to_tensor=True)
        similarity = util.cos_sim(resume_emb, jd_emb).item()
        return round(max(0.0, min(1.0, similarity)) * 100, 1)


def _chunked_score(model, jd_emb, sections: dict) -> float:
    """
    Computes weighted average of per-section cosine similarities.

    Section weights reflect their importance for job matching:
      - experience: 0.30 (most relevant — actual work done)
      - skills:     0.25 (direct skill overlap)
      - projects:   0.20 (practical demonstrations)
      - summary:    0.15 (candidate positioning)
      - other:      0.10 (certifications, education, misc)
    """
    weights = {
        "experience": 0.30,
        "skills":     0.25,
        "projects":   0.20,
        "summary":    0.15,
    }
    other_weight = 0.10

    weighted_sum = 0.0
    total_weight = 0.0

    for section_name, text in sections.items():
        text = text.strip()
        if not text or len(text) < 20:  # skip near-empty sections
            continue

        section_emb = model.encode(text, convert_to_tensor=True)
        similarity = util.cos_sim(section_emb, jd_emb).item()
        similarity = max(0.0, min(1.0, similarity))

        weight = weights.get(section_name, other_weight)
        weighted_sum += similarity * weight
        total_weight += weight

    if total_weight == 0:
        return 0.0

    # Normalize by total weight used (not all sections may be present)
    score = (weighted_sum / total_weight) * 100
    return round(score, 1)


def compute_skill_gap(resume_skills: list, jd_skills: list) -> dict:
    """
    Compares extracted skills from the resume and JD.

    Returns:
    {
        "matched_skills": [...],
        "missing_skills": [...],
        "extra_skills": [...],
        "skill_coverage_pct": 75.0
    }
    """
    resume_set = set(s.lower() for s in resume_skills)
    jd_set = set(s.lower() for s in jd_skills)

    matched = sorted(resume_set & jd_set)
    missing = sorted(jd_set - resume_set)
    extra = sorted(resume_set - jd_set)

    coverage = round((len(matched) / len(jd_set) * 100), 1) if jd_set else 0.0

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "extra_skills": extra,
        "skill_coverage_pct": coverage,
    }
