"""
inject_insights_section.py
Builds the Insights & Conclusion section and injects it into books_dashboard.html
before <!-- S2: Ratings -->
"""
import json, base64, pathlib

with open("charts/insight_stats.json", encoding="utf-8") as f:
    ins = json.load(f)

# base64-encode the 5 insight charts
charts_b64 = {}
for key in ["ins_1_engagement","ins_2_pages","ins_3_language","ins_4_prolific","ins_5_ratings"]:
    charts_b64[key] = base64.b64encode(pathlib.Path(f"charts/{key}.png").read_bytes()).decode()

# ── Helper: rank badge ────────────────────────────────────────────────────────
def rank_badge(rank):
    colors = {1:"#f59e0b",2:"#60a5fa",3:"#a78bfa",4:"#34d399",5:"#718096"}
    return (f'<span style="display:inline-flex;align-items:center;justify-content:center;'
            f'width:22px;height:22px;border-radius:50%;background:{colors[rank]};'
            f'color:#0f1117;font-size:.72rem;font-weight:800;flex-shrink:0">#{rank}</span>')

# ── Insight card builder ──────────────────────────────────────────────────────
def insight_card(key, chart_key, rank):
    d = ins[key]
    rb = rank_badge(rank)
    return f"""
    <div style="background:#1a1d2e;border:1px solid #2d3748;border-radius:12px;padding:0;overflow:hidden;margin-bottom:24px">
      <!-- header -->
      <div style="padding:14px 18px 12px;border-bottom:1px solid #2d3748;display:flex;align-items:center;gap:10px">
        {rb}
        <div style="font-size:.92rem;font-weight:700;color:#e2e8f0;line-height:1.3">{d['title']}</div>
      </div>
      <!-- chart -->
      <img src="data:image/png;base64,{charts_b64[chart_key]}" style="width:100%;display:block"/>
      <!-- stats row -->
      <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:0;border-top:1px solid #2d3748">
        <div style="padding:10px 14px;border-right:1px solid #2d3748">
          <div style="font-size:.62rem;font-weight:700;text-transform:uppercase;letter-spacing:.07em;color:#4a5568;margin-bottom:3px">The Number</div>
          <div style="font-size:.78rem;color:#60a5fa;font-weight:600;line-height:1.4">{d['number']}</div>
        </div>
        <div style="padding:10px 14px;border-right:1px solid #2d3748">
          <div style="font-size:.62rem;font-weight:700;text-transform:uppercase;letter-spacing:.07em;color:#4a5568;margin-bottom:3px">Stat / Test</div>
          <div style="font-size:.78rem;color:#a78bfa;font-weight:600;line-height:1.4">{d['stat']}</div>
        </div>
        <div style="padding:10px 14px">
          <div style="font-size:.62rem;font-weight:700;text-transform:uppercase;letter-spacing:.07em;color:#4a5568;margin-bottom:3px">Confidence</div>
          <div style="font-size:.78rem;color:#34d399;font-weight:600;line-height:1.4">{d['confidence']}</div>
        </div>
      </div>
      <!-- interpretation -->
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:0;border-top:1px solid #2d3748">
        <div style="padding:10px 14px;border-right:1px solid #2d3748">
          <div style="font-size:.62rem;font-weight:700;text-transform:uppercase;letter-spacing:.07em;color:#4a5568;margin-bottom:4px">&#128200; What the data SHOWS</div>
          <div style="font-size:.8rem;color:#a0aec0;line-height:1.5">{d['shows']}</div>
        </div>
        <div style="padding:10px 14px">
          <div style="font-size:.62rem;font-weight:700;text-transform:uppercase;letter-spacing:.07em;color:#f59e0b;margin-bottom:4px">&#10024; What we GUESS (not proven)</div>
          <div style="font-size:.8rem;color:#a0aec0;line-height:1.5">{d['guess']}</div>
        </div>
      </div>
    </div>"""

# ── Rank table ────────────────────────────────────────────────────────────────
insight_keys_ranked = [
    ("insight1","ins_1_engagement"),
    ("insight2","ins_2_pages"),
    ("insight4","ins_4_prolific"),
    ("insight3","ins_3_language"),
    ("insight5","ins_5_ratings"),
]

all_insight_cards = ""
for ik, ck in insight_keys_ranked:
    all_insight_cards += insight_card(ik, ck, ins[ik]["rank"])

c = ins["conclusion"]

# ── Limitations list ──────────────────────────────────────────────────────────
lim_items = "".join(f'<li style="margin-bottom:6px">{l}</li>' for l in c["limitations"])
next_items = "".join(f'<li style="margin-bottom:6px">{n}</li>' for n in c["next_steps"])

# ── Full section HTML ─────────────────────────────────────────────────────────
section = f"""
  <!-- SINS: Insights & Conclusion -->
  <div class="story-section" id="sins">
    <div class="section-header">
      <div class="section-num amber">6</div>
      <div>
        <div class="section-title">Insights &amp; Conclusion</div>
        <div class="section-subtitle">5 ranked insights &#183; what the data shows vs what we guess &#183; confidence &#183; limitations &#183; next steps</div>
      </div>
    </div>
    <div class="section-insight">
      Each insight card shows: <strong>rank</strong> (most &#8594; least important) &#8226;
      the key <strong>number</strong> &#8226; <strong>statistical test</strong> &#8226;
      <strong>confidence level</strong> &#8226; what the data <em>actually shows</em> vs what we are <em>guessing</em>.
    </div>

    <!-- Rank legend -->
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:20px;align-items:center">
      <span style="font-size:.72rem;color:#718096;font-weight:600;text-transform:uppercase;letter-spacing:.06em">Rank by importance:</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:.78rem;color:#f59e0b">&#9679; #1 Most important</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:.78rem;color:#60a5fa">&#9679; #2 Core answer</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:.78rem;color:#a78bfa">&#9679; #3</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:.78rem;color:#34d399">&#9679; #4</span>
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:.78rem;color:#718096">&#9679; #5 Supporting</span>
    </div>

    {all_insight_cards}

    <!-- CONCLUSION BOX -->
    <div style="background:#111827;border:2px solid #3b82d4;border-radius:12px;padding:22px 24px;margin-bottom:24px">
      <div style="font-size:1rem;font-weight:800;color:#60a5fa;margin-bottom:14px;letter-spacing:-.01em">
        &#127942; Conclusion for P47 &#8212; Plain English for a Non-Technical Manager
      </div>

      <!-- Project question answer -->
      <div style="margin-bottom:16px">
        <div style="font-size:.68rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#4a5568;margin-bottom:5px">Answer to: How do pages, popularity and language relate to a book&#8217;s rating?</div>
        <div style="font-size:.88rem;color:#e2e8f0;line-height:1.7">{c['project_question_answer']}</div>
      </div>

      <!-- Most important factor -->
      <div style="background:#1a1d2e;border-radius:8px;padding:12px 14px;margin-bottom:16px;border-left:3px solid #f59e0b">
        <div style="font-size:.68rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#4a5568;margin-bottom:4px">&#127942; Single most important factor</div>
        <div style="font-size:.88rem;color:#fbbf24;font-weight:700">{c['most_important_factor']}</div>
      </div>

      <!-- 2 Recommendations -->
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px">
        <div style="background:#1a1d2e;border-radius:8px;padding:12px 14px;border-left:3px solid #34d399">
          <div style="font-size:.68rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#4a5568;margin-bottom:5px">&#128273; Recommendation 1 &#8212; For Publishers &amp; Editors</div>
          <div style="font-size:.8rem;color:#a0aec0;line-height:1.5">{c['recommendation_1']}</div>
        </div>
        <div style="background:#1a1d2e;border-radius:8px;padding:12px 14px;border-left:3px solid #a78bfa">
          <div style="font-size:.68rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#4a5568;margin-bottom:5px">&#128273; Recommendation 2 &#8212; For Recommendation Engine Teams</div>
          <div style="font-size:.8rem;color:#a0aec0;line-height:1.5">{c['recommendation_2']}</div>
        </div>
      </div>

      <!-- Limitations + Next steps -->
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
        <div style="background:#1a1d2e;border-radius:8px;padding:12px 14px">
          <div style="font-size:.68rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#f87171;margin-bottom:7px">&#9888; Limitations</div>
          <ul style="margin:0;padding-left:16px;font-size:.78rem;color:#a0aec0;line-height:1.6">
            {lim_items}
          </ul>
        </div>
        <div style="background:#1a1d2e;border-radius:8px;padding:12px 14px">
          <div style="font-size:.68rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#34d399;margin-bottom:7px">&#128640; Next Steps</div>
          <ul style="margin:0;padding-left:16px;font-size:.78rem;color:#a0aec0;line-height:1.6">
            {next_items}
          </ul>
        </div>
      </div>
    </div>

  </div>

"""

# ── Inject into HTML ──────────────────────────────────────────────────────────
html_path = pathlib.Path("books_dashboard.html")
html = html_path.read_text(encoding="utf-8")

marker = "  <!-- S2: Ratings -->"
if marker not in html:
    print("ERROR: injection marker not found"); exit(1)

html = html.replace(marker, section + marker, 1)

# nav item — insert after Visualisation nav item
nav_old = '''    <span class="icon">&#128202;</span> Visualisation
  </a>
  <a class="nav-item" onclick="scrollTo(\'s2\')" href="#">'''

nav_new = '''    <span class="icon">&#128202;</span> Visualisation
  </a>
  <a class="nav-item" onclick="scrollTo(\'sins\')" href="#">
    <span class="icon">&#128161;</span> Insights
  </a>
  <a class="nav-item" onclick="scrollTo(\'s2\')" href="#">'''

html = html.replace(nav_old, nav_new, 1)

# update JS sections array
for old, new in [
    ("['s0','s1','sdist','scorr','sviz','s2','s3','s4','s5','s6','s7']",
     "['s0','s1','sdist','scorr','sviz','sins','s2','s3','s4','s5','s6','s7']"),
    # fallback if already updated
    ("['s0','s1','sdist','scorr','s2','s3','s4','s5','s6','s7']",
     "['s0','s1','sdist','scorr','sviz','sins','s2','s3','s4','s5','s6','s7']"),
]:
    if old in html:
        html = html.replace(old, new, 1)
        break

html_path.write_text(html, encoding="utf-8")
size = html_path.stat().st_size
print(f"books_dashboard.html updated  ({size/1024:.0f} KB)")
