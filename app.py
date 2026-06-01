import streamlit as st
import time
from graph.pipeline import build_graph
from agents.orchestrator import orchestrator
from agents.search_agent import search_agent
from agents.reading_agent import reading_agent
from agents.synthesis_agent import synthesis_agent
from agents.report_agent import report_agent
import os
# ── Page Config ──────────────────────────────────────────────
st.set_page_config(
    page_title="Research Synthesis Agent",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

:root {
    --bg:         #0A0E1A;
    --surface:    #111827;
    --surface2:   #1A2236;
    --border:     #1E2D45;
    --blue:       #1A73E8;
    --blue-glow:  rgba(26,115,232,0.15);
    --blue-light: #4A9EFF;
    --green:      #34A853;
    --green-glow: rgba(52,168,83,0.15);
    --text:       #E8EDF5;
    --muted:      #6B7A99;
    --accent:     #FF6B35;
}

html, body, [data-testid="stAppViewContainer"] {
    background-color: var(--bg) !important;
    font-family: 'DM Sans', sans-serif;
    color: var(--text);
}

[data-testid="stSidebar"] {
    background-color: var(--surface) !important;
    border-right: 1px solid var(--border);
}

#MainMenu, footer, header { visibility: hidden; }

.hero {
    background: linear-gradient(135deg, #0D1B35 0%, #0A0E1A 50%, #0D2040 100%);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 48px 40px;
    margin-bottom: 32px;
    position: relative;
    overflow: hidden;
}

.hero::before {
    content: '';
    position: absolute;
    top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(ellipse at 30% 40%, rgba(26,115,232,0.08) 0%, transparent 60%),
                radial-gradient(ellipse at 70% 60%, rgba(52,168,83,0.05) 0%, transparent 60%);
    pointer-events: none;
}

.hero-tag {
    display: inline-block;
    font-family: 'Space Mono', monospace;
    font-size: 11px;
    color: var(--blue-light);
    background: var(--blue-glow);
    border: 1px solid rgba(26,115,232,0.3);
    border-radius: 20px;
    padding: 4px 14px;
    margin-bottom: 20px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.hero h1 {
    font-family: 'DM Sans', sans-serif;
    font-size: 42px;
    font-weight: 600;
    color: var(--text);
    margin: 0 0 12px 0;
    line-height: 1.15;
    letter-spacing: -0.02em;
}

.hero h1 span { color: var(--blue-light); }

.hero p {
    font-size: 16px;
    color: var(--muted);
    margin: 0;
    max-width: 560px;
    line-height: 1.6;
}

.hero-stack {
    display: flex;
    gap: 10px;
    margin-top: 24px;
    flex-wrap: wrap;
}

.stack-tag {
    font-family: 'Space Mono', monospace;
    font-size: 10px;
    color: var(--muted);
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 4px 10px;
    letter-spacing: 0.05em;
}

.stTextArea textarea {
    background-color: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--text) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 15px !important;
    padding: 16px !important;
}

.stTextArea textarea:focus {
    border-color: var(--blue) !important;
    box-shadow: 0 0 0 3px var(--blue-glow) !important;
}

.stButton > button {
    background: var(--blue) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 15px !important;
    font-weight: 600 !important;
    padding: 12px 32px !important;
    width: 100% !important;
    transition: all 0.2s !important;
}

.stButton > button:hover {
    background: var(--blue-light) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 24px rgba(26,115,232,0.3) !important;
}

.pipeline-steps {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 10px;
    margin: 24px 0;
}

.step-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 12px;
    text-align: center;
    transition: all 0.3s;
}

.step-card.active {
    border-color: var(--blue);
    background: var(--blue-glow);
    box-shadow: 0 0 20px rgba(26,115,232,0.15);
}

.step-card.done {
    border-color: var(--green);
    background: var(--green-glow);
}

.step-emoji { font-size: 24px; margin-bottom: 8px; }

.step-name {
    font-family: 'Space Mono', monospace;
    font-size: 10px;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.stats-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin: 24px 0;
}

.stat-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 20px;
    text-align: center;
}

.stat-number {
    font-family: 'Space Mono', monospace;
    font-size: 32px;
    font-weight: 700;
    color: var(--blue-light);
}

.stat-label { font-size: 13px; color: var(--muted); margin-top: 4px; }

.log-terminal {
    background: #050810;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px;
    font-family: 'Space Mono', monospace;
    font-size: 12px;
    color: #4ADE80;
    max-height: 200px;
    overflow-y: auto;
    line-height: 1.8;
}

.success-banner {
    background: linear-gradient(135deg, #0D2A1A, #0A1F14);
    border: 1px solid rgba(52,168,83,0.4);
    border-radius: 12px;
    padding: 20px 24px;
    display: flex;
    align-items: center;
    gap: 16px;
    margin: 24px 0;
}

.success-icon { font-size: 28px; }
.success-text { font-size: 15px; color: #86EFAC; font-weight: 500; }
.success-sub  { font-size: 13px; color: var(--muted); margin-top: 2px; }

[data-testid="stSelectbox"] > div > div {
    background-color: var(--surface) !important;
    border-color: var(--border) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
}
</style>
""", unsafe_allow_html=True)


# ── Build Pipeline ────────────────────────────────────────────
@st.cache_resource
def get_pipeline():
    return build_graph(
        search_fn=search_agent,
        reading_fn=reading_agent,
        synthesis_fn=synthesis_agent,
        report_fn=report_agent,
        orchestrator_fn=orchestrator
    )


# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding: 8px 0 24px 0;'>
        <div style='font-family: Space Mono, monospace; font-size: 11px; color: #1A73E8; letter-spacing: 0.1em; text-transform: uppercase;'>
            ◈ Research Agent
        </div>
        <div style='font-size: 20px; font-weight: 600; color: #E8EDF5; margin-top: 6px;'>
            Configuration
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**Search Settings**")
    max_papers = st.slider("Max Papers to Fetch", min_value=3, max_value=15, value=8,
        help="More papers = deeper review but slower")
    sort_by = st.selectbox("ArXiv Sort By", ["Relevance", "Newest First"], index=0)

    st.markdown("---")
    st.markdown("**Example Queries**")

    examples = [
        "Hallucination reduction techniques in LLMs",
        "Multi-agent systems for healthcare AI",
        "RAG vs fine-tuning for domain adaptation",
        "Diffusion models for medical imaging",
        "Federated learning privacy challenges",
    ]

    for ex in examples:
        if st.button(f"↗ {ex[:35]}", key=ex):
            st.session_state["query_input"] = ex

    st.markdown("---")
    st.markdown("""
    <div style='font-family: Space Mono, monospace; font-size: 10px; color: #6B7A99; line-height: 1.8;'>
        STACK<br>
        LangGraph · Gemini 2.5 Flash<br>
        ArXiv API · Google CSE<br>
        PyMuPDF · Streamlit
    </div>
    """, unsafe_allow_html=True)


# ── Hero ──────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-tag">🧠 Multi-Agent · Google Gemini · LangGraph</div>
    <h1>Research <span>Synthesis</span> Agent</h1>
    <p>Ask any research question. The agent autonomously finds papers, reads them, compares findings, and generates a structured literature review as a PDF.</p>
    <div class="hero-stack">
        <span class="stack-tag">LangGraph</span>
        <span class="stack-tag">Gemini 2.5 Flash</span>
        <span class="stack-tag">ArXiv API</span>
        <span class="stack-tag">Google Search</span>
        <span class="stack-tag">PyMuPDF</span>
        <span class="stack-tag">Vertex AI Ready</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ── Input ─────────────────────────────────────────────────────
col1, col2 = st.columns([3, 1])

with col1:
    query = st.text_area(
        "Research Question",
        value=st.session_state.get("query_input", ""),
        placeholder="e.g. What are the latest techniques for reducing hallucinations in large language models?",
        height=100,
        label_visibility="collapsed"
    )

with col2:
    st.markdown("<div style='height: 12px'></div>", unsafe_allow_html=True)
    run_btn = st.button("🔍  Run Research", type="primary")
    st.markdown("<div style='height: 8px'></div>", unsafe_allow_html=True)
    if st.button("🗑  Clear", type="secondary"):
        st.session_state.clear()
        st.rerun()


# ── Pipeline ──────────────────────────────────────────────────
if run_btn and query.strip():

    st.markdown("---")

    steps = [
        ("🧭", "Orchestrator"),
        ("🔍", "Search"),
        ("📄", "Reading"),
        ("🧠", "Synthesis"),
        ("📝", "Report"),
    ]

    step_placeholder = st.empty()
    log_placeholder  = st.empty()
    logs = []

    def render_steps(active_idx, done_indices):
        cards = ""
        for i, (emoji, name) in enumerate(steps):
            cls       = "done" if i in done_indices else ("active" if i == active_idx else "")
            indicator = "✓"   if i in done_indices else emoji
            cards += f'<div class="step-card {cls}"><div class="step-emoji">{indicator}</div><div class="step-name">{name}</div></div>'
        step_placeholder.markdown(f'<div class="pipeline-steps">{cards}</div>', unsafe_allow_html=True)

    def add_log(msg):
        logs.append(f"$ {msg}")
        log_placeholder.markdown(
            f'<div class="log-terminal">' + '<br>'.join(logs[-8:]) + '</div>',
            unsafe_allow_html=True
        )

    render_steps(0, set())
    add_log(f"Initialising pipeline...")
    add_log(f"Query: {query[:60]}...")

    initial_state = {
        "query":        query,
        "papers_found": [],
        "papers_read":  [],
        "synthesis":    "",
        "final_report": "",
        "current_step": "search",
        "error":        None
    }

    start_time  = time.time()
    final_state = None

    try:
        pipeline = get_pipeline()

        render_steps(0, set())
        add_log("Orchestrator: Analysing query...")

        # ── stream step by step so UI updates live ──
       # accumulate full state across all steps
        final_state = dict(initial_state)

        for step_output in pipeline.stream(initial_state):
            node_name  = list(step_output.keys())[0]
            step_state = list(step_output.values())[0]

            # merge each step's output into full state
            final_state.update(step_state)

            if node_name == "search_agent":
                render_steps(1, {0})
                count = len(final_state.get("papers_found", []))
                add_log(f"Search Agent: Found {count} papers from ArXiv")

            elif node_name == "reading_agent":
                render_steps(2, {0, 1})
                count = len(final_state.get("papers_read", []))
                add_log(f"Reading Agent: Successfully read {count} papers")

            elif node_name == "synthesis_agent":
                render_steps(3, {0, 1, 2})
                add_log("Synthesis Agent: Cross-paper analysis complete")

            elif node_name == "report_agent":
                render_steps(4, {0, 1, 2, 3})
                add_log("Report Agent: Literature review generated")

        if not final_state:
            st.error("Pipeline returned no output")
            st.stop()

        if final_state.get("error"):
            st.error(f"Pipeline Error: {final_state['error']}")
            st.stop()

        # all done
        render_steps(4, {0, 1, 2, 3, 4})
        elapsed = round(time.time() - start_time, 1)
        add_log(f"Done! Completed in {elapsed}s")

        # ── Stats ──
        papers_found = len(final_state.get("papers_found", []))
        papers_read  = len(final_state.get("papers_read",  []))
        word_count   = len(final_state.get("final_report", "").split())

        st.markdown(f"""
        <div class="stats-row">
            <div class="stat-card">
                <div class="stat-number">{papers_found}</div>
                <div class="stat-label">Papers Found</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{papers_read}</div>
                <div class="stat-label">Papers Read</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{word_count}</div>
                <div class="stat-label">Words Generated</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Success Banner ──
        st.markdown(f"""
        <div class="success-banner">
            <div class="success-icon">✅</div>
            <div>
                <div class="success-text">Literature Review Complete</div>
                <div class="success-sub">Generated in {elapsed}s · {papers_read} papers synthesised · PDF saved to outputs/</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Tabs ──
        tab1, tab2, tab3 = st.tabs(["📄 Literature Review", "🔍 Papers Found", "🧠 Raw Synthesis"])

        with tab1:
            st.markdown(final_state["final_report"])

            # PDF download
            report_path = final_state.get("report_path", "")
            if report_path and os.path.exists(report_path):
                with open(report_path, "rb") as f:
                    st.download_button(
                        label="⬇ Download PDF Report",
                        data=f,
                        file_name=f"literature_review_{query[:20].replace(' ','_')}.pdf",
                        mime="application/pdf"
                    )
            else:
                # fallback — offer markdown download
                st.download_button(
                    label="⬇ Download Report (.md)",
                    data=final_state["final_report"],
                    file_name=f"literature_review_{query[:20].replace(' ','_')}.md",
                    mime="text/markdown"
                )

        with tab2:
            st.markdown(f"### {papers_found} Papers Discovered")
            for i, paper in enumerate(final_state.get("papers_found", [])):
                with st.expander(f"{i+1}. {paper.get('title', 'Untitled')[:80]}"):
                    col_a, col_b = st.columns([2, 1])
                    with col_a:
                        st.markdown("**Abstract:**")
                        st.write(paper.get("abstract", paper.get("snippet", "No abstract"))[:500] + "...")
                    with col_b:
                        st.markdown(f"**Authors:** {', '.join(paper.get('authors', ['Unknown']))[:80]}")
                        st.markdown(f"**Published:** {paper.get('published', 'Unknown')}")
                        if paper.get("url"):
                            st.markdown(f"[🔗 Open Paper]({paper['url']})")

        with tab3:
            st.markdown("### Raw Synthesis from Gemini")
            st.markdown(
                f'<div class="log-terminal" style="max-height:500px;color:#93C5FD;font-size:13px;line-height:1.9;">'
                f'{final_state.get("synthesis","").replace(chr(10),"<br>")}</div>',
                unsafe_allow_html=True
            )

    except Exception as e:
        st.error(f"Something went wrong: {str(e)}")
        st.exception(e)

elif run_btn and not query.strip():
    st.warning("Please enter a research question first.")

else:
    st.markdown("""
    <div style='text-align:center;padding:60px 0;color:#6B7A99;'>
        <div style='font-size:48px;margin-bottom:16px;'>🔬</div>
        <div style='font-family:Space Mono,monospace;font-size:13px;letter-spacing:0.08em;text-transform:uppercase;'>
            Enter a research question above to begin
        </div>
        <div style='font-size:14px;margin-top:8px;'>
            The agent will search ArXiv, read papers, and generate a PDF literature review
        </div>
    </div>
    """, unsafe_allow_html=True)
