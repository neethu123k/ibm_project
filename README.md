# 📚 P47 — Goodreads Books: Are Long Books Rated Higher?

> **Data Analysis Project · MCA 1st Year · St. Aloysius College**

| Field | Detail |
|---|---|
| **Student** | Neethu K |
| **Roll Number** | 26250164 |
| **Branch** | MCA |
| **Year** | 1st Year |
| **College** | St. Aloysius |
| **Date** | 19 / 12 / 2026 |

---

## 🎯 Project Question

**Do longer books get higher ratings on Goodreads?**
How do page count, reader popularity, and language relate to a book's average rating?

---

## 📊 Dataset

| Property | Value |
|---|---|
| **Source** | Kaggle — Goodreads Books |
| **Link** | [kaggle.com/datasets/jealousleopard/goodreadsbooks](https://www.kaggle.com/datasets/jealousleopard/goodreadsbooks) |
| **File** | `books.csv` |
| **Rows** | 11,123 books |
| **Columns** | 12 (bookID, title, authors, average_rating, isbn, isbn13, language_code, num_pages, ratings_count, text_reviews_count, publication_date, publisher) |

---

## 🗂️ Project Structure

```
myfinalprojectibm/
│
├── books.csv                    ← Raw dataset (Goodreads books)
├── books_dashboard.html         ← 🌐 Main dashboard (open in any browser)
│
├── make_viz_charts.py           ← Day 2: Plotly visualisation charts
├── make_insight_charts.py       ← Day 2: Insight charts + stats (scipy)
├── inject_viz_section.py        ← Injects Visualisation section into HTML
├── inject_insights_section.py   ← Injects Insights section into HTML
│
├── results.json                 ← Analysis results (stats, top lists)
├── cleaning_report.json         ← Data audit & cleaning report
│
└── charts/                      ← All generated chart images
    ├── rating_distribution.png
    ├── publications_per_year.png
    ├── top_authors.png
    ├── language_distribution.png
    ├── top_publishers.png
    ├── dist_average_rating.png
    ├── dist_num_pages.png
    ├── dist_ratings_count.png
    ├── dist_text_reviews_count.png
    ├── corr_heatmap.png
    ├── corr_scatter_matrix.png
    ├── viz_scatter.png
    ├── viz_bar.png
    ├── viz_histogram.png
    ├── viz_facet.png
    ├── viz_interactive.html     ← Standalone interactive Plotly chart
    ├── ins_1_engagement.png
    ├── ins_2_pages.png
    ├── ins_3_language.png
    ├── ins_4_prolific.png
    ├── ins_5_ratings.png
    ├── distribution_stats.json
    └── correlation_stats.json
```

---

## 🚀 How to Run

### Step 1 — Install dependencies

```bash
pip install pandas matplotlib plotly kaleido scipy
```

### Step 2 — Generate visualisation charts

```bash
python make_viz_charts.py
```

### Step 3 — Generate insight charts + stats

```bash
python make_insight_charts.py
```

### Step 4 — Inject sections into the dashboard

```bash
python inject_viz_section.py
python inject_insights_section.py
```

### Step 5 — Open the dashboard

Just **double-click** `books_dashboard.html` in any browser.
No server needed — all charts are embedded as base64 images.

> To view the **interactive chart**, open `charts/viz_interactive.html` separately.

---

## 📋 Dashboard Sections

The dashboard (`books_dashboard.html`) has a **3-panel layout**:

| Panel | Content |
|---|---|
| **Left (20%)** | Navigation — jump between story chapters |
| **Center (60%)** | Main analysis content (scrollable) |
| **Right (20%)** | Student details, project info, quick stats |

### Story Chapters

| # | Section | Description |
|---|---|---|
| 1 | **About Data** | Dataset title, description, data preview table (7 rows + scroll), colour-coded column dictionary |
| 2 | **Data Cleaning** | 11 quality checks, severity badges, before/after for each issue found |
| 3 | **Data Distribution** | Histogram + box plot for all 4 numeric columns (interactive tab switcher) |
| 4 | **Data Correlation** | Pearson & Spearman heatmaps, scatter matrix, pairwise interpretation cards |
| 5 | **Visualisation** | Scatter (pages vs rating), bar (top authors), histogram (ratings), small multiples (language facets) |
| 6 | **Insights** | 5 ranked insight cards with p-values, 95% CIs, "shows vs guesses", conclusion for a manager |
| 7+ | **Ratings, Authors, Language, Publishers, Trends, Top Books** | Additional analysis sections |

---

## 📈 Key Findings

### Core Answer
**Page count has negligible effect on rating** — Pearson r = 0.15 (95% CI [0.13, 0.17], p < 0.001).
A book's length explains only **2.2% of the variance** in its rating.

### 5 Ranked Insights

| Rank | Insight | Stat |
|---|---|---|
| **#1** | Popular books are rated slightly higher | ANOVA p < 0.001 |
| **#2** | Page count has negligible effect on rating | r = 0.15, p < 0.001 |
| **#3** | Prolific authors maintain above-average quality | 8 of top-10 authors beat dataset mean |
| **#4** | Language group has minimal impact on rating | Median range 3.8–4.2 across all groups |
| **#5** | Popularity is power-law: top 1% of books get ~88% of ratings | Skew = 22.4 |

### Recommendations
1. **For publishers/editors:** Do not use page count as a quality proxy. Invest in discoverability instead.
2. **For recommendation teams:** Weight algorithms by engagement tier — the bottom 99% of the catalogue is under-surfaced.

---

## ⚠️ Limitations

- Dataset contains **editions**, not unique titles — popular books appear multiple times with different page counts.
- No publication-year filter — older books have had decades to accumulate ratings.
- Language codes identify **edition language**, not reader language — cultural differences cannot be reliably measured.
- Goodreads users are self-selected book enthusiasts — ratings likely skew higher than the general population.
- 2 rows have invalid publication dates (Nov 31 and Jun 31) — kept with `pub_year = NaN`.

---

## 🔭 Next Steps

- Deduplicate by ISBN13 to get true per-title statistics.
- Add genre/category labels — genre may be a far stronger predictor of rating.
- Collect time-series rating data to study whether ratings change as a book ages.
- Apply multivariate regression (pages + language + publisher + year) to isolate individual effects.

---

## 🛠️ Tools & Libraries

| Tool | Purpose |
|---|---|
| **Python 3** | All data analysis |
| **pandas** | Data loading, cleaning, aggregation |
| **matplotlib** | Distribution, correlation, insight charts |
| **Plotly + Kaleido** | Visualisation charts (Day 2) |
| **scipy** | Statistical tests (ANOVA, Pearson, Spearman, 95% CIs) |
| **HTML + CSS + JS** | Dashboard display — no frameworks, no server |

---

## 📄 License

This project is submitted as an academic assignment. The dataset is sourced from Kaggle under its respective licence.
Data source: [Goodreads Books — jealousleopard on Kaggle](https://www.kaggle.com/datasets/jealousleopard/goodreadsbooks)
