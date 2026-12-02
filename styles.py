"""
Executive Light Theme Stylesheet for Signal Stack Dashboard.
Custom CSS providing a crisp, modern editorial intelligence aesthetic:
Soft cloud backgrounds, pure white elevated cards, subtle slate borders, and high-contrast status badges.
"""

EXECUTIVE_CSS = """
<style>
/* -------------------------------------------------------------
   GLOBAL & ROOT LIGHT THEME OVERRIDES
------------------------------------------------------------- */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --bg-primary: #F4F7FB;
    --bg-surface: #FFFFFF;
    --bg-surface-elevated: #F8FAFC;
    --bg-surface-glass: rgba(255, 255, 255, 0.92);
    --border-subtle: #E2E8F0;
    --border-accent: rgba(37, 99, 235, 0.35);
    --text-primary: #0F172A;
    --text-secondary: #334155;
    --text-muted: #64748B;
    --accent-blue: #2563EB;
    --accent-indigo: #4F46E5;
    --accent-emerald: #059669;
    --accent-amber: #D97706;
    --accent-crimson: #DC2626;
    --accent-violet: #7C3AED;
    --accent-cyan: #0891B2;
}

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background-color: var(--bg-primary) !important;
    color: var(--text-primary) !important;
}

/* Hide Streamlit Deploy button, action menu & footer while keeping sidebar expand button visible */
.stAppDeployButton,
[data-testid="stAppDeployButton"],
.stDeployButton,
[data-testid="stToolbarActions"],
[data-testid="stMainMenu"],
#MainMenu,
footer {
    display: none !important;
    visibility: hidden !important;
}

[data-testid="stExpandSidebarButton"] {
    display: flex !important;
    visibility: visible !important;
}

/* Streamlit main block container */
.block-container {
    padding-top: 2.6rem !important;
    padding-bottom: 3rem !important;
    max-width: 96% !important;
}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
    background-color: #FFFFFF !important;
    border-right: 1px solid var(--border-subtle) !important;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 2rem !important;
}

/* Headers & Base Typography */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: var(--text-primary) !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em !important;
}

p, label, span, li {
    color: inherit;
}

/* Top App Header Banner */
.executive-header {
    background: linear-gradient(135deg, #FFFFFF 0%, #EFF6FF 100%);
    border: 1px solid #DBEAFE;
    border-left: 4px solid var(--accent-blue);
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
}

.executive-header .title {
    font-size: 1.65rem;
    font-weight: 800;
    color: #0F172A;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 12px;
}

.executive-header .subtitle {
    font-size: 0.88rem;
    color: var(--text-secondary);
    margin-top: 4px;
    margin-bottom: 0;
}

/* Metric / Stat Card */
.stat-card {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 16px 18px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}
.stat-card:hover {
    border-color: rgba(37, 99, 235, 0.4);
    box-shadow: 0 6px 16px rgba(15, 23, 42, 0.08);
    transform: translateY(-2px);
}
.stat-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: var(--accent-gradient, linear-gradient(90deg, #2563EB, #4F46E5));
}
.stat-label {
    font-size: 0.76rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-muted);
    margin-bottom: 6px;
}
.stat-value {
    font-size: 1.7rem;
    font-weight: 800;
    color: #0F172A;
    font-family: 'JetBrains Mono', monospace;
    line-height: 1.1;
}
.stat-delta {
    font-size: 0.78rem;
    font-weight: 600;
    margin-top: 6px;
    display: inline-flex;
    align-items: center;
    gap: 4px;
}

/* Status Pill Indicators */
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-size: 0.74rem;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 20px;
    border: 1px solid transparent;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
.status-pill.online {
    background-color: #ECFDF5;
    border-color: #A7F3D0;
    color: #047857;
}
.status-pill.warning {
    background-color: #FFFBEB;
    border-color: #FDE68A;
    color: #B45309;
}
.status-pill.critical {
    background-color: #FEF2F2;
    border-color: #FECACA;
    color: #B91C1C;
}
.status-pill.info {
    background-color: #EFF6FF;
    border-color: #BFDBFE;
    color: #1D4ED8;
}
.status-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background-color: currentColor;
}

/* Custom Tabs Styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background-color: #FFFFFF;
    padding: 6px;
    border-radius: 10px;
    border: 1px solid var(--border-subtle);
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
}

.stTabs [data-baseweb="tab"] {
    height: 44px;
    padding: 0 20px;
    border-radius: 8px;
    font-size: 0.88rem;
    font-weight: 600;
    color: var(--text-muted);
    background-color: transparent;
    border: none;
    transition: all 0.2s ease;
}

.stTabs [data-baseweb="tab"]:hover {
    color: #0F172A;
    background-color: #F1F5F9;
}

.stTabs [aria-selected="true"] {
    background-color: #EFF6FF !important;
    color: #1D4ED8 !important;
    border-bottom: 2px solid var(--accent-blue) !important;
    box-shadow: 0 1px 4px rgba(37, 99, 235, 0.12);
}

/* Custom Card Layouts */
.intel-card {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 18px 20px;
    margin-bottom: 14px;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
.intel-card:hover {
    border-color: #CBD5E1;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06);
}

/* Signal Feed Card */
.signal-feed-card {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 16px 18px;
    margin-bottom: 14px;
    position: relative;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
    transition: all 0.2s ease;
}
.signal-feed-card:hover {
    border-color: #93C5FD;
    box-shadow: 0 6px 16px rgba(15, 23, 42, 0.06);
}
.signal-feed-card.impact-high {
    border-left: 4px solid var(--accent-crimson);
}
.signal-feed-card.impact-medium {
    border-left: 4px solid var(--accent-amber);
}
.signal-feed-card.impact-low {
    border-left: 4px solid var(--accent-emerald);
}

.evidence-quote {
    background: #F8FAFC;
    border-left: 3px solid #94A3B8;
    padding: 10px 14px;
    margin: 10px 0;
    font-size: 0.85rem;
    font-style: italic;
    color: #334155;
    border-radius: 0 6px 6px 0;
}

/* Source Card */
.source-card {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-radius: 8px;
    padding: 14px 16px;
    margin-bottom: 12px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    height: 100%;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
}
.source-card:hover {
    border-color: #A5B4FC;
    box-shadow: 0 4px 12px rgba(79, 70, 229, 0.08);
}

/* Badge System */
.badge {
    display: inline-block;
    padding: 3px 8px;
    font-size: 0.72rem;
    font-weight: 700;
    border-radius: 4px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.badge-p0 {
    background: #FEF2F2;
    color: #B91C1C;
    border: 1px solid #FECACA;
}
.badge-p1 {
    background: #FFFBEB;
    color: #B45309;
    border: 1px solid #FDE68A;
}
.badge-p2 {
    background: #EFF6FF;
    color: #1D4ED8;
    border: 1px solid #BFDBFE;
}

.badge-tag {
    background: #F1F5F9;
    color: #475569;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 2px 9px;
    font-size: 0.7rem;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    gap: 4px;
}

/* Takeaway card */
.takeaway-box {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 16px;
    margin-bottom: 12px;
    position: relative;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
}
.takeaway-box::before {
    content: '';
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 4px;
    border-radius: 10px 0 0 10px;
    background: #2563EB;
}
.takeaway-box.critical::before {
    background: #059669;
}
.takeaway-box.threat::before {
    background: #DC2626;
}
.takeaway-box.strategic::before {
    background: #7C3AED;
}
.takeaway-box.efficiency::before {
    background: #D97706;
}

/* Verified Facts vs Assumptions Panel */
.facts-box {
    background: #ECFDF5;
    border: 1px solid #A7F3D0;
    border-radius: 8px;
    padding: 14px;
    margin-bottom: 12px;
}
.assumptions-box {
    background: #FFFBEB;
    border: 1px solid #FDE68A;
    border-radius: 8px;
    padding: 14px;
    margin-bottom: 12px;
}

/* Chat bubble styling */
.chat-agent-bubble {
    background: #FFFFFF;
    border: 1px solid #BFDBFE;
    border-left: 4px solid #2563EB;
    border-radius: 12px 12px 12px 2px;
    padding: 16px 18px;
    margin-bottom: 14px;
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.05);
}
.chat-founder-bubble {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 12px 12px 2px 12px;
    padding: 14px 16px;
    margin-bottom: 14px;
}

/* Form inputs & buttons */
div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border-color: #CBD5E1 !important;
    color: #0F172A !important;
}
input, textarea {
    background-color: #FFFFFF !important;
    color: #0F172A !important;
    border: 1px solid #CBD5E1 !important;
}

/* Custom table tweaks */
table {
    border-collapse: separate !important;
    border-spacing: 0 !important;
    width: 100% !important;
    border-radius: 8px !important;
    overflow: hidden !important;
    border: 1px solid #E2E8F0 !important;
}
th {
    background-color: #F1F5F9 !important;
    color: #334155 !important;
    font-size: 0.78rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
    padding: 12px 14px !important;
    border-bottom: 1px solid #CBD5E1 !important;
}
td {
    background-color: #FFFFFF !important;
    color: #0F172A !important;
    font-size: 0.84rem !important;
    padding: 12px 14px !important;
    border-bottom: 1px solid #F1F5F9 !important;
}
tr:hover td {
    background-color: #F8FAFC !important;
}

/* Progress bar customization */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #2563EB 0%, #059669 100%) !important;
}

/* Expander styling */
.streamlit-expanderHeader, [data-testid="stExpander"] summary {
    background-color: #FFFFFF !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 8px !important;
    color: #0F172A !important;
    font-weight: 600 !important;
}

/* Custom scrollbar */
::-webkit-scrollbar {
    width: 7px;
    height: 7px;
}
::-webkit-scrollbar-track {
    background: #F1F5F9;
}
::-webkit-scrollbar-thumb {
    background: #CBD5E1;
    border-radius: 4px;
}
::-webkit-scrollbar-thumb:hover {
    background: #94A3B8;
}
</style>
"""


def render_html(html_str: str) -> None:
    """
    Renders raw HTML cleanly in Streamlit without CommonMark indented-code-block (<pre><code>) artifacts.
    Strips leading indentation and blank lines so nested/conditional HTML blocks never break.
    """
    import streamlit as st
    cleaned = "\n".join(line.lstrip() for line in html_str.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)

