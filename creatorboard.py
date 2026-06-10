"""
Creatorboard Dashboard
======================
Run with:  python creator_dashboard.py
Opens a polished social media stats dashboard in your default browser.
No external packages required — uses only the Python standard library.

To plug in real data, replace the values in the PLATFORM_DATA dict below.
"""

import json
import webbrowser
import tempfile
import os
from datetime import datetime, timedelta
import random
from youtube_auth import get_youtube_stats
from instagram_auth import get_instagram_stats

# ──────────────────────────────────────────────
# DATA  — swap these out with real API data
# ──────────────────────────────────────────────

TODAY = datetime.now()

def gen_growth(start, end, days=30, noise=0.4):
    """Generate a smooth growth curve with slight noise."""
    vals = []
    for i in range(days):
        t = i / (days - 1)
        smooth = start + (end - start) * (t ** 0.8)
        jitter = random.uniform(-noise, noise) * (end - start) / days
        vals.append(round(smooth + jitter))
    vals[-1] = end
    return vals

random.seed(42)
days = 30
labels = [(TODAY - timedelta(days=days - 1 - i)).strftime("%b %d") for i in range(days)]

PLATFORM_DATA = {
    "youtube": get_youtube_stats(),
    "instagram": get_instagram_stats(),
    "tiktok": {
        "handle": "@yourhandle",
        "color": "#69C9D0",
        "emoji": "♪",
        "connected": True,
        "stats": {
            "Followers":        {"value": "356K", "raw": 356000,  "delta": "+22.7%", "bar": 0.35},
            "Video Views (30d)":{"value": "12.1M","raw": 12100000,"delta": "+31.4%", "bar": 0.88},
            "Likes":            {"value": "2.8M", "raw": 2800000, "delta": "+18.9%", "bar": 0.72},
            "Comments":         {"value": "47.3K","raw": 47300,   "delta": "+12.3%", "bar": 0.41},
            "Shares":           {"value": "91.2K","raw": 91200,   "delta": "+27.5%", "bar": 0.59},
        },
        "growth": gen_growth(210, 356, days),
    },
}

TOP_CONTENT = [
    {"rank": 1, "title": "How I Edited 100 Videos in a Week", "platform": "YouTube", "color": "#FF0000", "age": "12 days ago", "views": "2.1M", "trending": True},
    {"rank": 2, "title": "POV: My Morning Routine 2024",       "platform": "TikTok",   "color": "#69C9D0","age": "3 days ago",  "views": "1.8M", "trending": False},
    {"rank": 3, "title": "Behind the Scenes — Studio Shoot",  "platform": "Instagram","color": "#E1306C","age": "7 days ago",  "views": "943K", "trending": False},
    {"rank": 4, "title": "Every Piece of Gear I Use (2024)",   "platform": "YouTube",  "color": "#FF0000","age": "18 days ago", "views": "712K", "trending": False},
    {"rank": 5, "title": "Answering Your Questions (Q&A)",     "platform": "Instagram","color": "#E1306C","age": "5 days ago",  "views": "498K", "trending": False},
]

# ──────────────────────────────────────────────
# HTML TEMPLATE
# ──────────────────────────────────────────────

def fmt_total_followers():
    total = sum(
        p["stats"][list(p["stats"].keys())[0]]["raw"]
        for p in PLATFORM_DATA.values()
    )
    if total >= 1_000_000:
        return f"{total/1_000_000:.1f}M"
    return f"{total/1_000:.0f}K"

def build_summary_cards():
    platform_names = {"youtube": "YouTube", "instagram": "Instagram", "tiktok": "TikTok"}
    colors = {"youtube": "#FF0000", "instagram": "#E1306C", "tiktok": "#69C9D0"}
    follower_keys = {"youtube": "Subscribers", "instagram": "Followers", "tiktok": "Followers"}
    cards = ""
    for pid, pdata in PLATFORM_DATA.items():
        key = follower_keys[pid]
        stat = pdata["stats"][key]
        cards += f"""
        <div class="summary-card" style="--accent-color:{colors[pid]}">
          <div class="card-label">{platform_names[pid]}</div>
          <div class="card-value" style="color:{colors[pid]}">{stat['value']}</div>
          <div class="card-delta delta-pos">↑ {stat['delta']} this month</div>
        </div>"""
    return cards

def build_chart_data():
    return {
        "labels": labels,
        "yt":     PLATFORM_DATA["youtube"]["growth"],
        "ig":     PLATFORM_DATA["instagram"]["growth"],
        "tt":     PLATFORM_DATA["tiktok"]["growth"],
    }

def build_top_content():
    rows = ""
    emojis = {"YouTube": "🎥", "TikTok": "📱", "Instagram": "📸"}
    for item in TOP_CONTENT:
        trending_badge = '<span style="color:#c8f135;font-size:10px">↑ trending</span>' if item["trending"] else ""
        rows += f"""
        <div class="content-item">
          <div class="content-rank">{item['rank']}</div>
          <div class="content-thumb" style="background:{item['color']}22">{emojis.get(item['platform'],'📄')}</div>
          <div class="content-info">
            <div class="content-name">{item['title']}</div>
            <div class="content-meta">{item['platform']} · {item['age']}</div>
          </div>
          <div class="content-views">{item['views']}<br>{trending_badge}</div>
        </div>"""
    return rows

def build_platform_cards():
    platform_names = {"youtube": "YouTube", "instagram": "Instagram", "tiktok": "TikTok"}
    emojis = {"youtube": "▶", "instagram": "◉", "tiktok": "♪"}
    cards = ""
    for pid, pdata in PLATFORM_DATA.items():
        color = pdata["color"]
        rows = ""
        for stat_name, stat_data in pdata["stats"].items():
            val_color = "#c8f135" if stat_data.get("accent") else "var(--text)"
            delta_sign = "delta-pos" if "+" in stat_data["delta"] else "delta-neg"
            rows += f"""
            <div class="stat-row">
              <div style="flex:1">
                <div class="stat-name">{stat_name}</div>
                <div class="bar-track">
                  <div class="bar-fill" style="width:{int(stat_data['bar']*100)}%;background:{color}"></div>
                </div>
              </div>
              <div style="text-align:right;margin-left:16px">
                <div class="stat-val" style="color:{val_color}">{stat_data['value']}</div>
                <div class="card-delta {delta_sign}" style="font-size:10px">{stat_data['delta']}</div>
              </div>
            </div>"""
        cards += f"""
        <div class="stat-card">
          <div class="platform-header">
            <div class="platform-badge" style="background:{color}22;color:{color}">{emojis[pid]}</div>
            <div>
              <div class="platform-name" style="color:{color}">{platform_names[pid]}</div>
              <div class="platform-handle">{pdata['handle']}</div>
            </div>
          </div>
          <div class="stats-list">{rows}</div>
        </div>"""
    return cards

def build_html():
    chart_data = build_chart_data()
    today_str = TODAY.strftime("%a, %b %d %Y").upper()

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Creatorboard Dashboard</title>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
  :root {{
    --bg:#0a0a0c; --surface:#111114; --surface2:#18181d;
    --border:rgba(255,255,255,0.07); --text:#f0eff4; --muted:#6b6a75; --accent:#c8f135;
  }}
  *,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
  body{{background:var(--bg);color:var(--text);font-family:'DM Sans',sans-serif;min-height:100vh;overflow-x:hidden}}
  body::before{{content:'';position:fixed;inset:0;background-image:url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.04'/%3E%3C/svg%3E");pointer-events:none;z-index:999;opacity:.4}}
  header{{display:flex;align-items:center;justify-content:space-between;padding:24px 40px;border-bottom:1px solid var(--border);position:sticky;top:0;background:rgba(10,10,12,.9);backdrop-filter:blur(12px);z-index:100}}
  .logo{{font-family:'Bebas Neue',sans-serif;font-size:28px;letter-spacing:2px;color:var(--accent)}}
  .logo span{{color:var(--muted)}}
  .date-badge{{font-family:'DM Mono',monospace;font-size:11px;color:var(--muted);background:var(--surface2);padding:6px 14px;border-radius:100px;border:1px solid var(--border);letter-spacing:1px}}
  main{{max-width:1280px;margin:0 auto;padding:48px 40px}}
  .page-title{{margin-bottom:40px;animation:fadeUp .6s ease both}}
  .page-title h1{{font-family:'Bebas Neue',sans-serif;font-size:clamp(42px,6vw,72px);letter-spacing:3px;line-height:.95;margin-bottom:12px}}
  .page-title h1 em{{font-style:normal;color:var(--accent)}}
  .page-title p{{color:var(--muted);font-size:14px;font-weight:300}}
  .summary-grid{{display:grid;grid-template-columns:1.2fr repeat(3,1fr);gap:16px;margin-bottom:32px;animation:fadeUp .6s .1s ease both}}
  .summary-card{{background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:24px;position:relative;overflow:hidden;transition:transform .2s,border-color .2s}}
  .summary-card:hover{{transform:translateY(-2px);border-color:rgba(255,255,255,.14)}}
  .summary-card::before{{content:'';position:absolute;top:0;left:0;right:0;height:3px;border-radius:16px 16px 0 0;background:var(--accent-color,var(--accent))}}
  .card-label{{font-size:11px;font-weight:500;color:var(--muted);letter-spacing:1.5px;text-transform:uppercase;margin-bottom:12px}}
  .card-value{{font-family:'Bebas Neue',sans-serif;font-size:40px;letter-spacing:1px;line-height:1;margin-bottom:8px}}
  .card-delta{{font-size:12px;font-family:'DM Mono',monospace}}
  .delta-pos{{color:var(--accent)}} .delta-neg{{color:#ff6b6b}}
  .content-grid{{display:grid;grid-template-columns:2fr 1fr;gap:24px;margin-bottom:24px;animation:fadeUp .6s .3s ease both}}
  .chart-card,.top-card{{background:var(--surface);border:1px solid var(--border);border-radius:20px;padding:32px}}
  .card-header{{display:flex;align-items:center;justify-content:space-between;margin-bottom:28px}}
  .card-title{{font-family:'Bebas Neue',sans-serif;font-size:22px;letter-spacing:1.5px}}
  .card-subtitle{{font-size:12px;color:var(--muted);margin-top:2px}}
  .time-range{{display:flex;gap:4px}}
  .range-btn{{padding:5px 12px;border-radius:8px;font-size:11px;font-family:'DM Mono',monospace;border:1px solid var(--border);background:transparent;color:var(--muted);cursor:pointer;transition:all .15s;letter-spacing:.5px}}
  .range-btn.active,.range-btn:hover{{background:var(--surface2);color:var(--text);border-color:rgba(255,255,255,.2)}}
  .chart-area{{width:100%;height:200px;position:relative}}
  .chart-svg{{width:100%;height:100%;overflow:visible}}
  .chart-grid-line{{stroke:var(--border);stroke-width:1;stroke-dasharray:4 4}}
  .chart-line-yt{{stroke:#FF0000;stroke-width:2.5;fill:none;stroke-linecap:round;stroke-linejoin:round}}
  .chart-line-ig{{stroke:#E1306C;stroke-width:2.5;fill:none;stroke-linecap:round;stroke-linejoin:round}}
  .chart-line-tt{{stroke:#69C9D0;stroke-width:2.5;fill:none;stroke-linecap:round;stroke-linejoin:round}}
  .chart-area-yt{{fill:url(#gradYT);opacity:.12}} .chart-area-ig{{fill:url(#gradIG);opacity:.12}} .chart-area-tt{{fill:url(#gradTT);opacity:.12}}
  .chart-labels{{display:flex;justify-content:space-between;margin-top:12px;padding:0 4px}}
  .chart-label{{font-family:'DM Mono',monospace;font-size:10px;color:var(--muted)}}
  .chart-legend{{display:flex;gap:20px;margin-top:20px}}
  .legend-item{{display:flex;align-items:center;gap:6px;font-size:12px;color:var(--muted)}}
  .legend-line{{width:20px;height:2px;border-radius:2px}}
  .content-list{{display:flex;flex-direction:column;gap:10px}}
  .content-item{{display:flex;align-items:center;gap:14px;padding:10px 12px;border-radius:12px;border:1px solid transparent;transition:all .2s;cursor:pointer}}
  .content-item:hover{{background:var(--surface2);border-color:var(--border)}}
  .content-rank{{font-family:'Bebas Neue',sans-serif;font-size:24px;color:var(--muted);width:24px;text-align:center;flex-shrink:0}}
  .content-thumb{{width:44px;height:44px;border-radius:8px;flex-shrink:0;display:flex;align-items:center;justify-content:center;font-size:18px}}
  .content-info{{flex:1;min-width:0}}
  .content-name{{font-size:13px;font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-bottom:3px}}
  .content-meta{{font-size:11px;color:var(--muted);font-family:'DM Mono',monospace}}
  .content-views{{font-family:'DM Mono',monospace;font-size:12px;color:var(--muted);text-align:right;flex-shrink:0}}
  .bottom-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;animation:fadeUp .6s .4s ease both}}
  .stat-card{{background:var(--surface);border:1px solid var(--border);border-radius:20px;padding:28px}}
  .platform-header{{display:flex;align-items:center;gap:10px;margin-bottom:20px}}
  .platform-badge{{width:36px;height:36px;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:18px;font-weight:700}}
  .platform-name{{font-family:'Bebas Neue',sans-serif;font-size:18px;letter-spacing:1px}}
  .platform-handle{{font-size:11px;color:var(--muted);font-family:'DM Mono',monospace}}
  .stats-list{{display:flex;flex-direction:column;gap:14px}}
  .stat-row{{display:flex;align-items:center;justify-content:space-between;padding-bottom:14px;border-bottom:1px solid var(--border)}}
  .stat-row:last-child{{border-bottom:none;padding-bottom:0}}
  .stat-name{{font-size:12px;color:var(--muted)}}
  .stat-val{{font-family:'DM Mono',monospace;font-size:13px;font-weight:500}}
  .bar-track{{width:100%;height:3px;background:var(--surface2);border-radius:2px;margin-top:5px;overflow:hidden}}
  .bar-fill{{height:100%;border-radius:2px;transition:width 1.2s cubic-bezier(.4,0,.2,1)}}
  .tooltip{{position:absolute;background:var(--surface2);border:1px solid var(--border);border-radius:10px;padding:10px 14px;font-family:'DM Mono',monospace;font-size:12px;pointer-events:none;opacity:0;transform:translateY(-4px);transition:opacity .15s,transform .15s;white-space:nowrap;z-index:50}}
  .tooltip.visible{{opacity:1;transform:translateY(0)}}
  @keyframes fadeUp{{from{{opacity:0;transform:translateY(20px)}}to{{opacity:1;transform:translateY(0)}}}}
  @keyframes drawLine{{from{{stroke-dashoffset:1500}}to{{stroke-dashoffset:0}}}}
  .chart-line-yt,.chart-line-ig,.chart-line-tt{{stroke-dasharray:1500;stroke-dashoffset:1500;animation:drawLine 1.6s .4s cubic-bezier(.4,0,.2,1) forwards}}
  ::-webkit-scrollbar{{width:4px}} ::-webkit-scrollbar-track{{background:var(--bg)}} ::-webkit-scrollbar-thumb{{background:var(--surface2);border-radius:4px}}
  @media(max-width:900px){{main{{padding:24px 16px}}header{{padding:14px 16px}}.summary-grid{{grid-template-columns:1fr 1fr}}.content-grid,.bottom-grid{{grid-template-columns:1fr}}}}
</style>
</head>
<body>
<header>
  <div class="logo">Creator<span>board</span></div>
  <div class="date-badge">{today_str}</div>
</header>
<main>
  <div class="page-title">
    <h1>YOUR <em>STATS</em><br>DASHBOARD</h1>
    <p>All your platforms. One place. Real time.</p>
  </div>

  <div class="summary-grid">
    <div class="summary-card" style="--accent-color:var(--accent)">
      <div class="card-label">Total Followers</div>
      <div class="card-value">{fmt_total_followers()}</div>
      <div class="card-delta delta-pos">↑ +14.2% this month</div>
    </div>
    {build_summary_cards()}
  </div>

  <div class="content-grid">
    <div class="chart-card">
      <div class="card-header">
        <div>
          <div class="card-title">Follower Growth</div>
          <div class="card-subtitle">Across all platforms — last 30 days</div>
        </div>
      </div>
      <div class="chart-area" id="chartArea">
        <div class="tooltip" id="tooltip"></div>
        <svg class="chart-svg" id="chartSvg" viewBox="0 0 600 200" preserveAspectRatio="none">
          <defs>
            <linearGradient id="gradYT" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#FF0000"/><stop offset="100%" stop-color="#FF0000" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="gradIG" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#E1306C"/><stop offset="100%" stop-color="#E1306C" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="gradTT" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#69C9D0"/><stop offset="100%" stop-color="#69C9D0" stop-opacity="0"/>
            </linearGradient>
          </defs>
          <line x1="0" y1="50"  x2="600" y2="50"  class="chart-grid-line"/>
          <line x1="0" y1="100" x2="600" y2="100" class="chart-grid-line"/>
          <line x1="0" y1="150" x2="600" y2="150" class="chart-grid-line"/>
          <path id="areaYT" class="chart-area-yt"/>
          <path id="areaIG" class="chart-area-ig"/>
          <path id="areaTT" class="chart-area-tt"/>
          <path id="lineYT" class="chart-line-yt"/>
          <path id="lineIG" class="chart-line-ig"/>
          <path id="lineTT" class="chart-line-tt"/>
          <circle id="dotYT" r="5" fill="#FF0000" opacity="0"/>
          <circle id="dotIG" r="5" fill="#E1306C" opacity="0"/>
          <circle id="dotTT" r="5" fill="#69C9D0" opacity="0"/>
          <rect id="hoverRect" x="0" y="0" width="600" height="200" fill="transparent"/>
        </svg>
      </div>
      <div class="chart-labels" id="chartLabels"></div>
      <div class="chart-legend">
        <div class="legend-item"><div class="legend-line" style="background:#FF0000"></div> YouTube</div>
        <div class="legend-item"><div class="legend-line" style="background:#E1306C"></div> Instagram</div>
        <div class="legend-item"><div class="legend-line" style="background:#69C9D0"></div> TikTok</div>
      </div>
    </div>

    <div class="top-card">
      <div class="card-header">
        <div>
          <div class="card-title">Top Content</div>
          <div class="card-subtitle">By views this month</div>
        </div>
      </div>
      <div class="content-list">
        {build_top_content()}
      </div>
    </div>
  </div>

  <div class="bottom-grid">
    {build_platform_cards()}
  </div>
</main>

<script>
const CHART = {json.dumps(build_chart_data())};

function buildPath(data, allData, W, H, close=false) {{
  const allVals = [...allData.yt, ...allData.ig, ...allData.tt];
  const minV = Math.min(...allVals) * 0.98;
  const maxV = Math.max(...allVals) * 1.02;
  const n = data.length;
  const pts = data.map((v, i) => [
    (i / (n-1)) * W,
    H - ((v - minV) / (maxV - minV)) * H
  ]);
  let d = `M ${{pts[0][0]}} ${{pts[0][1]}}`;
  for (let i = 1; i < pts.length; i++) {{
    const cpx = (pts[i-1][0] + pts[i][0]) / 2;
    d += ` C ${{cpx}} ${{pts[i-1][1]}}, ${{cpx}} ${{pts[i][1]}}, ${{pts[i][0]}} ${{pts[i][1]}}`;
  }}
  if (close) d += ` L ${{pts[pts.length-1][0]}} ${{H}} L ${{pts[0][0]}} ${{H}} Z`;
  return {{ path: d, pts }};
}}

function renderChart() {{
  const W = 600, H = 200;
  const {{ path: ytP, pts: ytPts }} = buildPath(CHART.yt, CHART, W, H);
  const {{ path: igP, pts: igPts }} = buildPath(CHART.ig, CHART, W, H);
  const {{ path: ttP, pts: ttPts }} = buildPath(CHART.tt, CHART, W, H);
  document.getElementById('lineYT').setAttribute('d', ytP);
  document.getElementById('lineIG').setAttribute('d', igP);
  document.getElementById('lineTT').setAttribute('d', ttP);
  const {{ path: ytA }} = buildPath(CHART.yt, CHART, W, H, true);
  const {{ path: igA }} = buildPath(CHART.ig, CHART, W, H, true);
  const {{ path: ttA }} = buildPath(CHART.tt, CHART, W, H, true);
  document.getElementById('areaYT').setAttribute('d', ytA);
  document.getElementById('areaIG').setAttribute('d', igA);
  document.getElementById('areaTT').setAttribute('d', ttA);
  const step = Math.max(1, Math.floor(CHART.labels.length / 6));
  const shown = CHART.labels.filter((_, i) => i % step === 0 || i === CHART.labels.length-1);
  document.getElementById('chartLabels').innerHTML = shown.map(l => `<span class="chart-label">${{l}}</span>`).join('');
  const tooltip = document.getElementById('tooltip');
  const chartArea = document.getElementById('chartArea');
  document.getElementById('hoverRect').onmousemove = function(e) {{
    const rect = document.getElementById('chartSvg').getBoundingClientRect();
    const xRel = (e.clientX - rect.left) / rect.width;
    const idx = Math.max(0, Math.min(CHART.yt.length-1, Math.round(xRel * (CHART.yt.length-1))));
    [['dotYT', ytPts], ['dotIG', igPts], ['dotTT', ttPts]].forEach(([id, pts]) => {{
      const el = document.getElementById(id);
      el.setAttribute('cx', pts[idx][0]); el.setAttribute('cy', pts[idx][1]); el.setAttribute('opacity','1');
    }});
    tooltip.innerHTML = `<strong style="color:var(--muted);font-size:10px">${{CHART.labels[idx]}}</strong><br>
      <span style="color:#FF0000">▶ YT</span> ${{(CHART.yt[idx]/1000).toFixed(0)}}K &nbsp;
      <span style="color:#E1306C">● IG</span> ${{(CHART.ig[idx]/1000).toFixed(0)}}K &nbsp;
      <span style="color:#69C9D0">♪ TT</span> ${{(CHART.tt[idx]/1000).toFixed(0)}}K`;
    const cx = e.clientX - chartArea.getBoundingClientRect().left;
    tooltip.style.left = Math.min(cx, chartArea.getBoundingClientRect().width - 230) + 'px';
    tooltip.style.top = '-48px';
    tooltip.classList.add('visible');
  }};
  document.getElementById('hoverRect').onmouseleave = function() {{
    tooltip.classList.remove('visible');
    ['dotYT','dotIG','dotTT'].forEach(id => document.getElementById(id).setAttribute('opacity','0'));
  }};
}}

renderChart();
</script>
</body>
</html>"""

# ──────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────

def main():
    html = build_html()
    # Write to a temp file and open in browser
    tmp = tempfile.NamedTemporaryFile(
        mode='w', suffix='.html', delete=False,
        encoding='utf-8', prefix='creatorboard_'
    )
    tmp.write(html)
    tmp.close()
    print(f"✅  Dashboard built → {tmp.name}")
    print("🌐  Opening in your browser...")
    webbrowser.open(f"file://{tmp.name}")
    print("\nTo save permanently, copy the file or run:")
    print(f"  cp {tmp.name} ~/creator_dashboard.html")
    print("\nTo use real data, edit the PLATFORM_DATA dict at the top of this script.")

if __name__ == "__main__":
    main()
