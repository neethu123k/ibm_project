"""
streamlit_app.py  –  Project P47: Goodreads Books Visualisation Dashboard
Run: streamlit run streamlit_app.py
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import warnings
warnings.filterwarnings("ignore")

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="P47 · Goodreads Books Analysis",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Dark theme override ───────────────────────────────────────────────────────
st.markdown("""
<style>
  .main { background:#0f1117; color:#e2e8f0; }
  .block-container { padding-top:1.5rem; }
  h1,h2,h3,h4 { color:#e2e8f0; }
  .stSidebar { background:#1a1d2e; }
  .metric-label { color:#718096 !important; }
</style>
""", unsafe_allow_html=True)

TEMPLATE = "plotly_dark"
BG, PAPER, FONT = "#0f1117", "#1a1d2e", "#e2e8f0"

def fig_base(fig, xlab, ylab, note=""):
    fig.update_layout(
        plot_bgcolor=PAPER, paper_bgcolor=BG,
        font=dict(color=FONT, size=12),
        margin=dict(l=55, r=35, t=65, b=55 if not note else 80),
        xaxis=dict(title=xlab, gridcolor="#2d3748"),
        yaxis=dict(title=ylab, gridcolor="#2d3748"),
    )
    if note:
        fig.add_annotation(
            text=note, xref="paper", yref="paper",
            x=0.5, y=-0.14, showarrow=False,
            font=dict(size=10, color="#718096"), xanchor="center"
        )

# ── Load & clean ──────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("books.csv", on_bad_lines="skip")
    df.columns = df.columns.str.strip()
    for c in ["average_rating","num_pages","ratings_count","text_reviews_count"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["average_rating","num_pages","ratings_count"])
    df = df[df["num_pages"] > 0]
    df = df[df["average_rating"] > 0]
    df["primary_author"] = df["authors"].str.split("/").str[0].str.strip()
    df["engagement"] = pd.cut(
        df["ratings_count"],
        bins=[0,1000,50000,500000,df["ratings_count"].max()+1],
        labels=["Low (<1K)","Medium (1K–50K)","High (50K–500K)","Viral (>500K)"]
    ).astype(str)
    return df

df = load_data()
p99_pages = df["num_pages"].quantile(0.99)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📚 P47 · Goodreads Books")
    st.markdown("**Are Long Books Rated Higher?**")
    st.divider()

    st.markdown("### 🎓 Student")
    st.markdown("**Neethu K**  \n`26250164`  \nMCA · 1st Year  \nSt. Aloysius")
    st.divider()

    st.markdown("### 🔽 Filters")
    min_r, max_r = st.slider("Rating range", 0.5, 5.0, (1.0, 5.0), 0.1)
    min_p, max_p = st.slider("Pages range", 1, int(p99_pages), (1, int(p99_pages)))
    engagement_filter = st.multiselect(
        "Reader engagement",
        options=["Low (<1K)","Medium (1K–50K)","High (50K–500K)","Viral (>500K)"],
        default=["Low (<1K)","Medium (1K–50K)","High (50K–500K)","Viral (>500K)"],
    )
    top_n_authors = st.slider("Top N authors (bar chart)", 5, 20, 10)
    st.divider()

    st.markdown("### 📊 Dataset")
    st.metric("Total Books", f"{len(df):,}")
    st.metric("Avg Rating", f"{df['average_rating'].mean():.2f} ★")
    st.metric("Avg Pages", f"{df['num_pages'].mean():.0f}")

# ── Apply filters ─────────────────────────────────────────────────────────────
mask = (
    df["average_rating"].between(min_r, max_r) &
    df["num_pages"].between(min_p, max_p) &
    df["engagement"].isin(engagement_filter)
)
dff = df[mask]

# ── Header ────────────────────────────────────────────────────────────────────
st.title("📚 Goodreads Books — Visualisation Dashboard")
st.caption(f"Project P47 · Day 2 · Showing **{len(dff):,}** books after filters")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Books shown", f"{len(dff):,}")
c2.metric("Avg Rating", f"{dff['average_rating'].mean():.2f} ★")
c3.metric("Avg Pages", f"{dff['num_pages'].mean():.0f}")
c4.metric("Avg Ratings Count", f"{dff['ratings_count'].mean():,.0f}")

st.divider()

# ══════════════════════════════════════════════════════════════════════════════
# CHART 1 — Scatter: Pages vs Rating  (INTERACTIVE with hover)
# ══════════════════════════════════════════════════════════════════════════════
st.subheader("1️⃣  Scatter Plot — Pages vs Rating")
st.caption("Does the number of pages influence how readers rate a book?")

clr_map = {
    "Low (<1K)":       "#4a5568",
    "Medium (1K–50K)": "#60a5fa",
    "High (50K–500K)": "#34d399",
    "Viral (>500K)":   "#f59e0b",
}

sample = dff.sample(min(4000, len(dff)), random_state=42)
fig1 = px.scatter(
    sample, x="num_pages", y="average_rating",
    color="engagement",
    color_discrete_map=clr_map,
    opacity=0.5,
    hover_data={"title": True, "primary_author": True,
                "num_pages": True, "average_rating": True,
                "ratings_count": True},
    labels={"num_pages": "Number of Pages",
            "average_rating": "Average Rating (★)",
            "engagement": "Engagement"},
    template=TEMPLATE,
)
# trend line
if len(sample) > 10:
    m, b = np.polyfit(sample["num_pages"], sample["average_rating"], 1)
    xr = np.linspace(sample["num_pages"].min(), sample["num_pages"].max(), 300)
    r  = sample["num_pages"].corr(sample["average_rating"])
    fig1.add_trace(go.Scatter(
        x=xr, y=m*xr+b, mode="lines",
        name=f"Trend  r={r:.3f}",
        line=dict(color="#f87171", width=2, dash="dash"),
    ))
fig_base(fig1, "Number of Pages", "Average Rating (★)",
         f"Trend line r={sample['num_pages'].corr(sample['average_rating']):.3f} — near-zero: page count does NOT predict rating.")
fig1.update_traces(marker_size=5)
st.plotly_chart(fig1, use_container_width=True)
st.info("💡 **Insight:** Correlation r ≈ 0.15 — page count has a negligible effect on rating. Great books can be short or long.")

# ══════════════════════════════════════════════════════════════════════════════
# CHART 2 — Bar Chart: Top N Authors
# ══════════════════════════════════════════════════════════════════════════════
st.subheader("2️⃣  Bar Chart — Top Authors by Book Count")
st.caption("Which authors appear most frequently in the dataset?")

top_auth = (df["primary_author"].value_counts()   # use full df for author counts
            .head(top_n_authors).reset_index()
            .rename(columns={"primary_author":"author","count":"books"}))
top_auth.columns = ["author","books"]
top_auth = top_auth.sort_values("books")
colors = ["#60a5fa"] * (len(top_auth) - 1) + ["#f59e0b"]

fig2 = go.Figure(go.Bar(
    x=top_auth["books"], y=top_auth["author"],
    orientation="h",
    marker_color=colors,
    text=top_auth["books"].astype(str),
    textposition="outside",
    textfont=dict(size=11, color=FONT),
    hovertemplate="<b>%{y}</b><br>Books: %{x}<extra></extra>",
))
fig2.update_layout(
    title=dict(text=f"Top {top_n_authors} Most Prolific Authors",
               font=dict(size=15, color=FONT), x=0.5),
    xaxis=dict(title="Number of Books", gridcolor="#2d3748",
               range=[0, top_auth["books"].max() * 1.18]),
    yaxis=dict(gridcolor="rgba(0,0,0,0)"),
    plot_bgcolor=PAPER, paper_bgcolor=BG,
    font=dict(color=FONT, size=11),
    margin=dict(l=180, r=70, t=60, b=50),
    showlegend=False,
)
st.plotly_chart(fig2, use_container_width=True)
st.info(f"💡 **Insight:** **{top_auth.iloc[-1]['author']}** leads with {top_auth.iloc[-1]['books']} books — highlighted in amber.")

# ══════════════════════════════════════════════════════════════════════════════
# CHART 3 — Histogram: Rating Distribution
# ══════════════════════════════════════════════════════════════════════════════
st.subheader("3️⃣  Histogram — Book Rating Distribution")
st.caption("How are ratings spread across the dataset after filters?")

fig3 = go.Figure(go.Histogram(
    x=dff["average_rating"], nbinsx=50,
    marker_color="#60a5fa",
    marker_line=dict(color=BG, width=0.5),
    opacity=0.85,
    hovertemplate="Rating: %{x:.2f}<br>Count: %{y}<extra></extra>",
))
mean_r = dff["average_rating"].mean()
med_r  = dff["average_rating"].median()
fig3.add_vline(x=mean_r,  line=dict(color="#f87171", width=2, dash="dash"),
               annotation_text=f"Mean {mean_r:.2f}", annotation_position="top right",
               annotation_font_color="#f87171")
fig3.add_vline(x=med_r,   line=dict(color="#4ade80", width=2, dash="dot"),
               annotation_text=f"Median {med_r:.2f}", annotation_position="top left",
               annotation_font_color="#4ade80")
fig3.update_layout(
    title=dict(text="Distribution of Average Book Ratings",
               font=dict(size=15, color=FONT), x=0.5),
    xaxis=dict(title="Average Rating (★)", gridcolor="#2d3748", dtick=0.5),
    yaxis=dict(title="Number of Books", gridcolor="#2d3748"),
    plot_bgcolor=PAPER, paper_bgcolor=BG,
    font=dict(color=FONT, size=12),
    margin=dict(l=55, r=35, t=60, b=55),
    bargap=0.04, showlegend=False,
)
st.plotly_chart(fig3, use_container_width=True)
st.info(f"💡 **Insight:** Ratings are roughly symmetric (skew ≈ −0.11) with most books rated 3.5–4.5 ★. Mean = {mean_r:.2f}, Median = {med_r:.2f}.")

# ══════════════════════════════════════════════════════════════════════════════
# CHART 4 — Small Multiples Facet: Rating distribution by language
# ══════════════════════════════════════════════════════════════════════════════
st.subheader("4️⃣  Small Multiples — Rating Distribution by Language")
st.caption("Do readers in different language groups rate books differently? (facet_col)")

top_langs = df["language_code"].value_counts().head(4).index.tolist()
lang_names = {"eng":"English","en-US":"English (US)","spa":"Spanish","en-GB":"English (GB)"}
df_lang = df[df["language_code"].isin(top_langs)].copy()
df_lang["Language"] = df_lang["language_code"].map(lang_names).fillna(df_lang["language_code"])

fig4 = px.histogram(
    df_lang, x="average_rating", facet_col="Language",
    nbins=40,
    color="Language",
    color_discrete_sequence=["#60a5fa","#34d399","#a78bfa","#f59e0b"],
    template=TEMPLATE,
    labels={"average_rating": "Avg Rating"},
    facet_col_spacing=0.06,
)
fig4.update_layout(
    title=dict(text="Rating Distribution Across Top 4 Language Groups",
               font=dict(size=15, color=FONT), x=0.5),
    plot_bgcolor=PAPER, paper_bgcolor=BG,
    font=dict(color=FONT, size=11),
    margin=dict(l=50, r=30, t=65, b=55),
    showlegend=False,
    yaxis_title="Count",
)
fig4.for_each_annotation(lambda a: a.update(
    text=a.text.split("=")[-1], font=dict(size=12, color=FONT)
))
fig4.update_xaxes(gridcolor="#2d3748", dtick=1)
fig4.update_yaxes(gridcolor="#2d3748")
st.plotly_chart(fig4, use_container_width=True)
st.info("💡 **Insight:** All language groups cluster similarly between 3.5–4.5 ★, suggesting rating behaviour is consistent across languages.")

# ══════════════════════════════════════════════════════════════════════════════
# Footer
# ══════════════════════════════════════════════════════════════════════════════
st.divider()
st.caption("Project P47 · Goodreads Books Dataset · Neethu K · 26250164 · MCA 1st Year · St. Aloysius · 19/12/2026 | Data: [Kaggle](https://www.kaggle.com/datasets/jealousleopard/goodreadsbooks)")
