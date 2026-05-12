import streamlit as st
import duckdb
import plotly.graph_objects as go
import os

st.set_page_config(page_title="Vakanser per yrke", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background-color: #0f1117; color: #e8eaf0; }
section[data-testid="stSidebar"] { background-color: #161a24; border-right: 1px solid #1e2433; }
h1, h2, h3 { color: #f1f5f9 !important; font-weight: 600 !important; letter-spacing: -0.02em !important; }
.stSelectbox label { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; color: #6b7280; }
.page-header { margin-bottom: 2rem; padding-bottom: 1.5rem; border-bottom: 1px solid #1e2433; }
.page-title { font-size: 1.8rem; font-weight: 600; color: #f1f5f9; letter-spacing: -0.02em; }
.page-subtitle { font-size: 0.875rem; color: #6b7280; margin-top: 4px; font-family: 'DM Mono', monospace; }
.rank-card { background: #161a24; border: 1px solid #1e2433; border-radius: 10px; padding: 14px 18px; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: center; }
.rank-num { font-family: 'DM Mono', monospace; color: #3b82f6; font-size: 0.8rem; width: 24px; }
.rank-name { color: #e8eaf0; font-size: 0.9rem; flex: 1; padding: 0 12px; }
.rank-count { font-family: 'DM Mono', monospace; color: #6b7280; font-size: 0.85rem; }
</style>
""", unsafe_allow_html=True)

DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "dlt", "data", "hr_analytics.duckdb"
)

st.markdown("""
<div class="page-header">
    <div class="page-title">Vakanser per yrke</div>
    <div class="page-subtitle">Fordelning av annonser per yrkeskategori</div>
</div>
""", unsafe_allow_html=True)

try:
    con = duckdb.connect(DB_PATH, read_only=True)
    df = con.execute("""
        SELECT
            o.occupation_label,
            o.occupation_group_label,
            o.occupation_field_label,
            COUNT(*) as antal_annonser,
            SUM(f.number_of_vacancies) as antal_vakanser
        FROM marts.fact_job_ads f
        LEFT JOIN marts.dim_occupation o ON f.occupation_key = o.occupation_key
        WHERE o.occupation_label IS NOT NULL
        GROUP BY o.occupation_label, o.occupation_group_label, o.occupation_field_label
        ORDER BY antal_annonser DESC
    """).df()
    con.close()

    col_filter, _ = st.columns([1, 3])
    with col_filter:
        options = ["Alla"] + sorted(df["occupation_field_label"].dropna().unique().tolist())
        selected = st.selectbox("Yrkesomrade", options)

    if selected != "Alla":
        df = df[df["occupation_field_label"] == selected]

    col1, col2 = st.columns([3, 2])

    with col1:
        df_top = df.head(15)
        fig = go.Figure(go.Bar(
            x=df_top["antal_annonser"],
            y=df_top["occupation_label"],
            orientation="h",
            marker=dict(
                color=df_top["antal_annonser"],
                colorscale=[[0, "#1a3a2a"], [1, "#22c55e"]],
                line=dict(color="#0f1117", width=1),
            ),
            text=df_top["antal_annonser"],
            textposition="outside",
            textfont=dict(color="#6b7280", size=11),
        ))
        fig.update_layout(
            title=dict(text="Top 15 yrken", font=dict(size=14, color="#f1f5f9")),
            yaxis=dict(
                categoryorder="total ascending",
                gridcolor="#1e2433",
                linecolor="#1e2433",
                tickfont=dict(size=12, color="#e8eaf0"),
            ),
            xaxis=dict(gridcolor="#1e2433", linecolor="#1e2433", showticklabels=False),
            paper_bgcolor="#0f1117",
            plot_bgcolor="#0f1117",
            font=dict(family="DM Sans", color="#e8eaf0"),
            margin=dict(l=10, r=60, t=40, b=10),
            height=500,
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("**Yrkesgrupper — ranking**")
        st.markdown("<br>", unsafe_allow_html=True)

        df_group = df.groupby("occupation_group_label")["antal_annonser"].sum().reset_index()
        df_group = df_group.sort_values("antal_annonser", ascending=False).head(10)

        for i, row in enumerate(df_group.itertuples(), 1):
            st.markdown(f"""
            <div class="rank-card">
                <span class="rank-num">{i:02d}</span>
                <span class="rank-name">{row.occupation_group_label}</span>
                <span class="rank-count">{row.antal_annonser} st</span>
            </div>
            """, unsafe_allow_html=True)

except Exception as e:
    st.error(f"Fel: {e}")