import html
import time

import streamlit as st

# ── Page config (must be the first Streamlit call) ───────────────────────────
st.set_page_config(
    page_title="ResearchMind · AI Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ── Lazy, cached agent loading ───────────────────────────────────────────────
# The heavy LangChain imports now happen only when you press "Run", and only
# once per server session. This is what makes the page appear instantly.
@st.cache_resource(show_spinner=False)
def load_agents():
    from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain
    return build_search_agent(), build_reader_agent(), writer_chain, critic_chain


# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@600;700;800&family=DM+Mono:wght@400;500&family=DM+Sans:wght@300;400;500&display=swap');

/* ── Force dark everywhere, whatever the browser/OS theme is ── */
html { color-scheme: dark; }
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background-color: #0a0a0f;
    background-image:
        radial-gradient(ellipse 80% 50% at 20% -10%, rgba(255,140,50,0.12) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 110%, rgba(255,80,30,0.08) 0%, transparent 55%);
}
.stApp, .stApp p, .stApp li, .stApp label,
.stMarkdown, .stMarkdown p, .stMarkdown li {
    color: #e8e4dc;
}
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
    color: #f0ebe0;
}

/* ── Hide default streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem 4rem; max-width: 1200px; }

/* ── Never dim the page while the pipeline runs ── */
[data-stale="true"],
div[data-stale="true"],
.element-container[data-stale="true"] {
    opacity: 1 !important;
    transition: none !important;
}

/* ── Hero header ── */
.hero { text-align: center; padding: 3.5rem 0 2.5rem; }
.hero-eyebrow {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem; font-weight: 500;
    letter-spacing: 0.25em; text-transform: uppercase;
    color: #ff8c32; margin-bottom: 1rem;
}
.hero h1 {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.8rem, 6vw, 5rem);
    font-weight: 800; line-height: 1.0;
    letter-spacing: -0.03em; color: #f0ebe0;
    margin: 0 0 1rem;
}
.hero h1 span { color: #ff8c32; }
.hero-sub {
    font-size: 1.05rem; font-weight: 300; color: #a09890;
    max-width: 520px; margin: 0 auto; line-height: 1.65;
}
.divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,140,50,0.3), transparent);
    margin: 2rem 0;
}

/* ── Bordered containers act as cards (input card, report, feedback) ── */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,140,50,0.18) !important;
    border-radius: 16px !important;
    padding: 0.6rem 0.8rem !important;
}

/* ── Text input: dark box + visible light text ── */
.stTextInput [data-baseweb="input"],
.stTextInput [data-baseweb="base-input"],
.stTextInput [data-testid="stTextInputRootElement"],
.stTextInput [data-baseweb="input"] > div,
.stTextInput [data-baseweb="base-input"] > div {
    background: #16161e !important;
    background-color: #16161e !important;
    border-radius: 10px !important;
}
.stTextInput [data-testid="stTextInputRootElement"] {
    border: 1px solid rgba(255,140,50,0.35) !important;
}
.stTextInput [data-testid="stTextInputRootElement"]:focus-within {
    border-color: #ff8c32 !important;
    box-shadow: 0 0 0 3px rgba(255,140,50,0.15) !important;
}
.stTextInput input {
    background: transparent !important;
    background-color: transparent !important;
    color: #f0ebe0 !important;
    -webkit-text-fill-color: #f0ebe0 !important;
    caret-color: #ff8c32 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 1rem !important;
    padding: 0.75rem 1rem !important;
    border: none !important;
}
.stTextInput input::placeholder {
    color: #7a726a !important;
    -webkit-text-fill-color: #7a726a !important;
    opacity: 1 !important;
}
.stTextInput input:-webkit-autofill {
    -webkit-box-shadow: 0 0 0 1000px #16161e inset !important;
    -webkit-text-fill-color: #f0ebe0 !important;
}
.stTextInput label, .stTextInput label p {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.15em !important;
    text-transform: uppercase !important;
    color: #ff8c32 !important;
    font-weight: 500 !important;
}

/* ── Button ── */
.stButton > button {
    background: linear-gradient(135deg, #ff8c32 0%, #ff5a1a 100%) !important;
    color: #0a0a0f !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.7rem 2.2rem !important;
    box-shadow: 0 4px 20px rgba(255,140,50,0.3) !important;
    width: 100%;
}
.stButton > button p { color: #0a0a0f !important; }
.stButton > button:hover { opacity: 0.92 !important; }

/* ── Pipeline step cards ── */
.step-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 1.3rem 1.6rem;
    margin-bottom: 1rem;
    position: relative;
    overflow: hidden;
}
.step-card.active { border-color: rgba(255,140,50,0.45); background: rgba(255,140,50,0.05); }
.step-card.done   { border-color: rgba(80,200,120,0.3);  background: rgba(80,200,120,0.03); }
.step-card::before {
    content: ''; position: absolute; left: 0; top: 0; bottom: 0;
    width: 3px; background: rgba(255,255,255,0.05);
}
.step-card.active::before { background: #ff8c32; }
.step-card.done::before   { background: #50c878; }
.step-header { display: flex; align-items: center; gap: 0.8rem; margin-bottom: 0.3rem; }
.step-num {
    font-family: 'DM Mono', monospace; font-size: 0.68rem;
    letter-spacing: 0.15em; color: #ff8c32; opacity: 0.8;
}
.step-title { font-family: 'Syne', sans-serif; font-size: 0.95rem; font-weight: 700; color: #f0ebe0; }
.step-status {
    margin-left: auto; font-family: 'DM Mono', monospace;
    font-size: 0.68rem; letter-spacing: 0.1em;
}
.status-waiting { color: #777; }
.status-running { color: #ff8c32; }
.status-done    { color: #50c878; }
.step-desc { font-size: 0.82rem; color: #8a8178; margin-top: 0.3rem; }

/* ── Result panels ── */
.result-panel-title {
    font-family: 'DM Mono', monospace; font-size: 0.7rem;
    letter-spacing: 0.2em; text-transform: uppercase;
    color: #ff8c32; margin-bottom: 0.8rem; padding-bottom: 0.6rem;
    border-bottom: 1px solid rgba(255,140,50,0.15);
}
.result-content {
    font-size: 0.92rem; line-height: 1.8; color: #cdc8bf;
    white-space: pre-wrap; font-family: 'DM Sans', sans-serif;
}
.panel-label {
    font-family: 'DM Mono', monospace; font-size: 0.7rem;
    letter-spacing: 0.2em; text-transform: uppercase;
    margin-bottom: 0.8rem; padding-bottom: 0.6rem;
}
.panel-label.orange { color: #ff8c32; border-bottom: 1px solid rgba(255,140,50,0.15); }
.panel-label.green  { color: #50c878; border-bottom: 1px solid rgba(80,200,120,0.15); }

.stSpinner > div { color: #ff8c32 !important; }

details summary {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.75rem !important;
    color: #a09890 !important;
}

.section-heading {
    font-family: 'Syne', sans-serif; font-size: 1.3rem; font-weight: 700;
    color: #f0ebe0; margin: 0 0 1rem;
}
.chips { display: flex; gap: 0.5rem; flex-wrap: wrap; align-items: center; margin-top: 1rem; }
.chips .try { font-family: 'DM Mono', monospace; font-size: 0.68rem; color: #7a726a; letter-spacing: 0.1em; }
.chip {
    background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08);
    border-radius: 6px; padding: 0.25rem 0.7rem; font-size: 0.75rem; color: #a09890;
}
.notice {
    font-family: 'DM Mono', monospace; font-size: 0.72rem; color: #7a726a;
    text-align: center; margin-top: 3rem; letter-spacing: 0.08em;
}
</style>
""", unsafe_allow_html=True)


# ── Pipeline definition + card renderer ──────────────────────────────────────
STEPS = [
    ("search", "01", "Search Agent", "Gathers recent web information"),
    ("reader", "02", "Reader Agent", "Scrapes & extracts deep content"),
    ("writer", "03", "Writer Chain", "Drafts the full research report"),
    ("critic", "04", "Critic Chain", "Reviews & scores the report"),
]
STATUS = {
    "waiting": ("WAITING", "status-waiting", ""),
    "running": ("● RUNNING", "status-running", "active"),
    "done":    ("✓ DONE", "status-done", "done"),
}


def card_html(num, title, state, desc):
    label, status_cls, card_cls = STATUS[state]
    return (
        f'<div class="step-card {card_cls}">'
        f'<div class="step-header">'
        f'<span class="step-num">{num}</span>'
        f'<span class="step-title">{title}</span>'
        f'<span class="step-status {status_cls}">{label}</span>'
        f'</div>'
        f'<div class="step-desc">{desc}</div>'
        f'</div>'
    )


def draw_pipeline(slots, states):
    for key, num, title, desc in STEPS:
        slots[key].markdown(card_html(num, title, states[key], desc), unsafe_allow_html=True)


# ── Session state ─────────────────────────────────────────────────────────────
if "results" not in st.session_state:
    st.session_state.results = {}


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
<div class="hero-eyebrow">Multi-Agent AI System</div>
<h1>Research<span>Mind</span></h1>
<p class="hero-sub">Four specialized AI agents collaborate — searching, scraping, writing,
and critiquing — to deliver a polished research report on any topic.</p>
</div>
<div class="divider"></div>
""", unsafe_allow_html=True)


# ── Layout: input left, pipeline right ───────────────────────────────────────
col_input, _spacer, col_pipeline = st.columns([5, 0.5, 4])

with col_input:
    with st.container(border=True):
        topic = st.text_input(
            "Research Topic",
            placeholder="e.g. Quantum computing breakthroughs in 2025",
        )
        run_btn = st.button("⚡  Run Research Pipeline", use_container_width=True)

    st.markdown(
        '<div class="chips"><span class="try">TRY →</span>'
        '<span class="chip">LLM agents 2025</span>'
        '<span class="chip">CRISPR gene editing</span>'
        '<span class="chip">Fusion energy progress</span></div>',
        unsafe_allow_html=True,
    )

with col_pipeline:
    st.markdown('<div class="section-heading">Pipeline</div>', unsafe_allow_html=True)
    slots = {key: st.empty() for key, *_ in STEPS}

# Initial card state (done if results already exist from a previous run)
states = {key: ("done" if key in st.session_state.results else "waiting") for key, *_ in STEPS}
draw_pipeline(slots, states)


# ── Run pipeline (inline, with live card updates) ────────────────────────────
if run_btn:
    if not topic.strip():
        st.warning("Please enter a research topic first.")
    else:
        topic_val = topic.strip()
        results = {}
        st.session_state.results = {}
        states = {key: "waiting" for key, *_ in STEPS}
        draw_pipeline(slots, states)

        try:
            with st.spinner("Loading AI agents (only slow the first time)…"):
                search_agent, reader_agent, writer_chain, critic_chain = load_agents()

            # Step 1: Search
            states["search"] = "running"; draw_pipeline(slots, states)
            sr = search_agent.invoke({
                "messages": [("user", f"Find recent, reliable and detailed information about: {topic_val}")]
            })
            results["search"] = sr["messages"][-1].content
            states["search"] = "done"; draw_pipeline(slots, states)

            # Step 2: Reader
            states["reader"] = "running"; draw_pipeline(slots, states)
            rr = reader_agent.invoke({
                "messages": [("user",
                    f"Based on the following search results about '{topic_val}', "
                    f"pick the most relevant URL and scrape it for deeper content.\n\n"
                    f"Search Results:\n{results['search'][:800]}"
                )]
            })
            results["reader"] = rr["messages"][-1].content
            states["reader"] = "done"; draw_pipeline(slots, states)

            # Step 3: Writer
            states["writer"] = "running"; draw_pipeline(slots, states)
            research_combined = (
                f"SEARCH RESULTS:\n{results['search']}\n\n"
                f"DETAILED SCRAPED CONTENT:\n{results['reader']}"
            )
            results["writer"] = writer_chain.invoke({
                "topic": topic_val,
                "research": research_combined,
            })
            states["writer"] = "done"; draw_pipeline(slots, states)

            # Step 4: Critic
            states["critic"] = "running"; draw_pipeline(slots, states)
            results["critic"] = critic_chain.invoke({"report": results["writer"]})
            states["critic"] = "done"; draw_pipeline(slots, states)

        except Exception as e:
            st.error(f"Pipeline stopped: {e}")
        finally:
            # Keep whatever finished, even if a later step failed
            st.session_state.results = dict(results)


# ── Results display ───────────────────────────────────────────────────────────
r = st.session_state.results

if r:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Results</div>', unsafe_allow_html=True)

    if "search" in r:
        with st.expander("🔍 Search Results (raw)", expanded=False):
            st.markdown(
                '<div class="result-panel-title">Search Agent Output</div>'
                f'<div class="result-content">{html.escape(str(r["search"]))}</div>',
                unsafe_allow_html=True,
            )

    if "reader" in r:
        with st.expander("📄 Scraped Content (raw)", expanded=False):
            st.markdown(
                '<div class="result-panel-title">Reader Agent Output</div>'
                f'<div class="result-content">{html.escape(str(r["reader"]))}</div>',
                unsafe_allow_html=True,
            )

    if "writer" in r:
        with st.container(border=True):
            st.markdown('<div class="panel-label orange">📝 Final Research Report</div>',
                        unsafe_allow_html=True)
            st.markdown(r["writer"])
        st.download_button(
            label="⬇  Download Report (.md)",
            data=r["writer"],
            file_name=f"research_report_{int(time.time())}.md",
            mime="text/markdown",
        )

    if "critic" in r:
        with st.container(border=True):
            st.markdown('<div class="panel-label green">🧐 Critic Feedback</div>',
                        unsafe_allow_html=True)
            st.markdown(r["critic"])


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="notice">ResearchMind · Powered by LangChain multi-agent pipeline · Built with Streamlit</div>
""", unsafe_allow_html=True)