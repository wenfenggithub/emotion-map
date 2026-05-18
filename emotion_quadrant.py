"""
情绪四象限散点图生成器
从 input.txt 读取情绪数据，生成交互式 HTML 散点图。
支持「四象限视图」与「七分类视图」切换。

用法: python emotion_quadrant.py
输出: emotion_quadrant_200.html
"""

import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_FILE = os.path.join(SCRIPT_DIR, "input.txt")
OUTPUT_FILE = os.path.join(SCRIPT_DIR, "emotion_quadrant_200.html")

QUADRANT_META = {
    "desire": {"color": "#4caf50", "label": "进取", "desc": "推动×可控"},
    "greed":  {"color": "#f44336", "label": "贪婪", "desc": "推动×失控"},
    "fear":   {"color": "#2196f3", "label": "恐惧", "desc": "收缩×可控"},
    "escape": {"color": "#9e9e9e", "label": "逃避", "desc": "收缩×失控"},
}

CATEGORY_META = {
    "A": {"color": "#FFD700", "emoji": "😊", "label": "快乐/正向"},
    "B": {"color": "#6495ED", "emoji": "😢", "label": "悲伤/低落"},
    "C": {"color": "#FF4500", "emoji": "😡", "label": "愤怒/对抗"},
    "D": {"color": "#9370DB", "emoji": "😨", "label": "恐惧/焦虑"},
    "E": {"color": "#2E8B57", "emoji": "🤢", "label": "厌恶/排斥"},
    "F": {"color": "#FF69B4", "emoji": "😲", "label": "惊讶/认知"},
    "G": {"color": "#20B2AA", "emoji": "❤️", "label": "社会关系"},
}


def parse_input(filepath):
    """解析 input.txt，返回情绪列表 [{name, x, y, q, cat}, ...]"""
    emotions = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(",")
            if len(parts) < 4:
                continue
            name = parts[0].strip()
            x = float(parts[1].strip())
            y = float(parts[2].strip())
            q = parts[3].strip()
            cat = parts[4].strip() if len(parts) >= 5 else "A"
            if q not in QUADRANT_META:
                continue
            emotions.append({"name": name, "x": x, "y": y, "q": q, "cat": cat})
    return emotions


def generate_html(emotions):
    """生成完整的 HTML 文件内容"""

    # 统计
    q_counts = {}
    cat_counts = {}
    for e in emotions:
        q_counts[e["q"]] = q_counts.get(e["q"], 0) + 1
        cat_counts[e["cat"]] = cat_counts.get(e["cat"], 0) + 1
    total = len(emotions)

    # 生成情绪点 HTML — 带 data 属性
    dots_html = ""
    for e in emotions:
        qm = QUADRANT_META[e["q"]]
        cm = CATEGORY_META.get(e["cat"], CATEGORY_META["A"])
        px = 3 + e["x"] * 94
        py = 3 + (1 - e["y"]) * 94
        dots_html += (
            f'    <div class="emotion-dot" '
            f'data-q="{e["q"]}" data-cat="{e["cat"]}" '
            f'data-qcolor="{qm["color"]}" data-ccolor="{cm["color"]}" '
            f'style="left:{px:.1f}%;top:{py:.1f}%" '
            f'title="{e["name"]}（{qm["label"]}象限 · {cm["label"]}）'
            f'&#10;失控度:{e["x"]:.2f} | 推动度:{e["y"]:.2f}">'
            f'<div class="dot" style="background:{qm["color"]}"></div>'
            f'<div class="dot-label">{e["name"]}</div>'
            f'</div>\n'
        )

    # 四象限图例
    q_legend = ""
    for qk in ["desire", "greed", "fear", "escape"]:
        m = QUADRANT_META[qk]
        n = q_counts.get(qk, 0)
        q_legend += (
            f'      <span><span class="swatch" style="background:{m["color"]}"></span>'
            f'{m["label"]} ({m["desc"]}) · {n}</span>\n'
        )

    # 七分类图例
    cat_legend = ""
    for ck in ["A", "B", "C", "D", "E", "F", "G"]:
        m = CATEGORY_META[ck]
        n = cat_counts.get(ck, 0)
        cat_legend += (
            f'      <span><span class="swatch" style="background:{m["color"]}"></span>'
            f'{m["emoji"]} {m["label"]} · {n}</span>\n'
        )

    # 四象限筛选按钮
    q_filters = f'      <button class="filter-btn active" data-q="all">全部 ({total})</button>\n'
    for qk in ["desire", "greed", "fear", "escape"]:
        m = QUADRANT_META[qk]
        n = q_counts.get(qk, 0)
        q_filters += f'      <button class="filter-btn" data-q="{qk}">{m["label"]} ({n})</button>\n'

    # 七分类筛选按钮
    cat_filters = f'      <button class="filter-btn active" data-cat="all">全部 ({total})</button>\n'
    for ck in ["A", "B", "C", "D", "E", "F", "G"]:
        m = CATEGORY_META[ck]
        n = cat_counts.get(ck, 0)
        cat_filters += f'      <button class="filter-btn" data-cat="{ck}">{m["emoji"]} {m["label"]} ({n})</button>\n'

    html = f"""\
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>情绪四象限分布</title>
<style>
  :root {{
    --bg: #0f1117;
    --surface: #1a1d27;
    --border: #2a2d3a;
    --text: #e0e0e0;
    --text-muted: #888;
  }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, "Segoe UI", Roboto, "Noto Sans SC", sans-serif;
    line-height: 1.6;
  }}
  header {{
    text-align: center;
    padding: 48px 20px 32px;
    background: linear-gradient(180deg, #1a1d2a 0%, var(--bg) 100%);
  }}
  header h1 {{ font-size: 2rem; margin-bottom: 8px; letter-spacing: 2px; }}
  header p {{ color: var(--text-muted); font-size: 1rem; max-width: 700px; margin: 0 auto; }}

  .container {{ max-width: 1200px; margin: 0 auto; padding: 0 20px 60px; }}

  /* 视图切换 */
  .view-toggle {{
    display: flex;
    justify-content: center;
    gap: 0;
    margin-bottom: 20px;
  }}
  .view-btn {{
    padding: 10px 28px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text-muted);
    cursor: pointer;
    font-size: 0.95rem;
    transition: all 0.2s;
  }}
  .view-btn:first-child {{ border-radius: 24px 0 0 24px; }}
  .view-btn:last-child {{ border-radius: 0 24px 24px 0; }}
  .view-btn.active {{
    background: #2a2d4a;
    color: #ffd700;
    border-color: #ffd700;
    font-weight: 600;
    z-index: 1;
  }}

  /* 搜索框 */
  .search-bar {{
    display: flex;
    justify-content: center;
    margin-bottom: 20px;
  }}
  .search-bar input {{
    width: 320px;
    padding: 10px 18px;
    border-radius: 24px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    font-size: 0.95rem;
    outline: none;
    transition: border-color 0.2s;
  }}
  .search-bar input::placeholder {{ color: #555; }}
  .search-bar input:focus {{ border-color: #ffd700; }}

  /* 筛选栏 */
  .filters {{
    display: flex;
    justify-content: center;
    gap: 10px;
    margin-bottom: 20px;
    flex-wrap: wrap;
  }}
  .filters.hidden {{ display: none; }}
  .filter-btn {{
    padding: 7px 16px;
    border-radius: 20px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text-muted);
    cursor: pointer;
    font-size: 0.85rem;
    transition: all 0.2s;
  }}
  .filter-btn:hover {{ border-color: #555; color: var(--text); }}
  .filter-btn.active {{ border-color: currentColor; color: var(--text); font-weight: 600; }}
  /* 四象限按钮颜色 */
  .q-filters .filter-btn[data-q="all"].active {{ border-color: #ffd700; color: #ffd700; }}
  .q-filters .filter-btn[data-q="desire"] {{ color: #4caf50; }}
  .q-filters .filter-btn[data-q="greed"]  {{ color: #f44336; }}
  .q-filters .filter-btn[data-q="fear"]   {{ color: #2196f3; }}
  .q-filters .filter-btn[data-q="escape"] {{ color: #9e9e9e; }}
  /* 七分类按钮颜色 */
  .cat-filters .filter-btn[data-cat="all"].active {{ border-color: #ffd700; color: #ffd700; }}
  .cat-filters .filter-btn[data-cat="A"] {{ color: #FFD700; }}
  .cat-filters .filter-btn[data-cat="B"] {{ color: #6495ED; }}
  .cat-filters .filter-btn[data-cat="C"] {{ color: #FF4500; }}
  .cat-filters .filter-btn[data-cat="D"] {{ color: #9370DB; }}
  .cat-filters .filter-btn[data-cat="E"] {{ color: #2E8B57; }}
  .cat-filters .filter-btn[data-cat="F"] {{ color: #FF69B4; }}
  .cat-filters .filter-btn[data-cat="G"] {{ color: #20B2AA; }}

  /* 统计 */
  .stats {{
    text-align: center;
    color: var(--text-muted);
    font-size: 0.85rem;
    margin-bottom: 16px;
  }}

  /* 散点图 */
  .scatter-plot {{
    position: relative;
    width: 100%;
    aspect-ratio: 1;
    background: var(--surface);
    border-radius: 12px;
    overflow: hidden;
  }}
  .quadrant-bg {{
    position: absolute;
    width: 50%; height: 50%;
    transition: opacity 0.3s;
  }}
  .quadrant-bg.q-tl {{ top: 0; left: 0; background: rgba(76,175,80,0.06); }}
  .quadrant-bg.q-tr {{ top: 0; right: 0; background: rgba(244,67,54,0.06); }}
  .quadrant-bg.q-bl {{ bottom: 0; left: 0; background: rgba(33,150,243,0.06); }}
  .quadrant-bg.q-br {{ bottom: 0; right: 0; background: rgba(158,158,158,0.06); }}

  .axis-line-h, .axis-line-v {{ position: absolute; background: var(--border); }}
  .axis-line-h {{ width: 100%; height: 1px; top: 50%; left: 0; }}
  .axis-line-v {{ height: 100%; width: 1px; left: 50%; top: 0; }}

  .axis-text {{
    position: absolute; color: var(--text-muted);
    font-size: 0.78rem; white-space: nowrap; z-index: 5;
  }}
  .axis-text.at-top    {{ top: 8px; left: 50%; transform: translateX(-50%); }}
  .axis-text.at-bottom {{ bottom: 8px; left: 50%; transform: translateX(-50%); }}
  .axis-text.at-left   {{ left: 8px; top: 50%; transform: translateY(-50%); }}
  .axis-text.at-right  {{ right: 8px; top: 50%; transform: translateY(-50%); }}

  .qlabel {{
    position: absolute; font-size: 1.1rem; font-weight: 700;
    opacity: 0.18; pointer-events: none; z-index: 1;
  }}
  .qlabel.ql-tl {{ top: 16px; left: 20px; color: #4caf50; }}
  .qlabel.ql-tr {{ top: 16px; right: 20px; color: #f44336; }}
  .qlabel.ql-bl {{ bottom: 16px; left: 20px; color: #2196f3; }}
  .qlabel.ql-br {{ bottom: 16px; right: 20px; color: #9e9e9e; }}

  .emotion-dot {{
    position: absolute;
    transform: translate(-50%, -50%);
    cursor: default;
    text-align: center;
    transition: transform 0.2s, opacity 0.3s;
    z-index: 2;
  }}
  .emotion-dot:hover {{ transform: translate(-50%, -50%) scale(1.5); z-index: 10; }}
  .emotion-dot.dimmed {{ opacity: 0.08; }}
  .emotion-dot.highlight {{
    transform: translate(-50%, -50%) scale(1.6);
    z-index: 10;
  }}
  .emotion-dot .dot {{
    width: 16px; height: 16px; border-radius: 50%;
    margin: 0 auto 3px; opacity: 0.9;
    transition: background 0.4s;
  }}
  .emotion-dot .dot-label {{
    font-size: 0.85rem; white-space: nowrap;
    color: var(--text); opacity: 0.85;
    text-shadow: 0 1px 5px rgba(0,0,0,0.9), 0 0 8px rgba(0,0,0,0.7);
  }}
  .emotion-dot:hover .dot-label {{ opacity: 1; font-weight: 600; font-size: 0.95rem; }}
  .emotion-dot.highlight .dot-label {{ opacity: 1; font-weight: 700; font-size: 1rem; color: #ffd700; }}

  /* 图例 */
  .scatter-legend {{
    display: flex; justify-content: center; gap: 18px;
    margin-top: 16px; flex-wrap: wrap;
  }}
  .scatter-legend.hidden {{ display: none; }}
  .scatter-legend span {{
    display: flex; align-items: center; gap: 6px;
    font-size: 0.82rem; color: var(--text-muted);
  }}
  .swatch {{
    width: 12px; height: 12px; border-radius: 50%; display: inline-block;
  }}

  footer {{
    text-align: center; padding: 32px 20px;
    color: var(--text-muted); font-size: 0.8rem;
    border-top: 1px solid var(--border);
  }}

  @media (max-width: 600px) {{
    header h1 {{ font-size: 1.4rem; }}
    .search-bar input {{ width: 260px; }}
    .emotion-dot .dot-label {{ font-size: 0.5rem; }}
    .view-btn {{ padding: 8px 16px; font-size: 0.85rem; }}
  }}
</style>
</head>
<body>

<header>
  <h1>情绪四象限分布</h1>
  <p>将{total}种人类情绪按「可控↔失控」与「收缩↔推动」定位，支持四象限与七分类两种视角切换</p>
</header>

<div class="container">
  <!-- 视图切换 -->
  <div class="view-toggle">
    <button class="view-btn active" data-view="quadrant">四象限视图</button>
    <button class="view-btn" data-view="category">七分类视图</button>
  </div>

  <div class="search-bar">
    <input type="text" id="searchInput" placeholder="搜索情绪...">
  </div>

  <!-- 四象限筛选 -->
  <div class="filters q-filters" id="qFilters">
{q_filters}  </div>
  <!-- 七分类筛选 -->
  <div class="filters cat-filters hidden" id="catFilters">
{cat_filters}  </div>

  <div class="stats" id="stats">显示 {total} / {total} 种情绪</div>

  <div class="scatter-plot" id="scatterPlot">
    <div class="quadrant-bg q-tl"></div>
    <div class="quadrant-bg q-tr"></div>
    <div class="quadrant-bg q-bl"></div>
    <div class="quadrant-bg q-br"></div>
    <div class="axis-line-h"></div>
    <div class="axis-line-v"></div>
    <div class="axis-text at-top">↑ 推动 / 扩张</div>
    <div class="axis-text at-bottom">↓ 收缩 / 保护</div>
    <div class="axis-text at-left">可控 ←</div>
    <div class="axis-text at-right">→ 失控</div>
    <div class="qlabel ql-tl">进取</div>
    <div class="qlabel ql-tr">贪婪</div>
    <div class="qlabel ql-bl">恐惧</div>
    <div class="qlabel ql-br">逃避</div>
{dots_html}  </div>

  <!-- 四象限图例 -->
  <div class="scatter-legend" id="qLegend">
{q_legend}  </div>
  <!-- 七分类图例 -->
  <div class="scatter-legend hidden" id="catLegend">
{cat_legend}  </div>
</div>

<footer>{total}种情绪四象限分布 · 由 emotion_quadrant.py 生成</footer>

<script>
  const total = {total};
  const dots = document.querySelectorAll('.emotion-dot');
  const stats = document.getElementById('stats');
  const searchInput = document.getElementById('searchInput');
  const qFiltersEl = document.getElementById('qFilters');
  const catFiltersEl = document.getElementById('catFilters');
  const qLegend = document.getElementById('qLegend');
  const catLegend = document.getElementById('catLegend');
  const viewBtns = document.querySelectorAll('.view-btn');

  let currentView = 'quadrant'; // 'quadrant' or 'category'
  let activeQ = 'all';
  let activeCat = 'all';

  // 切换圆点颜色
  function setDotColors() {{
    dots.forEach(dot => {{
      const d = dot.querySelector('.dot');
      if (currentView === 'quadrant') {{
        d.style.background = dot.dataset.qcolor;
      }} else {{
        d.style.background = dot.dataset.ccolor;
      }}
    }});
  }}

  // 筛选逻辑
  function applyFilter() {{
    const keyword = searchInput.value.trim().toLowerCase();
    let shown = 0;
    dots.forEach(dot => {{
      const name = dot.querySelector('.dot-label').textContent.toLowerCase();
      const dotQ = dot.dataset.q;
      const dotCat = dot.dataset.cat;

      let matchFilter;
      if (currentView === 'quadrant') {{
        matchFilter = activeQ === 'all' || dotQ === activeQ;
      }} else {{
        matchFilter = activeCat === 'all' || dotCat === activeCat;
      }}
      const matchSearch = !keyword || name.includes(keyword);

      if (matchFilter && matchSearch) {{
        dot.classList.remove('dimmed');
        if (keyword && matchSearch) dot.classList.add('highlight');
        else dot.classList.remove('highlight');
        shown++;
      }} else {{
        dot.classList.add('dimmed');
        dot.classList.remove('highlight');
      }}
    }});
    stats.textContent = `显示 ${{shown}} / ${{total}} 种情绪`;
  }}

  // 视图切换
  viewBtns.forEach(btn => {{
    btn.addEventListener('click', () => {{
      viewBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      currentView = btn.dataset.view;

      if (currentView === 'quadrant') {{
        qFiltersEl.classList.remove('hidden');
        catFiltersEl.classList.add('hidden');
        qLegend.classList.remove('hidden');
        catLegend.classList.add('hidden');
      }} else {{
        qFiltersEl.classList.add('hidden');
        catFiltersEl.classList.remove('hidden');
        qLegend.classList.add('hidden');
        catLegend.classList.remove('hidden');
      }}
      setDotColors();
      // 重置筛选
      activeQ = 'all';
      activeCat = 'all';
      qFiltersEl.querySelectorAll('.filter-btn').forEach((b,i) => b.classList.toggle('active', i===0));
      catFiltersEl.querySelectorAll('.filter-btn').forEach((b,i) => b.classList.toggle('active', i===0));
      applyFilter();
    }});
  }});

  // 四象限筛选按钮
  qFiltersEl.querySelectorAll('.filter-btn').forEach(btn => {{
    btn.addEventListener('click', () => {{
      qFiltersEl.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeQ = btn.dataset.q;
      applyFilter();
    }});
  }});

  // 七分类筛选按钮
  catFiltersEl.querySelectorAll('.filter-btn').forEach(btn => {{
    btn.addEventListener('click', () => {{
      catFiltersEl.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeCat = btn.dataset.cat;
      applyFilter();
    }});
  }});

  searchInput.addEventListener('input', applyFilter);
</script>
</body>
</html>"""

    return html


def main():
    emotions = parse_input(INPUT_FILE)
    print(f"读取到 {len(emotions)} 种情绪:\n")

    print("【四象限分布】")
    for q_key in ["desire", "greed", "fear", "escape"]:
        n = sum(1 for e in emotions if e["q"] == q_key)
        print(f"  {QUADRANT_META[q_key]['label']}象限: {n} 个")

    print("\n【七分类分布】")
    for c_key in ["A", "B", "C", "D", "E", "F", "G"]:
        n = sum(1 for e in emotions if e["cat"] == c_key)
        print(f"  {CATEGORY_META[c_key]['emoji']} {CATEGORY_META[c_key]['label']}: {n} 个")

    html = generate_html(emotions)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"\n已生成: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
