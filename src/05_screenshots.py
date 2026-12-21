"""
05_screenshots.py  -  dashboard screenshots for the report + architecture diagram
=================================================================================
Opens the dashboard in headless Google Chrome with different filter states (set through the
URL hash, exactly as a user's bookmark would), saves full-page screenshots, trims the empty
background, and draws the solution-architecture diagram.

Run:  python src/05_screenshots.py      (needs Google Chrome installed)
"""
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
DASH = (ROOT / "dashboard" / "Malaysia_Tourism_Dashboard.html").resolve()
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

VIEWS = {
    "dash_overview": "tab=overview",
    "dash_markets": "tab=markets",
    "dash_season": "tab=season",
    "dash_spending": "tab=spending",
    "dash_about": "tab=about",
    "dash_filter_china": "tab=overview&from=2023-12&to=2026-09&market=CHN",
    "dash_filter_johor_female": "tab=markets&from=2025-01&to=2025-12&state=Johor&sex=female",
    "dash_filter_spending_pct": "tab=spending&sfrom=2010&sto=2022&smode=pct",
}


def shoot(name, hash_):
    out = FIG / f"{name}.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=8000",
                    "--window-size=1440,1800", "--force-device-scale-factor=1", f"--screenshot={out}",
                    DASH.as_uri() + "#" + hash_], check=True, capture_output=True, timeout=120)
    im = Image.open(out).convert("RGB")
    a = np.asarray(im).astype(int)
    page = np.array([0xf4, 0xf6, 0xf9])
    rows = np.where((np.abs(a - page).sum(axis=2) > 12).any(axis=1))[0]
    im.crop((0, 0, im.width, min(im.height, rows.max() + 16))).save(out)
    print("saved", out.name, im.size)


for k, v in VIEWS.items():
    shoot(k, v)

# ------------------------------------------------------------------ architecture diagram
steps = [
    ("Data sources", "data.gov.my CSV\n5 raw files\n(arrivals +\nspending)"),
    ("Pre-processing", "6 quality checks\ncleaning, merging\nderived fields\n(pandas)"),
    ("EDA", "statistics,\nfrequencies,\ndistributions,\ncorrelations"),
    ("Visualisation", "10 static charts\n(matplotlib)\n12 interactive\n(Plotly.js)"),
    ("Dashboard", "1 offline HTML\n5 pages, 10 filters\nclick-to-filter\nCSV export"),
    ("Decision makers", "planners,\npromotion boards,\nstate agencies"),
]
fig, ax = plt.subplots(figsize=(7.2, 1.7))
ax.set_xlim(0, 6)
ax.set_ylim(0, 1.7)
ax.axis("off")
for i, (title, sub) in enumerate(steps):
    x = i + 0.05
    fc = "#d9e9fb" if i == 4 else ("#ffffff" if i == 5 else "#eef5fd")
    ax.add_patch(FancyBboxPatch((x, 0.08), 0.84, 1.5, boxstyle="round,pad=0,rounding_size=0.08", fc=fc, ec="#1b64be", lw=1))
    ax.text(x + 0.42, 1.36, title, ha="center", va="center", fontsize=7, weight="bold", color="#0e3d7e", family="Arial")
    ax.text(x + 0.42, 0.66, sub, ha="center", va="center", fontsize=6.1, color="#333", linespacing=1.3, family="Arial")
    if i < len(steps) - 1:
        ax.annotate("", xy=(i + 1.05, 0.83), xytext=(i + 0.89, 0.83), arrowprops=dict(arrowstyle="-|>", color="#1b64be", lw=1.1))
fig.savefig(FIG / "architecture.png", dpi=250, bbox_inches="tight", pad_inches=0.03)
print("saved architecture.png")
