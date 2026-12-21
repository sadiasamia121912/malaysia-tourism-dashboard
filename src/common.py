"""Shared paths, colours and matplotlib style used by every script (one visual system)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

TEXT, TEXT2, GRID = "#191919", "#5f6368", "#e6e6e6"
# categorical palette - colour follows the entity, never its rank
CAT = ["#257de0", "#f47230", "#00a37a", "#e0a000", "#d1589a", "#008a17", "#6a4ce2", "#c43c3d"]
OTHER = "#b3b3b3"
ACCENT = CAT[0]
REGION_COL = {"ASEAN": CAT[0], "East Asia": CAT[1], "South Asia": CAT[4], "Middle East & N. Africa": CAT[3],
              "Europe & rest of world": CAT[6], "Oceania": CAT[2], "Americas": CAT[5], "Unknown": OTHER}
PRODUCT_COL = {"Shopping (tourism goods)": CAT[0], "Accommodation": CAT[1], "Food & beverage": CAT[2],
               "Passenger transport": CAT[3], "Travel agencies": CAT[4], "Culture, sport & recreation": CAT[5],
               "Other tourism services": CAT[6], "Automotive fuel": OTHER}
BLUE_SEQ = LinearSegmentedColormap.from_list(
    "blue", ["#f4f8fd", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
DIVERGE = LinearSegmentedColormap.from_list(
    "div", ["#1b64be", "#84b9f3", "#f2f2f2", "#f39a9a", "#c42f30"])

plt.rcParams.update({
    "font.family": "Arial", "font.size": 8.5, "text.color": TEXT,
    "axes.labelcolor": TEXT2, "axes.edgecolor": "#bdbdbd", "axes.linewidth": 0.6,
    "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 6,
    "xtick.color": TEXT2, "ytick.color": TEXT2, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "legend.fontsize": 7.5, "figure.dpi": 100,
    "savefig.dpi": 250, "savefig.bbox": "tight", "savefig.pad_inches": 0.05,
})


def human(x, _=None):
    """axis formatter: 1.2M / 350k / 900"""
    ax = abs(x)
    if ax >= 1e6:
        return f"{x/1e6:.1f}M".replace(".0M", "M")
    if ax >= 1e3:
        return f"{x/1e3:.0f}k"
    return f"{x:.0f}"


def save(fig, name):
    fig.savefig(FIG / name)
    plt.close(fig)
    print("saved", name)
