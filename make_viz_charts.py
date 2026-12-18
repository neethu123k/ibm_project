"""
make_viz_charts.py  –  Day 2 Visualisation for Project P47
Generates:
  charts/viz_scatter.png       – Scatter: Pages vs Rating
  charts/viz_bar.png           – Bar: Top 10 Authors
  charts/viz_histogram.png     – Histogram: Rating Distribution
  charts/viz_facet.png         – Facet: Rating distribution by language group
  charts/viz_interactive.html  – Interactive Plotly: scatter with hover + filter
Run: python make_viz_charts.py
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pathlib, warnings
warnings.filterwarnings("ignore")

CHARTS = pathlib.Path("charts")
CHARTS.mkdir(exist_ok=True)

# ── Load & clean ───────────────────────────────────────────────────────────────
df = pd.read_csv("books.csv", on_bad_lines="skip")
df.columns = df.columns.str.strip()
df["average_rating"]     = pd.to_numeric(df["average_rating"],     errors="coerce")
df["num_pages"]          = pd.to_numeric(df["num_pages"],           errors="coerce")
df["ratings_count"]      = pd.to_numeric(df["ratings_count"],       errors="coerce")
df["text_reviews_count"] = pd.to_numeric(df["text_reviews_count"],  errors="coerce")
df = df.dropna(subset=["average_rating","num_pages","ratings_count"])
df = df[df["num_pages"] > 0]                     # remove 0-page placeholders
df = df[df["average_rating"] > 0]               # remove unrated books
df["primary_author"] = df["authors"].str.split("/").str[0].str.strip()

# shared dark theme
TEMPLATE = "plotly_dark"
BG       = "#0f1117"
PAPER    = "#1a1d2e"
FONT     = "#e2e8f0"
ACCENT   = "#60a5fa"

def fig_style(fig, title, xlab, ylab):
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color=FONT), x=0.5, xanchor="center"),
        xaxis_title=xlab, yaxis_title=ylab,
        plot_bgcolor=PAPER, paper_bgcolor=BG,
        font=dict(color=FONT, size=12),
        margin=dict(l=60, r=40, t=70, b=60),
        xaxis=dict(gridcolor="#2d3748", showline=True, linecolor="#2d3748"),
        yaxis=dict(gridcolor="#2d3748", showline=True, linecolor="#2d3748"),
    )

# ══════════════════════════════════════════════════════════════════════════════
# 1. SCATTER PLOT – Pages vs Rating
# ══════════════════════════════════════════════════════════════════════════════
# cap pages at 99th pct for readability
p99 = df["num_pages"].quantile(0.99)
df_sc = df[df["num_pages"] <= p99].copy()

# bin ratings_count for colour (engagement level)
df_sc["engagement"] = pd.cut(
    df_sc["ratings_count"],
    bins=[0, 1000, 50000, 500000, df_sc["ratings_count"].max()+1],
    labels=["Low (<1K)", "Medium (1K–50K)", "High (50K–500K)", "Viral (>500K)"]
)

fig1 = px.scatter(
    df_sc.sample(min(3000, len(df_sc)), random_state=42),  # sample for clean plot
    x="num_pages", y="average_rating",
    color="engagement",
    color_discrete_sequence=["#4a5568", "#60a5fa", "#34d399", "#f59e0b"],
    opacity=0.55, size_max=5,
    hover_data={"title": True, "primary_author": True,
                "num_pages": True, "average_rating": True,
                "engagement": True},
    labels={"num_pages": "Number of Pages",
            "average_rating": "Average Rating (0–5)",
            "engagement": "Reader Engagement"},
    template=TEMPLATE,
)
# add trend line manually
import numpy as np
m, b = np.polyfit(df_sc["num_pages"], df_sc["average_rating"], 1)
x_line = np.linspace(df_sc["num_pages"].min(), df_sc["num_pages"].max(), 300)
fig1.add_trace(go.Scatter(
    x=x_line, y=m * x_line + b,
    mode="lines", name=f"Trend (r≈{df_sc['num_pages'].corr(df_sc['average_rating']):.2f})",
    line=dict(color="#f87171", width=2, dash="dash")
))
fig_style(fig1,
    "📄 Pages vs Rating — Does Page Count Affect How Readers Rate a Book?",
    "Number of Pages", "Average Rating (0–5)"
)
fig1.update_layout(
    annotations=[dict(
        text="Trend line shows near-zero correlation — book length does not predict rating quality.",
        xref="paper", yref="paper", x=0.5, y=-0.14,
        showarrow=False, font=dict(size=10, color="#718096"), xanchor="center"
    )]
)
fig1.write_image(str(CHARTS / "viz_scatter.png"), width=1100, height=620, scale=1.4)
print("  saved: charts/viz_scatter.png")

# ══════════════════════════════════════════════════════════════════════════════
# 2. BAR CHART – Top 10 Authors by book count
# ══════════════════════════════════════════════════════════════════════════════
top_authors = (df["primary_author"].value_counts()
               .head(10).reset_index()
               .rename(columns={"primary_author": "author", "count": "books"}))
top_authors.columns = ["author", "books"]
top_authors = top_authors.sort_values("books")          # ascending for horizontal
top_authors["color"] = ["#60a5fa"] * (len(top_authors) - 1) + ["#f59e0b"]  # highlight top

fig2 = go.Figure(go.Bar(
    x=top_authors["books"],
    y=top_authors["author"],
    orientation="h",
    marker_color=top_authors["color"].tolist(),
    text=top_authors["books"].astype(str),
    textposition="outside",
    textfont=dict(size=11, color=FONT),
    hovertemplate="<b>%{y}</b><br>Books: %{x}<extra></extra>",
))
fig2.update_layout(
    title=dict(text="✍️ Top 10 Most Prolific Authors (by book count)",
               font=dict(size=16, color=FONT), x=0.5, xanchor="center"),
    xaxis_title="Number of Books",
    yaxis_title="",
    plot_bgcolor=PAPER, paper_bgcolor=BG,
    font=dict(color=FONT, size=11),
    margin=dict(l=180, r=80, t=70, b=50),
    xaxis=dict(gridcolor="#2d3748", range=[0, top_authors["books"].max() * 1.18]),
    yaxis=dict(gridcolor="rgba(0,0,0,0)"),
    annotations=[
        dict(text=f"★ {top_authors.iloc[-1]['author']} leads with {top_authors.iloc[-1]['books']} books",
             xref="paper", yref="paper", x=0.98, y=0.02,
             showarrow=False, font=dict(size=10, color="#f59e0b"),
             bgcolor="#2d1b08", borderpad=5, xanchor="right")
    ]
)
fig2.write_image(str(CHARTS / "viz_bar.png"), width=1100, height=580, scale=1.4)
print("  saved: charts/viz_bar.png")

# ══════════════════════════════════════════════════════════════════════════════
# 3. HISTOGRAM – Rating Distribution
# ══════════════════════════════════════════════════════════════════════════════
fig3 = go.Figure()
fig3.add_trace(go.Histogram(
    x=df["average_rating"],
    nbinsx=50,
    marker_color=ACCENT,
    marker_line=dict(color=BG, width=0.5),
    opacity=0.85,
    name="Books",
    hovertemplate="Rating: %{x:.2f}<br>Count: %{y}<extra></extra>",
))
mean_r  = df["average_rating"].mean()
med_r   = df["average_rating"].median()
fig3.add_vline(x=mean_r,  line=dict(color="#f87171", width=2, dash="dash"),
               annotation_text=f"Mean {mean_r:.2f}", annotation_position="top right",
               annotation_font_color="#f87171")
fig3.add_vline(x=med_r,   line=dict(color="#4ade80", width=2, dash="dot"),
               annotation_text=f"Median {med_r:.2f}", annotation_position="top left",
               annotation_font_color="#4ade80")
fig3.update_layout(
    title=dict(text="⭐ Distribution of Average Book Ratings",
               font=dict(size=16, color=FONT), x=0.5, xanchor="center"),
    xaxis_title="Average Rating (0–5)",
    yaxis_title="Number of Books",
    plot_bgcolor=PAPER, paper_bgcolor=BG,
    font=dict(color=FONT, size=12),
    margin=dict(l=60, r=40, t=70, b=60),
    xaxis=dict(gridcolor="#2d3748", dtick=0.5),
    yaxis=dict(gridcolor="#2d3748"),
    bargap=0.04,
    showlegend=False,
    annotations=[dict(
        text="Most books cluster between 3.5–4.5 ★ — readers rate generously on Goodreads.",
        xref="paper", yref="paper", x=0.5, y=-0.14,
        showarrow=False, font=dict(size=10, color="#718096"), xanchor="center"
    )]
)
fig3.write_image(str(CHARTS / "viz_histogram.png"), width=1100, height=580, scale=1.4)
print("  saved: charts/viz_histogram.png")

# ══════════════════════════════════════════════════════════════════════════════
# 4. SMALL MULTIPLES FACET – Rating distribution by language group
# ══════════════════════════════════════════════════════════════════════════════
# keep top 4 languages only for clean facets
top_langs = df["language_code"].value_counts().head(4).index.tolist()
df_lang = df[df["language_code"].isin(top_langs)].copy()
lang_names = {"eng":"English","en-US":"English (US)","spa":"Spanish","en-GB":"English (GB)"}
df_lang["language"] = df_lang["language_code"].map(lang_names).fillna(df_lang["language_code"])

fig4 = px.histogram(
    df_lang, x="average_rating", facet_col="language",
    nbins=40,
    color="language",
    color_discrete_sequence=["#60a5fa","#34d399","#a78bfa","#f59e0b"],
    template=TEMPLATE,
    labels={"average_rating": "Avg Rating", "language": "Language"},
    facet_col_spacing=0.06,
)
fig4.update_layout(
    title=dict(text="🌍 Rating Distribution by Language Group (Small Multiples)",
               font=dict(size=15, color=FONT), x=0.5, xanchor="center"),
    plot_bgcolor=PAPER, paper_bgcolor=BG,
    font=dict(color=FONT, size=11),
    margin=dict(l=50, r=30, t=70, b=60),
    showlegend=False,
    yaxis_title="Count",
)
fig4.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1],
                                              font=dict(size=12, color=FONT)))
fig4.update_xaxes(gridcolor="#2d3748", dtick=1)
fig4.update_yaxes(gridcolor="#2d3748")
fig4.write_image(str(CHARTS / "viz_facet.png"), width=1200, height=500, scale=1.4)
print("  saved: charts/viz_facet.png")

# ══════════════════════════════════════════════════════════════════════════════
# 5. INTERACTIVE PLOTLY HTML – scatter with hover + dropdown filter
# ══════════════════════════════════════════════════════════════════════════════
df_int = df[df["num_pages"] <= p99].copy()
df_int["engagement"] = pd.cut(
    df_int["ratings_count"],
    bins=[0, 1000, 50000, 500000, df_int["ratings_count"].max()+1],
    labels=["Low (<1K)", "Medium (1K–50K)", "High (50K–500K)", "Viral (>500K)"]
).astype(str)

clr_map = {
    "Low (<1K)":       "#4a5568",
    "Medium (1K–50K)": "#60a5fa",
    "High (50K–500K)": "#34d399",
    "Viral (>500K)":   "#f59e0b",
}

fig5 = go.Figure()
groups = ["Low (<1K)", "Medium (1K–50K)", "High (50K–500K)", "Viral (>500K)"]
for grp in groups:
    sub = df_int[df_int["engagement"] == grp]
    fig5.add_trace(go.Scatter(
        x=sub["num_pages"],
        y=sub["average_rating"],
        mode="markers",
        name=grp,
        visible=True,
        marker=dict(color=clr_map[grp], opacity=0.55, size=5),
        customdata=sub[["title","primary_author","ratings_count"]].values,
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "Author: %{customdata[1]}<br>"
            "Pages: %{x}<br>"
            "Rating: %{y:.2f} ★<br>"
            "Ratings: %{customdata[2]:,}<extra></extra>"
        ),
    ))

# dropdown buttons to filter by engagement
buttons = [dict(
    label="All Engagement Levels",
    method="update",
    args=[{"visible": [True] * len(groups)},
          {"title": "Pages vs Rating — All Engagement Levels"}]
)]
for i, grp in enumerate(groups):
    vis = [i == j for j in range(len(groups))]
    buttons.append(dict(
        label=grp,
        method="update",
        args=[{"visible": vis},
              {"title": f"Pages vs Rating — {grp}"}]
    ))

fig5.update_layout(
    title=dict(text="📄 Pages vs Rating — Interactive (use filter dropdown ↓)",
               font=dict(size=15, color=FONT), x=0.5, xanchor="center"),
    xaxis_title="Number of Pages",
    yaxis_title="Average Rating (0–5)",
    plot_bgcolor=PAPER, paper_bgcolor=BG,
    font=dict(color=FONT, size=12),
    margin=dict(l=60, r=40, t=90, b=60),
    xaxis=dict(gridcolor="#2d3748"),
    yaxis=dict(gridcolor="#2d3748"),
    legend=dict(title="Engagement", bgcolor="rgba(0,0,0,0)"),
    updatemenus=[dict(
        type="dropdown",
        direction="down",
        x=0.01, y=1.12,
        showactive=True,
        buttons=buttons,
        bgcolor="#1a1d2e",
        font=dict(color=FONT),
        bordercolor="#2d3748",
    )],
)
fig5.write_html(
    str(CHARTS / "viz_interactive.html"),
    full_html=True,
    include_plotlyjs="cdn",
    config={"displayModeBar": True, "responsive": True},
)
print("  saved: charts/viz_interactive.html")

print("\nAll visualisation charts complete.")
