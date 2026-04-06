"""
app.py - Streamlit frontend for the AI-Based ATS Analysis System.
"""

import streamlit as st
import json

# ──────────────────────────────────────────────
# Page Config
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="AI ATS Analyzer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ──────────────────────────────────────────────
# Custom CSS for premium look
# ──────────────────────────────────────────────
st.markdown("""
<style>
    /* Import font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Dark header bar */
    .main-header {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
        padding: 2rem 2.5rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        text-align: center;
    }
    .main-header h1 {
        color: white;
        font-size: 2.4rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .main-header p {
        color: rgba(255,255,255,0.7);
        font-size: 1rem;
        margin-top: 0.4rem;
    }

    /* Score cards */
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        color: white;
        box-shadow: 0 4px 20px rgba(102, 126, 234, 0.35);
    }
    .score-card .score-number {
        font-size: 3rem;
        font-weight: 700;
        line-height: 1;
    }
    .score-card .score-label {
        font-size: 0.85rem;
        opacity: 0.85;
        margin-top: 0.3rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .metric-card {
        background: #f8f9ff;
        border: 1px solid #e8eaf6;
        border-radius: 10px;
        padding: 1.2rem;
        text-align: center;
    }
    .metric-card .metric-number {
        font-size: 2rem;
        font-weight: 700;
        color: #302b63;
    }
    .metric-card .metric-label {
        font-size: 0.8rem;
        color: #666;
        text-transform: uppercase;
        letter-spacing: 0.3px;
    }

    /* Skill pill tags */
    .skill-tag-matched {
        display: inline-block;
        background: #d4edda;
        color: #155724;
        border: 1px solid #c3e6cb;
        border-radius: 20px;
        padding: 3px 12px;
        font-size: 0.8rem;
        margin: 3px;
        font-weight: 500;
    }
    .skill-tag-missing {
        display: inline-block;
        background: #fdecea;
        color: #721c24;
        border: 1px solid #f5c6cb;
        border-radius: 20px;
        padding: 3px 12px;
        font-size: 0.8rem;
        margin: 3px;
        font-weight: 500;
    }
    .skill-tag-extra {
        display: inline-block;
        background: #d1ecf1;
        color: #0c5460;
        border: 1px solid #bee5eb;
        border-radius: 20px;
        padding: 3px 12px;
        font-size: 0.8rem;
        margin: 3px;
        font-weight: 500;
    }

    /* Section dividers */
    .section-header {
        font-size: 1.1rem;
        font-weight: 600;
        color: #302b63;
        border-left: 4px solid #667eea;
        padding-left: 0.75rem;
        margin: 1.5rem 0 0.75rem 0;
    }

    /* LLM analysis box */
    .llm-box {
        background: #f4f3ff;
        border: 1px solid #d0cefc;
        border-radius: 10px;
        padding: 1.5rem;
        line-height: 1.7;
    }

    /* Fit badge */
    .badge-high { background:#d4edda; color:#155724; padding: 4px 14px; border-radius:20px; font-weight:600; font-size:0.9rem; }
    .badge-medium { background:#fff3cd; color:#856404; padding: 4px 14px; border-radius:20px; font-weight:600; font-size:0.9rem; }
    .badge-low { background:#fdecea; color:#721c24; padding: 4px 14px; border-radius:20px; font-weight:600; font-size:0.9rem; }

    /* Override Streamlit's default top padding */
    .block-container { padding-top: 1rem; }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# Header
# ──────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🎯 AI ATS Analyzer</h1>
    <p>Semantic Resume-to-Job Matching · Skill Gap Analysis · LLM-Powered Insights</p>
</div>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Helper: Render skills as HTML pills
# ──────────────────────────────────────────────
def render_skill_pills(skills: list, tag_class: str) -> str:
    if not skills:
        return "<em style='color:#999'>None detected</em>"
    return " ".join(f'<span class="{tag_class}">{s}</span>' for s in skills)


def get_score_color(score: float) -> str:
    if score >= 70:
        return "#28a745"
    elif score >= 50:
        return "#ffc107"
    return "#dc3545"


# ──────────────────────────────────────────────
# Sidebar — Configuration
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")

    llm_provider = st.selectbox(
        "LLM Provider",
        options=["groq", "openai", "ollama"],
        index=0,
        help="Groq: free cloud API (fastest). OpenAI: paid API. Ollama: free local (needs Ollama installed).",
    )

    if llm_provider == "groq":
        groq_key_input = st.text_input(
            "Groq API Key",
            type="password",
            help="Your Groq API key from console.groq.com. Will override the .env file value.",
        )
        if groq_key_input:
            import os
            os.environ["GROQ_API_KEY"] = groq_key_input

    elif llm_provider == "openai":
        api_key_input = st.text_input(
            "OpenAI API Key",
            type="password",
            help="Your OpenAI API key. Will override the .env file value.",
        )
        if api_key_input:
            import os
            os.environ["OPENAI_API_KEY"] = api_key_input

    enable_llm = st.toggle("Enable AI Analysis (LLM)", value=True)

    required_exp = st.number_input(
        "Required Experience (years)",
        min_value=0.0,
        max_value=30.0,
        value=2.0,
        step=0.5,
        help="Enter the years of experience required for the job.",
    )

    st.markdown("---")
    st.markdown("**About**")
    st.caption(
        "Pipeline: PDF Parser → NLP → Embeddings → Skill Gap → LangChain LLM → Insights"
    )

# ──────────────────────────────────────────────
# Main form
# ──────────────────────────────────────────────
col_left, col_right = st.columns(2, gap="large")

with col_left:
    st.markdown("#### 📄 Upload Resume")
    uploaded_resume = st.file_uploader(
        "Upload your resume (PDF)",
        type=["pdf"],
        label_visibility="collapsed",
    )
    if uploaded_resume:
        st.success(f"✅ Loaded: **{uploaded_resume.name}**  ({round(uploaded_resume.size/1024, 1)} KB)")

with col_right:
    st.markdown("#### 📋 Paste Job Description")
    jd_text = st.text_area(
        "Job Description",
        placeholder="Paste the full job description here...",
        height=220,
        label_visibility="collapsed",
    )
    if jd_text:
        st.caption(f"📝 {len(jd_text.split())} words detected")

st.markdown("")

# ──────────────────────────────────────────────
# Analyze Button
# ──────────────────────────────────────────────
analyze_clicked = st.button(
    "🚀 Analyze Resume",
    use_container_width=True,
    type="primary",
)

# ──────────────────────────────────────────────
# Pipeline Execution
# ──────────────────────────────────────────────
if analyze_clicked:
    if not uploaded_resume:
        st.error("Please upload a resume (PDF) to continue.")
        st.stop()
    if not jd_text.strip():
        st.error("Please paste a job description to continue.")
        st.stop()

    with st.spinner("🔍 Analyzing — extracting, embedding, and reasoning..."):
        try:
            from pipeline import run_pipeline

            result = run_pipeline(
                resume_bytes=uploaded_resume.read(),
                resume_filename=uploaded_resume.name,
                jd_text=jd_text,
                required_experience=required_exp,
                llm_provider=llm_provider,
                enable_llm=enable_llm,
            )
        except Exception as e:
            st.error(f"❌ Pipeline error: {e}")
            st.stop()

    st.markdown("---")
    st.markdown("## 📊 Analysis Results")

    # ── Top Score Row ──────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4, gap="small")
    with c1:
        st.markdown(f"""
        <div class="score-card">
            <div class="score-number">{result['composite_score']}%</div>
            <div class="score-label">ATS Composite Score</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-number" style="color:{get_score_color(result['semantic_score'])}">{result['semantic_score']}%</div>
            <div class="metric-label">Semantic Match</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-number" style="color:{get_score_color(result['skill_coverage_pct'])}">{result['skill_coverage_pct']}%</div>
            <div class="metric-label">Skill Coverage</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-number" style="color:#302b63">{result['experience_years']} yrs</div>
            <div class="metric-label">Experience ({result['experience_gap']})</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Scores Progress Bars ───────────────────────────────────────────
    st.markdown('<div class="section-header">Score Breakdown</div>', unsafe_allow_html=True)
    pcol1, pcol2 = st.columns(2)
    with pcol1:
        st.markdown("**Semantic Match Score**")
        st.progress(int(result['semantic_score']))
        st.markdown("**Skill Coverage**")
        st.progress(int(result['skill_coverage_pct']))
    with pcol2:
        st.markdown("**ATS Composite Score**")
        st.progress(int(result['composite_score']))
        # Experience bar capped at 100%
        exp_pct = min(int((result['experience_years'] / max(result['required_experience'], 1)) * 100), 100)
        st.markdown(f"**Experience Fulfillment ({exp_pct}%)**")
        st.progress(exp_pct)

    # ── Skill Analysis ─────────────────────────────────────────────────
    st.markdown('<div class="section-header">Skill Analysis</div>', unsafe_allow_html=True)
    sk1, sk2, sk3 = st.columns(3)

    with sk1:
        st.markdown(f"**✅ Matched Skills ({len(result['matched_skills'])})**")
        st.markdown(render_skill_pills(result['matched_skills'], 'skill-tag-matched'), unsafe_allow_html=True)

    with sk2:
        st.markdown(f"**❌ Missing Skills ({len(result['missing_skills'])})**")
        st.markdown(render_skill_pills(result['missing_skills'], 'skill-tag-missing'), unsafe_allow_html=True)

    with sk3:
        st.markdown(f"**➕ Additional Skills ({len(result['extra_skills'])})**")
        st.markdown(render_skill_pills(result['extra_skills'], 'skill-tag-extra'), unsafe_allow_html=True)

    # ── Extracted Metadata ─────────────────────────────────────────────
    st.markdown('<div class="section-header">Extracted Profile</div>', unsafe_allow_html=True)
    m1, m2 = st.columns(2)
    with m1:
        st.markdown("**Detected Roles**")
        st.markdown(", ".join(result['roles']) if result['roles'] else "_None detected_")
        st.markdown("**Education Qualifications**")
        st.markdown(", ".join(result['education']).upper() if result['education'] else "_None detected_")
    with m2:
        st.markdown("**JD Required Skills**")
        st.markdown(render_skill_pills(result['jd_skills'], 'skill-tag-extra'), unsafe_allow_html=True)

    # ── LLM Analysis ──────────────────────────────────────────────────
    if enable_llm and result.get("llm_analysis"):
        st.markdown('<div class="section-header">🤖 AI-Powered Evaluation</div>', unsafe_allow_html=True)
        st.markdown(result["llm_analysis"])

    # ── Raw JSON Debug (collapsible) ────────────────────────────────────
    with st.expander("🔧 Raw Analysis Data (JSON)", expanded=False):
        display_result = {k: v for k, v in result.items() if k != "llm_analysis"}
        st.json(display_result)
