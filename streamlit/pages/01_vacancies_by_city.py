import streamlit as st
import duckdb
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(page_title="Vakanser per stad", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background-color: #0f1117; color: #e8eaf0; }
section[data-testid="stSidebar"] { background-color: #161a24; border-right: 1px solid #1e2433; }
div[data-testid="stMetric"] { background: #161a24; border: 1px solid #1e2433; border-radius: 12px; padding: 20px 24px; }
div[data-testid="stMetricLabel"] { font-size: 0.75rem !important; text-transform: uppercase; letter-spacing: 0.08em; color: #6b7280 !important; }
div[data-testid="stMetricValue"] { font-size: 2rem !important; font-weight: 600 !important; color: #f1f5f9 !important; }
h1, h2, h3 { color: #f1f5f9 !important; font-weight: 600 !important; letter-spacing: -0.02em !important; }
.stSelectbox label { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; color: #6b7280; }
.page-header { margin-bottom: 2rem; padding-bottom: 1.5rem; border-bottom: 1px solid #1e2433; }
.page-title { font-size: 1.8rem; font-weight: 600; color: #f1f5f9; letter-spacing: -0.02em; }
.page-subtitle { font-size: 0.875rem; color: #6b7280; margin-top: 4px; font-family: 'DM Mono', monospace; }
</style>
""", unsafe_allow_html=True)

PLOTLY_THEME = dict(
    paper_bgcolor="#0f1117",
    plot_bgcolor="#0f1117",
    font=dict(family="DM Sans", color="#e8eaf0"),
    xaxis=dict(gridcolor="#1e2433", linecolor="#1e2433"),
    yaxis=dict(gridcolor="#1e2433", linecolor="#1e2433"),
)

DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "dlt", "data", "hr_analytics.duckdb"
)

st.markdown("""
<div class="page-header">
    <div class="page-title">Vakanser per stad</div>
    <div class="page-subtitle">Geografisk fordelning av jobbannonser</div>
</div>
""", unsafe_allow_html=True)

try:
    con = duckdb.connect(DB_PATH, read_only=True)
    df = con.execute("""
        SELECT
            l.municipality,
            l.region,
            f.fetched_occupation_field,
            COUNT(*) as antal_annonser,
            SUM(f.number_of_vacancies) as antal_vakanser
        FROM marts.fact_job_ads f
        LEFT JOIN marts.dim_location l ON f.location_key = l.location_key
        WHERE l.municipality IS NOT NULL
        GROUP BY l.municipality, l.region, f.fetched_occupation_field
        ORDER BY antal_annonser DESC
    """).df()
    con.close()

    col_filter, _ = st.columns([1, 3])
    with col_filter:
        options = ["Alla"] + sorted(df["fetched_occupation_field"].dropna().unique().tolist())
        selected = st.selectbox("Yrkesomrade", options)

    if selected != "Alla":
        df = df[df["fetched_occupation_field"] == selected]

    df_city = df.groupby("municipality")["antal_annonser"].sum().reset_index()
    df_city = df_city.sort_values("antal_annonser", ascending=False).head(20)

    col1, col2 = st.columns([3, 1])

    with col1:
        fig = go.Figure(go.Bar(
            x=df_city["municipality"],
            y=df_city["antal_annonser"],
            marker=dict(
                color=df_city["antal_annonser"],
                colorscale=[[0, "#1e3a5f"], [1, "#3b82f6"]],
                line=dict(color="#0f1117", width=1),
            ),
        ))
        fig.update_layout(
            title=dict(text="Top 20 kommuner", font=dict(size=14, color="#f1f5f9")),
            xaxis_title="",
            yaxis_title="Antal annonser",
            xaxis_tickangle=-45,
            **PLOTLY_THEME,
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        df_region = df.groupby("region")["antal_annonser"].sum().reset_index()
        df_region = df_region.sort_values("antal_annonser", ascending=False).head(10)
        st.dataframe(
            df_region.rename(columns={"region": "Region", "antal_annonser": "Annonser"}),
            use_container_width=True,
            hide_index=True,
        )

except Exception as e:
    st.error(f"Fel: {e}")