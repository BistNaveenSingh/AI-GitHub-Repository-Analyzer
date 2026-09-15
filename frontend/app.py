"""
Streamlit Frontend — AI GitHub Repository Analyzer Dashboard.

Professional dashboard styled with a Figma-inspired warm palette (#FFFCF2 canvas,
#252422 text, #403D39 sidebar, #EB5E28 accent) and Material Symbols.
"""
import streamlit as st
import requests
import plotly.express as px
import plotly.graph_objects as go
import time
import os

# ── Page Configuration ──────────────────────────────────────────────

st.set_page_config(
    page_title="AI GitHub Repository Analyzer",
    page_icon=":material/terminal:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ──────────────────────────────────────────────────────

st.markdown("""
<style>
    /* Global Base */
    html, body, [data-testid="stAppViewContainer"] {
        background-color: #FFFCF2;
        color: #252422;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
        font-size: 18px !important;
    }

    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1240px;
    }

    /* Header styling */
    .main-header {
        text-align: center;
        padding: 1.5rem 0 1.25rem 0;
        border-bottom: 1px solid #E6DFD3;
        margin-bottom: 1.5rem;
    }
    .main-header h1 {
        color: #252422;
        font-size: 2.2rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin-bottom: 0.35rem;
    }
    .main-header p {
        color: #66615B;
        font-size: 1.05rem;
        margin: 0;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E6DFD3;
        border-top: 3px solid #EB5E28;
        padding: 1rem 1.1rem;
        border-radius: 8px;
        box-shadow: 0 1px 3px rgba(37, 36, 34, 0.05);
    }
    div[data-testid="stMetric"] label {
        color: #66615B !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        font-size: 0.75rem !important;
        letter-spacing: 0.04em;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #252422 !important;
        font-weight: 700 !important;
        font-size: 1.65rem !important;
    }

    /* Repository Meta Info Bar */
    .repo-info-card {
        background: #FFFFFF;
        border: 1px solid #E6DFD3;
        border-radius: 8px;
        padding: 0.85rem 1.25rem;
        margin-bottom: 1.25rem;
    }

    /* Score card */
    .score-card {
        text-align: center;
        padding: 1.75rem 1rem;
        border-radius: 12px;
        margin: 0.5rem 0 1rem 0;
        box-shadow: 0 2px 4px rgba(37, 36, 34, 0.04);
    }
    .score-high {
        background: #EBF5EE;
        border: 1px solid #A3D9B1;
        color: #2B7A4B;
    }
    .score-medium {
        background: #FDF2E9;
        border: 1px solid #F8C291;
        color: #C05621;
    }
    .score-low {
        background: #FDF0F0;
        border: 1px solid #F5B7B7;
        color: #C53030;
    }

    .score-card h2 {
        font-size: 3.2rem;
        margin: 0;
        font-weight: 800;
        line-height: 1;
    }
    .score-card p {
        margin: 0.4rem 0 0 0;
        font-size: 1rem;
        font-weight: 600;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #403D39 !important;
        border-right: 1px solid #56524D;
    }
    section[data-testid="stSidebar"] * {
        color: #FFFCF2 !important;
    }
    section[data-testid="stSidebar"] .stTextInput input {
        background-color: #2B2825 !important;
        color: #FFFCF2 !important;
        border: 1px solid #5C5852 !important;
        border-radius: 6px;
    }
    section[data-testid="stSidebar"] .stTextInput input:focus {
        border-color: #EB5E28 !important;
        box-shadow: 0 0 0 1px #EB5E28 !important;
    }
    section[data-testid="stSidebar"] hr {
        border-color: #56524D !important;
    }
    section[data-testid="stSidebar"] button[kind="primary"] {
        background-color: #EB5E28 !important;
        border-color: #EB5E28 !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }
    section[data-testid="stSidebar"] button[kind="primary"]:hover {
        background-color: #D54F1C !important;
        border-color: #D54F1C !important;
    }

    /* Tree view */
    .tree-view {
        font-family: 'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, 'Courier New', monospace;
        font-size: 0.9rem;
        background: #252422;
        color: #FFFCF2;
        padding: 1.25rem 1.5rem;
        border-radius: 8px;
        border: 1px solid #403D39;
        overflow-x: auto;
        white-space: pre !important;
        line-height: 1.7;
        max-height: 540px;
        overflow-y: auto;
    }

    /* Enhanced Large Tab Navigation Bar */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px !important;
        border-bottom: 2px solid #E6DFD3 !important;
        padding-top: 0.5rem !important;
        padding-bottom: 4px !important;
        margin-bottom: 1.75rem !important;
    }
    .stTabs [data-baseweb="tab"] {
        height: auto !important;
        padding: 14px 26px !important;
        border-radius: 8px 8px 0 0 !important;
        color: #5A5550 !important;
        font-size: 1.15rem !important;
        font-weight: 600 !important;
        letter-spacing: -0.01em !important;
        background-color: transparent !important;
        transition: all 0.2s ease !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background-color: #F6F2E9 !important;
        color: #252422 !important;
    }
    .stTabs [data-baseweb="tab"] [data-testid="stMarkdownContainer"] p {
        font-size: 1.15rem !important;
        font-weight: 600 !important;
        line-height: 1.4 !important;
        margin: 0 !important;
    }
    .stTabs [data-baseweb="tab"] span[translate="no"],
    .stTabs [data-baseweb="tab"] [data-testid="stIconMaterial"] {
        font-size: 1.35rem !important;
        vertical-align: -0.15em !important;
    }
    .stTabs [aria-selected="true"] {
        color: #EB5E28 !important;
        font-weight: 700 !important;
        border-bottom: 3px solid #EB5E28 !important;
        background-color: #FFF8F4 !important;
    }
    .stTabs [aria-selected="true"] [data-testid="stMarkdownContainer"] p {
        color: #EB5E28 !important;
        font-weight: 700 !important;
    }
    .stTabs [aria-selected="true"] span[translate="no"],
    .stTabs [aria-selected="true"] [data-testid="stIconMaterial"] {
        color: #EB5E28 !important;
    }

    /* Hide default streamlit menu/footer but keep header transparent so sidebar toggle works */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {
        background-color: transparent !important;
    }

    /* Ensure sidebar expand/toggle button is always visible when collapsed */
    [data-testid="stSidebarCollapsedControl"] {
        visibility: visible !important;
        display: flex !important;
        z-index: 1000001 !important;
    }
    [data-testid="stSidebarCollapsedControl"] button {
        background-color: #FFFFFF !important;
        color: #252422 !important;
        border: 1px solid #E6DFD3 !important;
        border-radius: 6px !important;
        box-shadow: 0 1px 3px rgba(37, 36, 34, 0.08) !important;
        transition: all 0.2s ease;
    }
    /* ── Gooey Metaball Loader (Theme Matched - Full Area) ────────────── */
    .loader-stage-card {
        background: #FFFFFF;
        border: 1px solid #E6DFD3;
        border-top: 5px solid #EB5E28;
        border-radius: 16px;
        padding: 3.5rem 4rem;
        max-width: 1060px;
        width: 100%;
        margin: 1.5rem auto 3rem auto;
        box-shadow: 0 16px 48px rgba(37, 36, 34, 0.08);
        min-height: 420px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .loader-top-row {
        display: flex;
        align-items: center;
        gap: 3rem;
    }
    .gooey-loader {
        filter: url(#goo);
        position: relative;
        width: 200px;
        height: 120px;
        flex-shrink: 0;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .gooey-loader .ball-main {
        position: absolute;
        width: 72px;
        height: 72px;
        background: #EB5E28;
        border-radius: 50%;
        left: 64px;
        top: 24px;
        animation: pulse-main 2.2s ease-in-out infinite;
    }
    .gooey-loader .ball-sub {
        position: absolute;
        width: 42px;
        height: 42px;
        background: #EB5E28;
        border-radius: 50%;
        top: 39px;
        left: 64px;
        animation: orbit-satellite 2.2s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite;
    }
    @keyframes pulse-main {
        0%, 100% {
            transform: scale(1);
        }
        50% {
            transform: scale(1.08);
        }
    }
    @keyframes orbit-satellite {
        0% {
            transform: translateX(-66px) scale(0.9);
        }
        25% {
            transform: translate(-18px, -14px) scale(1.06);
        }
        50% {
            transform: translateX(68px) scale(0.95);
        }
        75% {
            transform: translate(-18px, 14px) scale(0.85);
        }
        100% {
            transform: translateX(-66px) scale(0.9);
        }
    }
    .loader-text-group {
        flex: 1;
    }
    .loader-title {
        color: #252422 !important;
        font-size: 2.1rem !important;
        font-weight: 800 !important;
        margin: 0 0 0.5rem 0 !important;
        letter-spacing: -0.025em;
        line-height: 1.2 !important;
    }
    .loader-subtitle {
        color: #66615B !important;
        font-size: 1.18rem !important;
        margin: 0 !important;
        line-height: 1.5 !important;
        font-weight: 400;
    }
    .loader-progress-track {
        background: #F6F2E9;
        height: 10px;
        border-radius: 999px;
        margin: 2.75rem 0 2rem 0;
        overflow: hidden;
        border: 1px solid #E6DFD3;
    }
    .loader-progress-bar {
        background: linear-gradient(90deg, #EB5E28 0%, #F58A53 100%);
        height: 100%;
        border-radius: 999px;
        transition: width 0.45s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .loader-steps {
        display: flex;
        justify-content: space-between;
        gap: 0.75rem;
        flex-wrap: wrap;
    }
    .loader-step-item {
        font-size: 0.92rem;
        color: #8A817C;
        display: flex;
        align-items: center;
        gap: 8px;
        font-weight: 500;
        padding: 8px 18px;
        background: #FAF8F4;
        border: 1px solid #EBE5DB;
        border-radius: 999px;
        transition: all 0.25s ease;
    }
    .loader-step-item.active {
        color: #EB5E28;
        font-weight: 700;
        background: #FFF4ED;
        border-color: #EB5E28;
        box-shadow: 0 2px 8px rgba(235, 94, 40, 0.16);
    }
    .loader-step-item.completed {
        color: #2B7A4B;
        font-weight: 600;
        background: #EBF5EE;
        border-color: #A3D9B1;
    }
</style>
""", unsafe_allow_html=True)

# ── Configuration ───────────────────────────────────────────────────

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

# Plotly brand color sequence matching Figma design palette
BRAND_CHART_COLORS = ["#EB5E28", "#403D39", "#8A817C", "#BC6C25", "#2B7A4B", "#4A5568", "#CCC5B9"]


# ── Helper Functions ────────────────────────────────────────────────

def render_file_tree(nodes: list, indent: str = "", is_last: bool = True) -> str:
    """Render a file tree as a clean text string with clear hierarchy."""
    lines = []
    for i, node in enumerate(nodes):
        is_final = i == len(nodes) - 1
        connector = "└── " if is_final else "├── "
        if node.get("is_dir"):
            label = f"▸ {node['name']}/"
        else:
            label = f"  {node['name']}"
        lines.append(f"{indent}{connector}{label}")

        if node.get("children"):
            extension = "    " if is_final else "│   "
            child_tree = render_file_tree(node["children"], indent + extension)
            lines.append(child_tree)

    return "\n".join(lines)


def get_score_class(score: int) -> str:
    if score >= 70:
        return "score-high"
    elif score >= 40:
        return "score-medium"
    return "score-low"


def get_score_label(score: int) -> str:
    if score >= 80:
        return "Excellent"
    elif score >= 70:
        return "Good"
    elif score >= 50:
        return "Fair"
    elif score >= 30:
        return "Needs Improvement"
    return "Poor"


def render_loader_html(step_idx: int, stage_text: str, percent: int) -> str:
    """Render a theme-matched gooey metaball loading screen matching the user's video."""
    steps = [
        "Validate",
        "Clone",
        "AST Scan",
        "AI Insights",
        "Assemble View",
    ]
    step_chips = []
    for idx, name in enumerate(steps, 1):
        if idx < step_idx:
            status_class = "completed"
            dot = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: -1px; margin-right: 4px;"><polyline points="20 6 9 17 4 12"></polyline></svg>'
        elif idx == step_idx:
            status_class = "active"
            dot = '<svg width="10" height="10" viewBox="0 0 24 24" fill="currentColor" style="vertical-align: 0px; margin-right: 4px;"><circle cx="12" cy="12" r="10"></circle></svg>'
        else:
            status_class = ""
            dot = '<svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="vertical-align: 0px; margin-right: 4px;"><circle cx="12" cy="12" r="9"></circle></svg>'
        step_chips.append(f'<div class="loader-step-item {status_class}">{dot}{name}</div>')

    steps_html = "".join(step_chips)

    return f"""
<svg style="position: absolute; width: 0; height: 0; pointer-events: none;" xmlns="http://www.w3.org/2000/svg" version="1.1">
  <defs>
    <filter id="goo">
      <feGaussianBlur in="SourceGraphic" stdDeviation="12" result="blur" />
      <feColorMatrix in="blur" mode="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 22 -9" result="goo" />
      <feComposite in="SourceGraphic" in2="goo" operator="atop"/>
    </filter>
  </defs>
</svg>

<div class="loader-stage-card">
  <div class="loader-top-row">
    <div class="gooey-loader">
      <div class="ball-main"></div>
      <div class="ball-sub"></div>
    </div>
    <div class="loader-text-group">
      <h3 class="loader-title">Analyzing Repository</h3>
      <p class="loader-subtitle">{stage_text}</p>
    </div>
  </div>
  <div class="loader-progress-track">
    <div class="loader-progress-bar" style="width: {percent}%;"></div>
  </div>
  <div class="loader-steps">
    {steps_html}
  </div>
</div>
"""


# ── Sidebar ─────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### :material/terminal: AI GitHub Analyzer")
    st.markdown("---")

    repo_url = st.text_input(
        ":material/link: GitHub Repository URL",
        placeholder="https://github.com/user/repo",
        help="Enter a public GitHub repository URL to analyze",
    )

    analyze_clicked = st.button(":material/play_arrow: Analyze Repository", type="primary")

    st.markdown("---")
    st.markdown("##### :material/info: How it works")
    st.markdown("""
    1. Enter a GitHub URL
    2. Click **Analyze Repository**
    3. Explore the dashboard tabs
    4. Ask AI about the codebase
    """)

    st.markdown("---")
    st.markdown("##### :material/layers: Powered by")
    st.markdown(":material/code: Python AST · :material/psychology: OpenAI · :material/database: FAISS")

    if "analysis" in st.session_state:
        st.markdown("---")
        st.success(f":material/check_circle: Analyzing: {st.session_state['analysis']['repo_id']}")

# ── Main Content ────────────────────────────────────────────────────

# Header
st.markdown("""
<div class="main-header">
    <h1>AI GitHub Repository Analyzer</h1>
    <p>Analyze, inspect architecture, and explore any public GitHub repository with AI</p>
</div>
""", unsafe_allow_html=True)

if analyze_clicked and not repo_url:
    st.warning(":material/warning: Please enter a GitHub repository URL.")

if analyze_clicked and repo_url:
    loader_placeholder = st.empty()

    try:
        loader_placeholder.markdown(
            render_loader_html(1, "Validating repository URL & checking repository accessibility...", 15),
            unsafe_allow_html=True,
        )
        time.sleep(0.3)

        loader_placeholder.markdown(
            render_loader_html(2, "Cloning repository files into isolated analysis workspace...", 30),
            unsafe_allow_html=True,
        )
        time.sleep(0.3)

        loader_placeholder.markdown(
            render_loader_html(3, "Scanning source files, AST parsing, and extracting dependencies...", 50),
            unsafe_allow_html=True,
        )

        # Make the API call
        response = requests.post(
            f"{BACKEND_URL}/api/repository/analyze",
            json={"url": repo_url},
            timeout=300,
        )

        loader_placeholder.markdown(
            render_loader_html(4, "Synthesizing AI architectural overview & quality metrics...", 75),
            unsafe_allow_html=True,
        )

        if response.status_code == 200:
            loader_placeholder.markdown(
                render_loader_html(5, "Finalizing report and assembling interactive dashboard...", 95),
                unsafe_allow_html=True,
            )
            time.sleep(0.3)
            st.session_state["analysis"] = response.json()
            loader_placeholder.markdown(
                render_loader_html(6, "Analysis complete! Launching dashboard...", 100),
                unsafe_allow_html=True,
            )
            time.sleep(0.4)
            loader_placeholder.empty()
            st.rerun()
        else:
            loader_placeholder.empty()
            error_detail = response.json().get("detail", "Unknown error occurred during analysis.")
            st.error(f":material/error: {error_detail}")

    except requests.exceptions.ConnectionError:
        loader_placeholder.empty()
        st.error(
            ":material/error: Cannot connect to the backend server. "
            "Make sure the FastAPI backend is running on " + BACKEND_URL
        )
    except requests.exceptions.Timeout:
        loader_placeholder.empty()
        st.error(":material/error: Analysis timed out. The repository might be too large.")
    except Exception as e:
        loader_placeholder.empty()
        st.error(f":material/error: Error: {str(e)}")

# ── Dashboard / Welcome Screen ──────────────────────────────────────

elif "analysis" in st.session_state:
    data = st.session_state["analysis"]
    meta = data["metadata"]
    stats = data["statistics"]
    languages = data.get("languages", [])
    file_tree = data.get("file_tree", [])
    quality = data.get("code_quality", {})
    deps = data.get("dependencies", [])
    important = data.get("important_files", [])
    ai_insights = data.get("ai_insights", {})
    functions = data.get("functions", [])
    classes = data.get("classes", [])

    # ── Repository Info Bar ─────────────────────────────────────────
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"**:material/inventory_2: {meta['full_name']}**")
    with col2:
        st.markdown(f":material/star: {meta['stars']:,} stars")
    with col3:
        st.markdown(f":material/call_split: {meta['forks']:,} forks")
    with col4:
        st.markdown(f":material/code: {meta.get('primary_language', 'N/A')}")

    if meta.get("description"):
        st.caption(meta["description"])

    # ── Tabs ────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        ":material/dashboard: Overview",
        ":material/account_tree: Structure",
        ":material/code_blocks: Code Analysis",
        ":material/inventory_2: Dependencies",
        ":material/verified: Code Quality",
        ":material/psychology: AI Insights",
        ":material/chat: Ask AI",
    ])

    # ── Tab 1: Overview ─────────────────────────────────────────────
    with tab1:
        st.subheader("Repository Overview")

        # Metrics row 1
        c1, c2, c3, c4 = st.columns(4)
        c1.metric(":material/description: Total Files", f"{stats['total_files']:,}")
        c2.metric(":material/format_list_numbered: Lines of Code", f"{stats['total_lines']:,}")
        c3.metric(":material/code: Python Files", f"{stats['python_files']:,}")
        c4.metric(":material/source: Source Files", f"{stats['source_files']:,}")

        # Metrics row 2
        c5, c6, c7, c8 = st.columns(4)
        c5.metric(":material/functions: Functions", f"{stats['num_functions']:,}")
        c6.metric(":material/category: Classes", f"{stats['num_classes']:,}")
        c7.metric(":material/inventory_2: Dependencies", f"{stats['num_dependencies']:,}")
        c8.metric(":material/input: Imports", f"{stats['num_imports']:,}")

        st.markdown("---")

        # Language distribution
        col_chart, col_meta = st.columns([2, 1])

        with col_chart:
            st.subheader(":material/pie_chart: Language Distribution")
            if languages:
                lang_df = {
                    "Language": [l["language"] for l in languages],
                    "Percentage": [l["percentage"] for l in languages],
                }
                fig = px.pie(
                    lang_df,
                    values="Percentage",
                    names="Language",
                    color_discrete_sequence=BRAND_CHART_COLORS,
                    hole=0.45,
                )
                fig.update_traces(textposition="inside", textinfo="percent+label")
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#252422", family="sans-serif"),
                    margin=dict(t=20, b=20, l=20, r=20),
                    height=350,
                    showlegend=True,
                    legend=dict(orientation="h", yanchor="bottom", y=-0.2),
                )
                st.plotly_chart(fig)
            else:
                st.info(":material/info: No language data available.")

        with col_meta:
            st.subheader(":material/info: Repository Details")
            st.markdown(f"**Owner:** {meta['owner']}")
            st.markdown(f"**Default Branch:** {meta['default_branch']}")
            if meta.get("license"):
                st.markdown(f"**License:** {meta['license']}")
            st.markdown(f"**Open Issues:** {meta['open_issues']:,}")
            if meta.get("created_at"):
                st.markdown(f"**Created:** {meta['created_at'][:10]}")
            if meta.get("updated_at"):
                st.markdown(f"**Last Updated:** {meta['updated_at'][:10]}")
            st.markdown(f"**Size:** {meta.get('size_kb', 0):,} KB")
            st.markdown(f"[:material/open_in_new: View on GitHub]({meta['url']})")

    # ── Tab 2: Structure ────────────────────────────────────────────
    with tab2:
        st.subheader(":material/account_tree: Project Structure")

        if file_tree:
            tree_text = render_file_tree(file_tree)
            st.markdown(f'<pre class="tree-view"><code>{tree_text}</code></pre>', unsafe_allow_html=True)
        else:
            st.info(":material/info: No file tree data available.")

        # Important files
        if important:
            st.markdown("---")
            st.subheader(":material/star: Important Files")
            for f in important:
                with st.expander(f":material/description: {f['name']}", expanded=False):
                    st.markdown(f"**Path:** `{f['path']}`")
                    st.markdown(f"**Why important:** {f['description']}")
                    if f.get("lines"):
                        st.markdown(f"**Lines:** {f['lines']:,}")

    # ── Tab 3: Code Analysis ───────────────────────────────────────
    with tab3:
        st.subheader(":material/code_blocks: Code Analysis")

        # Code stats
        c1, c2, c3, c4 = st.columns(4)
        c1.metric(":material/code: Code Lines", f"{stats.get('code_lines', 0):,}")
        c2.metric(":material/chat_bubble_outline: Comments", f"{stats.get('comment_lines', 0):,}")
        c3.metric(":material/space_bar: Blank Lines", f"{stats.get('blank_lines', 0):,}")
        c4.metric(":material/pending_actions: TODO / FIXME", f"{stats.get('num_todo_comments', 0):,}")

        st.markdown("---")

        # Functions
        col_funcs, col_classes = st.columns(2)

        with col_funcs:
            st.subheader(f":material/functions: Functions ({len(functions)})")
            if functions:
                sorted_funcs = sorted(functions, key=lambda x: -x.get("complexity", 0))
                for func in sorted_funcs[:20]:
                    complexity = func.get("complexity", 1)
                    badge = ":green-badge[Low]" if complexity <= 5 else ":orange-badge[Medium]" if complexity <= 10 else ":red-badge[High]"
                    async_badge = " :material/bolt: `ASYNC`" if func.get("is_async") else ""
                    doc_badge = " :material/notes: `DOC`" if func.get("has_docstring") else ""
                    st.markdown(
                        f"{badge} **{func['name']}**{async_badge} "
                        f"(`{func['file_path']}:{func['lineno']}`) "
                        f"— complexity: `{complexity}`{doc_badge}"
                    )
            else:
                st.info(":material/info: No functions detected.")

        with col_classes:
            st.subheader(f":material/category: Classes ({len(classes)})")
            if classes:
                for cls in classes[:20]:
                    bases = f" → {', '.join(cls['bases'])}" if cls.get("bases") else ""
                    doc_badge = " :material/notes: `DOC`" if cls.get("has_docstring") else ""
                    st.markdown(
                        f":material/deployed_code: **{cls['name']}{bases}** "
                        f"(`{cls['file_path']}:{cls['lineno']}`) "
                        f"— {cls.get('num_methods', 0)} methods{doc_badge}"
                    )
            else:
                st.info(":material/info: No classes detected.")

    # ── Tab 4: Dependencies ────────────────────────────────────────
    with tab4:
        st.subheader(":material/inventory_2: Dependencies")

        if deps:
            st.metric(":material/inventory_2: Total Dependencies", len(deps))
            st.markdown("---")

            # Group by source file
            by_source: dict[str, list] = {}
            for d in deps:
                src = d.get("source_file", "unknown")
                if src not in by_source:
                    by_source[src] = []
                by_source[src].append(d)

            for source, dep_list in by_source.items():
                st.markdown(f"**From `{source}`:**")
                cols = st.columns(4)
                for i, dep in enumerate(dep_list):
                    version = dep.get("version", "")
                    version_str = f" `{version}`" if version else ""
                    cols[i % 4].markdown(f":material/package_2: **{dep['name']}**{version_str}")
                st.markdown("---")
        else:
            st.info(":material/info: No dependencies detected.")

    # ── Tab 5: Code Quality ────────────────────────────────────────
    with tab5:
        st.subheader(":material/verified: Code Quality Analysis")

        score = quality.get("overall_score", 0)
        score_class = get_score_class(score)
        score_label = get_score_label(score)

        col_score, col_breakdown = st.columns([1, 2])

        with col_score:
            st.markdown(
                f'<div class="score-card {score_class}">'
                f'<h2>{score}/100</h2>'
                f'<p>{score_label}</p>'
                f'</div>',
                unsafe_allow_html=True,
            )

            # Issue summary
            st.markdown("#### Issue Summary")
            st.markdown(f":red-badge[High Severity]: **{quality.get('high_issues', 0)}**")
            st.markdown(f":orange-badge[Medium Severity]: **{quality.get('medium_issues', 0)}**")
            st.markdown(f":green-badge[Low Severity]: **{quality.get('low_issues', 0)}**")

        with col_breakdown:
            issues = quality.get("issues", [])
            if issues:
                severity_meta = {
                    "HIGH": (":material/error:", "HIGH"),
                    "MEDIUM": (":material/warning:", "MEDIUM"),
                    "LOW": (":material/info:", "LOW"),
                }
                for severity in ["HIGH", "MEDIUM", "LOW"]:
                    sev_issues = [i for i in issues if i["severity"] == severity]
                    if sev_issues:
                        icon_name, sev_label = severity_meta[severity]
                        with st.expander(f"{icon_name} {sev_label} Issues ({len(sev_issues)})", expanded=(severity == "HIGH")):
                            for issue in sev_issues[:15]:
                                line_info = f" (line {issue['line']})" if issue.get("line") else ""
                                st.markdown(f"- **{issue['category']}**: {issue['message']} — `{issue['file_path']}{line_info}`")
            else:
                st.success(":material/check_circle: No code quality issues detected!")

        # Complexity metrics
        st.markdown("---")
        st.subheader(":material/trending_up: Complexity Metrics")
        c1, c2 = st.columns(2)
        c1.metric("Average Complexity", f"{stats.get('avg_complexity', 0):.1f}")
        c2.metric("Max Complexity", stats.get("max_complexity", 0))

    # ── Tab 6: AI Insights ─────────────────────────────────────────
    with tab6:
        st.subheader(":material/psychology: AI-Powered Insights")

        # Project Overview
        overview = ai_insights.get("project_overview")
        if overview:
            with st.expander(":material/summarize: Project Overview", expanded=True):
                st.markdown(overview)
        else:
            st.info(":material/info: AI project overview not available. Make sure OPENAI_API_KEY is configured.")

        st.markdown("---")

        # Architecture
        architecture = ai_insights.get("architecture")
        if architecture:
            with st.expander(":material/account_tree: Architecture Explanation", expanded=True):
                st.markdown(architecture)

        st.markdown("---")

        # File Explanation
        st.subheader(":material/description: Explain a File")
        if important:
            file_options = [f["path"] for f in important]
            selected_file = st.selectbox("Select a file to explain:", file_options)

            if st.button(":material/search: Explain File"):
                with st.spinner("Generating explanation..."):
                    try:
                        resp = requests.post(
                            f"{BACKEND_URL}/api/explain-file",
                            json={
                                "repo_id": data["repo_id"],
                                "file_path": selected_file,
                                "file_content": "See repository analysis",
                            },
                            timeout=60,
                        )
                        if resp.status_code == 200:
                            result = resp.json()
                            st.markdown(result.get("explanation", "No explanation available."))
                        else:
                            st.error(":material/error: Failed to generate explanation.")
                    except Exception as e:
                        st.error(f":material/error: Error: {str(e)}")

    # ── Tab 7: Ask AI (Chat) ──────────────────────────────────────
    with tab7:
        st.subheader(":material/chat: Ask AI About This Repository")
        st.caption("Ask questions about the codebase, architecture, or implementation details.")

        # Initialize chat history
        if "chat_history" not in st.session_state:
            st.session_state["chat_history"] = []

        # Suggested questions
        st.markdown("**:material/lightbulb: Try asking:**")
        suggestions = [
            "What does this project do?",
            "How does the main application work?",
            "What are the key dependencies?",
            "How is the code structured?",
            "Are there any potential issues?",
        ]
        cols = st.columns(len(suggestions))
        for i, suggestion in enumerate(suggestions):
            if cols[i].button(suggestion, key=f"suggest_{i}"):
                st.session_state["pending_question"] = suggestion

        st.markdown("---")

        # Display chat history using native chat_message components
        for msg in st.session_state["chat_history"]:
            if msg["role"] == "user":
                with st.chat_message("user", avatar=":material/person:"):
                    st.markdown(msg["content"])
            else:
                with st.chat_message("assistant", avatar=":material/smart_toy:"):
                    st.markdown(msg["content"])
                    if msg.get("files"):
                        st.caption(f":material/folder_open: Referenced files: {', '.join(msg['files'])}")

        # Chat input
        question = st.chat_input("Ask a question about the repository...")

        # Handle pending question from suggestion buttons
        if "pending_question" in st.session_state:
            question = st.session_state.pop("pending_question")

        if question:
            st.session_state["chat_history"].append({"role": "user", "content": question})

            with st.spinner("Analyzing codebase..."):
                try:
                    resp = requests.post(
                        f"{BACKEND_URL}/api/chat",
                        json={
                            "repo_id": data["repo_id"],
                            "question": question,
                        },
                        timeout=60,
                    )

                    if resp.status_code == 200:
                        result = resp.json()
                        st.session_state["chat_history"].append({
                            "role": "assistant",
                            "content": result["answer"],
                            "files": result.get("relevant_files", []),
                        })
                    else:
                        st.session_state["chat_history"].append({
                            "role": "assistant",
                            "content": "Sorry, I couldn't process your question. Please try again.",
                        })
                except Exception as e:
                    st.session_state["chat_history"].append({
                        "role": "assistant",
                        "content": f"Error: {str(e)}",
                    })

            st.rerun()

else:
    # ── Welcome Screen ──────────────────────────────────────────────
    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### :material/analytics: Repository Analytics")
        st.markdown(
            "Get comprehensive statistics about any public GitHub repository — "
            "file counts, lines of code, language distribution, and more."
        )

    with col2:
        st.markdown("### :material/code_blocks: Code Analysis")
        st.markdown(
            "Deep Python code analysis using AST — functions, classes, imports, "
            "complexity metrics, and code quality scoring."
        )

    with col3:
        st.markdown("### :material/psychology: AI-Powered Insights")
        st.markdown(
            "Get AI-generated project overviews, architecture explanations, "
            "and chat with the codebase using RAG."
        )

    st.markdown("---")

    st.info(
        ":material/arrow_back: **Enter a GitHub URL in the sidebar** and click **Analyze Repository** to get started. "
        "\n\nTry: `https://github.com/BistNaveenSingh/AskDoc-AI`"
    )

    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #8A817C; font-size: 0.85rem;'>"
        "Built with Python · FastAPI · Streamlit · OpenAI · FAISS"
        "</div>",
        unsafe_allow_html=True,
    )
