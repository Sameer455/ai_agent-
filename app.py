"""
app.py - DEMO Streamlit frontend for AI ATS Analyzer.
Supports: Groq (cloud), Ollama (local), or BOTH side-by-side for comparison.
Run: streamlit run app.py
"""

import os
import json
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI ATS Analyzer — Demo",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Premium CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ── Hero header ── */
.hero {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    padding: 2.2rem 2.5rem;
    border-radius: 16px;
    margin-bottom: 1.5rem;
    text-align: center;
    box-shadow: 0 8px 32px rgba(102,126,234,0.25);
}
.hero h1 { color: #fff; font-size: 2.4rem; font-weight: 800; margin:0; letter-spacing:-1px; }
.hero p  { color: rgba(255,255,255,0.7); font-size: 1rem; margin-top: 0.4rem; }
.hero .badge {
    display:inline-block; background:rgba(255,255,255,0.12);
    color:#a5b4fc; border:1px solid rgba(165,180,252,0.3);
    border-radius:20px; padding:3px 14px; font-size:0.8rem;
    margin: 0.6rem 3px 0; font-weight:500;
}

/* ── Score cards ── */
.score-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 14px; padding: 1.5rem;
    text-align: center; color: white;
    box-shadow: 0 4px 20px rgba(102,126,234,0.35);
}
.score-card .score-number { font-size: 3rem; font-weight: 800; line-height: 1; }
.score-card .score-label  { font-size: 0.8rem; opacity: 0.85; margin-top: 0.3rem;
    text-transform: uppercase; letter-spacing: 0.5px; }

.metric-card {
    background: #f8f9ff; border: 1px solid #e8eaf6;
    border-radius: 12px; padding: 1.2rem; text-align: center;
}
.metric-card .metric-number { font-size: 2rem; font-weight: 700; color: #302b63; }
.metric-card .metric-label  { font-size: 0.78rem; color: #666;
    text-transform: uppercase; letter-spacing: 0.3px; }

/* ── Skill pills ── */
.skill-tag-matched { display:inline-block; background:#d1fae5; color:#065f46;
    border:1px solid #6ee7b7; border-radius:20px; padding:3px 12px;
    font-size:0.78rem; margin:3px; font-weight:500; }
.skill-tag-missing { display:inline-block; background:#fee2e2; color:#991b1b;
    border:1px solid #fca5a5; border-radius:20px; padding:3px 12px;
    font-size:0.78rem; margin:3px; font-weight:500; }
.skill-tag-extra { display:inline-block; background:#dbeafe; color:#1e40af;
    border:1px solid #93c5fd; border-radius:20px; padding:3px 12px;
    font-size:0.78rem; margin:3px; font-weight:500; }

/* ── Section header ── */
.section-header {
    font-size: 1rem; font-weight: 700; color: #2d2b55;
    border-left: 4px solid #667eea; padding-left: 0.75rem;
    margin: 1.5rem 0 0.75rem 0;
}

/* ── LLM analysis box ── */
.llm-box {
    background: #f4f3ff; border: 1px solid #d0cefc;
    border-radius: 12px; padding: 1.5rem; line-height: 1.75;
}

/* ── Provider badges ── */
.provider-groq   { background:#f0fdf4; border:1px solid #86efac; color:#166534;
    border-radius:8px; padding:6px 14px; font-size:0.82rem; font-weight:600; }
.provider-ollama { background:#eff6ff; border:1px solid #93c5fd; color:#1d4ed8;
    border-radius:8px; padding:6px 14px; font-size:0.82rem; font-weight:600; }

/* ── Comparison columns ── */
.compare-col {
    background:#fafafa; border:1px solid #e5e7eb;
    border-radius:12px; padding:1rem 1.25rem;
}

/* Streamlit overrides */
.block-container { padding-top: 1rem; }
.stButton>button { border-radius: 10px !important; font-weight: 600 !important; }
</style>
""", unsafe_allow_html=True)


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>🎯 AI ATS Analyzer</h1>
  <p>Semantic Resume-to-Job Matching · Skill Gap Analysis · LLM-Powered Insights</p>
  <span class="badge">🟢 Embeddings</span>
  <span class="badge">🔮 Fuzzy Matching</span>
  <span class="badge">🤖 Groq / Ollama</span>
  <span class="badge">📊 Demo Mode</span>
</div>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────
def render_pills(skills: list, cls: str) -> str:
    if not skills:
        return "<em style='color:#999'>None detected</em>"
    return " ".join(f'<span class="{cls}">{s}</span>' for s in skills)

def score_color(s: float) -> str:
    if s >= 70: return "#059669"
    if s >= 50: return "#d97706"
    return "#dc2626"

def safe_int(v) -> int:
    try: return min(max(int(v), 0), 100)
    except: return 0


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    st.markdown("---")

    # ── Mode selector ──
    st.markdown("### 🔀 Mode")
    mode = st.radio(
        "Run mode",
        options=["Single Provider", "🔬 Compare Groq vs Ollama"],
        index=0,
        label_visibility="collapsed",
    )
    compare_mode = (mode == "🔬 Compare Groq vs Ollama")

    st.markdown("---")

    # ── Provider selector (single mode) ──
    if not compare_mode:
        st.markdown("### 🤖 LLM Provider")
        llm_provider = st.selectbox(
            "Provider",
            options=["groq", "ollama", "openai"],
            index=0,
            format_func=lambda x: {"groq": "⚡ Groq (Cloud — Fast)", "ollama": "🏠 Ollama (Local)", "openai": "🧠 OpenAI (Cloud)"}[x],
            label_visibility="collapsed",
        )
    else:
        llm_provider = "groq"   # placeholder; both run in compare mode

    st.markdown("---")

    # ── Groq API Key ──
    st.markdown("### 🔑 Groq API Key")
    groq_key_input = st.text_input(
        "Groq Key",
        type="password",
        value=os.getenv("GROQ_API_KEY", ""),
        placeholder="gsk_...",
        label_visibility="collapsed",
        help="Get a free key at console.groq.com",
    )
    if groq_key_input:
        os.environ["GROQ_API_KEY"] = groq_key_input
        st.success("✅ Groq key set")
    else:
        st.warning("⚠️ No Groq key — Ollama only")

    # ── Ollama status ──
    if not compare_mode and llm_provider == "ollama" or compare_mode:
        st.markdown("---")
        st.markdown("### 🏠 Ollama Status")
        if st.button("🔍 Check Ollama", use_container_width=True):
            try:
                import httpx
                r = httpx.get("http://localhost:11434/api/tags", timeout=3)
                if r.status_code == 200:
                    models = [m["name"] for m in r.json().get("models", [])]
                    st.success(f"✅ Running — {len(models)} model(s)")
                    if models:
                        st.caption(", ".join(models[:5]))
            except:
                st.error("❌ Ollama not running\n`ollama serve`")

    st.markdown("---")

    # ── OpenAI key (single mode only) ──
    if not compare_mode and llm_provider == "openai":
        st.markdown("### 🔑 OpenAI API Key")
        oa_key = st.text_input("OpenAI Key", type="password", label_visibility="collapsed")
        if oa_key:
            os.environ["OPENAI_API_KEY"] = oa_key
            st.success("✅ OpenAI key set")

    st.markdown("---")

    # ── Options ──
    st.markdown("### 📐 Options")
    enable_llm = st.toggle("Enable AI Analysis (LLM)", value=True)
    required_exp = st.number_input(
        "Required Experience (years)",
        min_value=0.0, max_value=30.0, value=2.0, step=0.5,
    )

    st.markdown("---")
    st.caption("Pipeline: PDF → NLP → Embeddings → Fuzzy Skills → LLM → Report")


# ── Upload area ───────────────────────────────────────────────────────────────
col_l, col_r = st.columns(2, gap="large")
with col_l:
    st.markdown("#### 📄 Upload Resume (PDF)")
    uploaded = st.file_uploader("Resume", type=["pdf"], label_visibility="collapsed")
    if uploaded:
        st.success(f"✅ **{uploaded.name}** — {round(uploaded.size/1024, 1)} KB")

with col_r:
    st.markdown("#### 📋 Paste Job Description")
    jd_text = st.text_area(
        "JD", placeholder="Paste the full job description here...",
        height=220, label_visibility="collapsed",
    )
    if jd_text:
        st.caption(f"📝 {len(jd_text.split())} words")

st.markdown("")

# ── Run button ────────────────────────────────────────────────────────────────
run_btn = st.button("🚀  Analyze Resume", use_container_width=True, type="primary")


# ── Pipeline helper ───────────────────────────────────────────────────────────
def run(provider: str, resume_bytes: bytes, filename: str) -> dict:
    from pipeline import run_pipeline
    return run_pipeline(
        resume_bytes=resume_bytes,
        resume_filename=filename,
        jd_text=jd_text,
        required_experience=required_exp,
        llm_provider=provider,
        enable_llm=enable_llm,
    )


# ── Result renderer ───────────────────────────────────────────────────────────
def render_result(result: dict, provider_label: str = ""):
    if provider_label:
        cls = "provider-groq" if "groq" in provider_label.lower() else "provider-ollama"
        st.markdown(f'<span class="{cls}">📡 {provider_label}</span>', unsafe_allow_html=True)
        st.markdown("")

    # Score row
    c1, c2, c3, c4 = st.columns(4, gap="small")
    with c1:
        st.markdown(f"""
        <div class="score-card">
          <div class="score-number">{result.get('composite_score', 0)}%</div>
          <div class="score-label">ATS Composite</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        ss = result.get('semantic_score', 0)
        st.markdown(f"""
        <div class="metric-card">
          <div class="metric-number" style="color:{score_color(ss)}">{ss}%</div>
          <div class="metric-label">Semantic Match</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        sk = result.get('skill_coverage_pct', 0)
        st.markdown(f"""
        <div class="metric-card">
          <div class="metric-number" style="color:{score_color(sk)}">{sk}%</div>
          <div class="metric-label">Skill Coverage</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        ey = result.get('experience_years', 0)
        eg = result.get('experience_gap', '')
        st.markdown(f"""
        <div class="metric-card">
          <div class="metric-number" style="color:#302b63">{ey} yrs</div>
          <div class="metric-label">Experience ({eg})</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Progress bars
    st.markdown('<div class="section-header">Score Breakdown</div>', unsafe_allow_html=True)
    p1, p2 = st.columns(2)
    with p1:
        st.markdown("**Semantic Match**")
        st.progress(safe_int(result.get('semantic_score', 0)))
        st.markdown("**Skill Coverage**")
        st.progress(safe_int(result.get('skill_coverage_pct', 0)))
    with p2:
        st.markdown("**ATS Composite**")
        st.progress(safe_int(result.get('composite_score', 0)))
        req = max(result.get('required_experience', 1), 1)
        exp_pct = min(int((result.get('experience_years', 0) / req) * 100), 100)
        st.markdown(f"**Experience ({exp_pct}%)**")
        st.progress(exp_pct)

    # Skills
    st.markdown('<div class="section-header">Skill Analysis</div>', unsafe_allow_html=True)
    sk1, sk2, sk3 = st.columns(3)
    with sk1:
        matched = result.get('matched_skills', [])
        st.markdown(f"**✅ Matched ({len(matched)})**")
        st.markdown(render_pills(matched, 'skill-tag-matched'), unsafe_allow_html=True)
    with sk2:
        missing = result.get('missing_skills', [])
        st.markdown(f"**❌ Missing ({len(missing)})**")
        st.markdown(render_pills(missing, 'skill-tag-missing'), unsafe_allow_html=True)
    with sk3:
        extra = result.get('extra_skills', [])
        st.markdown(f"**➕ Additional ({len(extra)})**")
        st.markdown(render_pills(extra, 'skill-tag-extra'), unsafe_allow_html=True)

    # Profile
    st.markdown('<div class="section-header">Extracted Profile</div>', unsafe_allow_html=True)
    m1, m2 = st.columns(2)
    with m1:
        st.markdown("**Detected Roles**")
        roles = result.get('roles', [])
        st.markdown(", ".join(roles) if roles else "_None detected_")
        st.markdown("**Education**")
        edu = result.get('education', [])
        st.markdown(", ".join(edu).upper() if edu else "_None detected_")
    with m2:
        st.markdown("**JD Required Skills**")
        st.markdown(render_pills(result.get('jd_skills', []), 'skill-tag-extra'), unsafe_allow_html=True)

    # LLM Analysis
    if enable_llm and result.get("llm_analysis"):
        st.markdown('<div class="section-header">🤖 AI-Powered Evaluation</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="llm-box">{result["llm_analysis"]}</div>',
            unsafe_allow_html=True
        )

    # Download JSON
    export = {k: v for k, v in result.items() if k != "llm_analysis"}
    st.download_button(
        "⬇️ Download Result JSON",
        data=json.dumps(result, indent=2, default=str),
        file_name=f"ats_result_{provider_label.replace(' ','_').lower() or 'result'}.json",
        mime="application/json",
    )

    with st.expander("🔧 Raw Analysis Data (JSON)", expanded=False):
        st.json(export)


# ── Execution ─────────────────────────────────────────────────────────────────
if run_btn:
    if not uploaded:
        st.error("⚠️ Please upload a resume PDF first.")
        st.stop()
    if not jd_text.strip():
        st.error("⚠️ Please paste a job description.")
        st.stop()

    resume_bytes = uploaded.read()

    st.markdown("---")
    st.markdown("## 📊 Analysis Results")

    # ── Comparison mode ──────────────────────────────────────────────────────
    if compare_mode:
        if not groq_key_input:
            st.warning("⚠️ Groq API key not set — only Ollama will run.")

        left, right = st.columns(2, gap="large")

        groq_result = ollama_result = None

        with left:
            st.markdown("### ⚡ Groq (Cloud)")
            if groq_key_input:
                with st.spinner("Running Groq analysis..."):
                    try:
                        groq_result = run("groq", resume_bytes, uploaded.name)
                        render_result(groq_result, "Groq — llama-3.1-8b-instant")
                    except Exception as e:
                        st.error(f"Groq error: {e}")
            else:
                st.info("Set a Groq API key in the sidebar to enable cloud analysis.")

        with right:
            st.markdown("### 🏠 Ollama (Local)")
            with st.spinner("Running Ollama analysis..."):
                try:
                    ollama_result = run("ollama", resume_bytes, uploaded.name)
                    render_result(ollama_result, "Ollama — llama3.1 (local)")
                except Exception as e:
                    st.error(f"Ollama error: {e}")

        # ── Delta table ──────────────────────────────────────────────────────
        if groq_result and ollama_result:
            st.markdown("---")
            st.markdown("### 🔬 Score Comparison")
            metrics = ["composite_score", "semantic_score", "skill_coverage_pct"]
            labels  = ["ATS Composite", "Semantic Match", "Skill Coverage"]
            c1, c2, c3 = st.columns(3)
            for col, m, label in zip([c1, c2, c3], metrics, labels):
                g = groq_result.get(m, 0)
                o = ollama_result.get(m, 0)
                delta = round(g - o, 1)
                with col:
                    st.metric(f"{label}", f"G: {g}%", delta=f"{delta:+.1f}% vs Ollama")

    # ── Single mode ──────────────────────────────────────────────────────────
    else:
        provider_label = {
            "groq":   "⚡ Groq — llama-3.1-8b-instant",
            "ollama": "🏠 Ollama — llama3.1 (local)",
            "openai": "🧠 OpenAI — gpt-4o-mini",
        }.get(llm_provider, llm_provider)

        with st.spinner(f"🔍 Running {provider_label} analysis..."):
            try:
                result = run(llm_provider, resume_bytes, uploaded.name)
            except Exception as e:
                st.error(f"❌ Pipeline error: {e}")
                st.stop()

        render_result(result, provider_label)
