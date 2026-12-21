"""
06_test_dashboard.py  -  automated functional test of the dashboard (evaluation evidence)
=======================================================================================
Injects a small test script into a temporary copy of the dashboard, opens it in headless
Chrome, simulates user actions (changing every filter, clicking chart elements, switching
pages, resetting) and checks that the numbers on screen react correctly. Results are written to
data/processed/dashboard_test_results.csv and printed.

Run:  python src/06_test_dashboard.py
"""
import csv
import sys
sys.stdout.reconfigure(encoding="utf-8")
import html
import re
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DASH = ROOT / "dashboard" / "Malaysia_Tourism_Dashboard.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

TEST_JS = r"""
<script>
(function () {
  const R = [];
  const ok = (name, cond, detail) => R.push([name, cond ? "PASS" : "FAIL", detail]);
  const txt = id => document.getElementById(id).textContent.trim();
  const fire = (id, v) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event("change")); };
  const t0 = performance.now();
  try {
    // 0. initial render
    ok("Initial load renders KPIs", txt("kTotal") !== "–", "Foreign arrivals = " + txt("kTotal"));
    const base = txt("kTotal");
    // 1. date filters
    fire("fFrom", D.months.indexOf("2025-01")); fire("fTo", D.months.indexOf("2025-12"));
    ok("Date filter (From/To) changes totals", txt("kTotal") !== base, "2025 total = " + txt("kTotal"));
    const y25 = txt("kTotal");
    // 2. region filter
    fire("fRegion", "East Asia"); fillMarkets();
    ok("Region filter (East Asia)", txt("kTotal") !== y25 && txt("selInfo").includes("East Asia"), "East Asia 2025 = " + txt("kTotal"));
    ok("Region filter narrows market list", document.getElementById("fMarket").options.length < D.countries.length, document.getElementById("fMarket").options.length - 1 + " markets listed");
    // 3. market filter
    fire("fMarket", D.countries.findIndex(c => c.code === "CHN"));
    ok("Market filter (China)", txt("kTop").startsWith("China"), "China 2025 = " + txt("kTotal") + ", " + txt("kChange"));
    // 4. state filter
    fire("fState", D.states.indexOf("Selangor"));
    ok("Gateway-state filter (Selangor)", txt("kTop").includes("Selangor"), "China via Selangor 2025 = " + txt("kTotal"));
    // 5. sex filter
    const before = txt("kTotal"); fire("fSex", "female");
    ok("Visitor-sex filter (female)", txt("kTotal") !== before && txt("kFem") === "–", "female only = " + txt("kTotal"));
    // 6. reset
    document.getElementById("reset").click();
    ok("Reset restores defaults", txt("kTotal") === base && txt("selInfo").startsWith("All"), "after reset = " + txt("kTotal"));
    // 7. click-to-filter on charts (Plotly events)
    const pm = document.getElementById("pMarkets");
    const sg = D.countries.findIndex(c => c.code === "SGP");
    pm.emit("plotly_click", {points:[{customdata:[sg]}]});
    ok("Click bar in market chart filters to Singapore", document.getElementById("fMarket").value == sg, "selection: " + txt("selInfo"));
    document.getElementById("reset").click();
    document.getElementById("pRegion").emit("plotly_click", {points:[{label:"South Asia"}]});
    ok("Click donut slice filters region", document.getElementById("fRegion").value === "South Asia", "selection: " + txt("selInfo"));
    document.getElementById("reset").click();
    document.getElementById("pTrend").emit("plotly_relayout", {"xaxis.range[0]":"2023-12-01", "xaxis.range[1]":"2024-11-30"});
    ok("Drag on trend chart sets date range", D.months[document.getElementById("fFrom").value] === "2023-12" && D.months[document.getElementById("fTo").value] === "2024-11", txt("kTotalSub"));
    document.getElementById("reset").click();
    // 8. navigation: every page renders its charts
    const pages = {markets:["pStates","pSankey","pGrowth","pFem"], season:["pHeat","pBox","pHist"], spending:["pSpendArea","pSpendDonut","pReceipts"], overview:["pTrend","pMarkets","pRegion"]};
    for (const [tab, ids] of Object.entries(pages)) {
      document.querySelector('nav button[data-tab="' + tab + '"]').click();
      const drawn = ids.filter(id => document.getElementById(id).querySelector(".main-svg"));
      ok("Navigation: page '" + tab + "' draws its charts", drawn.length === ids.length, drawn.length + "/" + ids.length + " charts drawn");
    }
    document.getElementById("pStates").emit("plotly_click", {points:[{customdata:[D.states.indexOf("Sarawak")]}]});
    ok("Click bar in state chart filters gateway", D.states[document.getElementById("fState").value] === "Sarawak", "selection: " + txt("selInfo"));
    document.getElementById("reset").click();
    // 9. spending filters
    document.querySelector('nav button[data-tab="spending"]').click();
    const sAll = txt("sTotal");
    fire("sFrom", 2015); fire("sTo", 2019);
    ok("Spending year-range filter", txt("sTotal") !== sAll, "2015-2019 spending = " + txt("sTotal") + ", growth " + txt("sCagr"));
    const cb = document.querySelector('#sProducts input[data-p="0"]'); cb.checked = false; cb.dispatchEvent(new Event("change", {bubbles:true}));
    ok("Spending product filter (untick Shopping)", txt("sTotalSub").includes("7 of 8"), txt("sTotal") + " without shopping");
    fire("sMode", "pct");
    const yt = document.getElementById("pSpendArea").layout.yaxis.ticksuffix;
    ok("Spending unit toggle (% share)", yt === "%", "y-axis suffix = " + yt);
    document.getElementById("sReset").click();
    ok("Spending reset", txt("sTotal") === sAll, txt("sTotal"));
    // 10. bookmarkable URL
    ok("Selection stored in URL hash", location.hash.includes("tab=spending"), location.hash);
    // 11. CSV export builds a file
    document.querySelector('nav button[data-tab="overview"]').click();
    let blobOk = false; const orig = URL.createObjectURL; URL.createObjectURL = b => { blobOk = b.size > 100; return "blob:x"; };
    HTMLAnchorElement.prototype.click = function () {};
    document.getElementById("dl").click(); URL.createObjectURL = orig;
    ok("Download CSV produces a file", blobOk, "CSV blob created");
  } catch (e) { R.push(["Script error", "FAIL", String(e)]); }
  R.push(["Total test time", "INFO", (performance.now() - t0).toFixed(0) + " ms for all interactions"]);
  const pre = document.createElement("pre"); pre.id = "TESTRESULTS";
  pre.textContent = R.map(r => r.join(" | ")).join("\n"); document.body.appendChild(pre);
})();
</script>
"""

src = DASH.read_text(encoding="utf-8")
tmp = Path(tempfile.gettempdir()) / "dashboard_selftest.html"
tmp.write_text(src.replace("</body>", TEST_JS + "</body>"), encoding="utf-8")
t = time.time()
r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--virtual-time-budget=15000", "--window-size=1440,1800",
                    "--dump-dom", tmp.as_uri()], capture_output=True, text=True, encoding="utf-8", timeout=180)
elapsed = time.time() - t
m = re.search(r'<pre id="TESTRESULTS">(.*?)</pre>', r.stdout, re.S)
rows = [line.split(" | ", 2) for line in html.unescape(m.group(1)).splitlines()] if m else [["No results", "FAIL", r.stderr[-500:]]]
rows.append(["Headless load + full test run", "INFO", f"{elapsed:.1f} s wall-clock"])
rows.append(["Dashboard file size", "INFO", f"{DASH.stat().st_size / 1e6:.1f} MB single HTML file"])
out = ROOT / "data" / "processed" / "dashboard_test_results.csv"
with open(out, "w", newline="", encoding="utf-8") as fh:
    csv.writer(fh).writerows([["test", "result", "detail"]] + rows)
for row in rows:
    print(" | ".join(row))
tmp.unlink()
print(f"\n{sum(r[1] == 'PASS' for r in rows)} passed, {sum(r[1] == 'FAIL' for r in rows)} failed")
