"""
03_visualisations.py  -  Stage (d) Data visualisation (10 explanatory charts)
=============================================================================
 V1  Line chart        monthly foreign arrivals 2020-2026 with policy phases
 V2  Bar chart         top-10 source markets 2025 with change vs 2024
 V3  Histogram         annual arrivals per nationality 2025 (long tail)
 V4  Box plot          monthly arrivals by calendar month, 2023-2026 (seasonality spread)
 V5  Scatter / bubble  market size 2024 vs growth 2025 (where to target)
 V6  Donut chart       share of 2025 arrivals by world region
 V7  Stacked area      inbound visitor spending by product 2000-2022
 V8  Bar + line panels tourists, receipts and receipts per tourist 2015-2020
 V9  Heatmap           month x year calendar of arrivals
 V10 Heatmap           which states of entry each top market uses (2025)

Run:  python src/03_visualisations.py
"""
import json

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import (ACCENT, BLUE_SEQ, CAT, OTHER, PROC, PRODUCT_COL, REGION_COL, TEXT, TEXT2, human, save)

nat = pd.read_csv(PROC / "arrivals_nationality_clean.csv", parse_dates=["date"])
soe = pd.read_csv(PROC / "arrivals_state_clean.csv", parse_dates=["date"])
tot = pd.read_csv(PROC / "arrivals_total_monthly.csv", parse_dates=["date"])
spend = pd.read_csv(PROC / "spending_by_product_clean.csv")
annual = pd.read_csv(PROC / "spending_annual.csv")
NAME = dict(zip(nat.country, nat.country_name))
REGION = dict(zip(nat.country, nat.region))
V = {}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# =========================================================================== V1 line chart
fig, ax = plt.subplots(figsize=(7.2, 2.7))
phases = [("2020-01-01", "2020-03-18", ""), ("2020-03-18", "2022-04-01", "Border closure"),
          ("2022-04-01", "2023-12-01", "Reopening"), ("2023-12-01", "2026-09-30", "Visa-free era")]
for (a, b, lab), c in zip(phases, ["#ffffff", "#f1f1f1", "#ffffff", "#eef5fd"]):
    ax.axvspan(pd.Timestamp(a), pd.Timestamp(b), color=c, lw=0, zorder=0)
    if lab:
        ax.text(pd.Timestamp(a) + (pd.Timestamp(b) - pd.Timestamp(a)) / 2, 4.62e6, lab, ha="center",
                fontsize=7.5, color=TEXT2)
ax.plot(tot.date, tot.arrivals, color=ACCENT, lw=2, label="Monthly arrivals")
r12 = tot.loc[tot.date >= "2021-01-01"]
ax.plot(r12.date, r12.rolling_12m / 12, color=CAT[1], lw=1.2, ls="--", label="12-month moving average")
ax.axhline(tot.arrivals.iloc[0], color=TEXT2, lw=0.7, ls=":")
ax.text(pd.Timestamp("2020-06-15"), tot.arrivals.iloc[0] + 9e4, f"Jan 2020 level ({tot.arrivals.iloc[0]/1e6:.2f}M)",
        fontsize=7, color=TEXT2)
pk = tot.loc[tot.arrivals.idxmax()]
lo = tot.loc[tot.arrivals.idxmin()]
for r, lbl, dy, ha in [(lo, f"{lo.date:%b %Y} low: {lo.arrivals:,.0f}", 2.6e5, "left"),
                       (pk, f"{pk.date:%b %Y} peak: {pk.arrivals/1e6:.2f}M", 1.5e5, "center")]:
    ax.scatter(r.date, r.arrivals, s=20, color=ACCENT, edgecolor="white", lw=1, zorder=3)
    ax.text(r.date, r.arrivals + dy, lbl, fontsize=7, ha=ha)
ax.set_ylim(0, 4.9e6)
ax.set_xlim(pd.Timestamp("2020-01-01"), pd.Timestamp("2026-09-30"))
ax.yaxis.set_major_formatter(human)
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.grid(axis="x", visible=False)
ax.set_ylabel("Foreign arrivals per month")
ax.legend(loc="upper left", bbox_to_anchor=(0.07, 0.45))
ax.set_title("V1. Monthly foreign arrivals to Malaysia, Jan 2020 - Sep 2026")
save(fig, "v1_line_trend.png")

# =========================================================================== V2 bar chart
yr = nat[nat.year.isin([2024, 2025])].pivot_table(index="country", columns="year", values="arrivals", aggfunc="sum")
t10 = yr[2025].nlargest(10).index
d = yr.loc[t10].copy()
d["chg"] = (d[2025] / d[2024] - 1) * 100
d = d.iloc[::-1]
fig, ax = plt.subplots(figsize=(7.2, 3.0))
ax.barh([NAME[c] for c in d.index], d[2025], color=[REGION_COL[REGION[c]] for c in d.index], height=0.68)
tot25 = yr[2025].sum()
for i, (c, r) in enumerate(d.iterrows()):
    ax.text(r[2025] + 2.5e5, i, f"{r[2025]/1e6:.2f}M  ({r[2025]/tot25*100:.1f}%)", va="center", fontsize=7)
    ax.text(28.3e6, i, f"{r.chg:+.1f}%", va="center", ha="right", fontsize=7,
            color="#0a7d1f" if r.chg >= 0 else "#c42f30", weight="bold")
ax.text(28.3e6, len(d) - 0.35, "vs 2024", ha="right", fontsize=7, color=TEXT2)
ax.set_xlim(0, 28.5e6)
ax.xaxis.set_major_formatter(human)
ax.set_xlabel("Arrivals in 2025 (share of all foreign arrivals); colour = world region")
ax.grid(axis="y", visible=False)
ax.set_title("V2. Top 10 source markets, 2025")
from matplotlib.patches import Patch  # noqa: E402
regs = list(dict.fromkeys(REGION[c] for c in d.index[::-1]))
ax.legend(handles=[Patch(color=REGION_COL[r], label=r) for r in regs], loc="center right",
          bbox_to_anchor=(0.86, 0.35), fontsize=7)
save(fig, "v2_bar_top_markets.png")
V["top10_change_2025_vs_2024"] = {NAME[c]: round(v, 1) for c, v in d.chg.items()}
V["total_change_2025_vs_2024"] = round((yr[2025].sum() / yr[2024].sum() - 1) * 100, 1)

# =========================================================================== V3 histogram
a25 = nat[nat.year == 2025].groupby("country").arrivals.sum()
lv = np.log10(a25[a25 > 0])
fig, ax = plt.subplots(figsize=(7.2, 2.5))
n_, b_, patches = ax.hist(lv, bins=np.arange(0, 7.75, 0.5), color=ACCENT, edgecolor="white", lw=0.8)
for p_, left in zip(patches, b_[:-1]):
    if left >= 5:
        p_.set_facecolor(CAT[1])
ax.set_xticks(range(0, 8))
ax.set_xticklabels(["1", "10", "100", "1k", "10k", "100k", "1M", "10M"])
ax.set_xlabel("Total arrivals from one nationality in 2025 (log scale)")
ax.set_ylabel("Number of nationalities")
ax.grid(axis="x", visible=False)
med = a25.median()
ax.axvline(np.log10(med), color=TEXT, lw=0.8, ls="--")
ax.text(np.log10(med) + 0.08, max(n_) * 0.93, f"median nationality: {med:,.0f} visitors a year", fontsize=7)
big = a25[a25 >= 1e5]
ax.text(5.05, max(n_) * 0.55, f"{len(big)} nationalities with 100k+\n= {big.sum()/a25.sum()*100:.0f}% of all arrivals",
        fontsize=7, color=CAT[1])
ax.set_title(f"V3. Distribution of 2025 arrivals across {int((a25 > 0).sum())} nationalities")
save(fig, "v3_histogram_markets.png")
V["hist"] = {"median": float(med), "n_100k_plus": int(len(big)), "share_100k_plus": round(big.sum() / a25.sum() * 100, 1),
             "n_under_1000": int((a25 < 1000).sum())}

# =========================================================================== V4 box plot
w = tot[(tot.date >= "2023-01-01")]
fig, ax = plt.subplots(figsize=(7.2, 2.6))
data = [w.loc[w.month == m, "arrivals"] for m in range(1, 13)]
bp = ax.boxplot(data, tick_labels=MON, patch_artist=True, widths=0.6, medianprops={"color": TEXT, "lw": 1.2},
                whiskerprops={"color": TEXT2}, capprops={"color": TEXT2},
                flierprops={"marker": "o", "ms": 3, "mfc": CAT[7], "mec": "none"})
meds = [x.median() for x in data]
for b, m in zip(bp["boxes"], meds):
    b.set(facecolor=CAT[1] if m == max(meds) else ("#cce3fd"), edgecolor=ACCENT)
for i, x in enumerate(data):
    ax.scatter(np.full(len(x), i + 1) + np.linspace(-0.12, 0.12, len(x)), x, s=7, color=TEXT2, zorder=3, lw=0)
ax.yaxis.set_major_formatter(lambda x, _: f"{x/1e6:.1f}M")
ax.set_ylabel("National arrivals in the month")
ax.grid(axis="x", visible=False)
ax.set_title("V4. Monthly arrivals by calendar month, Jan 2023 - Sep 2026 (dots = years)")
save(fig, "v4_boxplot_months.png")
V["box_month_medians"] = {MON[i]: int(m) for i, m in enumerate(meds)}

# =========================================================================== V5 scatter / bubble
yy = nat[nat.year.isin([2024, 2025])].pivot_table(index="country", columns="year", values="arrivals", aggfunc="sum")
yy = yy[yy[2024] >= 20000].copy()
yy["g"] = (yy[2025] / yy[2024] - 1) * 100
fig, ax = plt.subplots(figsize=(7.2, 3.3))
for rg, g in yy.groupby(yy.index.map(REGION)):
    ax.scatter(g[2024], g.g, s=12 + 600 * (g[2025] / yy[2025].max()) ** 0.6, color=REGION_COL[rg], alpha=0.8,
               edgecolor="white", lw=0.6, label=rg)
ax.axhline(V["total_change_2025_vs_2024"], color=TEXT2, lw=0.8, ls="--")
ax.text(2.1e5, V["total_change_2025_vs_2024"] + 0.9, f"all markets {V['total_change_2025_vs_2024']:+.1f}%",
        fontsize=7, color=TEXT2, ha="left")
ax.axhline(0, color="#999", lw=0.6)
ax.set_xscale("log")
ax.xaxis.set_major_formatter(human)
ax.set_xlabel("Arrivals in 2024 (log scale) - bubble size = arrivals in 2025")
ax.set_ylabel("Growth 2025 vs 2024 (%)")
lab = yy.sort_values(2025, ascending=False).head(9).index.tolist() + yy.g.nlargest(3).index.tolist() + yy.g.nsmallest(3).index.tolist()
for c in dict.fromkeys(lab):
    ax.annotate(NAME[c], (yy.loc[c, 2024], yy.loc[c, "g"]), xytext=(6, 3), textcoords="offset points", fontsize=6.6)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([], [], marker="o", ls="", ms=6, mfc=REGION_COL[r], mec="white", label=r)
                   for r in REGION_COL if r != "Unknown"], fontsize=6.5, loc="upper right", ncol=2,
          handletextpad=0.2, columnspacing=0.8)
ax.set_title(f"V5. Market size vs growth, {len(yy)} markets with 20k+ arrivals in 2024")
save(fig, "v5_scatter_growth.png")
V["growth_fastest"] = {NAME[c]: round(v, 1) for c, v in yy.g.nlargest(5).items()}
V["growth_slowest"] = {NAME[c]: round(v, 1) for c, v in yy.g.nsmallest(5).items()}
V["n_growth_markets"] = int(len(yy))
V["n_markets_growing"] = int((yy.g > 0).sum())

# =========================================================================== V6 donut
rg = nat[nat.year == 2025].groupby("region").arrivals.sum().drop("Unknown", errors="ignore").sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(5.0, 3.0))
wedges, _ = ax.pie(rg, colors=[REGION_COL[r] for r in rg.index], startangle=90, counterclock=False,
                   wedgeprops={"width": 0.36, "edgecolor": "white", "linewidth": 1.5})
ax.text(0, 0.08, f"{rg.sum()/1e6:.1f}M", ha="center", va="center", fontsize=13, weight="bold")
ax.text(0, -0.17, "arrivals in 2025", ha="center", va="center", fontsize=7.5, color=TEXT2)
ax.legend(wedges, [f"{r}  {v/rg.sum()*100:.1f}%" for r, v in rg.items()], loc="center left",
          bbox_to_anchor=(1.0, 0.5), fontsize=7.5)
ax.set_title("V6. Share of foreign arrivals by world region, 2025")
save(fig, "v6_donut_regions.png")
V["region_share_2025"] = {r: round(v / rg.sum() * 100, 1) for r, v in rg.items()}

# =========================================================================== V7 stacked area
pv = spend.pivot_table(index="year", columns="product_short", values="visitor_spend_rm_mn").fillna(0) / 1000
order = list(PRODUCT_COL)
pv = pv[order]
fig, ax = plt.subplots(figsize=(7.2, 3.0))
ax.stackplot(pv.index, pv.T.values, colors=[PRODUCT_COL[c] for c in order], labels=order, edgecolor="white", lw=0.4)
for x, lbl, y in [(2003, "SARS\n2003", 27), (2020, "COVID-19\nclosure", 22), (2022, "2022\n(preliminary)", 38)]:
    ax.annotate(lbl, (x, pv.loc[x].sum()), xytext=(x - (1.6 if x == 2022 else 0), y + 14), ha="center", fontsize=6.8,
                arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.6))
ax.set_xlim(2000, 2022)
ax.set_xticks(range(2000, 2023, 2))
ax.set_ylim(0, 100)
ax.set_ylabel("Inbound visitor spending (RM billion)")
ax.legend(loc="upper left", fontsize=6.6, ncol=2)
ax.grid(axis="x", visible=False)
ax.set_title("V7. What inbound visitors spend on, 2000-2022 (RM billion, current prices)")
save(fig, "v7_area_spending.png")
sh = spend.pivot_table(index="year", columns="product_short", values="share_of_year_pct")
V["spend_share_2019"] = sh.loc[2019].round(1).sort_values(ascending=False).to_dict()
V["spend_share_2022"] = sh.loc[2022].round(1).sort_values(ascending=False).to_dict()
V["spend_total"] = {int(y): round(v / 1000, 1) for y, v in annual.set_index("year").visitor_spend_rm_mn.items()}
V["spend_cagr_2000_2019"] = round(((annual.set_index("year").loc[2019, "visitor_spend_rm_mn"] /
                                    annual.set_index("year").loc[2000, "visitor_spend_rm_mn"]) ** (1 / 19) - 1) * 100, 1)
V["spend_2022_vs_2019_pct"] = round((annual.set_index("year").loc[2022, "visitor_spend_rm_mn"] /
                                     annual.set_index("year").loc[2019, "visitor_spend_rm_mn"] - 1) * 100, 1)

# =========================================================================== V8 tourists & receipts panels
e = annual.dropna(subset=["tourists"])
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.5))
xl = [f"{y}\n{t/1e6:.1f}M" for y, t in zip(e.year, e.tourists)]
bars = a1.bar(xl, e.receipts_rm_bn, color=ACCENT, width=0.65)
for b, v in zip(bars, e.receipts_rm_bn):
    a1.text(b.get_x() + b.get_width() / 2, v + 2, f"RM{v:.1f}bn", ha="center", fontsize=6.8)
a1.set_xlabel("Year / tourist arrivals", fontsize=7)
a1.set_ylim(0, 100)
a1.set_ylabel("Tourism receipts (RM billion)")
a1.grid(axis="x", visible=False)
a1.set_title("(a) Receipts and tourist arrivals")
a2.plot(e.year.astype(str), e.receipts_per_tourist_rm, color=CAT[1], lw=2, marker="o", ms=5)
for x, v in zip(e.year.astype(str), e.receipts_per_tourist_rm):
    below = x in ("2015", "2020")
    a2.text(x, v - 95 if below else v + 40, f"RM{v:,.0f}", ha="center", fontsize=6.8)
a2.set_ylim(2400, 3500)
a2.set_ylabel("Receipts per tourist (RM)")
a2.grid(axis="x", visible=False)
a2.set_title("(b) Average spending per tourist")
fig.suptitle("V8. Tourism receipts and spending per tourist, 2015-2020", x=0.01, ha="left", fontsize=9.5, weight="bold")
fig.tight_layout(w_pad=2)
save(fig, "v8_receipts_per_tourist.png")
V["receipts_per_tourist"] = {int(y): round(v, 0) for y, v in zip(e.year, e.receipts_per_tourist_rm)}

# =========================================================================== V9 calendar heatmap
cal = tot.pivot_table(index="year", columns="month", values="arrivals")
fig, ax = plt.subplots(figsize=(7.2, 2.6))
im = ax.imshow(cal.values / 1e6, cmap=BLUE_SEQ, aspect="auto", vmin=0, vmax=4.1)
ax.set_xticks(range(12))
ax.set_xticklabels(MON)
ax.set_yticks(range(len(cal)))
ax.set_yticklabels(cal.index)
ax.grid(False)
for s_ in ax.spines.values():
    s_.set_visible(False)
for i in range(cal.shape[0]):
    for k in range(12):
        v = cal.values[i, k]
        if not np.isnan(v):
            ax.text(k, i, f"{v/1e6:.2f}" if v >= 1e5 else f"{v/1e3:.0f}k", ha="center", va="center", fontsize=6.6,
                    color="white" if v > 2.3e6 else TEXT)
cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
cb.set_label("Arrivals (million)", fontsize=7, color=TEXT2)
cb.outline.set_visible(False)
ax.set_title("V9. Calendar heatmap of monthly arrivals (million)")
save(fig, "v9_heatmap_calendar.png")

# =========================================================================== V10 gateway heatmap
top10 = a25.nlargest(10).index
states = soe[soe.year == 2025].groupby("soe").arrivals.sum().nlargest(9).index.tolist()
h = soe[(soe.year == 2025) & soe.country.isin(top10)].pivot_table(index="country", columns="soe", values="arrivals",
                                                                   aggfunc="sum").fillna(0)
hp = h.div(h.sum(axis=1), axis=0) * 100
hp["Other"] = 100 - hp[states].sum(axis=1)
hp = hp.loc[top10, states + ["Other"]]
fig, ax = plt.subplots(figsize=(7.2, 3.0))
im = ax.imshow(hp.values, cmap=BLUE_SEQ, vmin=0, vmax=100, aspect="auto")
ax.set_xticks(range(hp.shape[1]))
ax.set_xticklabels(hp.columns, rotation=30, ha="right")
ax.set_yticks(range(len(top10)))
ax.set_yticklabels([NAME[c] for c in top10])
ax.grid(False)
for s_ in ax.spines.values():
    s_.set_visible(False)
for i in range(hp.shape[0]):
    for k in range(hp.shape[1]):
        v = hp.values[i, k]
        if v >= 0.5:
            ax.text(k, i, f"{v:.0f}", ha="center", va="center", fontsize=6.8, color="white" if v > 55 else TEXT)
cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
cb.set_label("% of the market's 2025 arrivals", fontsize=7, color=TEXT2)
cb.outline.set_visible(False)
ax.set_title("V10. Where each top market enters Malaysia, 2025 (% of the market's arrivals)")
save(fig, "v10_heatmap_gateways.png")
V["gateway_pct_2025"] = {NAME[c]: {k: round(v, 1) for k, v in hp.loc[c].items() if v >= 3} for c in top10}

(PROC / "visualisation_stats.json").write_text(json.dumps(V, indent=2, default=float))
print(json.dumps(V, indent=1, default=float))
