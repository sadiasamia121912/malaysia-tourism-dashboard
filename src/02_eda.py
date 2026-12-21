"""
02_eda.py  -  Stage (c) Exploratory Data Analysis
=================================================
Techniques: descriptive statistics, frequency analysis, histograms, box plots, scatter plots,
correlation analysis (Pearson + Spearman) and distribution analysis (skewness, kurtosis,
log transform, Q-Q plot, Shapiro-Wilk).

Input : data/processed/*.csv           (from 01_preprocess.py)
Output: figures/eda_*.png, data/processed/eda_*.csv, data/processed/eda_stats.json

Run:  python src/02_eda.py
"""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats as ss

from common import (ACCENT, CAT, DIVERGE, OTHER, PROC, REGION_COL, TEXT, TEXT2, human, save)

nat = pd.read_csv(PROC / "arrivals_nationality_clean.csv", parse_dates=["date"])
soe = pd.read_csv(PROC / "arrivals_state_clean.csv", parse_dates=["date"])
tot = pd.read_csv(PROC / "arrivals_total_monthly.csv", parse_dates=["date"])
spend = pd.read_csv(PROC / "spending_by_product_clean.csv")
annual = pd.read_csv(PROC / "spending_annual.csv")
NAME = dict(zip(nat.country, nat.country_name))
S = {}  # everything quoted in the report


def describe(x, label):
    x = pd.Series(x, dtype=float).dropna()
    q1, q3 = x.quantile([.25, .75])
    return {"variable": label, "n": int(x.size), "mean": x.mean(), "median": x.median(), "std": x.std(),
            "min": x.min(), "q1": q1, "q3": q3, "max": x.max(), "iqr": q3 - q1,
            "cv_pct": x.std() / x.mean() * 100 if x.mean() else np.nan,
            "skewness": ss.skew(x), "kurtosis": ss.kurtosis(x)}


# =================================================================== 1. DESCRIPTIVE STATISTICS
cells25 = nat[nat.year == 2025]
ann25 = cells25.groupby("country").arrivals.sum()
state_month = soe.groupby(["date", "soe"]).arrivals.sum().reset_index()
desc = [
    describe(tot.arrivals, "National monthly arrivals, Jan 2020 - Sep 2026"),
    describe(tot.loc[tot.date >= "2023-12-01", "arrivals"], "National monthly arrivals, visa-free era (Dec 2023 - Sep 2026)"),
    describe(tot.loc[tot.phase == "2 Border closure", "arrivals"], "National monthly arrivals, border closure (Mar 2020 - Mar 2022)"),
    describe(cells25.arrivals, "Arrivals per nationality per month, 2025"),
    describe(ann25, "Annual arrivals per nationality, 2025"),
    describe(state_month.loc[state_month.date.dt.year == 2025, "arrivals"], "Arrivals per state of entry per month, 2025"),
    describe(tot.female_share_pct, "Female share of monthly arrivals (%)"),
    describe(annual.loc[annual.year <= 2019, "visitor_spend_rm_mn"], "Annual inbound visitor spending 2000-2019 (RM mn)"),
    describe(annual.receipts_per_tourist_rm, "Receipts per tourist 2015-2020 (RM)"),
]
desc = pd.DataFrame(desc)
desc.to_csv(PROC / "eda_descriptive.csv", index=False)
S["descriptive"] = desc.round(2).to_dict(orient="records")

S["annual_arrivals"] = {int(k): int(v) for k, v in tot.groupby("year").arrivals.sum().items()}
S["peak_month"] = [tot.loc[tot.arrivals.idxmax(), "date"].strftime("%b %Y"), int(tot.arrivals.max())]
S["low_month"] = [tot.loc[tot.arrivals.idxmin(), "date"].strftime("%b %Y"), int(tot.arrivals.min())]
S["jan2020"] = int(tot.arrivals.iloc[0])
first_above = tot.loc[(tot.date > "2020-03-01") & (tot.arrivals >= tot.arrivals.iloc[0]), "date"]
S["first_month_above_jan2020"] = first_above.iloc[0].strftime("%b %Y") if len(first_above) else None
S["ytd_2026_vs_2025_pct"] = round((tot.loc[tot.year == 2026, "arrivals"].sum() /
                                   tot.loc[(tot.year == 2025) & (tot.month <= 9), "arrivals"].sum() - 1) * 100, 1)

# =================================================================== 2. FREQUENCY ANALYSIS
bins = [-1, 0, 99, 999, 9999, 99999, np.inf]
labels = ["0", "1-99", "100-999", "1k-9.9k", "10k-99.9k", "100k+"]
freq_size = pd.cut(cells25.arrivals, bins=bins, labels=labels).value_counts().reindex(labels)
freq_size = pd.DataFrame({"size_class": labels, "nationality_months": freq_size.values,
                          "pct": (freq_size.values / freq_size.sum() * 100).round(1)})
freq_size.to_csv(PROC / "eda_frequency_size_class.csv", index=False)
reg = cells25.groupby("region").agg(nationalities=("country", "nunique"), arrivals=("arrivals", "sum"))
reg["arrivals_pct"] = (reg.arrivals / reg.arrivals.sum() * 100).round(1)
reg = reg.sort_values("arrivals", ascending=False)
reg.to_csv(PROC / "eda_frequency_region.csv")
st25 = soe[soe.year == 2025].groupby("soe").arrivals.sum().sort_values(ascending=False)
st_freq = pd.DataFrame({"arrivals": st25, "pct": (st25 / st25.sum() * 100).round(1)})
st_freq["cum_pct"] = st_freq.pct.cumsum().round(1)
st_freq.to_csv(PROC / "eda_frequency_state.csv")
S["freq_size_class_2025"] = freq_size.to_dict(orient="records")
S["freq_region_2025"] = reg.reset_index().to_dict(orient="records")
S["freq_state_2025"] = st_freq.reset_index().to_dict(orient="records")
top = ann25.sort_values(ascending=False)
S["top10_markets_2025"] = {NAME[c]: int(v) for c, v in top.head(10).items()}
S["top1_share_2025"] = round(top.iloc[0] / top.sum() * 100, 1)
S["top5_share_2025"] = round(top.head(5).sum() / top.sum() * 100, 1)
S["top10_share_2025"] = round(top.head(10).sum() / top.sum() * 100, 1)
S["markets_for_90pct"] = int((top.cumsum() / top.sum() < 0.9).sum() + 1)
S["hhi_markets_2025"] = int(round(((top / top.sum()) ** 2).sum() * 10000))

fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.4), gridspec_kw={"width_ratios": [1, 1.25]})
a1.bar(freq_size.size_class, freq_size.nationality_months, color=ACCENT, width=0.7)
for i, (v, p) in enumerate(zip(freq_size.nationality_months, freq_size.pct)):
    a1.text(i, v + 8, f"{v}\n({p:.0f}%)", ha="center", fontsize=6.8, color=TEXT)
a1.set_ylim(0, freq_size.nationality_months.max() * 1.28)
a1.set_title("(a) Nationality-months by size class, 2025")
a1.tick_params(axis="x", labelsize=6.6, rotation=25)
a1.set_xlabel("Arrivals from one nationality in one month")
a1.set_ylabel("Frequency")
a1.grid(axis="x", visible=False)
r2 = reg.drop("Unknown", errors="ignore").sort_values("arrivals")
a2.barh(r2.index, r2.arrivals, color=[REGION_COL[r] for r in r2.index], height=0.65)
for i, (v, n, p) in enumerate(zip(r2.arrivals, r2.nationalities, r2.arrivals_pct)):
    a2.text(v + 4e5, i, f"{p:.1f}%  ({n} nationalities)", va="center", fontsize=6.8)
a2.set_xlim(0, r2.arrivals.max() * 1.55)
a2.xaxis.set_major_formatter(human)
a2.set_title("(b) Arrivals by world region, 2025")
a2.set_xlabel("Arrivals")
a2.grid(axis="y", visible=False)
fig.tight_layout(w_pad=2)
save(fig, "eda1_frequency.png")

# =================================================================== 3. HISTOGRAMS + DISTRIBUTION ANALYSIS
pos = cells25.loc[cells25.arrivals > 0, "arrivals"].astype(float)
logv = np.log10(pos)
sw_stat, sw_p = ss.shapiro(logv.sample(min(len(logv), 2000), random_state=1))
S["distribution"] = {"raw_skew": round(float(ss.skew(pos)), 2), "raw_kurtosis": round(float(ss.kurtosis(pos)), 1),
                     "log_skew": round(float(ss.skew(logv)), 2), "log_kurtosis": round(float(ss.kurtosis(logv)), 2),
                     "shapiro_W_log": round(float(sw_stat), 3), "shapiro_p_log": float(sw_p),
                     "zero_cells_2025": int((cells25.arrivals == 0).sum()), "median_cell_2025": float(cells25.arrivals.median()),
                     "mean_cell_2025": round(float(cells25.arrivals.mean()), 0)}
fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.25), gridspec_kw={"width_ratios": [1, 1, 0.8]})
axs[0].hist(pos, bins=40, color=ACCENT, edgecolor="white", lw=0.5)
axs[0].set_yscale("log")
axs[0].xaxis.set_major_formatter(human)
axs[0].set_title("(a) Raw counts")
axs[0].set_xlabel("Arrivals per nationality-month")
axs[0].set_ylabel("Frequency (log scale)")
axs[0].text(0.95, 0.92, f"skew = {S['distribution']['raw_skew']}", transform=axs[0].transAxes, ha="right", fontsize=7)
axs[1].hist(logv, bins=np.arange(0, 6.75, 0.25), color=ACCENT, edgecolor="white", lw=0.5)
axs[1].set_xticks(range(7))
axs[1].set_xticklabels(["1", "10", "100", "1k", "10k", "100k", "1M"])
axs[1].axvline(logv.median(), color=TEXT, lw=0.8, ls="--")
axs[1].annotate(f"median of\nnon-zero cells\n{10**logv.median():,.0f}", xy=(logv.median(), axs[1].get_ylim()[1] * 0.80),
                xytext=(4.1, axs[1].get_ylim()[1] * 0.62), fontsize=6.8,
                arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.6))
axs[1].set_title("(b) log10 transformed")
axs[1].set_xlabel("Arrivals (log scale)")
axs[1].text(0.97, 0.92, f"skew = {S['distribution']['log_skew']}", transform=axs[1].transAxes, ha="right", fontsize=7)
(osm, osr), (slope, icpt, _) = ss.probplot(logv, dist="norm")
axs[2].scatter(osm, osr, s=3, color=ACCENT, alpha=0.5, lw=0)
axs[2].plot(osm, slope * np.array(osm) + icpt, color=CAT[1], lw=1)
axs[2].set_title("(c) Q-Q plot of log10")
axs[2].set_xlabel("Theoretical normal quantile")
axs[2].set_ylabel("Observed log10 arrivals")
fig.tight_layout(w_pad=1.5)
save(fig, "eda2_histograms.png")

# =================================================================== 4. BOX PLOTS
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.6), gridspec_kw={"width_ratios": [1, 1.35]})
years = sorted(tot.year.unique())
data = [tot.loc[tot.year == y, "arrivals"] for y in years]
bp = a1.boxplot(data, tick_labels=[str(y) if y < 2026 else "2026*" for y in years], patch_artist=True, widths=0.6,
                medianprops={"color": TEXT, "lw": 1}, flierprops={"marker": "o", "ms": 3, "mfc": CAT[7], "mec": "none"},
                whiskerprops={"color": TEXT2}, capprops={"color": TEXT2})
for b in bp["boxes"]:
    b.set(facecolor="#cce3fd", edgecolor=ACCENT)
a1.yaxis.set_major_formatter(human)
a1.set_title("(a) National monthly arrivals by year")
a1.set_ylabel("Arrivals per month")
a1.grid(axis="x", visible=False)
sm = state_month[state_month.date >= "2024-01-01"]
order = sm.groupby("soe").arrivals.median().sort_values(ascending=False).index
data = [np.log10(sm.loc[sm.soe == s_, "arrivals"] + 1) for s_ in order]
bp = a2.boxplot(data, tick_labels=[s_.replace("Negeri Sembilan", "N. Sembilan").replace("Pulau Pinang", "P. Pinang")
                                   for s_ in order], patch_artist=True, widths=0.6,
                medianprops={"color": TEXT, "lw": 1}, flierprops={"marker": "o", "ms": 3, "mfc": CAT[7], "mec": "none"},
                whiskerprops={"color": TEXT2}, capprops={"color": TEXT2})
for b in bp["boxes"]:
    b.set(facecolor="#cce3fd", edgecolor=ACCENT)
a2.set_yticks(range(1, 8))
a2.set_yticklabels(["10", "100", "1k", "10k", "100k", "1M", "10M"])
a2.tick_params(axis="x", rotation=55, labelsize=6.8)
a2.set_title("(b) Monthly arrivals by state of entry, Jan 2024 - Sep 2026")
a2.set_ylabel("Arrivals per month (log scale)")
a2.grid(axis="x", visible=False)
fig.tight_layout(w_pad=2)
save(fig, "eda3_boxplots.png")
S["state_median_monthly_2024_26"] = {s_: int(sm.loc[sm.soe == s_, "arrivals"].median()) for s_ in order}
S["box_by_year"] = {int(y): {"median": int(tot.loc[tot.year == y, "arrivals"].median()),
                             "iqr": int(tot.loc[tot.year == y, "arrivals"].quantile(.75) - tot.loc[tot.year == y, "arrivals"].quantile(.25))}
                    for y in years}

# =================================================================== 5. SCATTER PLOTS
jan = nat[nat.month == 1].pivot_table(index="country", columns="year", values="arrivals")
j = jan[(jan[2020] >= 1000) & (jan[2026] >= 1000)].copy()
j["region"] = j.index.map(dict(zip(nat.country, nat.region)))
j["ratio"] = j[2026] / j[2020]
r_p, p_p = ss.pearsonr(np.log10(j[2020]), np.log10(j[2026]))
S["scatter_jan"] = {"n_markets": int(len(j)), "pearson_log": round(float(r_p), 3), "p": float(p_p),
                    "above_line": int((j.ratio > 1).sum()),
                    "biggest_gain": {NAME[c]: round(v, 2) for c, v in j.ratio.nlargest(5).items()},
                    "biggest_loss": {NAME[c]: round(v, 2) for c, v in j.ratio.nsmallest(5).items()}}
yr = annual.dropna(subset=["tourists"])
r_t, p_t = ss.pearsonr(yr.tourists, yr.receipts_rm_bn)
yr19 = yr[yr.year <= 2019]
r_t19, p_t19 = ss.pearsonr(yr19.tourists, yr19.receipts_rm_bn)
S["scatter_receipts"] = {"pearson_2015_2020": round(float(r_t), 3), "p": round(float(p_t), 4),
                         "pearson_2015_2019": round(float(r_t19), 3), "p_2015_2019": round(float(p_t19), 3)}

fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw={"width_ratios": [1.3, 1]})
for rg, g in j.groupby("region"):
    a1.scatter(g[2020], g[2026], s=14, color=REGION_COL.get(rg, OTHER), alpha=0.85, lw=0.3, edgecolor="white", label=rg)
lim = [800, 3e6]
a1.plot(lim, lim, color=TEXT2, lw=0.8, ls="--")
a1.text(0.97, 0.04, "dashed line = no change", transform=a1.transAxes, fontsize=6.8, color=TEXT2, ha="right")
a1.set_xscale("log")
a1.set_yscale("log")
a1.set_xlim(lim)
a1.set_ylim(lim)
a1.xaxis.set_major_formatter(human)
a1.yaxis.set_major_formatter(human)
OFF = {"SGP": (-40, 6), "CHN": (-26, 8), "IDN": (8, -10), "IND": (12, -2), "THA": (-40, 6), "BRN": (-34, 8),
       "KOR": (8, -8), "AUS": (-36, 8), "JPN": (8, -10)}
for c, off in OFF.items():
    if c in j.index:
        a1.annotate(NAME[c], (j.loc[c, 2020], j.loc[c, 2026]), xytext=off, textcoords="offset points", fontsize=6.5,
                    arrowprops=dict(arrowstyle="-", lw=0.4, color=TEXT2, shrinkA=0, shrinkB=2))
a1.set_xlabel("Arrivals in January 2020 (log)")
a1.set_ylabel("Arrivals in January 2026 (log)")
a1.set_title(f"(a) Markets, Jan 2020 vs Jan 2026 (r = {r_p:.2f}, n = {len(j)})")
a1.legend(fontsize=6, loc="upper left", handletextpad=0.2, markerscale=1.2)
a2.scatter(yr.tourists / 1e6, yr.receipts_rm_bn, s=28, color=ACCENT, edgecolor="white", lw=0.5, zorder=3)
YOFF = {2015: (8, -3), 2016: (10, 2), 2017: (10, -12), 2018: (-26, -2), 2019: (-8, 9), 2020: (8, -3)}
for t, rcp, y in zip(yr.tourists / 1e6, yr.receipts_rm_bn, yr.year):
    a2.annotate(str(y), (t, rcp), xytext=YOFF.get(y, (4, -3)), textcoords="offset points", fontsize=6.8,
                arrowprops=dict(arrowstyle="-", lw=0.4, color=TEXT2, shrinkA=0, shrinkB=2))
a2.set_xlabel("Tourist arrivals (million)")
a2.set_ylabel("Tourism receipts (RM billion)")
a2.set_title(f"(b) Tourists vs receipts, 2015-2020 (r = {r_t:.2f})")
a2.set_xlim(0, 30)
a2.set_ylim(0, 100)
fig.tight_layout(w_pad=2)
save(fig, "eda4_scatter.png")

# =================================================================== 6. CORRELATION ANALYSIS
top8 = ann25.nlargest(8).index.tolist()
w = nat[(nat.date >= "2023-01-01") & nat.country.isin(top8)].pivot_table(index="date", columns="country", values="arrivals")
w = w[top8]
w.columns = [NAME[c] for c in top8]
w["National total"] = tot.set_index("date").loc[w.index, "arrivals"]
pear = w.corr(method="pearson")
spear = w.corr(method="spearman")
pear.round(3).to_csv(PROC / "eda_correlation_pearson.csv")
spear.round(3).to_csv(PROC / "eda_correlation_spearman.csv")
pairs = pear.where(np.triu(np.ones(pear.shape, bool), 1)).stack().dropna()
pairs = pairs[[("National total" not in a + b) for a, b in pairs.index]].sort_values()
S["corr_markets"] = {"window": "Jan 2023 - Sep 2026 (45 months)",
                     "strongest": {f"{a} ~ {b}": round(v, 2) for (a, b), v in pairs.tail(4).items()},
                     "weakest": {f"{a} ~ {b}": round(v, 2) for (a, b), v in pairs.head(4).items()},
                     "with_total": pear["National total"].drop("National total").round(2).to_dict()}
# spending by product: correlation of year-on-year growth rates (2001-2019, trend removed)
sp = spend[spend.year <= 2019].pivot_table(index="year", columns="product_short", values="visitor_spend_rm_mn")
sp = sp.drop(columns=["Automotive fuel"])
g = sp.pct_change().dropna().corr()
S["corr_spending_growth_mean"] = round(float(g.where(np.triu(np.ones(g.shape, bool), 1)).stack().dropna().mean()), 2)
# female share vs market size (Spearman, 2025, markets >= 50k)
f = cells25.groupby("country")[["arrivals", "arrivals_male", "arrivals_female"]].sum()
f = f[f.arrivals >= 50000]
fs = f.arrivals_female / (f.arrivals_male + f.arrivals_female) * 100
rho, prho = ss.spearmanr(f.arrivals, fs)
S["spearman_size_vs_female_share"] = {"rho": round(float(rho), 2), "p": round(float(prho), 3), "n": int(len(f))}

fig, ax = plt.subplots(figsize=(5.4, 3.6))
im = ax.imshow(pear.values, cmap=DIVERGE.reversed(), vmin=-1, vmax=1)
ax.set_xticks(range(len(pear)))
ax.set_xticklabels(pear.columns, rotation=40, ha="right")
ax.set_yticks(range(len(pear)))
ax.set_yticklabels(pear.index)
ax.grid(False)
for s_ in ax.spines.values():
    s_.set_visible(False)
for i in range(len(pear)):
    for k in range(len(pear)):
        v = pear.values[i, k]
        ax.text(k, i, f"{v:.2f}", ha="center", va="center", fontsize=6.6, color="white" if abs(v) > 0.7 else TEXT)
cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
cb.set_label("Pearson r", fontsize=7, color=TEXT2)
cb.outline.set_visible(False)
ax.set_title("Correlation of monthly arrivals, top 8 markets, Jan 2023 - Sep 2026")
save(fig, "eda5_correlation.png")

(PROC / "eda_stats.json").write_text(json.dumps(S, indent=2, default=float))
print(json.dumps(S, indent=1, default=float)[:6000])
print(desc.round(1).to_string())
