import streamlit as st
import duckdb
import os

st.set_page_config(
    page_title="HR Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background-color: #0f1117;
    color: #e8eaf0;
}

section[data-testid="stSidebar"] {
    background-color: #161a24;
    border-right: 1px solid #1e2433;
}

section[data-testid="stSidebar"] .stMarkdown p {
    color: #6b7280;
    font-size: 0.75rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}

.metric-card {
    background: #161a24;
    border: 1px solid #1e2433;
    border-radius: 12px;
    padding: 24px 28px;
    position: relative;
    overflow: hidden;
}

.metric-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, #3b82f6, #06b6d4);
}

.metric-label {
    font-size: 0.75rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #6b7280;
    margin-bottom: 8px;
    font-family: 'DM Mono', monospace;
}

.metric-value {
    font-size: 2.2rem;
    font-weight: 600;
    color: #f1f5f9;
    line-height: 1;
}

.page-header {
    margin-bottom: 2rem;
    padding-bottom: 1.5rem;
    border-bottom: 1px solid #1e2433;
}

.page-title {
    font-size: 1.8rem;
    font-weight: 600;
    color: #f1f5f9;
    letter-spacing: -0.02em;
}

.page-subtitle {
    font-size: 0.875rem;
    color: #6b7280;
    margin-top: 4px;
    font-family: 'DM Mono', monospace;
}

div[data-testid="stMetric"] {
    background: #161a24;
    border: 1px solid #1e2433;
    border-radius: 12px;
    padding: 20px 24px;
}

div[data-testid="stMetricLabel"] {
    font-size: 0.75rem !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #6b7280 !important;
    font-family: 'DM Mono', monospace;
}

div[data-testid="stMetricValue"] {
    font-size: 2rem !important;
    font-weight: 600 !important;
    color: #f1f5f9 !important;
}

.stSelectbox label {
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #6b7280;
    font-family: 'DM Mono', monospace;
}

.stDataFrame {
    border: 1px solid #1e2433;
    border-radius: 8px;
}

h1, h2, h3 {
    color: #f1f5f9 !important;
    font-weight: 600 !important;
    letter-spacing: -0.02em !important;
}

.stMarkdown hr {
    border-color: #1e2433;
}

.sidebar-brand {
    font-size: 1rem;
    font-weight: 600;
    color: #f1f5f9;
    letter-spacing: -0.01em;
    padding: 8px 0 24px 0;
}

.sidebar-tag {
    display: inline-block;
    background: #1e2433;
    color: #3b82f6;
    font-size: 0.7rem;
    font-family: 'DM Mono', monospace;
    padding: 2px 8px;
    border-radius: 4px;
    margin-top: 4px;
}
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown('<div class="sidebar-brand">HR Analytics<br><span class="sidebar-tag">LIVE</span></div>', unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("NAVIGATION")
    st.page_link("app.py", label="Oversikt")
    st.page_link("pages/01_vacancies_by_city.py", label="Vakanser per stad")
    st.page_link("pages/02_vacancies_by_occupation.py", label="Vakanser per yrke")
    st.page_link("pages/03_employment_types.py", label="Anstallningstyper")
    st.page_link("pages/04_trends_over_time.py", label="Trender")
    st.markdown("---")
    st.markdown("Kalla: JobTech API")
    st.markdown("Uppdateras: dagligen 06:00")

# Header
st.markdown("""
<div class="page-header">
    <div class="page-title">Oversikt</div>
    <div class="page-subtitle">Jobbannonser fran Arbetsformedlingen</div>
</div>
""", unsafe_allow_html=True)

DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "dlt", "data", "hr_analytics.duckdb"
)

try:
    con = duckdb.connect(DB_PATH, read_only=True)
    total_ads    = con.execute("SELECT COUNT(*) FROM marts.fact_job_ads").fetchone()[0]
    total_emp    = con.execute("SELECT COUNT(DISTINCT employer_key) FROM marts.fact_job_ads WHERE employer_key IS NOT NULL").fetchone()[0]
    total_cities = con.execute("SELECT COUNT(DISTINCT location_key) FROM marts.fact_job_ads WHERE location_key IS NOT NULL").fetchone()[0]
    total_vac    = con.execute("SELECT SUM(number_of_vacancies) FROM marts.fact_job_ads").fetchone()[0]
    con.close()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Totalt annonser", f"{total_ads:,}")
    col2.metric("Totalt vakanser", f"{int(total_vac):,}" if total_vac else "0")
    col3.metric("Arbetsgivare", f"{total_emp:,}")
    col4.metric("Platser", f"{total_cities:,}")

except Exception as e:
    st.error(f"Kunde inte ansluta till databasen: {e}")