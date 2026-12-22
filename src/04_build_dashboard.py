"""
04_build_dashboard.py  -  Stage (e) Interactive dashboard
=========================================================
Builds ONE self-contained HTML file, dashboard/Malaysia_Tourism_Dashboard.html, that works
offline in any modern browser (no server, no installation). Plotly.js is embedded and the
cleaned data are embedded as compact JSON.

Pages : 1 Overview  2 Markets & Gateways  3 Seasonality & Distribution  4 Tourist Spending  5 About
Charts: 12 interactive charts (line, bar, donut, bar, sankey, bubble scatter, line, heatmap,
        box plot, histogram, stacked area, donut, bar + line)
Filters: From, To, Region, Source market, Gateway state, Visitor sex (pages 1-3);
         From year, To year, Products, Unit (page 4); plus click-to-filter and drag-to-zoom.
Also  : "What stands out" finding cards on pages 1-4 (computed from the selection) and, on the
        About page, a data-quality summary (from data_quality_report.csv) and a requirement map.

Run:  python src/04_build_dashboard.py
"""
import html as html_lib
import json
from pathlib import Path

import pandas as pd
import plotly

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
OUT = ROOT / "dashboard"
OUT.mkdir(exist_ok=True)

# ------------------------------------------------------------------ arrivals (nationality x state x month)
soe = pd.read_csv(PROC / "arrivals_state_clean.csv", parse_dates=["date"])
nat = pd.read_csv(PROC / "arrivals_nationality_clean.csv")
soe = soe[soe.arrivals > 0].copy()          # drop structural zero rows to keep the file small
months = sorted(soe.date.dt.strftime("%Y-%m").unique())
m_idx = {m: i for i, m in enumerate(months)}
names = dict(zip(nat.country, nat.country_name))
regions = dict(zip(nat.country, nat.region))
ctot = soe.groupby("country").arrivals.sum().sort_values(ascending=False)
countries = list(ctot.index)
c_idx = {c: i for i, c in enumerate(countries)}
states = soe.groupby("soe").arrivals.sum().sort_values(ascending=False).index.tolist()
s_idx = {s: i for i, s in enumerate(states)}
rows = [[m_idx[d.strftime("%Y-%m")], c_idx[c], s_idx[s], int(a), int(ml), int(fm)]
        for d, c, s, a, ml, fm in soe[["date", "country", "soe", "arrivals", "arrivals_male",
                                       "arrivals_female"]].itertuples(index=False)]

# ------------------------------------------------------------------ spending
sp = pd.read_csv(PROC / "spending_by_product_clean.csv")
ann = pd.read_csv(PROC / "spending_annual.csv")
order = ["Shopping (tourism goods)", "Accommodation", "Food & beverage", "Passenger transport",
         "Travel agencies", "Culture, sport & recreation", "Other tourism services", "Automotive fuel"]
p_idx = {p: i for i, p in enumerate(order)}
sp_rows = [[int(y), p_idx[p], None if pd.isna(v) else round(float(v), 1)]
           for y, p, v in sp[["year", "product_short", "visitor_spend_rm_mn"]].itertuples(index=False)]
annual = [{"year": int(r.year), "total": round(float(r.visitor_spend_rm_mn), 1),
           "tourists": None if pd.isna(r.tourists) else int(r.tourists),
           "receipts_bn": None if pd.isna(r.receipts_rm_bn) else round(float(r.receipts_rm_bn), 2),
           "per_tourist": None if pd.isna(r.receipts_per_tourist_rm) else round(float(r.receipts_per_tourist_rm), 0)}
          for r in ann.itertuples()]

data = {
    "months": months,
    "countries": [{"code": c, "name": names.get(c, c), "region": regions.get(c, "Unknown")} for c in countries],
    "states": states,
    "regions": sorted(set(regions.values())),
    "rows": rows,
    "spend": {"years": sorted(sp.year.unique().tolist()), "products": order, "rows": sp_rows, "annual": annual},
}

# ------------------------------------------------------------------ data-quality section (About page), from stage (b)
dq = pd.read_csv(PROC / "data_quality_report.csv")
esc = lambda t: html_lib.escape(str(t))
CHECK_ORDER = ["Missing values", "Inconsistent formats", "Duplicate records", "Incorrect values", "Invalid observations", "Outliers"]
summary = []
for chk in CHECK_ORDER:
    part = dq[dq.check == chk]
    if part.empty:
        continue
    files = ", ".join(sorted({d.split(" ")[0] for d in part.dataset}))
    summary.append(f"<tr><td>{esc(chk)}</td><td>{files}</td><td class='n'>{len(part)}</td>"
                   f"<td class='n'>{int(part.records_affected.sum()):,}</td></tr>")
detail = "".join(f"<tr><td>{esc(r.dataset)}</td><td>{esc(r.check)}</td><td class='n'>{int(r.records_affected):,}</td>"
                 f"<td>{esc(r.action_taken)}</td></tr>" for r in dq.itertuples())
quality_html = (
    "<table><tr><th>Check</th><th>Files checked</th><th>Checks</th><th>Records affected</th></tr>" + "".join(summary) + "</table>"
    f"<details><summary>Show all {len(dq)} checks and the action taken for each</summary>"
    "<table><tr><th>File</th><th>Check</th><th>Records affected</th><th>Action taken</th></tr>" + detail + "</table></details>"
    "<p style='font-size:12.5px;color:var(--text2)'>Files: A arrivals by nationality, B arrivals by state of entry, "
    "C visitor spending by product, D tourist spending by product, E Tourism Malaysia tourists and receipts.</p>")

plotly_js = (Path(plotly.__file__).parent / "package_data" / "plotly.min.js").read_text(encoding="utf-8")
template = (ROOT / "src" / "dashboard_template.html").read_text(encoding="utf-8")
html = (template.replace("/*__PLOTLY__*/", plotly_js).replace("<!--__QUALITY__-->", quality_html)
        .replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":"))))
out = OUT / "Malaysia_Tourism_Dashboard.html"
out.write_text(html, encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB): {len(rows):,} arrival rows, {len(sp_rows)} spending rows, "
      f"{len(countries)} markets, {len(states)} states, {len(months)} months")
