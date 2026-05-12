import streamlit as st
import duckdb
import plotly.graph_objects as go
import os

st.set_page_config(page_title="Trender", layout="wide")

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

COLORS = ["#3b82f6", "#22c55e", "#f59e0b"]

DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "dlt", "data", "hr_analytics.duckdb"
)

st.markdown("""
<div class="page-header">
    <div class="page-title">Trender</div>
    <div class="page-subtitle">Annonsaktivitet och top arbetsgivare</div>
</div>
""", unsafe_allow_html=True)

try:
    con = duckdb.connect(DB_PATH, read_only=True)

    df_field = con.execute("""
        SELECT
            fetched_occupation_field,
            COUNT(*) as antal_annonser,
            SUM(number_of_vacancies) as antal_vakanser
        FROM marts.fact_job_ads
        GROUP BY fetched_occupation_field
        ORDER BY antal_annonser DESC
    """).df()

    df_emp = con.execute("""
        SELECT
            e.employer_name,
            f.fetched_occupation_field,
            COUNT(*) as antal_annonser
        FROM marts.fact_job_ads f
        LEFT JOIN marts.dim_employer e ON f.employer_key = e.employer_key
        WHERE e.employer_name IS NOT NULL
        GROUP BY e.employer_name, f.fetched_occupation_field
        ORDER BY antal_annonser DESC
        LIMIT 15
    """).df()

    df_deadline = con.execute("""
        SELECT
            CAST(application_deadline AS DATE) as deadline,
            fetched_occupation_field,
            COUNT(*) as antal_annonser
        FROM marts.fact_job_ads
        WHERE application_deadline IS NOT NULL
        GROUP BY deadline, fetched_occupation_field
        ORDER BY deadline
    """).df()

    con.close()

    col1, col2 = st.columns(2)

    with col1:
        fig1 = go.Figure(go.Bar(
            x=df_field["fetched_occupation_field"],
            y=df_field["antal_annonser"],
            marker=dict(
                color=COLORS[:len(df_field)],
                line=dict(color="#0f1117", width=1),
            ),
            text=df_field["antal_annonser"],
            textposition="outside",
            textfont=dict(color="#6b7280", size=12),
        ))
        fig1.update_layout(
            title=dict(text="Annonser per yrkesomrade", font=dict(size=14, color="#f1f5f9")),
            xaxis=dict(gridcolor="#1e2433", linecolor="#1e2433", tickfont=dict(size=11)),
            yaxis=dict(gridcolor="#1e2433", linecolor="#1e2433", showticklabels=False),
            paper_bgcolor="#0f1117",
            plot_bgcolor="#0f1117",
            font=dict(family="DM Sans", color="#e8eaf0"),
            showlegend=False,
            height=350,
        )
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        fig2 = go.Figure(go.Bar(
            x=df_field["fetched_occupation_field"],
            y=df_field["antal_vakanser"],
            marker=dict(
                color=COLORS[:len(df_field)],
                line=dict(color="#0f1117", width=1),
            ),
            text=df_field["antal_vakanser"].astype(int),
            textposition="outside",
            textfont=dict(color="#6b7280", size=12),
        ))
        fig2.update_layout(
            title=dict(text="Vakanser per yrkesomrade", font=dict(size=14, color="#f1f5f9")),
            xaxis=dict(gridcolor="#1e2433", linecolor="#1e2433", tickfont=dict(size=11)),
            yaxis=dict(gridcolor="#1e2433", linecolor="#1e2433", showticklabels=False),
            paper_bgcolor="#0f1117",
            plot_bgcolor="#0f1117",
            font=dict(family="DM Sans", color="#e8eaf0"),
            showlegend=False,
            height=350,
        )
        st.plotly_chart(fig2, use_container_width=True)

    fig3 = go.Figure(go.Bar(
        x=df_emp["antal_annonser"],
        y=df_emp["employer_name"],
        orientation="h",
        marker=dict(
            color=df_emp["antal_annonser"],
            colorscale=[[0, "#1e3a5f"], [1, "#3b82f6"]],
            line=dict(color="#0f1117", width=1),
        ),
        text=df_emp["antal_annonser"],
        textposition="outside",
        textfont=dict(color="#6b7280", size=11),
    ))
    fig3.update_layout(
        title=dict(text="Top 15 arbetsgivare", font=dict(size=14, color="#f1f5f9")),
        yaxis=dict(categoryorder="total ascending", gridcolor="#1e2433", tickfont=dict(size=11)),
        xaxis=dict(gridcolor="#1e2433", showticklabels=False),
        paper_bgcolor="#0f1117",
        plot_bgcolor="#0f1117",
        font=dict(family="DM Sans", color="#e8eaf0"),
        height=500,
        margin=dict(r=60),
    )
    st.plotly_chart(fig3, use_container_width=True)

except Exception as e:
    st.error(f"Fel: {e}")