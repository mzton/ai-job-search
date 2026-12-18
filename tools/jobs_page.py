#!/usr/bin/env python3
"""Render job_scraper/seen_jobs.json as a self-contained HTML page.

Run from anywhere:
    python tools/jobs_page.py                 # -> reports/jobs.html
    python tools/jobs_page.py --out x.html    # custom output path
    python tools/jobs_page.py --state other.json

The page has no network requests: the job data is embedded as JSON and rendered
in the browser with textContent only (never innerHTML), because every title,
company and strengths/gaps bullet is untrusted third-party text. Links render
only for http(s) URLs. Re-run after each /scrape or /rank to refresh it.
"""

import argparse
import html
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_STATE = ROOT / "job_scraper" / "seen_jobs.json"
DEFAULT_OUT = ROOT / "reports" / "jobs.html"

FIELDS = (
    "title", "company", "url", "location", "first_seen", "posted_date", "deadline",
    "employment_type", "fit", "status", "portal", "source", "rank_score",
    "rank_verdict", "rank_date", "location_verdict", "language_gate",
    "language_note", "strengths", "gaps", "guard", "expired_reason",
    "last_fetch_error",
)


def load_jobs(state: Path) -> list[dict]:
    if not state.exists():
        return []
    data = json.loads(state.read_text(encoding="utf-8"))
    seen = data.get("seen", {}) if isinstance(data, dict) else {}
    jobs = []
    for key, entry in seen.items():
        if not isinstance(entry, dict):
            continue
        job = {"key": str(key)}
        for f in FIELDS:
            v = entry.get(f)
            if isinstance(v, (str, int, float)) or v is None:
                job[f] = v
            elif isinstance(v, list):
                job[f] = [str(x) for x in v if isinstance(x, (str, int, float))][:5]
        # Legacy entries may carry a verdict in `location`.
        if job.get("location") in ("PASS", "FAIL", "FLAG") and not job.get("location_verdict"):
            job["location_verdict"], job["location"] = job["location"], None
        jobs.append(job)
    return jobs


def render(jobs: list[dict], generated: str) -> str:
    # Embed safely inside <script type="application/json">.
    payload = json.dumps(jobs, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--")
    return TEMPLATE.replace("__GENERATED__", html.escape(generated)).replace("__DATA__", payload)


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>Job pipeline</title>
<style>
  :root {
    --bg: #f7f7f5; --panel: #fff; --ink: #1d1d1b; --muted: #6b6b66; --line: #e3e3de;
    --accent: #2a7d73; --high: #1f7a4a; --med: #a86a00; --low: #9a3a3a; --chip: #efefea;
  }
  @media (prefers-color-scheme: dark) {
    :root { --bg: #151514; --panel: #1e1e1c; --ink: #ecece7; --muted: #9b9b94; --line: #33332f;
      --accent: #5cc0b3; --high: #5fcf8f; --med: #e0a63a; --low: #e07a7a; --chip: #2a2a27; }
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--ink);
    font: 14px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
  header { padding: 24px 28px 8px; display: flex; align-items: baseline; gap: 16px; flex-wrap: wrap; }
  h1 { margin: 0; font-size: 22px; letter-spacing: -0.01em; }
  .gen { color: var(--muted); font-size: 12px; }
  .kpis { display: flex; gap: 10px; padding: 8px 28px 4px; flex-wrap: wrap; }
  .kpi { background: var(--panel); border: 1px solid var(--line); border-radius: 10px;
    padding: 10px 14px; min-width: 110px; cursor: pointer; }
  .kpi b { display: block; font-size: 22px; font-variant-numeric: tabular-nums; }
  .kpi span { color: var(--muted); font-size: 12px; }
  .kpi.on { border-color: var(--accent); box-shadow: inset 0 0 0 1px var(--accent); }
  .bar { display: flex; gap: 8px; padding: 12px 28px; flex-wrap: wrap; align-items: center;
    position: sticky; top: 0; background: var(--bg); z-index: 2; border-bottom: 1px solid var(--line); }
  input, select { font: inherit; color: var(--ink); background: var(--panel);
    border: 1px solid var(--line); border-radius: 8px; padding: 7px 10px; }
  input[type=search] { min-width: 260px; flex: 1; max-width: 420px; }
  label.tog { color: var(--muted); display: flex; gap: 6px; align-items: center; }
  .count { color: var(--muted); margin-left: auto; font-size: 12px; }
  main { padding: 12px 28px 40px; }
  table { width: 100%; border-collapse: collapse; background: var(--panel);
    border: 1px solid var(--line); border-radius: 10px; overflow: hidden; }
  th, td { text-align: left; padding: 9px 12px; border-bottom: 1px solid var(--line); vertical-align: top; }
  th { font-size: 12px; color: var(--muted); font-weight: 600; cursor: pointer; user-select: none; white-space: nowrap; }
  th[data-dir=asc]::after { content: " ▲"; } th[data-dir=desc]::after { content: " ▼"; }
  tr.row { cursor: pointer; } tr.row:hover td { background: var(--chip); }
  .t { font-weight: 600; } .c { color: var(--muted); font-size: 13px; }
  .num { font-variant-numeric: tabular-nums; white-space: nowrap; }
  .chip { display: inline-block; padding: 1px 8px; border-radius: 99px; background: var(--chip);
    font-size: 12px; white-space: nowrap; }
  .fit-high { color: var(--high); } .fit-medium { color: var(--med); } .fit-low { color: var(--low); }
  .v-FAIL { color: var(--low); } .v-FLAG { color: var(--med); } .v-PASS { color: var(--high); }
  .score { font-weight: 700; font-size: 15px; }
  a { color: var(--accent); }
  tr.det td { background: var(--bg); font-size: 13px; }
  .det-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }
  .det-grid h4 { margin: 0 0 4px; font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: .04em; }
  .det-grid ul { margin: 0; padding-left: 18px; }
  .empty { text-align: center; padding: 60px 20px; color: var(--muted); }
  .empty code { background: var(--chip); padding: 2px 6px; border-radius: 4px; }
  @media (max-width: 760px) { .hide-sm { display: none; } header, .kpis, .bar, main { padding-left: 14px; padding-right: 14px; } }
</style>
</head>
<body>
<header><h1>Job pipeline</h1><span class="gen">Generated __GENERATED__ · re-run <code>python tools/jobs_page.py</code> after /scrape or /rank</span></header>
<div class="kpis" id="kpis"></div>
<div class="bar">
  <input type="search" id="q" placeholder="Search title, company, location…">
  <select id="status"><option value="">All statuses</option></select>
  <select id="fit"><option value="">Any fit</option><option>high</option><option>medium</option><option>low</option></select>
  <select id="portal"><option value="">All sources</option></select>
  <label class="tog"><input type="checkbox" id="hide" checked> Hide skipped &amp; expired</label>
  <span class="count" id="count"></span>
</div>
<main id="main"></main>
<script type="application/json" id="data">__DATA__</script>
<script>
(() => {
  const jobs = JSON.parse(document.getElementById("data").textContent);
  const $ = id => document.getElementById(id);
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = String(text); return e; };
  const safeUrl = u => { try { const p = new URL(u); return (p.protocol === "https:" || p.protocol === "http:") ? p.href : null; } catch { return null; } };
  const FIT = { high: 3, medium: 2, low: 1 };
  const state = { sort: "score", dir: "desc", open: new Set(), kpi: "" };

  if (!jobs.length) {
    const d = el("div", "empty");
    d.append(el("p", null, "No jobs yet."));
    const p = el("p"); p.append("Run "); p.append(el("code", null, "/scrape")); p.append(" in Claude Code, then "); p.append(el("code", null, "python tools/jobs_page.py")); p.append(" to refresh this page.");
    d.append(p); $("main").append(d); return;
  }

  const uniq = k => [...new Set(jobs.map(j => j[k]).filter(Boolean))].sort();
  for (const s of uniq("status")) $("status").append(el("option", null, s));
  for (const s of uniq("portal")) $("portal").append(el("option", null, s));

  const kpiDefs = [
    ["", "All seen", () => true],
    ["new", "New", j => j.status === "new"],
    ["ranked", "Ranked", j => j.status === "ranked"],
    ["strong", "Score ≥ 70", j => (j.rank_score ?? -1) >= 70],
    ["high", "High fit", j => j.fit === "high"],
    ["deadline", "Deadline ≤ 7d", j => daysLeft(j) != null && daysLeft(j) >= 0 && daysLeft(j) <= 7],
  ];
  function daysLeft(j) { if (!j.deadline) return null; const d = new Date(j.deadline + "T23:59:59"); return isNaN(d) ? null : Math.floor((d - Date.now()) / 864e5); }

  function renderKpis() {
    const k = $("kpis"); k.replaceChildren();
    for (const [id, label, fn] of kpiDefs) {
      const b = el("div", "kpi" + (state.kpi === id ? " on" : ""));
      b.append(el("b", null, jobs.filter(fn).length), el("span", null, label));
      b.onclick = () => { state.kpi = state.kpi === id ? "" : id; if (state.kpi) $("hide").checked = false; renderKpis(); draw(); };
      k.append(b);
    }
  }

  const cols = [
    ["score", "Score", j => j.rank_score ?? -1],
    ["title", "Job", j => (j.title || "").toLowerCase()],
    ["location", "Location", j => (j.location || "").toLowerCase(), "hide-sm"],
    ["fit", "Fit", j => FIT[j.fit] || 0],
    ["status", "Status", j => j.status || ""],
    ["posted", "Posted", j => j.posted_date || "", "hide-sm"],
    ["seen", "First seen", j => j.first_seen || ""],
    ["deadline", "Deadline", j => j.deadline || "9999", "hide-sm"],
    ["portal", "Source", j => j.portal || "", "hide-sm"],
  ];

  function filtered() {
    const q = $("q").value.trim().toLowerCase();
    const st = $("status").value, fit = $("fit").value, po = $("portal").value, hide = $("hide").checked;
    const kfn = (kpiDefs.find(d => d[0] === state.kpi) || kpiDefs[0])[2];
    return jobs.filter(j =>
      kfn(j) &&
      (!st || j.status === st) && (!fit || j.fit === fit) && (!po || j.portal === po) &&
      (!hide || st || !["skipped", "expired"].includes(j.status)) &&
      (!q || [j.title, j.company, j.location, j.rank_verdict].some(v => (v || "").toLowerCase().includes(q))));
  }

  function draw() {
    const col = cols.find(c => c[0] === state.sort);
    const rows = filtered().sort((a, b) => {
      const x = col[2](a), y = col[2](b);
      const r = x < y ? -1 : x > y ? 1 : 0;
      return state.dir === "asc" ? r : -r;
    });
    $("count").textContent = rows.length + " of " + jobs.length + " jobs";
    const t = el("table"), thead = el("thead"), hr = el("tr");
    for (const [id, label, , cls] of cols) {
      const th = el("th", cls, label);
      if (state.sort === id) th.dataset.dir = state.dir;
      th.onclick = () => { state.dir = state.sort === id && state.dir === "desc" ? "asc" : "desc"; state.sort = id; draw(); };
      hr.append(th);
    }
    thead.append(hr); t.append(thead);
    const tb = el("tbody");
    for (const j of rows) {
      const tr = el("tr", "row");
      tr.append(el("td", "num score", j.rank_score ?? "–"));
      const job = el("td"); const u = safeUrl(j.url);
      const title = u ? Object.assign(el("a", "t", j.title || "(untitled)"), { href: u, target: "_blank", rel: "noopener noreferrer" }) : el("span", "t", j.title || "(untitled)");
      title.onclick = e => e.stopPropagation();
      job.append(title, el("div", "c", [j.company, j.employment_type && j.employment_type.replace("_", " ")].filter(Boolean).join(" · ")));
      tr.append(job);
      const loc = el("td", "hide-sm", j.location || "–");
      if (j.location_verdict && j.location_verdict !== "PASS") loc.append(" ", el("span", "chip v-" + j.location_verdict, "location " + j.location_verdict));
      tr.append(loc);
      const fitTd = el("td"); fitTd.append(j.fit ? el("span", "chip fit-" + j.fit, j.fit) : "–"); tr.append(fitTd);
      const stc = el("td"); stc.append(el("span", "chip", j.status || "–")); if (j.rank_verdict) stc.append(el("div", "c", j.rank_verdict)); tr.append(stc);
      tr.append(el("td", "num hide-sm", j.posted_date || "–"));
      tr.append(el("td", "num", j.first_seen || "–"));
      const dl = daysLeft(j); const dtd = el("td", "num hide-sm", j.deadline || "–");
      if (dl != null && dl >= 0 && dl <= 7) dtd.append(el("div", "c fit-medium", dl + "d left"));
      tr.append(dtd);
      tr.append(el("td", "c hide-sm", j.portal || j.source || "–"));
      tr.onclick = () => { state.open.has(j.key) ? state.open.delete(j.key) : state.open.add(j.key); draw(); };
      tb.append(tr);
      if (state.open.has(j.key)) {
        const d = el("tr", "det"), td = el("td"); td.colSpan = cols.length;
        const g = el("div", "det-grid");
        const block = (h, items) => { const s = el("div"); s.append(el("h4", null, h)); const ul = el("ul"); for (const i of items) ul.append(el("li", null, i)); s.append(ul); g.append(s); };
        if (j.strengths && j.strengths.length) block("Strengths", j.strengths);
        if (j.gaps && j.gaps.length) block("Gaps", j.gaps);
        const facts = [
          j.language_gate && j.language_gate !== "PASS" && "Language " + j.language_gate + (j.language_note ? ": " + j.language_note : ""),
          j.guard && "Guard: " + j.guard,
          j.expired_reason && "Expired: " + j.expired_reason,
          j.last_fetch_error && "Last fetch error: " + j.last_fetch_error,
          j.rank_date && "Ranked " + j.rank_date,
          j.source && "Found via " + j.source,
          "Key: " + j.key,
        ].filter(Boolean);
        block("Details", facts);
        if (!j.strengths && !j.gaps) g.prepend(Object.assign(el("div", "c", "Not ranked yet. Run /rank in Claude Code to score this job against your profile.")));
        td.append(g); d.append(td); tb.append(d);
      }
    }
    t.append(tb);
    $("main").replaceChildren(rows.length ? t : el("div", "empty", "No jobs match these filters."));
  }

  for (const id of ["q", "status", "fit", "portal", "hide"]) $(id).addEventListener("input", draw);
  renderKpis(); draw();
})();
</script>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--state", type=Path, default=DEFAULT_STATE)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args(argv)
    if args.out.suffix.lower() != ".html":
        print("error: --out must end in .html", file=sys.stderr)
        return 2
    try:
        jobs = load_jobs(args.state)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read {args.state}: {exc}", file=sys.stderr)
        return 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render(jobs, datetime.now().strftime("%Y-%m-%d %H:%M")), encoding="utf-8")
    print(f"wrote {args.out} ({len(jobs)} jobs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
