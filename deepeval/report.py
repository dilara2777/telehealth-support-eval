import webbrowser
import html
import json
from datetime import datetime
from pathlib import Path

RUN_FILE = Path(".deepeval/.latest_run_full.json")
REPORT_FILE = Path("report.html")

CSS = """
body { font-family: -apple-system, Helvetica, Arial, sans-serif; margin: 2rem auto; max-width: 960px; padding: 0 1rem; color: #1a1a1a; background: #fafafa; }
h1 { font-size: 1.5rem; }
.summary { font-size: 1.1rem; margin-bottom: 1.5rem; }
.card { background: #fff; border: 1px solid #ddd; border-radius: 8px; padding: 1rem 1.25rem; margin-bottom: 1.25rem; }
.card h2 { font-size: 1.15rem; margin: 0 0 0.75rem; }
.label { font-weight: 600; color: #555; margin: 0.75rem 0 0.25rem; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.04em; }
.answer { background: #f4f6f8; border-left: 3px solid #b8c4ce; padding: 0.6rem 0.8rem; margin: 0.25rem 0; }
table { width: 100%; border-collapse: collapse; margin-top: 0.75rem; font-size: 0.92rem; }
th, td { border-top: 1px solid #e5e5e5; padding: 0.5rem; text-align: left; vertical-align: top; }
th { color: #555; font-weight: 600; }
.score { font-variant-numeric: tabular-nums; font-weight: 600; }
.badge { display: inline-block; padding: 0.1rem 0.5rem; border-radius: 999px; font-size: 0.78rem; font-weight: 700; vertical-align: middle; }
.badge.pass { background: #e2f4e5; color: #14662c; }
.badge.fail { background: #fde3e3; color: #9c1c1c; }
.filters { margin-bottom: 1.25rem; }
.filter-btn { padding: 0.4rem 0.9rem; margin-right: 0.5rem; border: 1px solid #bbb; border-radius: 999px; background: #fff; cursor: pointer; font-size: 0.9rem; }
.filter-btn.active { background: #1a1a1a; color: #fff; border-color: #1a1a1a; }
.bar { display: flex; height: 14px; border-radius: 7px; overflow: hidden; background: #f0c9c9; margin: 0.5rem 0 1.25rem; }
.bar-pass { background: #2e9e4f; height: 100%; }
.card.hidden { display: none; }
.meta { display: flex; flex-wrap: wrap; gap: 1.5rem; background: #fff; border: 1px solid #ddd; border-radius: 8px; padding: 0.9rem 1.25rem; margin-bottom: 1.25rem; }
.meta .k { font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: #888; }
.meta .v { font-size: 1rem; font-weight: 600; margin-top: 0.15rem; }
.search { padding: 0.45rem 0.9rem; border: 1px solid #bbb; border-radius: 999px; font-size: 0.9rem; min-width: 220px; }
details { margin-top: 0.4rem; }
summary { cursor: pointer; color: #555; font-size: 0.85rem; }
pre { white-space: pre-wrap; background: #f7f7f7; padding: 0.6rem; border-radius: 6px; font-size: 0.82rem; }
"""

def esc(text):
    return html.escape(str(text)) if text is not None else ""

def main():
    data = json.loads(RUN_FILE.read_text())
    cases = sorted(data.get("testCases", []), key=lambda c: c.get("order", 0))
    passed = sum(1 for c in cases if c.get("success"))
    total = len(cases)
    rate = (passed / total * 100) if total else 0
    duration = sum(c.get("runDuration") or 0 for c in cases)
    judge = "unknown"
    for c in cases:
        for m in c.get("metricsData") or []:
            if m.get("evaluationModel"):
                judge = m["evaluationModel"]
                break
        if judge != "unknown":
            break
    run_date = datetime.fromtimestamp(RUN_FILE.stat().st_mtime).strftime("%b %d, %Y %H:%M")

    cards = []
    for case in cases:
        ok = case.get("success")
        badge = "PASSED" if ok else "FAILED"
        badge_class = "pass" if ok else "fail"
        rows = []
        for m in case.get("metricsData") or []:
            m_ok = m.get("success")
            status = "PASSED" if m_ok else "FAILED"
            status_class = "pass" if m_ok else "fail"
            score = m.get("score")
            score_text = f"{score:.2f}" if isinstance(score, (int, float)) else "n/a"
            verbose = m.get("verboseLogs")
            verbose_html = ""
            if verbose:
                verbose_html = (
                    "<details><summary>Evaluation steps</summary>"
                    f"<pre>{esc(verbose)}</pre></details>"
                )
            rows.append(f"""
            <tr>
              <td>{esc(m.get("name"))}</td>
              <td class="score">{score_text}</td>
              <td>{esc(m.get("threshold"))}</td>
              <td><span class="badge {status_class}">{status}</span></td>
              <td>{esc(m.get("reason"))}{verbose_html}</td>
            </tr>""")
        cards.append(f"""
        <section class="card" data-status="{badge_class}">
          <h2>{esc(case.get("name"))} <span class="badge {badge_class}">{badge}</span></h2>
          <p class="label">Question</p>
          <p>{esc(case.get("input"))}</p>
          <p class="label">Bot answer</p>
          <p class="answer">{esc(case.get("actualOutput"))}</p>
          <table>
            <thead><tr><th>Metric</th><th>Score</th><th>Threshold</th><th>Status</th><th>Judge reason</th></tr></thead>
            <tbody>{''.join(rows)}</tbody>
          </table>
        </section>""")

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>DeepEval report</title>
<style>{CSS}</style>
</head>
<body>
<h1>DeepEval report</h1>
<div class="meta">
<div><div class="k">Eval</div><div class="v">{esc(data.get("testFile"))}</div></div>
<div><div class="k">Date</div><div class="v">{run_date}</div></div>
<div><div class="k">Duration</div><div class="v">{duration:.1f}s</div></div>
<div><div class="k">Tests</div><div class="v">{total}</div></div>
<div><div class="k">Judge</div><div class="v">{esc(judge)}</div></div>
<div><div class="k">Cost</div><div class="v">$0</div></div>
</div>
<p class="summary"><strong>{passed} passed ({rate:.0f}%)</strong> · <strong>{total - passed} failed ({100 - rate:.0f}%)</strong> · {total} total</p>
<div class="bar"><div class="bar-pass" style="width:{rate:.0f}%"></div></div>
<div class="filters">
<button class="filter-btn active" onclick="filterCards('all', this)">All ({total})</button>
<button class="filter-btn" onclick="filterCards('pass', this)">Passed only ({passed})</button>
<button class="filter-btn" onclick="filterCards('fail', this)">Failed only ({total - passed})</button>
<input class="search" type="text" placeholder="Search tests..." oninput="searchCards(this.value)">
</div>
{''.join(cards)}
<script>
let currentMode = 'all';
let currentQuery = '';
function applyFilters() {{
  document.querySelectorAll('.card').forEach(card => {{
    const statusOk = currentMode === 'all' || card.dataset.status === currentMode;
    const textOk = card.textContent.toLowerCase().includes(currentQuery);
    card.classList.toggle('hidden', !(statusOk && textOk));
  }});
}}
function filterCards(mode, btn) {{
  currentMode = mode;
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  applyFilters();
}}
function searchCards(query) {{
  currentQuery = query.toLowerCase();
  applyFilters();
}}
</script>
</body>
</html>"""

    REPORT_FILE.write_text(page)
    print(f"Wrote {REPORT_FILE} ({passed}/{total} passed)")
    webbrowser.open(REPORT_FILE.resolve().as_uri())

if __name__ == "__main__":
    main()
    