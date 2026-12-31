#!/usr/bin/env python3
"""Build standalone sortable life-scenarios.html from life-scenarios.csv."""

import csv
import html
import json
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = OUT_DIR / "life-scenarios.csv"
HTML_PATH = OUT_DIR / "life-scenarios.html"

HEADERS = [
    "题号",
    "关联总排名",
    "优先级",
    "分类",
    "关联主题",
    "问题类型",
    "难度",
    "真实情境 / 误区",
    "根因 / 陷阱",
    "正确做法 / 防线",
    "掌握情况",
    "复习日期",
]

SEED_QUESTIONS = []


def write_csv() -> None:
    # Initial creation writes headers only; later runs append to life-scenarios.csv and rebuild HTML.
    with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADERS)
        w.writerows(SEED_QUESTIONS)


def load_rows() -> list[dict]:
    rows = []
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rows.append(
                {
                    "id": r["题号"].strip(),
                    "rank": int(r["关联总排名"]),
                    "priority": r["优先级"].strip(),
                    "category": r["分类"].strip(),
                    "concept": r["关联主题"].strip(),
                    "kind": r["问题类型"].strip(),
                    "difficulty": r["难度"].strip(),
                    "scenario": r["真实情境 / 误区"].strip(),
                    "rootCause": r["根因 / 陷阱"].strip(),
                    "solution": r["正确做法 / 防线"].strip(),
                    "mastery": r["掌握情况"].strip() or "未作答",
                    "date": r["复习日期"].strip(),
                }
            )
    return rows


def build_html(rows: list[dict]) -> str:
    concepts = sorted({(r["rank"], r["concept"]) for r in rows})
    kinds = sorted({r["kind"] for r in rows})
    concept_opts = "\n".join(
        f'      <option value="{html.escape(c)}">#{rk} {html.escape(c)}</option>'
        for rk, c in concepts
    )
    kind_opts = "\n".join(
        f'      <option value="{html.escape(k)}">{html.escape(k)}</option>'
        for k in kinds
    )

    tr_list = []
    for r in rows:
        diff_order = {"中": 1, "高": 2}.get(r["difficulty"], 0)
        pri_order = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}.get(r["priority"], 9)
        qid = html.escape(r["id"])
        pri = html.escape(r["priority"])
        mastery = r["mastery"]
        opts = [
            f'<option value="{s}"{" selected" if mastery == s else ""}>{s}</option>'
            for s in ("未作答", "需复习", "已掌握")
        ]
        tr_list.append(
            f"""        <tr data-id="{qid}" data-pri="{pri}" data-concept="{html.escape(r['concept'])}" data-kind="{html.escape(r['kind'])}" data-mastery="{html.escape(mastery)}">
          <td class="col-id" data-value="{qid}">{qid}</td>
          <td class="col-pri" data-value="{pri_order}"><span class="badge pri-{pri.lower()}">{pri}</span></td>
          <td class="col-concept" data-value="{r['rank']:03d}"><strong>#{r['rank']}</strong> {html.escape(r['concept'])}</td>
          <td class="col-kind" data-value="{html.escape(r['kind'])}"><span class="chip">{html.escape(r['kind'])}</span></td>
          <td class="col-diff" data-value="{diff_order}"><span class="chip diff-{html.escape(r['difficulty'])}">{html.escape(r['difficulty'])}</span></td>
          <td class="col-text">{html.escape(r['scenario'])}</td>
          <td class="col-text muted col-answer">
            <details class="answer-box">
              <summary>查看根因</summary>
              <div class="answer-body">{html.escape(r['rootCause'])}</div>
            </details>
          </td>
          <td class="col-text col-answer">
            <details class="answer-box">
              <summary>查看解法</summary>
              <div class="answer-body">{html.escape(r['solution'])}</div>
            </details>
          </td>
          <td class="col-mastery" data-value="{html.escape(mastery)}">
            <select class="cell-select mastery-select m-{html.escape(mastery)}" aria-label="{qid} 掌握情况">{''.join(opts)}</select>
          </td>
          <td class="col-date" data-value="{html.escape(r['date'])}">{html.escape(r['date'])}</td>
        </tr>"""
        )

    tbody_html = "\n".join(tr_list)
    seed_json = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>生活两难与避坑场景题库</title>
  <style>
    :root {{
      --bg: light-dark(#f6f7f9, #0f1115);
      --surface: light-dark(#ffffff, #161a22);
      --surface-2: light-dark(#f0f2f5, #1d222c);
      --border: light-dark(#e2e6ed, #2a3140);
      --text: light-dark(#16191f, #e8ecf2);
      --muted: light-dark(#5c6573, #98a2b3);
      --accent: light-dark(#2563eb, #60a5fa);
      --accent-soft: light-dark(#eff6ff, #172554);
      --ok-fg: light-dark(#15803d, #4ade80);
      --ok-bg: light-dark(#dcfce7, #14532d);
      --warn-fg: light-dark(#b45309, #fbbf24);
      --warn-bg: light-dark(#fef3c7, #451a03);
      --p0-fg: light-dark(#991b1b, #fca5a5);
      --p0-bg: light-dark(#fee2e2, #450a0a);
      color-scheme: light dark;
    }}
    * {{ box-sizing: border-box; }}
    html {{
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", system-ui, sans-serif;
      background: var(--bg);
      color: var(--text);
    }}
    body {{ margin: 0; padding: 16px 20px 28px; line-height: 1.5; }}
    .sr-only {{
      position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;
    }}
    header {{
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 14px;
    }}
    h1 {{ margin: 0; font-size: 1.2rem; }}
    header p {{ margin: 2px 0 0; font-size: 0.8rem; color: var(--muted); }}
    .actions {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    .btn {{
      height: 32px; padding: 0 12px; border-radius: 7px; border: 1px solid var(--border);
      background: var(--surface); color: var(--text); font-size: 0.82rem; font-weight: 500; cursor: pointer;
    }}
    .btn:hover {{ background: var(--surface-2); }}
    .btn-primary {{ background: var(--accent); border-color: var(--accent); color: #fff; }}
    .toolbar {{
      display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
      background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
      padding: 10px 12px; margin-bottom: 12px;
    }}
    .filter-control {{
      height: 30px; padding: 0 9px; font-size: 0.8rem; color: var(--text);
      background: var(--surface-2); border: 1px solid var(--border); border-radius: 6px;
    }}
    .search-input {{ flex: 1 1 200px; min-width: 160px; }}
    .table-wrapper {{
      overflow: auto; max-block-size: calc(100vh - 180px);
      background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
      container-type: inline-size;
    }}
    table {{ width: 100%; min-inline-size: 1060px; border-collapse: separate; border-spacing: 0; font-size: 0.82rem; }}
    thead {{ position: sticky; inset-block-start: 0; z-index: 2; background: var(--surface-2); }}
    thead th {{
      border-bottom: 1px solid var(--border); font-size: 0.75rem; color: var(--muted);
      text-align: left; white-space: nowrap; padding: 8px 10px;
    }}
    thead th:has(> button) {{ padding: 0; }}
    .sort-btn {{
      display: flex; align-items: center; gap: 4px; width: 100%; min-height: 36px; padding: 6px 10px;
      border: 0; background: transparent; color: inherit; font: inherit; font-weight: 600; cursor: pointer;
    }}
    .sort-icon {{
      display: inline-block; width: 9px; height: 9px; opacity: 0.35; background: currentColor;
      clip-path: polygon(50% 10%, 90% 45%, 10% 45%, 50% 10%, 50% 90%, 10% 55%, 90% 55%, 50% 90%);
    }}
    th[aria-sort] .sort-btn {{ color: var(--accent); }}
    th[aria-sort="ascending"] .sort-icon {{ opacity: 1; clip-path: polygon(50% 18%, 90% 76%, 10% 76%); }}
    th[aria-sort="descending"] .sort-icon {{ opacity: 1; clip-path: polygon(50% 82%, 90% 24%, 10% 24%); }}
    tbody tr {{ background: var(--surface); }}
    tbody tr:nth-child(even) {{ background: color-mix(in srgb, var(--surface-2) 45%, var(--surface)); }}
    tbody tr:hover {{ background: var(--accent-soft); }}
    tbody tr[hidden] {{ display: none !important; }}
    tbody td {{ border-bottom: 1px solid var(--border); padding: 9px 10px; vertical-align: top; }}
    .col-id, .col-pri, .col-kind, .col-diff, .col-mastery, .col-date {{ white-space: nowrap; text-align: center; font-variant-numeric: tabular-nums; }}
    .col-concept {{ min-width: 155px; white-space: nowrap; }}
    .col-text {{ min-width: 210px; max-width: 290px; }}
    .col-answer {{ min-width: 120px; max-width: 300px; }}
    .answer-box summary {{
      display: inline-flex; align-items: center; gap: 4px;
      padding: 3px 9px; border-radius: 6px; font-size: 0.75rem; font-weight: 500;
      color: var(--accent); background: var(--accent-soft);
      border: 1px solid color-mix(in srgb, var(--accent) 25%, transparent);
      cursor: pointer; list-style: none; user-select: none;
    }}
    .answer-box summary::-webkit-details-marker {{ display: none; }}
    .answer-box summary:hover {{ filter: brightness(0.96); }}
    .answer-box summary:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 2px; }}
    .answer-box[open] summary {{
      margin-bottom: 6px; color: var(--muted); background: var(--surface-2); border-color: var(--border);
    }}
    .answer-box[open] summary::after {{ content: "（收起）"; font-weight: 400; }}
    .answer-body {{ font-size: 0.81rem; line-height: 1.5; }}
    .muted {{ color: var(--muted); }}
    .badge {{ display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 0.72rem; font-weight: 700; }}
    .pri-p0 {{ color: var(--p0-fg); background: var(--p0-bg); }}
    .chip {{ display: inline-block; padding: 2px 7px; border-radius: 6px; font-size: 0.72rem; border: 1px solid var(--border); background: var(--surface-2); }}
    .diff-高 {{ color: var(--p0-fg); border-color: color-mix(in srgb, var(--p0-fg) 30%, transparent); background: var(--p0-bg); }}
    .cell-select {{
      height: 28px; padding: 0 6px; font-size: 0.78rem; color: var(--text);
      background: var(--surface); border: 1px solid var(--border); border-radius: 5px;
    }}
    .m-已掌握 {{ color: var(--ok-fg); background: var(--ok-bg); }}
    .m-需复习 {{ color: var(--warn-fg); background: var(--warn-bg); }}
    .meta {{ margin-left: auto; font-size: 0.76rem; color: var(--muted); font-variant-numeric: tabular-nums; }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>生活两难与避坑场景题库</h1>
      <p>沉淀学习过程中讨论过的真实情境、直觉误区与应对防线 · 答案默认折叠 · 支持排序 / 筛选 / 导出 CSV</p>
    </div>
    <div class="actions">
      <a class="btn" href="./life-common-knowledge.html" style="display:inline-flex;align-items:center;text-decoration:none;">← 常识总表</a>
      <button type="button" class="btn btn-primary" id="export-btn">导出 CSV</button>
    </div>
  </header>

  <section class="toolbar" aria-label="筛选">
    <select id="f-concept" class="filter-control" aria-label="按关联主题筛选">
      <option value="">全部关联主题</option>
{concept_opts}
    </select>
    <select id="f-kind" class="filter-control" aria-label="按问题类型筛选">
      <option value="">全部问题类型</option>
{kind_opts}
    </select>
    <select id="f-mastery" class="filter-control" aria-label="按掌握情况筛选">
      <option value="">全部掌握情况</option>
      <option value="需复习">需复习</option>
      <option value="已掌握">已掌握</option>
      <option value="未作答">未作答</option>
    </select>
    <input type="search" id="f-search" class="filter-control search-input" placeholder="搜索场景 / 根因 / 解法…" aria-label="搜索">
    <button type="button" class="btn" id="toggle-all-btn" aria-pressed="false">显示全部答案</button>
    <span class="meta" id="count-meta">{len(rows)} / {len(rows)}</span>
  </section>

  <div tabindex="0" role="region" aria-labelledby="cap" class="table-wrapper">
    <table id="q-table">
      <caption id="cap" class="sr-only">生活两难与避坑场景题库</caption>
      <thead>
        <tr>
          <th scope="col" data-type="text" aria-sort="ascending"><button type="button" class="sort-btn" commandfor="q-table" command="--sort" aria-description="Sortable">题号 <span class="sort-icon" aria-hidden="true"></span></button></th>
          <th scope="col" data-type="number"><button type="button" class="sort-btn" commandfor="q-table" command="--sort" aria-description="Sortable">优先级 <span class="sort-icon" aria-hidden="true"></span></button></th>
          <th scope="col" data-type="number"><button type="button" class="sort-btn" commandfor="q-table" command="--sort" aria-description="Sortable">关联主题 <span class="sort-icon" aria-hidden="true"></span></button></th>
          <th scope="col" data-type="text"><button type="button" class="sort-btn" commandfor="q-table" command="--sort" aria-description="Sortable">类型 <span class="sort-icon" aria-hidden="true"></span></button></th>
          <th scope="col" data-type="number"><button type="button" class="sort-btn" commandfor="q-table" command="--sort" aria-description="Sortable">难度 <span class="sort-icon" aria-hidden="true"></span></button></th>
          <th scope="col">真实情境 / 误区</th>
          <th scope="col">根因 / 陷阱</th>
          <th scope="col">正确做法 / 防线</th>
          <th scope="col" data-type="text"><button type="button" class="sort-btn" commandfor="q-table" command="--sort" aria-description="Sortable">掌握情况 <span class="sort-icon" aria-hidden="true"></span></button></th>
          <th scope="col" data-type="text"><button type="button" class="sort-btn" commandfor="q-table" command="--sort" aria-description="Sortable">复习日期 <span class="sort-icon" aria-hidden="true"></span></button></th>
        </tr>
      </thead>
      <tbody id="q-tbody">
{tbody_html if tbody_html else '        <tr class="empty-row"><td colspan="10" style="text-align:center;color:var(--muted);padding:32px 16px;">暂无场景题。开始学习任意主题后，通过 <code>scripts/update.py add-questions</code> 沉淀真实情境与避坑防线。</td></tr>'}
      </tbody>
    </table>
  </div>

  <div id="status" class="sr-only" role="status" aria-live="polite"></div>

  <script>
    (() => {{
      const KEY = "life-scenarios-mastery-v1";
      const HEADERS = {json.dumps(HEADERS, ensure_ascii=False)};
      const SEED = {seed_json};
      const table = document.getElementById("q-table");
      const tbody = document.getElementById("q-tbody");
      const meta = document.getElementById("count-meta");
      const statusEl = document.getElementById("status");
      const collator = new Intl.Collator("zh-CN", {{ numeric: true, sensitivity: "base" }});

      let saved = {{}};
      try {{ saved = JSON.parse(localStorage.getItem(KEY) || "{{}}") || {{}}; }} catch (e) {{}}

      for (const tr of tbody.rows) {{
        const id = tr.dataset.id;
        if (saved[id]) {{
          tr.dataset.mastery = saved[id];
          const sel = tr.querySelector(".mastery-select");
          sel.value = saved[id];
          sel.className = "cell-select mastery-select m-" + saved[id];
          tr.querySelector(".col-mastery").dataset.value = saved[id];
        }}
      }}

      function applyFilter() {{
        const c = document.getElementById("f-concept").value;
        const k = document.getElementById("f-kind").value;
        const m = document.getElementById("f-mastery").value;
        const q = document.getElementById("f-search").value.trim().toLowerCase();
        let shown = 0;
        for (const tr of tbody.rows) {{
          const ok =
            (!c || tr.dataset.concept === c) &&
            (!k || tr.dataset.kind === k) &&
            (!m || tr.dataset.mastery === m) &&
            (!q || tr.textContent.toLowerCase().includes(q));
          tr.hidden = !ok;
          if (ok) shown++;
        }}
        meta.textContent = `${{shown}} / ${{tbody.rows.length}}`;
        statusEl.textContent = `显示 ${{shown}} 题`;
        if (typeof syncToggleBtn === "function") syncToggleBtn();
      }}

      function sortBy(btn) {{
        const th = btn.closest("th");
        const dir = th.getAttribute("aria-sort") === "ascending" ? "descending" : "ascending";
        for (const h of table.tHead.rows[0].cells) h.removeAttribute("aria-sort");
        th.setAttribute("aria-sort", dir);
        const idx = th.cellIndex;
        const type = th.dataset.type || "text";
        const factor = dir === "ascending" ? 1 : -1;
        const rows = [...tbody.rows].sort((a, b) => {{
          const va = a.cells[idx].dataset.value ?? a.cells[idx].textContent.trim();
          const vb = b.cells[idx].dataset.value ?? b.cells[idx].textContent.trim();
          return factor * (type === "number" ? Number(va) - Number(vb) : collator.compare(va, vb));
        }});
        for (const r of rows) {{
          if (typeof tbody.moveBefore === "function") tbody.moveBefore(r, null);
          else tbody.appendChild(r);
        }}
      }}

      table.addEventListener("command", (e) => {{ if (e.command === "--sort") sortBy(e.source); }});
      if (!("commandForElement" in HTMLButtonElement.prototype)) {{
        for (const b of table.tHead.querySelectorAll('button[command="--sort"]')) b.addEventListener("click", () => sortBy(b));
      }}

      tbody.addEventListener("change", (e) => {{
        if (!e.target.classList.contains("mastery-select")) return;
        const tr = e.target.closest("tr");
        const v = e.target.value;
        saved[tr.dataset.id] = v;
        tr.dataset.mastery = v;
        tr.querySelector(".col-mastery").dataset.value = v;
        e.target.className = "cell-select mastery-select m-" + v;
        try {{ localStorage.setItem(KEY, JSON.stringify(saved)); }} catch (err) {{}}
        applyFilter();
      }});

      for (const id of ["f-concept", "f-kind", "f-mastery"]) {{
        document.getElementById(id).addEventListener("change", applyFilter);
      }}
      document.getElementById("f-search").addEventListener("input", applyFilter);

      const toggleAllBtn = document.getElementById("toggle-all-btn");
      function syncToggleBtn() {{
        const visibleDetails = [...tbody.querySelectorAll("tr:not([hidden]) details.answer-box")];
        const allOpen = visibleDetails.length > 0 && visibleDetails.every((d) => d.open);
        toggleAllBtn.setAttribute("aria-pressed", String(allOpen));
        toggleAllBtn.textContent = allOpen ? "隐藏全部答案" : "显示全部答案";
      }}
      toggleAllBtn.addEventListener("click", () => {{
        const shouldOpen = toggleAllBtn.getAttribute("aria-pressed") !== "true";
        for (const d of tbody.querySelectorAll("tr:not([hidden]) details.answer-box")) {{
          d.open = shouldOpen;
        }}
        syncToggleBtn();
      }});
      tbody.addEventListener("toggle", (e) => {{
        if (e.target.matches?.("details.answer-box")) syncToggleBtn();
      }}, true);

      const esc = (s) => {{
        s = String(s ?? "");
        return (s.includes('"') || s.includes(",") || s.includes("\\n")) ? '"' + s.replaceAll('"', '""') + '"' : s;
      }};
      document.getElementById("export-btn").addEventListener("click", () => {{
        const lines = [HEADERS.map(esc).join(",")];
        for (const r of SEED) {{
          lines.push([r.id, r.rank, r.priority, r.category, r.concept, r.kind, r.difficulty, r.scenario, r.rootCause, r.solution, saved[r.id] || r.mastery, r.date].map(esc).join(","));
        }}
        const url = URL.createObjectURL(new Blob(["\\ufeff" + lines.join("\\r\\n")], {{ type: "text/csv;charset=utf-8;" }}));
        const a = document.createElement("a");
        a.href = url; a.download = "life-scenarios.csv"; a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      }});
    }})();
  </script>
</body>
</html>
"""


def main() -> None:
    if not CSV_PATH.exists():
        write_csv()
    rows = load_rows()
    HTML_PATH.write_text(build_html(rows), encoding="utf-8")
    print(f"Built {CSV_PATH.name} and {HTML_PATH.name} with {len(rows)} scenario questions")


if __name__ == "__main__":
    main()
