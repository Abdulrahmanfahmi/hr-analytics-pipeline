import streamlit as st
import duckdb
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(page_title="Anstallningstyper", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background-color: #0f1117; color: #e8eaf0; }
section[data-testid="stSidebar"] { background-color: #161a24; border-right: 1px solid #1e2433; }
h1, h2, h3 { color: #f1f5f9 !important; font-weight: 600 !important; letter-spacing: -0.02em !important; }
.page-header { margin-bottom: 2rem; padding-bottom: 1.5rem; border-bottom: 1px solid #1e2433; }
.page-title { font-size: 1.8rem; font-weight: 600; color: #f1f5f9; letter-spacing: -0.02em; }
.page-subtitle { font-size: 0.875rem; color: #6b7280; margin-top: 4px; font-family: 'DM Mono', monospace; }
</style>
""", unsafe_allow_html=True)

PLOTLY_THEME = dict(
    paper_bgcolor="#0f1117",
    plot_bgcolor="#0f1117",
    font=dict(family="DM Sans", color="#e8eaf0"),
)

DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "dlt", "data", "hr_analytics.duckdb"
)

st.markdown("""
<div class="page-header">
    <div class="page-title">Anstallningstyper</div>
    <div class="page-subtitle">Fordelning av anstallningsformer och arbetstider</div>
</div>
""", unsafe_allow_html=True)

try:
    con = duckdb.connect(DB_PATH, read_only=True)
    df = con.execute("""
        SELECT
            et.employment_type_label,
            et.duration_label,
            et.working_hours_type,
            f.fetched_occupation_field,
            COUNT(*) as antal_annonser
        FROM marts.fact_job_ads f
        LEFT JOIN marts.dim_employment_type et ON f.employment_type_key = et.employment_type_key
        WHERE et.employment_type_label IS NOT NULL
        GROUP BY et.employment_type_label, et.duration_label, et.working_hours_type, f.fetched_occupation_field
        ORDER BY antal_annonser DESC
    """).df()
    con.close()

    COLORS = ["#3b82f6", "#22c55e", "#f59e0b", "#ef4444", "#8b5cf6", "#06b6d4"]

    col1, col2 = st.columns(2)

    with col1:
        df_type = df.groupby("employment_type_label")["antal_annonser"].sum().reset_index()
        fig1 = go.Figure(go.Pie(
            labels=df_type["employment_type_label"],
            values=df_type["antal_annonser"],
            hole=0.6,
            marker=dict(colors=COLORS, line=dict(color="#0f1117", width=2)),
        ))
        fig1.update_layout(
            title=dict(text="Anstallningstyp", font=dict(size=14, color="#f1f5f9")),
            **PLOTLY_THEME,
        )
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        df_hours = df.groupby("working_hours_type")["antal_annonser"].sum().reset_index()
        df_hours = df_hours[df_hours["working_hours_type"].notna()]
        fig2 = go.Figure(go.Pie(
            labels=df_hours["working_hours_type"],
            values=df_hours["antal_annonser"],
            hole=0.6,
            marker=dict(colors=COLORS, line=dict(color="#0f1117", width=2)),
        ))
        fig2.update_layout(
            title=dict(text="Arbetstid", font=dict(size=14, color="#f1f5f9")),
            **PLOTLY_THEME,
        )
        st.plotly_chart(fig2, use_container_width=True)

    df_field = df.groupby(["fetched_occupation_field", "employment_type_label"])["antal_annonser"].sum().reset_index()
    fig3 = px.bar(
        df_field,
        x="fetched_occupation_field",
        y="antal_annonser",
        color="employment_type_label",
        title="Anstallningstyp per yrkesomrade",
        labels={"fetched_occupation_field": "Yrkesomrade", "antal_annonser": "Antal annonser", "employment_type_label": "Typ"},
        barmode="group",
        color_discrete_sequence=COLORS,
    )
    fig3.update_layout(
        paper_bgcolor="#0f1117",
        plot_bgcolor="#0f1117",
        font=dict(family="DM Sans", color="#e8eaf0"),
        xaxis=dict(gridcolor="#1e2433"),
        yaxis=dict(gridcolor="#1e2433"),
    )
    st.plotly_chart(fig3, use_container_width=True)

except Exception as e:
    st.error(f"Fel: {e}")