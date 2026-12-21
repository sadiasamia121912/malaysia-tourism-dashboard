"""
report_content.py - text, tables and figure list of the project report.
Numbers are read from data/processed/*.json|csv (produced by scripts 01-06) so the report always
matches the data. Inline markup: **bold**, *italic*.
Blocks: ("h1", text) ("h2", text) ("p", text) ("bullets", [..]) ("numbered", [..])
        ("fig", file, caption, width_cm) ("table", caption, rows, col_widths_cm, note)
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
L = json.loads((PROC / "preprocessing_log.json").read_text())
S = json.loads((PROC / "eda_stats.json").read_text())
V = json.loads((PROC / "visualisation_stats.json").read_text())
DQ = pd.read_csv(PROC / "data_quality_report.csv")
DESC = pd.read_csv(PROC / "eda_descriptive.csv")
TEST = pd.read_csv(PROC / "dashboard_test_results.csv")
ANN = pd.read_csv(PROC / "spending_annual.csv").set_index("year")


def n0(x):
    return f"{x:,.0f}"


def m2(x):
    return f"{x / 1e6:.2f}M"


AA = {int(k): v for k, v in S["annual_arrivals"].items()}
DIST = S["distribution"]
SC = S["scatter_jan"]
CM = S["corr_markets"]
GW = V["gateway_pct_2025"]
FR = {r["soe"]: r for r in S["freq_state_2025"]}
SZ = {r["size_class"]: r for r in S["freq_size_class_2025"]}
RG = {r["region"]: r for r in S["freq_region_2025"]}
SP19, SP22 = V["spend_share_2019"], V["spend_share_2022"]
RPT = {int(k): v for k, v in V["receipts_per_tourist"].items()}
TESTS = TEST[TEST.result.isin(["PASS", "FAIL"])]
N_PASS = int((TESTS.result == "PASS").sum())

TITLE = ("Design and Development of an Interactive Data Visualisation Dashboard for Data-Driven Decision Making: "
         "Malaysia's Inbound Tourism Arrivals, Gateways and Spending")
SHORT_TITLE = "Malaysia inbound tourism dashboard"

MEMBERS = [("Sadia Afrin Samia", "AIU24102090"), ("Mahian Ibne Ferdous", "AIU24102056"),
           ("Khandakar Jahanjeb Faheem", "AIU24102353")]
UNIVERSITY = "Albukhary International University, Malaysia"
DASHBOARD_URL = "https://sadiasamia121912.github.io/malaysia-tourism-dashboard/"
DATASET_LINKS = [
    ("A", "Monthly arrivals by nationality & sex", "https://data.gov.my/data-catalogue/arrivals"),
    ("B", "Monthly arrivals by state of entry, nationality & sex", "https://data.gov.my/data-catalogue/arrivals_soe"),
    ("C", "Inbound tourism expenditure of visitors by products", "https://archive.data.gov.my/data/dataset/inbound-tourism-expenditure-of-visitors-by-products-rm-million"),
    ("D", "Inbound tourism expenditure of tourists by products", "https://archive.data.gov.my/data/dataset/inbound-tourism-expenditure-of-tourist-by-products"),
    ("E", "Malaysia tourist arrivals and receipts", "https://archive.data.gov.my/data/dataset/malaysia-tourist-arrival-and-reciepts"),
]

COVER = [("Project", "Group (1-4) members"), ("Course:", "Information Visualisation"), ("Course Code:", "CCS3133"),
         ("Total Marks:", "100 marks (20%)"), ("Student Id:", ";  ".join(i for _, i in MEMBERS)),
         ("Student Name:", ";  ".join(n for n, _ in MEMBERS)),
         ("Submission:", "Date: 22 Dec 2026, Time: 11.59pm")]

DELIVERABLES = [
    ["Deliverable", "Location in the submission folder"],
    ["Live dashboard (deployed online)", DASHBOARD_URL],
    ["Dataset links (online sources)", "Section 3.1 (files A-E of Table 3)"],
    ["Raw datasets (5 files, public)", "data/raw/ (+ data/reference/ ISO country codes)"],
    ["Cleaned data, data-quality report, EDA tables", "data/processed/"],
    ["Source code (Python + dashboard template)", "src/ (run_all.py runs everything)"],
    ["EDA figures and 10 visualisations", "figures/ (eda1-eda5 and v1-v10 PNG files)"],
    ["Interactive dashboard (offline copy, one file)", "dashboard/Malaysia_Tourism_Dashboard.html"],
    ["Dashboard screenshots", "figures/dash_*.png"],
    ["This report", "report/CCS3133_Project_Report.docx and .pdf"],
]

# ============================================================================== BODY
BODY = []
B = BODY.append

# ------------------------------------------------------------------ 1 Introduction
B(("h1", "1. Introduction"))
B(("p", "Tourism earns Malaysia more foreign exchange than almost any other sector. In 2019, the last year before "
        f"COVID-19, inbound visitors spent RM{ANN.loc[2019, 'visitor_spend_rm_mn'] / 1000:.1f} billion. In the years "
        "that followed, the sector went from a full border closure in March 2020 to record arrivals in December 2025, "
        "and the decisions made along the way were big ones that had to be made quickly: when to reopen, which "
        "nationalities should get visa-free entry (China and India received it on 1 December 2023), where to promote "
        "the *Visit Malaysia 2026* campaign, and which border gateways need more capacity. Public data that could "
        "support these decisions does exist. The problem is that it is spread over several portals, comes in "
        "inconsistent formats and is far too large to read as tables (one file alone has "
        f"{n0(L['raw_shapes']['B_arrivals_state_of_entry'][0])} rows)."))
B(("p", "In this project we take real, public tourism data, clean and check it, explore it with exploratory data "
        "analysis (EDA), and build an **interactive dashboard** that a planner can use to answer specific questions in "
        "a few clicks. Our topic area is **Tourism: tourist arrivals and spending**. We look at it from four angles: "
        "where visitors come from (source markets), where they enter the country (states of entry), when they come "
        "(seasonality), and what they spend their money on."))
B(("h2", "1.1 Objectives"))
B(("numbered", [
    "To select real-world tourism datasets with enough records and variables, and to document their source, size, variables, data types and measurement levels.",
    "To assess and improve data quality by dealing with missing values, duplicates, incorrect values, inconsistent formats, outliers and invalid observations.",
    "To carry out EDA (descriptive statistics, frequency analysis, histograms, box plots, scatter plots, correlation and distribution analysis) and identify the important patterns and relationships.",
    "To develop at least six meaningful visualisations and explain why each chart type was chosen.",
    "To develop an interactive dashboard with at least five visualisations, two filters, clear titles, labels and legends, a sensible layout and easy navigation.",
    "To evaluate how well the dashboard works and interpret the main findings for decision-making.",
]))
B(("h2", "1.2 Decision questions the dashboard must answer"))
B(("p", "We started from the decisions rather than from the data. Table 1 lists the six questions the dashboard was "
        "built to answer, who would typically ask them, and which page answers each one."))
B(("table", "Table 1: Decision questions, users and the dashboard page that answers them",
   [["#", "Decision question", "Typical user", "Page"],
    ["Q1", "How far has inbound tourism recovered, and is it still growing?", "Ministry / Tourism Malaysia", "1 Overview"],
    ["Q2", "Which source markets matter most, and which are growing or shrinking?", "Promotion board", "1, 2"],
    ["Q3", "Through which states do visitors from each market enter (where to invest at gateways)?", "State governments, airports", "2 Markets & Gateways"],
    ["Q4", "Which months are peak and off-peak (when to run campaigns, plan staff)?", "Operators, campaign planners", "3 Seasonality"],
    ["Q5", "What do visitors spend on, and has spending recovered to pre-pandemic levels?", "Policy makers, industry", "4 Spending"],
    ["Q6", "Did the visa-free policy for China and India change arrivals?", "Policy makers", "1, 2"]],
   [0.9, 8.2, 4.0, 2.8]))
B(("h2", "1.3 Scope"))
B(("p", f"The arrivals data are monthly, from January 2020 to September 2026, and cover {L['nationalities']} nationalities "
        f"and {len(L['states_of_entry'])} states of entry. The spending data are annual, from 2000 to 2022, and are split "
        "into eight tourism products using the UN Tourism Satellite Account classification. We also use Tourism "
        "Malaysia's tourist and receipt figures for 2015 to 2020. Domestic tourism and forecasting are outside our scope."))

# ------------------------------------------------------------------ 2 Tool
B(("h1", "2. Visualisation Tools and Why They Were Selected"))
B(("p", "We used two tools, each for a different job. **Python** handles the pre-processing, the EDA and the figures in "
        "this report, with pandas for the data, SciPy for the statistics and matplotlib for the static charts (McKinney, "
        "2010; Hunter, 2007; Virtanen et al., 2020). Because every step is a script, anyone can rerun it and check exactly "
        "what we did. The interactive dashboard is drawn with **Plotly.js**, the open-source JavaScript library that also "
        "sits underneath Plotly Dash. We embedded the cleaned data and the Plotly.js library in a **single HTML file**, so "
        "the dashboard opens in any browser without installing anything, running a server or paying for a licence. "
        "Table 2 compares this choice with the other options listed in the question paper."))
B(("table", "Table 2: Comparison of candidate visualisation technologies for this project",
   [["Tool", "Strengths", "Limitation for this project", "Decision"],
    ["R Shiny / Flexdashboard", "Strong statistics, reactive filters", "Needs an R server (shinyapps.io or local R) to run", "Not chosen"],
    ["Python Streamlit / Dash", "Python-native, quick to build", "Needs a running Python server; the marker must install packages", "Not chosen (Dash's engine, Plotly.js, is used directly)"],
    ["D3.js", "Unlimited flexibility", "Every chart, axis and legend coded by hand; long development time", "Not chosen"],
    ["Datawrapper / Google Charts", "Easy, attractive single charts", "Limited cross-filtering between charts; online account / internet needed", "Not chosen"],
    ["**Python + Plotly.js (chosen)**", "Scripted cleaning and EDA; 40+ interactive chart types (sankey, heatmap, box, bubble); hover, zoom, click events for cross-filtering", "Large file (about 6 MB) because data and library are embedded", "**Chosen** - offline, free, reproducible, fully interactive"]],
   [3.3, 4.6, 4.6, 3.4]))

# ------------------------------------------------------------------ 3 Stage a
B(("h1", "3. Stage (a): Dataset Selection"))
B(("p", "We combined five public files (Table 3). Files A and B are the core arrivals data. They come from the "
        "Immigration Department of Malaysia, which publishes them every month on the government open-data portal under "
        "a CC BY 4.0 licence (Immigration Department of Malaysia, 2026a, 2026b). Files C and D are from the Department of "
        "Statistics Malaysia's Tourism Satellite Account (DOSM, 2022, 2023), which measures visitor spending using the "
        "United Nations framework (United Nations et al., 2010). File E holds Tourism Malaysia's annual arrivals and "
        "receipts (Tourism Malaysia, 2021). Between them, the files cover both parts of our topic, **arrivals** and "
        "**spending**."))
rs = L["raw_shapes"]
B(("table", "Table 3: Source, number of records and number of variables of each dataset",
   [["ID", "Dataset (file)", "Source", "Period / grain", "Records", "Variables"],
    ["A", "Monthly arrivals by nationality & sex (arrivals.csv)", "Immigration Dept. via data.gov.my", "2020-01 - 2026-09, monthly", n0(rs["A_arrivals_nationality"][0]), str(rs["A_arrivals_nationality"][1])],
    ["B", "Monthly arrivals by state of entry, nationality & sex (arrivals_soe.csv)", "Immigration Dept. via data.gov.my", "2020-01 - 2026-09, monthly", n0(rs["B_arrivals_state_of_entry"][0]), str(rs["B_arrivals_state_of_entry"][1])],
    ["C", "Inbound tourism expenditure of visitors by products", "DOSM (data.gov.my archive)", "2000 - 2022, annual", n0(rs["C_expenditure_visitors"][0]), str(rs["C_expenditure_visitors"][1])],
    ["D", "Inbound tourism expenditure of tourists by products", "DOSM (data.gov.my archive)", "2000 - 2021, annual", n0(rs["D_expenditure_tourists"][0]), str(rs["D_expenditure_tourists"][1])],
    ["E", "Malaysia tourist arrivals and receipts", "Tourism Malaysia (data.gov.my archive)", "2015 - 2020, annual", n0(rs["E_arrivals_receipts"][0]), str(rs["E_arrivals_receipts"][1])]],
   [0.8, 5.0, 3.4, 2.9, 1.7, 1.9],
   f"Total: {n0(sum(v[0] for v in rs.values()))} raw records. After cleaning, {len(DQ)} quality checks were logged (Section 4)."))
B(("p", "Table 4 is the data dictionary. For measurement levels we followed Stevens' scheme. Country, state and product "
        "names are **nominal**, and the policy phase is **ordinal**. Dates and years are **interval**, since they have no "
        "true zero. All counts and money values are **ratio**: they do have a true zero, which is why ratios such as "
        "growth rates make sense for them."))
DD = pd.read_csv(PROC / "data_dictionary.csv")
B(("table", "Table 4: Variable descriptions, data types and measurement levels",
   [["Data", "Variable", "Description", "Data type", "Level"]] +
   [[r.dataset, r.variable, r.description, r.data_type, r.measurement_level] for r in DD.itertuples()],
   [1.2, 3.4, 6.0, 3.0, 2.3]))

B(("h2", "3.1 Dataset links"))
B(("p", "All five datasets are public and can be downloaded from the links below. We accessed them in December 2026."))
B(("bullets", [f"**{i} - {name}:** {url}" for i, name, url in DATASET_LINKS]))

# ------------------------------------------------------------------ 4 Stage b
B(("h1", "4. Stage (b): Data Pre-processing"))
B(("p", "We read every file **as text** first. That way, badly formatted values showed up as problems instead of being "
        "quietly converted when the file was loaded. We then checked every dataset for each of the six problem types in "
        "the brief, using a written rule that can be rerun (script *01_preprocess.py*). Table 5 summarises what we found "
        "and what we did about it. The full log of every check is in *data/processed/data_quality_report.csv*."))
B(("table", "Table 5: Data-quality investigation and treatment (A-E = datasets in Table 3)",
   [["Problem", "How it was checked", "What was found", "Treatment"],
    ["Missing values", "isna() and blank-string scan; '-' placeholders; blank rows/columns",
     f"A, B: none. C and D: {L['spending_missing_cells_C']} cells each coded '-' (automotive fuel, 2000-2014). E: 7 blank padding rows and 1 empty column.",
     "'-' converted to NaN and **not imputed** (product was not measured; fuel < 1% of spending). Blank rows/column removed."],
    ["Duplicate records", "exact duplicates and duplicates on the key (date, country[, state]) or (product, year)",
     "No duplicates in any file.", "drop_duplicates on the key kept as a safeguard for future releases."],
    ["Incorrect values", "negative counts; male + female > total; male + female < total; non-positive money",
     f"No negatives or impossible splits. {L['A_sex_unrecorded_rows']} nationality rows ({n0(L['A_sex_unrecorded_total'])} arrivals, all in 2026) have sex not recorded for some travellers.",
     "Kept; the gap stored as *arrivals_sex_unrecorded*; female share computed only over recorded sex."],
    ["Inconsistent formats", "regex on dates, ISO-3 codes, numbers, currency; label whitespace; codes vs ISO 3166 list",
     "C: 23 product labels with trailing spaces. D: years written '2021p'. E: receipts in two styles in one column ('RM 69,119,600,000' vs 'RM86,143,500,000.00'). A, B: withdrawn codes ZAR (Zaire) and ANT.",
     "Labels trimmed; '2021p' split into year + 'preliminary' flag; currency text parsed to numbers; ZAR recoded to COD (DR Congo) and merged so one country is not split in two."],
    ["Outliers", "Tukey 1.5 x IQR fences; robust z-score (median/MAD) > 3.5 on monthly log change; IQR on annual spending growth",
     f"Shock months: {', '.join(L['shock_months'])}. {n0(L['cell_outliers_iqr'])} nationality-months above the upper fence (big markets). Spending: 2003 (SARS), 2020-21 (COVID-19) and the rebounds.",
     "All are **real events**, so they were flagged and annotated, not deleted; log scales used for skewed data."],
    ["Invalid observations", "aggregate rows mixed with detail rows; logical rules; cross-source reconciliation",
     f"A: 81 'ALL' national-total rows would double-count. D: 2021 tourist spending > visitor spending (impossible: tourists are a subset of visitors) because D holds stale preliminary figures. E vs A: 2020 tourists {n0(L['cross_source_2020']['tm_tourists'])} vs Immigration arrivals {n0(L['cross_source_2020']['immigration_arrivals'])}.",
     "'ALL' rows moved to a separate national table (sum of countries reconciles exactly, gap = 0). D 2021 set to NaN in favour of the final release in C. Sources with different definitions are not mixed in one ratio."]],
   [2.4, 3.6, 5.2, 4.7]))
B(("p", "**Transformations.** We parsed the dates and replaced the ISO-3 country codes with full English names from an "
        "ISO 3166 reference table, then grouped the countries into seven world regions. Each month was tagged with a "
        "policy phase (pre-closure, border closure, reopening or visa-free era). We also added derived measures: "
        "year-on-year growth, a 12-month rolling total, the female share, each product's share of the year's spending, "
        "and receipts per tourist."))
B(("p", f"**Validation.** In every month, the national total equals the sum of all nationalities (largest gap "
        f"{L['max_gap_ALL_vs_sum_of_countries']}) and also the sum of all states of entry (largest gap "
        f"{L['max_gap_ALL_vs_sum_of_states']}). Tourism Malaysia's 2020 receipts (RM{L['cross_source_2020']['tm_receipts_rm_mn']:,.0f} mn) "
        f"are within 8% of DOSM's visitor spending for the same year (RM{L['cross_source_2020']['tsa_visitor_spend_rm_mn']:,.0f} mn). "
        f"After cleaning, file A has {n0(L['clean_shapes']['A'][0])} nationality-month rows and 13 variables."))

# ------------------------------------------------------------------ 5 Stage c
B(("h1", "5. Stage (c): Exploratory Data Analysis"))
B(("p", "Our EDA follows Tukey's (1977) advice to look at the data from several angles before drawing any conclusions. "
        "We applied every technique the brief asks for (script *02_eda.py*)."))
B(("h2", "5.1 Descriptive statistics"))
keep = [0, 1, 2, 3, 5, 7, 8]
rows = [["Variable", "n", "Mean", "Median", "Std. dev.", "Min", "Max", "Skew"]]
for i in keep:
    r = DESC.iloc[i]
    money = "RM" in r.variable
    f = (lambda x: f"{x:,.0f}")
    rows.append([r.variable, str(int(r.n)), f(r["mean"]), f(r["median"]), f(r["std"]), f(r["min"]), f(r["max"]), f"{r.skewness:.2f}"])
B(("table", "Table 6: Descriptive statistics of the key variables", rows, [5.6, 0.9, 1.7, 1.7, 1.7, 1.4, 1.7, 1.1]))
B(("p", f"Over the whole period, monthly arrivals averaged {m2(DESC.iloc[0]['mean'])}, but the coefficient of variation "
        f"was {DESC.iloc[0]['cv_pct']:.0f}%. That is not surprising, because the period includes both a near-total shutdown "
        f"(the lowest month, {S['low_month'][0]}, had {n0(S['low_month'][1])} arrivals) and record highs (the peak, "
        f"{S['peak_month'][0]}, had {m2(S['peak_month'][1])}). Splitting the data by policy phase removes most of this "
        f"variation, and in the visa-free era the coefficient of variation drops to {DESC.iloc[1]['cv_pct']:.0f}%. At "
        f"nationality level, the mean ({n0(DESC.iloc[3]['mean'])} a month) is roughly "
        f"{DESC.iloc[3]['mean'] / DESC.iloc[3]['median']:.0f} times the median ({DESC.iloc[3]['median']:,.0f}). This was "
        "our first sign that the distribution is extremely skewed."))
B(("h2", "5.2 Frequency analysis"))
B(("fig", "eda1_frequency.png", "Figure 1: Frequency analysis - (a) nationality-months by size class, (b) arrivals by world region, 2025", 16))
B(("p", f"In 2025, {SZ['0']['pct']}% of nationality-months had no arrivals at all and {SZ['1-99']['pct']}% had fewer "
        f"than 100. Only {SZ['100k+']['pct']}% went above 100,000. ASEAN supplied {RG['ASEAN']['arrivals_pct']}% of "
        f"arrivals from just {RG['ASEAN']['nationalities']} nationalities, while the "
        f"{RG['Europe & rest of world']['nationalities']} nationalities we grouped as Europe & rest of world supplied "
        f"{RG['Europe & rest of world']['arrivals_pct']}%. Entries by state are just as uneven. Johor received "
        f"{FR['Johor']['pct']}% of all 2025 entries and Selangor {FR['Selangor']['pct']}% (together "
        f"{FR['Selangor']['cum_pct']}%), whereas Terengganu recorded only {n0(FR['Terengganu']['arrivals'])} foreign "
        "entries in the entire year."))
B(("h2", "5.3 Histograms and distribution analysis"))
B(("fig", "eda2_histograms.png", "Figure 2: Distribution of arrivals per nationality-month, 2025 - (a) raw, (b) log10, (c) Q-Q plot", 16))
B(("p", f"The raw counts are extremely right-skewed (skewness {DIST['raw_skew']}, excess kurtosis {DIST['raw_kurtosis']:.0f}). "
        f"Taking log10 brings the skewness down to {DIST['log_skew']} and gives a roughly bell-shaped histogram, so "
        "arrivals are approximately **log-normal**. Even on the log scale they are not perfectly normal, though. The Q-Q "
        f"plot and a Shapiro-Wilk test (W = {DIST['shapiro_W_log']}, p < 0.001) both show a pile-up at 1 visitor and a "
        "heavy upper tail. This shaped our design choices: we use medians and log scales in the charts and the "
        "dashboard, and we never show an average on its own."))
B(("h2", "5.4 Box plots"))
B(("fig", "eda3_boxplots.png", "Figure 3: Box plots - (a) national monthly arrivals by year, (b) monthly arrivals by state of entry, 2024-2026 (log scale)", 16))
bby = S["box_by_year"]
B(("p", f"Panel (a) shows the recovery as a staircase. The median month rose from {n0(bby['2021']['median'])} in 2021 to "
        f"{m2(bby['2023']['median'])} in 2023 and {m2(bby['2025']['median'])} in 2025, and the boxes get narrower as the "
        "market settles down. The 2020 and 2022 boxes are wide because each of those years contains a change of regime. "
        "Panel (b) shows that gateways differ by five orders of magnitude: Johor's median month is about two million "
        "entries, while Terengganu's is 13. It also shows that the big gateways are the most stable ones, with short boxes."))
B(("h2", "5.5 Scatter plots"))
B(("fig", "eda4_scatter.png", "Figure 4: Scatter plots - (a) arrivals by market, January 2020 vs January 2026; (b) tourists vs receipts, 2015-2020", 16))
B(("p", f"In panel (a), {SC['above_line']} of the {SC['n_markets']} markets lie above the no-change line, which means their "
        "January 2026 was higher than the pre-pandemic January 2020. On the log scale, each market's size is also very "
        f"similar between the two Januaries (r = {SC['pearson_log']}). The Middle East is the exception: Saudi Arabia's "
        f"January 2026 was only {SC['biggest_loss']['Saudi Arabia']:.2f} times its January 2020 level. Panel (b) is a "
        "reminder to be careful with correlation. Over 2015-2020, tourists and receipts look strongly correlated "
        f"(r = {S['scatter_receipts']['pearson_2015_2020']}), but that figure comes almost entirely from the single 2020 "
        f"point. For 2015-2019 alone, r is only {S['scatter_receipts']['pearson_2015_2019']} "
        f"(p = {S['scatter_receipts']['p_2015_2019']}, n = 5). Receipts kept growing while tourist numbers stayed flat, so "
        "the growth came from each tourist spending more."))
B(("h2", "5.6 Correlation analysis"))
B(("fig", "eda5_correlation.png", "Figure 5: Pearson correlation of monthly arrivals of the top 8 markets and the national total, Jan 2023 - Sep 2026", 11.5))
wt = CM["with_total"]
B(("p", f"Singapore (r = {wt['Singapore']}) and China (r = {wt['China']}) move almost in step with the national total, "
        f"so in practice the national figure follows these two markets. Thailand (r = {wt['Thailand']}) and South Korea "
        f"(r = {wt['South Korea']}) behave quite differently. Their busy months do not line up with the total, which makes "
        "them useful for **filling the off-peak months**. Singapore, India and the Philippines are strongly correlated "
        "with each other (r = 0.82-0.86), which fits with their shared school-holiday and year-end peaks. We also checked "
        "whether bigger markets send a different share of women, using Spearman's rank correlation between market size "
        "and female share. The relationship was weak and not significant "
        f"(rho = {S['spearman_size_vs_female_share']['rho']}, p = {S['spearman_size_vs_female_share']['p']}, "
        f"n = {S['spearman_size_vs_female_share']['n']})."))
B(("h2", "5.7 What the EDA discovered"))
B(("bullets", [
    f"**Full recovery, then growth.** Monthly arrivals first passed the January 2020 level in {S['first_month_above_jan2020']}, the same month visa-free entry started. Arrivals for 2025 reached {m2(AA[2025])}, and January-September 2026 is {S['ytd_2026_vs_2025_pct']:+.1f}% compared with the same months of 2025.",
    f"**Extreme concentration.** Singapore alone supplied {S['top1_share_2025']}% of 2025 arrivals, and the top five markets {S['top5_share_2025']}%. The Herfindahl-Hirschman index across markets is {n0(S['hhi_markets_2025'])}. That is above the 1,800 'highly concentrated' threshold in the current U.S. merger guidelines, and above the older threshold of 2,500 as well (U.S. Department of Justice & Federal Trade Commission, 2010, 2023).",
    f"**Two main gateways.** Johor and Selangor handle {FR['Selangor']['cum_pct']}% of entries, and each market has its own typical gateway (Singapore through Johor, Brunei through Sarawak, Thailand through the northern land borders).",
    "**Log-normal data.** The mean is misleading for data like this, so counts need log scales or medians.",
    "**Markets have different seasons**, so they can balance each other out over the year.",
    f"**Before COVID-19, spending grew faster than visitor numbers.** Receipts per tourist went from RM{RPT[2015]:,.0f} in 2015 to RM{RPT[2019]:,.0f} in 2019.",
]))

# ------------------------------------------------------------------ 6 Stage d
B(("h1", "6. Stage (d): Data Visualisation"))
B(("p", "We produced ten explanatory visualisations (script *03_visualisations.py*), four more than the minimum of six. "
        "When choosing chart types, we kept in mind how accurately people read different visual channels. Position on a "
        "common scale is read best, followed by length, then angle and area, and colour comes last (Cleveland & McGill, "
        "1984; Munzner, 2014). We also kept to one colour system throughout, so each world region and each spending "
        "product has the same colour in every chart and in the dashboard. Table 7 explains why we picked each chart "
        "type, and our reading of each chart follows after the table."))
B(("table", "Table 7: The ten visualisations and why each chart type was selected",
   [["#", "Chart type", "Question", "Why this chart type"],
    ["V1", "Line chart", "How did arrivals evolve?", "Time is continuous and ordered; position along a common y-axis shows trend, shocks and recovery best. Shaded phases and a 12-month average add context."],
    ["V2", "Horizontal bar chart", "Which markets are largest?", "Length comparison is accurate; horizontal bars fit long country names; sorted for ranking; growth labels add change."],
    ["V3", "Histogram", "How are markets distributed by size?", "Shows the shape of a distribution; log bins are needed because sizes span seven orders of magnitude."],
    ["V4", "Box plot", "How do calendar months differ?", "Summarises median, spread and outliers per month in one view and allows fair comparison across 12 groups."],
    ["V5", "Scatter (bubble) plot", "Which markets are big and growing?", "Relationship between two numeric variables (size, growth) with a third (2025 size) as area; supports portfolio decisions."],
    ["V6", "Donut chart", "Where do visitors come from?", "Part-to-whole with few categories (7 regions); the centre shows the total. Used only where parts sum to 100%."],
    ["V7", "Stacked area chart", "What do visitors spend on over time?", "Shows the total and the contribution of each product at once across 23 years."],
    ["V8", "Bar + line (two panels)", "Does spending per tourist change?", "Bars for totals and a separate line panel for the ratio - avoids a misleading dual-axis chart."],
    ["V9", "Calendar heatmap", "When do peaks occur?", "Year x month grid reveals seasonality and the closure at a glance; colour intensity = volume."],
    ["V10", "Matrix heatmap", "Which gateway does each market use?", "Two categorical dimensions (market x state) with a percentage in each cell; row-normalised for comparison."]],
   [0.9, 2.8, 3.6, 8.6]))

VIS = [
    ("v1_line_trend.png", "Figure 6: V1 - Line chart of monthly foreign arrivals, January 2020 - September 2026",
     f"Arrivals fell from {m2(S['jan2020'])} in January 2020 to {n0(S['low_month'][1])} in {S['low_month'][0]} and stayed close to "
     f"zero for two years. Once the borders reopened in April 2022 they climbed steadily, passed the pre-pandemic January level in "
     f"{S['first_month_above_jan2020']} and peaked at {m2(S['peak_month'][1])} in {S['peak_month'][0]}. By 2026 the 12-month average "
     "has levelled off at about 3.7 million a month. In other words, the market has moved out of **recovery** and into **maturity**. "
     "The rebound is over, so any further growth will have to come from new markets or from visitors spending more."),
    ("v2_bar_top_markets.png", "Figure 7: V2 - Bar chart of the top 10 source markets, 2025, with change versus 2024",
     f"Singapore alone supplied {S['top1_share_2025']}% of 2025 arrivals, which is more than the next nine markets put together. China "
     f"grew fastest among the large markets ({V['top10_change_2025_vs_2024']['China']:+.1f}%). Brunei "
     f"({V['top10_change_2025_vs_2024']['Brunei']:+.1f}%) and South Korea ({V['top10_change_2025_vs_2024']['South Korea']:+.1f}%) "
     "went down, and both drops are worth looking into before they grow."),
    ("v3_histogram_markets.png", "Figure 8: V3 - Histogram of 2025 arrivals per nationality (log scale)",
     f"The median nationality sent only {n0(V['hist']['median'])} visitors in 2025, and {V['hist']['n_under_1000']} nationalities "
     f"sent fewer than 1,000. Just {V['hist']['n_100k_plus']} nationalities with 100,000 or more visitors accounted for "
     f"{V['hist']['share_100k_plus']}% of all arrivals. This is a typical long tail."),
    ("v4_boxplot_months.png", "Figure 9: V4 - Box plot of national arrivals by calendar month, January 2023 - September 2026",
     f"December is the busiest month (median {m2(V['box_month_medians']['Dec'])}), followed by August and June, when schools are on "
     f"holiday. February ({m2(V['box_month_medians']['Feb'])}) and October ({m2(V['box_month_medians']['Oct'])}) are the quietest. "
     "The January and February boxes are tall partly because Chinese New Year falls on a different date each year. The quiet "
     "months are the obvious time for promotions or for maintenance work."),
    ("v5_scatter_growth.png", "Figure 10: V5 - Bubble scatter of market size (2024) against growth 2025 vs 2024",
     f"Of the {V['n_growth_markets']} markets with 20,000+ arrivals, {V['n_markets_growing']} grew. The top-right quadrant holds the "
     f"markets that are large and growing faster than the average ({V['total_change_2025_vs_2024']:+.1f}%): China, India, Thailand "
     "and Singapore. These are the markets where capacity matters most. Some smaller markets, such as Turkey "
     f"({V['growth_fastest']['Turkey']:+.1f}%) and Poland ({V['growth_fastest']['Poland']:+.1f}%), are growing quickly from a low "
     f"base and could be worth promoting. Middle Eastern markets, on the other hand, are shrinking (Iran "
     f"{V['growth_slowest']['Iran']:+.1f}%, Saudi Arabia {V['growth_slowest']['Saudi Arabia']:+.1f}%)."),
    ("v6_donut_regions.png", "Figure 11: V6 - Donut chart of 2025 arrivals by world region",
     f"ASEAN ({V['region_share_2025']['ASEAN']}%) and East Asia ({V['region_share_2025']['East Asia']}%) together supply about 86% "
     f"of visitors. The long-haul regions are small: Europe {V['region_share_2025']['Europe & rest of world']}%, Oceania "
     f"{V['region_share_2025']['Oceania']}% and the Americas {V['region_share_2025']['Americas']}%. Measured by volume, Malaysia "
     "is mainly a regional destination."),
    ("v7_area_spending.png", "Figure 12: V7 - Stacked area chart of inbound visitor spending by product, 2000-2022",
     f"Spending rose from RM{V['spend_total']['2000']} billion in 2000 to RM{V['spend_total']['2019']} billion in 2019, or "
     f"{V['spend_cagr_2000_2019']}% a year, with dips only in 2003 (SARS) and 2015. Shopping is the biggest item "
     f"({SP19['Shopping (tourism goods)']}% in 2019), followed by accommodation ({SP19['Accommodation']}%). In 2022 total "
     f"spending was still {abs(V['spend_2022_vs_2019_pct']):.0f}% below 2019. Accommodation's share also dropped to "
     f"{SP22['Accommodation']}% while transport and food went up, which is what we would expect if visitors made shorter "
     "stays in the first year after reopening."),
    ("v8_receipts_per_tourist.png", "Figure 13: V8 - Tourism receipts, tourist arrivals and receipts per tourist, 2015-2020",
     f"Tourist arrivals stayed at about 26 million a year from 2015 to 2019, but receipts per tourist rose from RM{RPT[2015]:,.0f} "
     f"to RM{RPT[2019]:,.0f} (+{(RPT[2019] / RPT[2015] - 1) * 100:.0f}%). Even in 2020, each tourist spent RM{RPT[2020]:,.0f}. "
     "Tourism income therefore depends on how much each visitor spends, and not just on how many visitors come."),
    ("v9_heatmap_calendar.png", "Figure 14: V9 - Calendar heatmap of monthly arrivals (million)",
     "The heatmap shows all three periods at once. 2020-2021 is a pale band, the colour darkens gradually through 2022-2023, "
     "and 2024-2026 is consistently dark, with December the darkest cell in every year."),
    ("v10_heatmap_gateways.png", "Figure 15: V10 - Heatmap of the share of each top market's 2025 arrivals by state of entry",
     f"Every market has its own gateway pattern. For Singapore, {GW['Singapore']['Johor']}% of arrivals come in through Johor, and "
     f"for Brunei, {GW['Brunei']['Sarawak']}% come in through Sarawak. Visitors from Thailand enter through Perlis "
     f"({GW['Thailand']['Perlis']}%), Kelantan ({GW['Thailand']['Kelantan']}%) and Kedah ({GW['Thailand']['Kedah']}%), while "
     f"visitors from China ({GW['China']['Selangor']}%), Japan ({GW['Japan']['Selangor']}%) and Australia "
     f"({GW['Australia']['Selangor']}%) arrive mainly through Selangor (KLIA). South Korea stands out, with "
     f"{GW['South Korea']['Sabah']}% entering through Sabah. Investment at gateways should follow these patterns."),
]
for i, (f, cap, txt) in enumerate(VIS):
    B(("fig", f, cap, 15.5 if i != 5 else 10.5))
    B(("p", txt))

# ------------------------------------------------------------------ 7 Stage e
B(("h1", "7. Stage (e): Interactive Dashboard"))
B(("p", f"**Deployment link:** {DASHBOARD_URL}. We deployed the dashboard with GitHub Pages, so it opens in any modern "
        "browser without logging in or installing anything. The same file is also in the submission folder as an offline copy."))
B(("p", "The dashboard (*dashboard/Malaysia_Tourism_Dashboard.html*) is built as shown in Figure 16. The data travel from the "
        "public sources through pre-processing and EDA in Python and end up in a single HTML page. Inside that page, "
        "Plotly.js recalculates every chart in the browser each time a filter changes."))
B(("fig", "architecture.png", "Figure 16: Dashboard architecture - Data Source -> Pre-processing -> EDA -> Visualisation -> Dashboard -> User", 16))
B(("h2", "7.1 Layout and navigation"))
B(("p", "We designed it as an analytical, multi-page dashboard in the sense of Sarikaya et al. (2019), and the layout "
        "follows Shneiderman's (1996) mantra *overview first, zoom and filter, then details on demand*. A dark header holds "
        "the title, the data sources and a **tab bar with five pages**: 1 Overview, 2 Markets & Gateways, 3 Seasonality & "
        "Distribution, 4 Tourist Spending and 5 About the Data. Below it, the filter bar stays fixed at the top of the "
        "screen while the user scrolls. Page 1 starts with five KPI cards and an insight sentence that is written "
        "automatically for the current selection. The trend chart comes next, and the detail charts follow in a "
        "two-column grid. Each chart card is titled with a question (for example, *Which source markets send the most "
        "visitors?*) and has a one-line hint on how to interact with it."))
B(("fig", "dash_overview.png", "Figure 17: Page 1 - Overview (default view: January 2024 - September 2026)", 15.5))
B(("h2", "7.2 Charts, filters and interactivity"))
B(("table", "Table 8: Dashboard compliance with the stage (e) requirements",
   [["Requirement", "Minimum", "Delivered"],
    ["Visualisations", "5", "**13**: line, bar (markets), donut (regions), bar (states), sankey, bubble scatter, line (female share), calendar heatmap, box plot, histogram, stacked area, donut (spending mix), bar + line (receipts)"],
    ["Interactive filters", "2", "**10**: From, To, Region, Source market, Gateway state, Visitor sex (pages 1-3); From year, To year, Products, Unit RM / % (page 4)"],
    ["Titles and labels", "required", "Question-style title + hint on every chart; axis titles with units; data labels on bars and donuts"],
    ["Legends where required", "required", "Legends on all multi-series charts (regions, products, receipts); single-series charts are labelled directly"],
    ["Meaningful layout", "required", "KPIs -> insight -> trend -> detail; two-column grid; consistent colours; responsive to narrow screens"],
    ["Clear navigation", "required", "5-page tab bar, sticky filter bar, Reset buttons, bookmarkable URL, About page with instructions"],
    ["Extra interactivity", "-", "Click a bar / slice / bubble to filter; drag on the trend to set dates; hover tooltips; zoom; CSV download of the selection"]],
   [3.6, 2.0, 10.3]))
B(("p", "**Cross-filtering.** Clicking a market bar, a region slice, a state bar or a growth bubble sets that filter and "
        "redraws every chart. When a single market is selected, the market chart keeps the other markets in view but greys "
        "them out, so the user can still see the selected market's **rank** (Figure 18). Dragging across the trend chart "
        "sets the date range. Every 'change' figure is a **year-on-year comparison** (the selected months against the same "
        "months a year earlier), so seasonal swings do not distort growth. For **details on demand**, hovering over a chart "
        "shows exact values, and the *Download CSV* button exports the current selection. The selection is also saved in "
        "the URL, which means a view can be bookmarked or sent to someone else."))
B(("fig", "dash_filter_china.png", "Figure 18: Page 1 filtered to China, December 2023 - September 2026 (the visa-free period)", 15.5))
B(("fig", "dash_markets.png", "Figure 19: Page 2 - Markets & Gateways: states of entry, market-to-gateway sankey, growth bubbles and female share", 15.5))
B(("fig", "dash_season.png", "Figure 20: Page 3 - Seasonality & Distribution: calendar heatmap, monthly box plot and market-size histogram", 15.5))
B(("fig", "dash_spending.png", "Figure 21: Page 4 - Tourist Spending with its own filters (years, products, RM or % share)", 15.5))
B(("h2", "7.3 User experience and information design"))
B(("bullets", [
    "**Plain language:** chart titles are the decision questions themselves. Numbers are shortened (3.50M), and the exact value appears on hover.",
    "**Consistent colours:** each region and each product has one colour on every page. Green and red are used only for up and down, and grey is used for context, such as months outside the selection.",
    "**Honest scales:** bar charts start at zero, log scales are labelled as log scales, and the preliminary 2022 data are marked.",
    "**Guidance:** the insight box puts the main result of the current selection into a sentence. The About page explains definitions and caveats, for example that the state of entry is not necessarily where the visitor is going.",
    "**Easy to deliver:** it is a single file that loads in a few seconds, works offline and needs no installation.",
]))

# ------------------------------------------------------------------ 8 Evaluation
B(("h1", "8. Evaluation of the Visualisation Solution"))
B(("p", "We evaluated the dashboard in four ways: (1) an automated functional test, (2) a task-based walkthrough of the "
        "decision questions, (3) a heuristic review against well-known dashboard design principles, and (4) a review of its "
        "limitations. The next step would be a user study with the System Usability Scale (Brooke, 1996), which we have "
        "planned out in Appendix B."))
B(("h2", "8.1 Functional testing"))
B(("p", f"The script *06_test_dashboard.py* opens the dashboard in headless Google Chrome. It changes every filter, triggers "
        f"chart clicks, switches between pages and checks that the numbers on screen change the way they should. "
        f"**{N_PASS} of {len(TESTS)} tests passed** (Table 9)."))
B(("table", "Table 9: Automated functional test results", [["Test", "Result", "Evidence (value shown on screen)"]] +
   [[r.test, r.result, r.detail] for r in TEST.itertuples()], [6.0, 1.5, 8.4]))
B(("h2", "8.2 Task-based evaluation"))
B(("p", "For each decision question in Table 1, we started from the default view, found the answer on the dashboard and "
        "counted how many interactions it took. Every question could be answered in three interactions or fewer, without "
        "leaving the dashboard (Table 10)."))
B(("table", "Table 10: Task-based evaluation of the decision questions",
   [["Q", "Steps on the dashboard", "Answer obtained", "Interactions"],
    ["Q1", "Page 1, default view", f"Monthly average 3.50M; Dec 2025 peak {m2(S['peak_month'][1])}; above pre-pandemic level since {S['first_month_above_jan2020']}", "0"],
    ["Q2", "Page 2, growth bubbles", f"China, India, Thailand large and growing; Brunei and South Korea declining (2025)", "1-2"],
    ["Q3", "Page 1: click China bar; Page 2", f"China enters mainly via Selangor ({GW['China']['Selangor']:.0f}%) and Johor ({GW['China']['Johor']:.0f}%)", "2"],
    ["Q4", "Page 3", "December peak; February and October troughs; January/February vary with Chinese New Year", "1"],
    ["Q5", "Page 4", f"Shopping is the largest item (~{SP22['Shopping (tourism goods)']:.0f}%); 2022 spending {V['spend_2022_vs_2019_pct']:.0f}% vs 2019", "1"],
    ["Q6", "Page 1: From = Dec 2023, market = China (then India)", "China +40.2% vs a year earlier over Dec 2023 - Sep 2026; India and China both stepped up after Dec 2023", "3"]],
   [0.8, 4.8, 8.4, 1.9]))
B(("h2", "8.3 Heuristic evaluation against design principles"))
B(("p", "Table 11 checks the dashboard against the design principles we built it on. Most of them are fully met. Two are "
        "only partly met: there is no undo, and some category colours are hard to tell apart for colour-blind users."))
B(("table", "Table 11: Heuristic evaluation (Shneiderman, 1996; Few, 2006; Heer & Shneiderman, 2012; Bach et al., 2023)",
   [["Principle", "How the dashboard meets it", "Rating"],
    ["Overview first", "KPI cards, insight sentence and full 2020-2026 trend on page 1", "Met"],
    ["Zoom and filter", "10 filters, drag-to-zoom, click-to-filter on 4 charts", "Met"],
    ["Details on demand", "Hover tooltips with exact values; CSV export", "Met"],
    ["Relate / linked views", "All charts on a page share one selection; sankey links markets to gateways", "Met"],
    ["History", "Selection stored in the URL; Reset buttons", "Partly (no undo)"],
    ["Single-screen glanceability (Few)", "KPIs, insight sentence and trend fit the first screen; detail moved to pages 2-4", "Met"],
    ["Data-ink and honest encoding", "Zero-based bars, labelled log scales, no 3-D, no decorative graphics", "Met"],
    ["Accessibility", "Text labels with every colour; high-contrast text; but some category colours are hard to separate for colour-blind users", "Partly"]],
   [4.0, 9.6, 2.3]))
B(("h2", "8.4 Strengths and limitations"))
B(("p", "**Strengths.** The data are real, official and recent (up to September 2026). Every cleaning step follows a "
        "logged rule, so nothing is hidden. Arrivals and spending sit together in one tool, and the dashboard is highly "
        "interactive even though it is a single file that also works offline."))
B(("p", "**Limitations.** We are aware of the following weaknesses:"))
B(("bullets", [
    "**What is counted:** the immigration records count border crossings, not individual people, and they have no field for the purpose of the visit. Frequent Johor-Singapore commuters therefore inflate Singapore's share, and we cannot separate tourists from workers.",
    "**Different levels of detail:** arrivals are monthly and broken down by market and state, but spending is annual, national only and stops in 2022. Because of this, the two halves of the dashboard cannot filter each other, and there is no spending per market or per state.",
    "**State of entry is not the destination:** it only records where the visitor crossed the border. For example, all air arrivals at KLIA are counted under Selangor.",
    "**No causal claim:** we show the visa-free change as a before-and-after comparison, with no control group or significance test, so it is an association only.",
    "**Architecture:** all the data and the charting library sit in one 6 MB file, and every filter change re-scans the data in the browser. This works well for monthly data, but daily or traveller-level data would need the aggregation to happen on a server.",
    "**Evaluation:** the functional test checks that the dashboard gives correct results, not that it is easy to use. The task and heuristic evaluations were also done by our own team rather than by independent tourism users.",
]))

# ------------------------------------------------------------------ 9 Findings
B(("h1", "9. Interpretation of Major Findings"))
B(("numbered", [
    f"**The recovery is complete and the market is maturing.** Foreign arrivals reached a record {m2(AA[2025])} in 2025 ({V['total_change_2025_vs_2024']:+.1f}% on 2024), but growth slowed to {S['ytd_2026_vs_2025_pct']:+.1f}% in January-September 2026. For *Visit Malaysia 2026*, this suggests the targets should focus on value and new markets, since the rebound in visitor numbers has largely run its course.",
    f"**Visa-free entry coincided with a step change.** After visa-free entry began on 1 December 2023, arrivals from China rose from {m2(1661719)} in 2023 to {m2(3792788)} in 2024, and arrivals from India from {m2(930548)} to {m2(1517018)}. December 2023 was also the month the national total passed its pre-pandemic level. Our data can only show an association and cannot prove cause. Still, the timing fits earlier research finding that visa restrictions reduce travel and that post-pandemic visa waivers sped up recovery (Neumayer, 2010; Zheng et al., 2025).",
    f"**Relying on one market and one gateway is risky.** Singapore provides {S['top1_share_2025']}% of arrivals, and {GW['Singapore']['Johor']}% of those cross at Johor. Any disruption at the Johor-Singapore causeway would therefore hit almost half of all foreign arrivals. Growing other markets, such as China, India and emerging European markets, would reduce this risk.",
    "**Each market has its own gateway.** Selangor (KLIA) serves long-haul and East Asian air travellers, the northern land borders serve Thailand, Sarawak serves Brunei and Sabah serves South Korea. Promotion and infrastructure should therefore be planned for each market-gateway pair rather than for each state on its own.",
    "**Seasonality can be managed.** Arrivals peak in December and in the mid-year holidays, while February and October are the low points. Markets with different rhythms, such as Thailand and South Korea, can help fill the quiet months.",
    f"**Spending needs as much attention as arrivals.** From 2015 to 2019, spending per tourist rose {(RPT[2019] / RPT[2015] - 1) * 100:.0f}% while tourist numbers stayed flat. Shopping is the largest spending item, and in 2022 spending was still {abs(V['spend_2022_vs_2019_pct']):.0f}% below 2019. If spending were published by market and by month, the dashboard would be far more useful for decisions.",
]))

# ------------------------------------------------------------------ 10 Conclusion
B(("h1", "10. Conclusion"))
B(("p", "We completed every stage of the project. We documented five public datasets (stage a), investigated six kinds of "
        "data-quality problem and dealt with each using an explicit rule (stage b), and applied all seven required EDA "
        "techniques, which showed a log-normal, highly concentrated and seasonal market (stage c). We then produced ten "
        "visualisations, each with a reason for its chart type (stage d), and built and tested an interactive five-page "
        f"dashboard with 13 charts and 10 filters, which passed {N_PASS} of {len(TESTS)} tests (stage e)."))
B(("p", "The dashboard turns more than 130,000 rows of official data into answers to practical tourism questions: which "
        "markets to target, through which gateway, in which month, and with what kind of spending. With more time, we "
        "would add real-time updates through the data.gov.my API, arrival forecasts, spending data by market, and a proper "
        "user study with tourism officers."))

# ============================================================================== REFERENCES (APA 7)
REFERENCES = [
    "Bach, B., Freeman, E., Abdul-Rahman, A., Turkay, C., Khan, S., Fan, Y., & Chen, M. (2023). Dashboard design patterns. *IEEE Transactions on Visualization and Computer Graphics, 29*(1), 342–352. https://doi.org/10.1109/TVCG.2022.3209448",
    "Brooke, J. (1996). SUS: A \"quick and dirty\" usability scale. In P. W. Jordan, B. Thomas, B. A. Weerdmeester, & I. L. McClelland (Eds.), *Usability evaluation in industry* (pp. 189–194). Taylor & Francis.",
    "Cleveland, W. S., & McGill, R. (1984). Graphical perception: Theory, experimentation, and application to the development of graphical methods. *Journal of the American Statistical Association, 79*(387), 531–554. https://doi.org/10.1080/01621459.1984.10478080",
    "Department of Statistics Malaysia. (2022). *Inbound tourism expenditure of tourist by products, 2000–2021* [Data set]. data.gov.my. https://archive.data.gov.my/data/dataset/inbound-tourism-expenditure-of-tourist-by-products",
    "Department of Statistics Malaysia. (2023). *Inbound tourism expenditure of visitors by products (RM million), 2000–2022* [Data set]. data.gov.my. https://archive.data.gov.my/data/dataset/inbound-tourism-expenditure-of-visitors-by-products-rm-million",
    "Few, S. (2006). *Information dashboard design: The effective visual communication of data*. O'Reilly Media.",
    "Heer, J., & Shneiderman, B. (2012). Interactive dynamics for visual analysis. *Communications of the ACM, 55*(4), 45–54. https://doi.org/10.1145/2133806.2133821",
    "Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95. https://doi.org/10.1109/MCSE.2007.55",
    "Immigration Department of Malaysia. (2026a). *Monthly arrivals by nationality & sex* [Data set]. data.gov.my. https://data.gov.my/data-catalogue/arrivals",
    "Immigration Department of Malaysia. (2026b). *Monthly arrivals by state of entry, nationality & sex* [Data set]. data.gov.my. https://data.gov.my/data-catalogue/arrivals_soe",
    "McKinney, W. (2010). Data structures for statistical computing in Python. In S. van der Walt & J. Millman (Eds.), *Proceedings of the 9th Python in Science Conference* (pp. 56–61). https://doi.org/10.25080/Majora-92bf1922-00a",
    "Munzner, T. (2014). *Visualization analysis and design*. A K Peters/CRC Press.",
    "Neumayer, E. (2010). Visa restrictions and bilateral travel. *The Professional Geographer, 62*(2), 171–181. https://doi.org/10.1080/00330120903543714",
    "Plotly Technologies Inc. (2015). *Collaborative data science*. https://plot.ly",
    "Sarikaya, A., Correll, M., Bartram, L., Tory, M., & Fisher, D. (2019). What do we talk about when we talk about dashboards? *IEEE Transactions on Visualization and Computer Graphics, 25*(1), 682–692. https://doi.org/10.1109/TVCG.2018.2864903",
    "Shneiderman, B. (1996). The eyes have it: A task by data type taxonomy for information visualizations. In *Proceedings of the 1996 IEEE Symposium on Visual Languages* (pp. 336–343). IEEE. https://doi.org/10.1109/VL.1996.545307",
    "Tourism Malaysia. (2021). *Malaysia tourist arrivals and receipts, 2015–2020* [Data set]. data.gov.my. https://archive.data.gov.my/data/dataset/malaysia-tourist-arrival-and-reciepts",
    "Tukey, J. W. (1977). *Exploratory data analysis*. Addison-Wesley.",
    "United Nations, Eurostat, Organisation for Economic Co-operation and Development, & World Tourism Organization. (2010). *Tourism satellite account: Recommended methodological framework 2008* (Studies in Methods, Series F No. 80/Rev.1). United Nations.",
    "U.S. Department of Justice & Federal Trade Commission. (2010). *Horizontal merger guidelines*. https://www.justice.gov/atr/horizontal-merger-guidelines-08192010",
    "U.S. Department of Justice & Federal Trade Commission. (2023). *Merger guidelines*. https://www.justice.gov/atr/2023-merger-guidelines",
    "Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., Burovski, E., Peterson, P., Weckesser, W., Bright, J., van der Walt, S. J., Brett, M., Wilson, J., Millman, K. J., Mayorov, N., Nelson, A. R. J., Jones, E., Kern, R., Larson, E., ... SciPy 1.0 Contributors. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261–272. https://doi.org/10.1038/s41592-019-0686-2",
    "Zheng, C., Sun, X., & Wandelt, S. (2025). On the success of visa waiver policies: Post-pandemic evidence from China. *Transport Policy, 171*, 753–763. https://doi.org/10.1016/j.tranpol.2025.06.002",
]

# ============================================================================== APPENDICES
APPENDIX = [
    ("h1", "Appendix A: Submission Contents and How to Run"),
    ("table", "Table A1: Submission contents", DELIVERABLES, [7.0, 8.9]),
    ("p", "**To open the dashboard:** use the deployment link in Table A1, or double-click "
          "*dashboard/Malaysia_Tourism_Dashboard.html* to open the offline copy in Chrome, Edge or Firefox (no internet needed)."),
    ("p", "**To reproduce everything:** install Python 3 with pandas, numpy, scipy, matplotlib, plotly, pillow, python-docx and "
          "pypdf, then run *python src/run_all.py* from the project folder. This runs 01_preprocess, 02_eda, 03_visualisations, "
          "04_build_dashboard, 05_screenshots (which needs Google Chrome), 06_test_dashboard and 07_build_report, in that order."),
    ("h1", "Appendix B: Planned User Evaluation (System Usability Scale)"),
    ("p", "Our own evaluation in Section 8 is only a first step. Next, 5-10 participants (classmates or tourism staff) will "
          "complete tasks Q1-Q6 on the dashboard and then rate each statement in Table B1 from 1 (strongly disagree) to 5 "
          "(strongly agree). The SUS score is 2.5 x [sum of (score - 1) for odd items + sum of (5 - score) for even items], "
          "and a score above 68 counts as above average (Brooke, 1996)."),
    ("table", "Table B1: System Usability Scale items used in the planned user evaluation",
     [["#", "Statement"],
      ["1", "I think that I would like to use this dashboard frequently."],
      ["2", "I found the dashboard unnecessarily complex."],
      ["3", "I thought the dashboard was easy to use."],
      ["4", "I think that I would need the support of a technical person to be able to use this dashboard."],
      ["5", "I found the various functions in this dashboard were well integrated."],
      ["6", "I thought there was too much inconsistency in this dashboard."],
      ["7", "I would imagine that most people would learn to use this dashboard very quickly."],
      ["8", "I found the dashboard very cumbersome to use."],
      ["9", "I felt very confident using the dashboard."],
      ["10", "I needed to learn a lot of things before I could get going with this dashboard."]],
     [0.8, 15.1]),
]
