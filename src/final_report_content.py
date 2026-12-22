"""
Content of the final project report (used by 08_build_final_report.py).

Block types
  ("sec", title, key)            numbered section       ("app", title, key)  appendix
  ("sub", title, key)            numbered subsection    ("refs",)            unnumbered References heading
  ("p", text)                    paragraph              ("ul", [items]) / ("ol", [items])
  ("fig", file, key, caption, width, live_hash_or_None)
  ("tab", key, caption, widths, header, rows)          widths = relative column widths
  ("eq", latex, html)                                   displayed equation
  ("ref", text)                                         reference-list entry

Inline markup: **bold**, `code`.  URLs, "Table 3", "Figure 6", "Section 4.1" and "Appendix B" become
links automatically.
"""

LIVE = "https://sadiasamia121912.github.io/malaysia-tourism-dashboard/"
REPO = "https://github.com/sadiasamia121912/malaysia-tourism-dashboard"

TITLE = ("Design and Development of an Interactive Data Visualisation Dashboard for Data-Driven Decision "
         "Making: Malaysia's Inbound Tourism Arrivals, Gateways and Spending")
SHORT = "Malaysia's Inbound Tourism Dashboard"
COURSE = "CCS3133 Information Visualisation"

COVER = [
    ("Project", "Group (1-4) members"),
    ("Course:", "Information Visualisation"),
    ("Course Code:", "CCS3133"),
    ("Total Marks:", "100 marks (20%)"),
    ("Student Id:", "AIU24102090; AIU24102056; AIU24102353"),
    ("Student Name:", "Sadia Afrin Samia; Mahian Ibne Ferdous; Khandakar Jahanjeb Faheem"),
    ("Submission:", "Date: 22 Dec 2026, Time: 11.59pm"),
]
MEMBERS = [("Sadia Afrin Samia", "AIU24102090"), ("Mahian Ibne Ferdous", "AIU24102056"),
           ("Khandakar Jahanjeb Faheem", "AIU24102353")]
AFFIL = "Albukhary International University, Malaysia · December 2026"

B = []
add = B.append

# ============================================================================ 1
add(("sec", "Introduction", "1"))
add(("p", "Tourism is one of Malaysia's largest foreign exchange earners. RM89.4 billion was spent by inbound "
          "visitors in 2019, prior to the outbreak of the COVID-19 pandemic. The decisions were consequential and "
          "had to be taken swiftly in the years to come, from the closure of the borders in March 2020, through to "
          "the inclusion of China and India in the visa-free category on 1 December 2023, to where to promote the "
          "Visit Malaysia 2026 campaign and which border gateways need more capacity. There is public information "
          "that could help with these decisions, but it is spread across multiple portals, has inconsistent formats "
          "and is too big to read as flat tables (one file alone has 118,328 rows)."))
add(("p", "In this project we use real and public tourism data, clean and validate it, use exploratory data analysis "
          "(EDA) to explore it and create an interactive dashboard so that a planner can answer specific questions "
          "within just a few clicks. The topic area is Tourism: tourist arrivals and spending, from four "
          "perspectives: origin (source markets), destination (states of entry), time (seasonality) and spending "
          "(tourist expenditures)."))
add(("sub", "Objectives", "1.1"))
add(("ol", [
    "To choose real world tourism data sets that have a large enough number of records and variables and to "
    "record their source, size, variables, data types and measurement levels.",
    "To assess and improve data quality by dealing with missing values, duplicates, incorrect values, inconsistent "
    "formats, outliers and invalid observations.",
    "To carry out EDA (descriptive statistics, frequency analysis, histograms, box plots, scatter plots, correlation "
    "and distribution analysis) and identify the important patterns and relationships.",
    "Demonstrate at least six useful visualisations and why each type of chart was selected.",
    "To create an interactive dashboard that includes at least 5 visualisations, 2 filters, appropriate titles, "
    "labels and legends, a logical layout and navigation.",
    "To assess the effectiveness of the dashboard and to understand the overall results and make decisions based "
    "on analysis.",
]))
add(("sub", "Decision questions the dashboard must answer", "1.2"))
add(("p", "We began with decisions and not data. The six questions that the dashboard was designed to answer, who "
          "might ask the questions, and which page should answer the questions are summarised in Table 1."))
add(("tab", "1", "Decision questions, users and the dashboard page that answers them", [0.6, 4.7, 2.6, 2.9],
     ["#", "Decision questions", "Users", "Dashboard page that answers the questions"], [
         ["Q1", "What has been the recovery and growth of inbound tourism?", "Ministry / Tourism Malaysia", "1 Overview"],
         ["Q2", "What are the key source markets and what are they doing? Growing and shrinking?", "Promotion board", "1, 2"],
         ["Q3", "What are the states in which visitors are entering from each market (gateways to invest in)?",
          "State governments, airports", "2 Markets & Gateways"],
         ["Q4", "What are the peak and off-peak months (when to run campaigns, plan staff)?",
          "Operators, campaign planners", "3 Seasonality"],
         ["Q5", "What are visitors spending on? Has spending returned to previous levels?", "Policy makers, industry", "4 Spending"],
         ["Q6", "Was the visa-free policy for China and India a driver of arrivals?", "Policy makers", "1, 2"],
     ]))
add(("sub", "Scope", "1.3"))
add(("p", "Arrivals data are monthly (2020-2026) and relate to 226 nationalities and 14 states of entry. The spending "
          "data are annual (2000 to 2022) and segmented according to the UN Tourism Satellite Account classification "
          "of tourism products (eight products). In addition, we relied on Tourism Malaysia's tourist and receipt "
          "data for the 2015-2020 period. We do not cover domestic tourism and forecasting."))

# ============================================================================ 2
add(("sec", "Visualisation Tools and Why They Were Selected", "2"))
add(("p", "Two tools were used, one for each task. The pre-processing and the EDA as well as the figures presented in "
          "this report are done in Python, for the data in pandas (McKinney, 2010), for the statistics in SciPy "
          "(Virtanen et al., 2020) and for the static charts in matplotlib (Hunter, 2007). Each step is a script, so "
          "anyone can run it, and see what we did. The interactive dashboard is drawn directly with the open-source JavaScript library "
          "Plotly.js (Plotly Technologies Inc., 2015), the library that Plotly Dash is built on. The cleaned "
          "data and the Plotly.js library are embedded in the single HTML file, so the dashboard does not require "
          "installing anything, running a server or paying for a licence – it is available in any browser. This "
          "option is compared to the other options in the question paper in Table 2."))
add(("tab", "2", "This table compares the candidate visualisation technologies for this project.", [2.2, 3.6, 3.6, 2.4],
     ["Tool", "Strengths", "Limitation for this project", "Decision"], [
         ["R Shiny / Flexdashboard", "Strong statistics, interactive filters",
          "Requires R server (shinyapps.io or local R) to run", "Not selected"],
         ["Python Streamlit / Dash", "Python-native, fast to build",
          "Marker must install packages, requires a running Python server",
          "Not selected (Dash's engine, Plotly.js is used directly)"],
         ["D3.js", "Unlimited flexibility",
          "All charts, axes and legends are coded from scratch, and it takes a long time to develop.", "Not chosen."],
         ["Datawrapper / Google Charts", "Easy, pretty, single charts",
          "There is limited cross-filtering between charts, and an online account / internet is required.", "Not chosen."],
         ["**Python + Plotly.js (chosen)**",
          "Scripted cleaning and EDA; 40+ interactive chart types (sankey, heatmap, box, bubble); hover, zoom, click "
          "events for cross-filtering",
          "Large file (about 6 MB) because data and library are embedded",
          "**Chosen** – offline, free, reproducible; fully interactive"],
     ]))

# ============================================================================ 3
add(("sec", "Stage (a): Dataset Selection", "3"))
add(("p", "We combined five public files (Table 3). The core arrivals data (files A and B) is published monthly by the "
          "Immigration Department of Malaysia and is available on the government open-data portal using a CC BY 4.0 "
          "licence (Immigration Department of Malaysia, 2026a, 2026b). The data from files C and D were from the "
          "Tourism Satellite Account (DOSM, 2022 and 2023) of the Department of Statistics Malaysia which calculates "
          "the spending of visitors based on the framework of the United Nations (United Nations et al., 2010). The "
          "annual arrivals and receipts of Tourism Malaysia are included in File E (Tourism Malaysia, 2021). Between "
          "them, the files encompass both halves of our topic – arrivals and spending."))
add(("tab", "3", "Source, number of records and number of variables of each dataset", [0.5, 4.0, 2.4, 2.0, 1.2, 1.1],
     ["ID", "File (Dataset)", "Source", "Period / grain", "Records", "Variables"], [
         ["A", "Monthly arrivals by nationality & sex (`arrivals.csv`)", "Immigration Dept. via data.gov.my",
          "2020-01 – 2026-09, monthly", "18,468", "5"],
         ["B", "Monthly arrivals by state of entry, nationality & sex (`arrivals_soe.csv`)",
          "Immigration Dept. via data.gov.my", "2020-01 – 2026-09, monthly", "118,328", "6"],
         ["C", "Inbound tourism expenditure of visitors by products", "DOSM (data.gov.my archive)",
          "2000 – 2022, annual", "184", "4"],
         ["D", "Inbound tourism expenditure of tourists by products", "DOSM (data.gov.my archive)",
          "2000 – 2021, annual", "176", "3"],
         ["E", "Malaysia tourist arrivals and receipts", "Tourism Malaysia (data.gov.my archive)",
          "Annual, 2015 – 2020", "13", "4"],
     ]))
add(("p", "**Total: 137,169 raw records.** 29 quality checks (Section 4) were logged after cleaning."))
add(("p", "Table 4 is the data dictionary. The measurement levels were based on Stevens' scheme. The phase of the "
          "policy is ordinal; the name of the country, state, and product are nominal. Dates and years are interval "
          "(no true zero). All counts and money values are ratio: they do have a true zero and ratios like growth "
          "rates make sense for these."))
add(("tab", "4", "Variable descriptions, data types and measurement levels", [0.9, 3.3, 3.9, 2.2, 1.9],
     ["Data", "Variable", "Description", "Data type", "Level"], [
         ["A", "`date`", "First day of the reference month", "date (YYYY-MM-DD)", "Interval (time)"],
         ["A", "`country`", "Nationality of the visitor (ISO 3166-1 alpha-3 code; 'ALL' = national total)", "string", "Nominal"],
         ["A", "`arrivals`", "Foreign arrivals in the month", "integer", "Ratio"],
         ["A", "`arrivals_male`", "Arrivals recorded as male", "integer", "Ratio"],
         ["A", "`arrivals_female`", "Arrivals recorded as female", "integer", "Ratio"],
         ["B", "`date`", "First day of the reference month", "date", "Interval (time)"],
         ["B", "`country`", "Nationality (ISO-3)", "string", "Nominal"],
         ["B", "`soe`", "State of entry — state in which visitor crossed the border (14 states / FT)", "string", "Nominal"],
         ["B", "`arrivals` / `arrivals_male` / `arrivals_female`", "Arrivals by sex for nationality x state x month",
          "integer", "Ratio"],
         ["C", "Products", "Tourism product (UN TSA classification, 8 categories)", "string", "Nominal"],
         ["C", "Year", "Reference year", "integer", "Interval"],
         ["C", "Value in RM Million", "Inbound visitor spending on the product", "float (text in raw, '-' = missing)", "Ratio"],
         ["C", "Status data", "f = final, p = preliminary", "string", "Nominal"],
         ["D", "Products / Year / Value RM Million", "Same structure for overnight tourists only (2000-2021)",
          "string / text / float", "Nominal / Interval / Ratio"],
         ["E", "YEAR", "Reference year", "integer", "Interval"],
         ["E", "NO. OF TOURISTS", "Tourism Malaysia's tourist arrivals (counted)", "text with commas -> integer", "Ratio"],
         ["E", "RECEIPTS", "Tourism receipts (RM)", "text with 'RM' -> float", "Ratio"],
         ["derived", "`region`", "World region of the nationality (7 groups)", "string", "Nominal"],
         ["derived", "`phase`", "Policy phase: pre-closure, border closure, reopening, visa-free era", "string", "Ordinal"],
         ["derived", "`year` / `month`", "Calendar year and month number", "integer", "Interval / Ordinal (cyclic)"],
         ["derived", "`female_share_pct`", "Female / (male + female) x 100", "float", "Ratio"],
         ["derived", "`yoy_growth_pct`", "Year-on-year % change of monthly arrivals", "float", "Ratio"],
         ["derived", "`receipts_per_tourist_rm`", "Receipts / tourists", "float", "Ratio"],
         ["derived", "`spend_per_arrival_rm`", "TSA visitor spending / Immigration arrivals", "float", "Ratio"],
     ]))
add(("sub", "Dataset links", "3.1"))
add(("p", "All five datasets are public, and can be obtained from the links below. We accessed them in December 2026."))
add(("ul", [
    "**A** — Monthly arrivals by nationality & sex: https://data.gov.my/data-catalogue/arrivals",
    "**B** — Monthly arrivals by state of entry, nationality & sex: https://data.gov.my/data-catalogue/arrivals_soe",
    "**C** — Inbound tourism expenditure of visitors by products (RM million): "
    "https://archive.data.gov.my/data/dataset/inbound-tourism-expenditure-of-visitors-by-products-rm-million",
    "**D** — Inbound tourism expenditure of tourists by products: "
    "https://archive.data.gov.my/data/dataset/inbound-tourism-expenditure-of-tourist-by-products",
    "**E** — Malaysia tourist arrivals and receipts: "
    "https://archive.data.gov.my/data/dataset/malaysia-tourist-arrival-and-reciepts",
]))

# ============================================================================ 4
add(("sec", "Stage (b): Data Pre-processing", "4"))
add(("p", "We convert all files to text first so bad values would appear as problems rather than silently converted "
          "when loaded. Each dataset was then compared with each of the six problem types in the brief and a written "
          "rule that can be rerun (script `01_preprocess.py`) was used for this purpose. What we found and did about "
          "it is summarised in Table 5. The data quality report that shows the complete log of all the checks is in "
          "`data/processed/data_quality_report.csv`."))
add(("tab", "5", "This table shows the results from the data-quality investigation and treatment (A-E = datasets in "
                 "Table 3) process.", [1.7, 3.1, 4.0, 3.6],
     ["Problem", "How it was checked", "What was found", "Treatment"], [
         ["**Missing values**", "`isna()` and blank-string scan; '-' placeholders; blank rows/columns",
          "A, B: none. C and D: 15 cells each coded '-' (automotive fuel, 2000-2014). E: 7 blank padding rows and 1 "
          "empty column.",
          "'-' converted to NaN and not imputed (product was not measured; fuel < 1% of spending). Blank rows/column "
          "removed."],
         ["**Duplicate records**", "exact duplicates and duplicates on the key (date, country[, state]) and "
          "(product, year)", "No duplicates in any file.",
          "`drop_duplicates` on the key kept as a safeguard for future releases."],
         ["**Incorrect values**", "negative counts; male + female > total; male + female < total; non-positive money",
          "No negatives or impossible splits. For some travellers, the nationality row is not completed with sex "
          "(287 rows, 237,223 arrivals, all in 2026).",
          "Kept; the gap is stored as sex not recorded (`arrivals_sex_unrecorded`) and the female share is computed "
          "only over recorded sex."],
         ["**Inconsistent formats**", "regex on dates, ISO-3 codes, numbers, currency; label whitespace; codes vs ISO "
          "3166 list",
          "C: 23 product labels with trailing spaces. D: years written '2021p'. E: receipts in two styles in one "
          "column ('RM 69,119,600,000' vs 'RM86,143,500,000.00'). A, B: withdrawn codes ZAR (Zaire) and ANT.",
          "Labels trimmed; '2021p' split into year + 'preliminary' flag; currency text into numbers; ZAR recoded to "
          "COD (DR Congo) and combined so as not to split one country into two."],
         ["**Outliers**", "Tukey 1.5 x IQR fences; robust z-score (median/MAD) > 3.5 on monthly log change; IQR on "
          "annual spending growth",
          "Shock months: Feb 2020, Mar 2020, Apr 2020, Dec 2021, Apr 2022, May 2022. 3,358 nationality-months above "
          "the upper fence (big markets). Spending: 2003 (SARS), 2020-21 (COVID-19) and the rebounds.",
          "These are real events, and were flagged and annotated rather than deleted; log scales are used for "
          "skewed data."],
         ["**Invalid observations**", "aggregate rows mixed with detail rows; logical rules; cross-source "
          "reconciliation",
          "A: 81 'ALL' national-total rows would be counted twice. D: 2021 tourist spending > visitor spending "
          "(impossible: tourists are a subset of visitors) because D has stale preliminary figures. E vs A: 2020 "
          "tourists 4,332,722 vs Immigration arrivals 6,172,008.",
          "'ALL' rows moved to a separate national table (sum of countries reconciles exactly, gap = 0). D 2021 set "
          "to NaN in favour of the final release in C. The sources are not combined in one ratio if they have "
          "different definitions."],
     ]))
add(("p", "**Processing.** We cleaned the dates and replaced country ISO-3 codes with the corresponding full names, then "
          "divided the countries into 7 regions. Every month was marked as being in one of four policy phases: "
          "before border closure, during border closure, post-border reopening, or during the visa-free period. We "
          "then computed various statistics including year-on-year growth rates, 12 month rolling totals, proportion of "
          "women, product spending proportions, and revenue generated per tourist."))
add(("p", "**Cross Check.** The total for the country was found to be the sum of all nationalities as well as the sum "
          "of all states of entry for every month, with the largest discrepancy being 0 in either case. Tourism "
          "Malaysia's tourism receipts for 2020 of RM12,712mn was close to the figure of RM13,694mn for visitor "
          "expenditures for 2020, as reported by DOSM. After cleaning, the dataset file A now contains 18,306 rows "
          "(for each nationality/month) with 13 variables."))

# ============================================================================ 5
add(("sec", "Stage (c): Exploratory Data Analysis", "5"))
add(("p", "Our EDA implements the recommendations provided by Tukey (1977). In all instances, we followed the "
          "requirements set out in the document (script `02_eda.py`)."))
add(("sub", "Descriptive statistics", "5.1"))
add(("tab", "6", "Descriptive statistics of the key variables", [4.4, 0.7, 1.15, 1.15, 1.15, 1.0, 1.15, 0.7],
     ["Variable", "n", "Mean", "Median", "Std. dev.", "Min", "Max", "Skew"], [
         ["National monthly arrivals, Jan 2020 – Sep 2026", "81", "2,073,683", "2,416,296", "1,501,491", "14,282", "4,077,583", "-0.35"],
         ["National monthly arrivals, visa-free era (Dec 2023 – Sep 2026)", "34", "3,495,278", "3,537,500", "341,718", "2,573,413", "4,077,583", "-0.73"],
         ["National monthly arrivals, border closure (Mar 2020 – Mar 2022)", "24", "37,288", "32,484", "20,916", "14,282", "92,455", "1.31"],
         ["Arrivals per nationality per month, 2025", "2712", "15,912", "91", "122,674", "0", "2,070,239", "12.87"],
         ["Arrivals per state of entry per month, 2025", "165", "261,530", "57,790", "559,430", "4", "2,379,287", "2.65"],
         ["Annual inbound visitor spending 2000-2019 (RM mn)", "20", "55,784", "59,039", "24,115", "18,757", "89,421", "-0.12"],
         ["Receipts per tourist 2015-2020 (RM)", "6", "3,088", "3,173", "234", "2,687", "3,300", "-0.89"],
     ]))
add(("p", "Throughout the entire time span, average monthly arrivals amounted to 2.07 million with a coefficient of "
          "variation of 72%. It is understandable, given that the lowest arrivals were 14,282 in May 2020 and record "
          "breaking arrivals were 4.08 million in December 2025. With visa-free policies, the monthly average "
          "arrivals coefficient of variation is down to 10%. With regards to nationalities, mean monthly arrivals is "
          "15,912 and median arrivals is 91, revealing extreme skewness."))
add(("sub", "Frequency analysis", "5.2"))
add(("fig", "eda1_frequency.png", "1", "Frequency of various size classes of nationality-months, and of arrivals by "
                                       "world region, 2025.", 1.0, None))
add(("p", "Of nationality-months in 2025, 13.1% had no arrivals, and 38.2% had fewer than 100. Only 2.7% had more than "
          "100,000. The 9 nations of ASEAN accounted for 71.7% of arrivals that year, and the 169 nations in the "
          "remainder of the world accounted for 4.4%. The majority of entries were to two states; 57.9% to Johor, "
          "and 24.3% to Selangor. Together, these two states accounted for 82.2% of the entries that year. "
          "Terengganu had the lowest total, with 97 entries."))
add(("sub", "Histograms and other methods to assess the distribution of the data", "5.3"))
add(("fig", "eda2_histograms.png", "2", "Histograms of the number of arrivals per nationality-month, 2025, on the (a) "
                                        "original scale, and (b) after taking the logarithm (base 10). (c) Q-Q plot "
                                        "of the logarithms.", 1.0, None))
add(("p", "The distribution of the number of arrivals is very right-skewed (skewness = 11.99, excess kurtosis = 155). "
          "Taking the logarithm reduces the skewness to 0.38 and results in an approximately normal distribution. "
          "Even on the log scale the distribution is not normal, as can be seen from the Q-Q plot and from the "
          "result of the Shapiro-Wilk test (W = 0.984, p < 0.001). There are too many observations with 1 arrival, "
          "and too many large observations (a heavy upper tail). Because of this, medians and logarithms are used in "
          "constructing the charts and dashboard, and means are never shown on their own."))
add(("sub", "Box plots", "5.4"))
add(("fig", "eda3_boxplots.png", "3", "(a) monthly arrivals to Malaysia by year, and (b) by state of entry, 2024 to "
                                      "2026 (log scale)", 1.0, None))
add(("p", "From (a), it is seen that each year the median number of arrivals increased, from 35,650 in 2021 to 2.54 "
          "million in 2023, and 3.55 million in 2025. As time goes on, the spread in the data also decreases, as "
          "indicated by the narrowing of the boxes. The wide boxes for 2020 and 2022 reflect the upheaval in those "
          "years. From (b), it is apparent that the range in monthly arrivals between states varies by a factor of "
          "10^{5}. Johor had a median of about 2 million arrivals in a month, compared to 13 for Terengganu. Of the "
          "states shown, the larger ones have the most stable flow of arrivals."))
add(("sub", "Scatter plots", "5.5"))
add(("fig", "eda4_scatter.png", "4", "(a) Arrivals by market, January 2020 and 2026. (b) Tourists and receipts, 2015 "
                                     "to 2020.", 1.0, None))
add(("p", "Of the 59 markets, 42 had more arrivals in January 2026 than in January 2020. Using a log scale to plot "
          "each market's arrivals, each market's size is very similar from one January to the next (r = 0.968). The one "
          "exception is Saudi Arabia in the Middle East, whose arrivals in January 2026 were 0.25 times the January "
          "2020 total. From panel (b) it can be seen there is a very high correlation (r = 0.98) between tourists "
          "and receipts from 2015 to 2020. Almost all of this correlation is due to the point for 2020. Removing "
          "that year reduces the correlation to 0.546 (p = 0.341, n = 5). During 2015 to 2019 tourists did not "
          "increase, but the amount each spent did, so total receipts increased."))
add(("sub", "Correlations", "5.6"))
add(("p", "Figure 5 shows Pearson correlations of monthly arrivals from the top 8 markets with the national total, "
          "January 2023 through September 2026."))
add(("fig", "eda5_correlation.png", "5", "Pearson correlations of monthly arrivals from the top 8 markets with the "
                                         "national total, January 2023 through September 2026.", 0.72, None))
add(("p", "Of the markets shown, Singapore (r = 0.94) and China (r = 0.86) vary most in step with the national total, "
          "so to all intents and purposes, the national total follows these two markets. Thailand (r = 0.17) and "
          "South Korea (r = 0.25) have very different patterns of travel to this country, and so may be of some "
          "value in filling in off-peak periods. Singapore, India and the Philippines have very similar patterns of "
          "travel, with peaks at the end and beginning of the school year (r = 0.82 to 0.86). Using Spearman's rank "
          "correlation, we also looked at whether larger markets had a greater proportion of female travellers. There "
          "was very little relationship (rho = 0.22, p = 0.241, n = 30)."))
add(("sub", "What the EDA found", "5.7"))
add(("ul", [
    "**Full recovery, then expansion.** In December 2023, the same month visa-free entry started, monthly arrivals "
    "exceeded the January 2020 level for the first time. Arrivals for 2025 reached 43.15M, and January-September "
    "2026 is +3.7% compared to the same months of 2025.",
    "**Extreme concentration.** 48.3% of 2025 arrivals came from Singapore, and the top five markets contributed "
    "79.8%. The Herfindahl-Hirschman index across markets is 2,645, which is above both the 1,800 “highly "
    "concentrated” threshold in the current U.S. merger guidelines and the older threshold of 2,500 (U.S. Department "
    "of Justice & Federal Trade Commission, 2010, 2023).",
    "**Two main gateways.** Johor and Selangor account for 82.2% of entries and each market has its respective "
    "typical gateway (Singapore via Johor, Brunei via Sarawak, Thailand via the northern land borders).",
    "**Log-normal data.** For data like this counts need log scales or medians, the mean is misleading.",
    "**Markets have seasons**, and can cancel each other out over the course of a year.",
    "**Spending grew faster than visitor numbers before COVID-19.** Tourist receipts per tourist increased from "
    "RM2,687 in 2015 to RM3,300 in 2019.",
]))

# ============================================================================ 6
add(("sec", "Stage (d): Data Visualisation", "6"))
add(("p", "We generated ten explanatory visualisations (script `03_visualisations.py`), four more than the minimum of "
          "six. When we select chart types, we consider how accurately we can read different visual channels: "
          "position on a common scale is read most accurately, then length, then angle, then area, and finally colour "
          "(Cleveland & McGill, 1984; Munzner, 2014). We also used the same colour system throughout, so each world "
          "region and spending product is the same colour in each chart and in the dashboard. Our selection of each "
          "chart type is explained in Table 7, and our reading of each chart follows the table."))
add(("tab", "7", "The ten visualisations and why each chart type was chosen", [0.6, 2.2, 2.9, 6.3],
     ["#", "Chart type", "Question", "Why this chart type"], [
         ["V1", "Line chart", "How did arrivals evolve?", "Time is continuous and ordered; position along a common "
          "y-axis best shows trend, shocks and recovery. Shaded phases and 12-month average add context."],
         ["V2", "Horizontal bar chart", "Which markets are largest?", "Accurate length comparison; horizontal bars "
          "accommodate long country names; sorted to show ranking; growth labels indicate change."],
         ["V3", "Histogram", "How are markets distributed by size?", "Shows distribution shape, log bins needed "
          "because sizes span 7 orders of magnitude."],
         ["V4", "Box plot", "Variation of calendar month", "Combines median, spread and outliers in one view per "
          "month, for a fair comparison across the 12 groups."],
         ["V5", "Scatter (bubble) plot", "Where are big and growing markets?", "Relationship between two numeric "
          "variables (size, growth) with a third (2025 size) as area; supports portfolio decisions."],
         ["V6", "Donut chart", "Where do visitors come from?", "Part-to-whole with few categories (7 regions); "
          "centre shows total. Used only when the components add to 100%."],
         ["V7", "Stacked area chart", "What do visitors spend on over time?", "Shows sum and the share of each "
          "product at the same time over 23 years."],
         ["V8", "Bar + line (two panels)", "Does spending per tourist change?", "Totals in bars, ratio in separate "
          "line panel, no dual-axis chart that could be misleading."],
         ["V9", "Calendar heatmap", "When do peaks occur?", "Year x month grid shows seasonality & closure at a "
          "glance; colour intensity = volume."],
         ["V10", "Matrix heatmap", "Which gateway does each market use?", "Two categorical dimensions (market x "
          "state) with a percentage in each cell. Row-normalised for comparison."],
     ]))

VIS = [
    ("v1_line_trend.png", "6", "V1 — Line chart of monthly foreign arrivals, January 2020 – September 2026", 1.0,
     "Arrivals fell from 2.92M in January 2020 to 14,282 in May 2020 and stayed close to zero for two years. Once the "
     "borders reopened in April 2022 they climbed steadily, passed the pre-pandemic January level in Dec 2023 and "
     "peaked at 4.08M in Dec 2025. By 2026 the 12-month average has levelled off at about 3.7 million a month: the "
     "rebound is over, and the market has moved from recovery into maturity. Any further growth will have to come "
     "from new markets or from visitors spending more."),
    ("v2_bar_top_markets.png", "7", "V2 — Bar chart of the top 10 source markets, 2025, with change versus 2024", 0.92,
     "Singapore alone supplied 48.3% of 2025 arrivals, more than the next nine markets put together. China grew "
     "fastest among the large markets (+25.7%). Brunei (-9.0%) and South Korea (-0.4%) went down, and both drops are "
     "worth looking into before they grow."),
    ("v3_histogram_markets.png", "8", "V3 — Histogram of 2025 arrivals per nationality (log scale)", 0.9,
     "The median nationality sent only 1,168 visitors in 2025, and 108 nationalities sent fewer than 1,000. Just 23 "
     "nationalities with 100,000 or more visitors accounted for 96.4% of all arrivals — a typical long tail."),
    ("v4_boxplot_months.png", "9", "V4 — Box plot of national arrivals by calendar month, January 2023 – September "
                                   "2026", 0.92,
     "December is the busiest month (median 3.91M), followed by August and June, when schools are on holiday. "
     "February (2.95M) and October (3.10M) are the quietest. The January and February boxes are tall partly because "
     "Chinese New Year falls on a different date each year. The quiet months are the obvious time for promotions or "
     "for maintenance work."),
    ("v5_scatter_growth.png", "10", "V5 — Bubble scatter of market size (2024) against growth 2025 vs 2024", 0.95,
     "Of the 47 markets with 20,000+ arrivals, 40 grew. The top-right quadrant holds the markets that are large and "
     "growing faster than the average (+10.4%): China, India, Thailand and Singapore — these are the markets where "
     "capacity matters most. Some smaller markets, such as Turkey (+33.5%) and Poland (+31.2%), are growing quickly "
     "from a low base and could be worth promoting. Middle Eastern markets, on the other hand, are shrinking (Iran "
     "-20.2%, Saudi Arabia -13.2%)."),
    ("v6_donut_regions.png", "11", "V6 — Donut chart of 2025 arrivals by world region", 0.68,
     "ASEAN (71.7%) and East Asia (14.6%) together supply about 86% of visitors. The long-haul regions are small: "
     "Europe 4.4%, Oceania 1.3% and the Americas 1.2%. Measured by volume, Malaysia is mainly a regional destination."),
    ("v7_area_spending.png", "12", "V7 — Stacked area chart of inbound visitor spending by product, 2000-2022", 0.95,
     "Spending rose from RM18.8 billion in 2000 to RM89.4 billion in 2019, or 8.6% a year, with dips only in 2003 "
     "(SARS) and 2015. Shopping is the biggest item (33.5% in 2019), followed by accommodation (24.6%). In 2022 total "
     "spending was still 63% below 2019. Accommodation's share also dropped to 14.7% while transport and food went "
     "up, consistent with visitors making shorter stays in the first year after reopening."),
    ("v8_receipts_per_tourist.png", "13", "V8 — Tourism receipts, tourist arrivals and receipts per tourist, 2015-2020",
     1.0,
     "Tourist arrivals stayed at about 26 million a year from 2015 to 2019, but receipts per tourist rose from "
     "RM2,687 to RM3,300 (+23%). Even in 2020, each tourist spent RM2,934. Tourism income depends on how much each "
     "visitor spends, not just on how many visitors come."),
    ("v9_heatmap_calendar.png", "14", "V9 — Calendar heatmap of monthly arrivals (million)", 0.95,
     "The heatmap shows all three periods at once. 2020-2021 is a pale band, the colour darkens gradually through "
     "2022-2023, and 2024-2026 is consistently dark, with December the darkest cell in every year."),
    ("v10_heatmap_gateways.png", "15", "V10 — Heatmap of the share of each top market's 2025 arrivals by state of "
                                       "entry", 1.0,
     "Every market has its own gateway pattern. For Singapore, 94.5% of arrivals come in through Johor, and for "
     "Brunei, 93.7% come in through Sarawak. Visitors from Thailand enter through Perlis (32.6%), Kelantan (25.6%) "
     "and Kedah (25.4%), while visitors from China (56.5%), Japan (69.1%) and Australia (71.5%) arrive mainly through "
     "Selangor (KLIA). South Korea stands out, with 29.4% entering through Sabah. Investment at gateways should "
     "follow these patterns."),
]
for f, n, cap, w, txt in VIS:
    add(("fig", f, n, cap, w, None))
    add(("p", txt))

# ============================================================================ 7
add(("sec", "Stage (e): Interactive Dashboard", "7"))
add(("p", f"You can view the deployed dashboard at {LIVE}. GitHub Pages allows users to access it without the need to "
          "sign in or download anything. An offline copy has been provided as well in the submission folder."))
add(("p", "The structure of the dashboard is displayed in Figure 16. It starts from a set of Python files that process "
          "the public data files, and finishes with a single HTML file. The dashboard utilises Plotly.js, so all "
          "graphs will recalculate in the user's browser once a user alters any of the dashboard filters."))
add(("fig", "architecture.png", "16", "Dashboard architecture — Data Source -> Pre-processing -> EDA -> Visualisation "
                                      "-> Dashboard -> User", 1.0, None))
add(("sub", "Layout and navigation", "7.1"))
add(("p", "The dashboard is an analytical, multi-page dashboard (Sarikaya et al., 2019). The layout follows "
          "Shneiderman's (1996) design principles and has three sections: an overview, filtering/zooming, and "
          "detailed analysis. A dark coloured header is located at the top. The data source, page title, and a tabbed "
          "navigation system with five pages: 1 Overview, 2 Markets & Gateways, 3 Seasonality & Distribution, 4 "
          "Tourist Spending and 5 About the Data, are all contained here. The filters are sticky. Users scroll down "
          "to review the dashboard. Page 1 starts with the main indicators, and automatically written text based on "
          "the selection made, followed by \"What stands out\" cards with three key findings. There is a chart of the "
          "trend followed by details in two columns. The chart cards are "
          "framed with a question, such as \"Which source markets send the most visitors?\" and a hint for user "
          "interaction."))
add(("fig", "dash_overview.png", "17", "Page 1 — Overview (default view: January 2024 – September 2026)", 0.9,
     "tab=overview"))
add(("sub", "Charts, filters and interactivity", "7.2"))
add(("tab", "8", "Dashboard compliance with the stage (e) requirements", [2.3, 1.4, 8.3],
     ["Requirement", "Minimum", "Delivered"], [
         ["Visualisations", "5", "**13**: line, bar (markets), donut (regions), bar (states), sankey, bubble scatter, "
          "line (female share), calendar heatmap, box plot, histogram, stacked area, donut (spending mix), bar + line "
          "(receipts)"],
         ["Interactive filters", "2", "**10**: From, To, Region, Source market, Gateway state, Visitor sex (pages "
          "1-3); From year, To year, Products, Unit RM / % (page 4)"],
         ["Titles and labels", "required", "Question-style title + hint on every chart; axis titles with units; data "
          "labels on bars and donuts"],
         ["Legends where required", "required", "Legends on all multi-series charts (regions, products, receipts); "
          "single-series charts are labelled directly"],
         ["Meaningful layout", "required", "KPIs -> insight -> What stands out cards -> trend -> detail; two-column grid; consistent colours; "
          "responsive to narrow screens"],
         ["Clear navigation", "required", "5-page tab bar, sticky filter bar, Reset buttons, bookmarkable URL, About "
          "page with instructions"],
         ["Extra interactivity", "–", "Click a bar / slice / bubble to filter; drag on the trend to set dates; hover "
          "tooltips; zoom; CSV download of the selection"],
     ]))
add(("p", "**Cross-filtering.** Clicking on market bars, slices of regions, states, or bubbles with growth data, "
          "creates that filter. Once a filter is created, all charts are redrawn. When one market is selected, all "
          "the other markets in the market chart are greyed out, allowing the user to see the selected market's "
          "ranking (Figure 18). Similarly, clicking and dragging on the trend chart will select a range of dates. "
          "Since growth calculations use year-on-year data, seasonal effects do not distort the calculations. To get "
          "a closer look at the data, the user can hover over the data on any chart. A user can also download the "
          "data on the chart to a CSV file. Once a user has created their ideal data view, the user can bookmark or "
          "email a link to this data view."))
add(("fig", "dash_filter_china.png", "18", "Page 1 filtered to China, December 2023 – September 2026 (the visa-free "
                                           "period)", 0.86, "tab=overview&from=2023-12&to=2026-09&market=CHN"))
add(("fig", "dash_markets.png", "19", "Page 2 — Markets & Gateways: states of entry, market-to-gateway sankey, growth "
                                      "bubbles and female share", 0.72, "tab=markets"))
add(("fig", "dash_season.png", "20", "Page 3 — Seasonality & Distribution: calendar heatmap, monthly box plot and "
                                     "market-size histogram", 0.76, "tab=season"))
add(("fig", "dash_spending.png", "21", "Page 4 — Tourist Spending with its own filters (years, products, RM or % share)",
     0.84, "tab=spending"))
add(("sub", "User experience and information design", "7.3"))
add(("ul", [
    "**Plain language:** chart titles are the decision questions themselves. Numbers are shortened (3.50M), and the "
    "exact value appears on hover.",
    "**Consistent colours:** each region and each product has one colour on every page. Green and red are used only "
    "for up and down, and grey is used for context, such as months outside the selection.",
    "**Honest scales:** bar charts start at zero, log scales are labelled as log scales, and the preliminary 2022 "
    "data are marked.",
    "**Guidance:** the insight box puts the main result of the current selection into a sentence. The About page "
    "explains definitions and caveats, for example that the state of entry is not necessarily where the visitor is "
    "going.",
    "**Easy to deliver:** it is a single file that loads in a few seconds, works offline and needs no installation.",
]))

# ============================================================================ 8
add(("sec", "Evaluation of the Visualisation Solution", "8"))
add(("p", "We evaluated the dashboard in four ways, which are: an automated functional test, a task-based walk-through "
          "of the decision questions, a heuristic review against well-known dashboard design principles, and a "
          "review of its limitations. The next step would be a user study with the System Usability Scale (Brooke, "
          "1996), which we have planned out in Appendix B."))
add(("sub", "Functional testing", "8.1"))
add(("p", "The script `06_test_dashboard.py` opens the dashboard in headless Google Chrome. It changes every filter, "
          "triggers chart clicks, switches between pages and checks that the numbers on screen change the way they "
          "should. 22 of 22 tests passed (Table 9)."))
add(("tab", "9", "Automated functional test results", [5.4, 1.2, 5.4],
     ["Test", "Result", "Evidence (value shown on screen)"], [
         ["Initial load renders KPIs", "PASS", "Foreign arrivals = 115.66M"],
         ["Date filter (From/To) changes totals", "PASS", "2025 total = 43.15M"],
         ["Region filter (East Asia)", "PASS", "East Asia 2025 = 6.28M"],
         ["Region filter narrows market list", "PASS", "7 markets listed"],
         ["Market filter (China)", "PASS", "China 2025 = 4.77M, ▲ +25.7%"],
         ["Gateway-state filter (Selangor)", "PASS", "China via Selangor 2025 = 2.70M"],
         ["Visitor-sex filter (female)", "PASS", "female only = 1.30M"],
         ["Reset restores defaults", "PASS", "after reset = 115.66M"],
         ["Click bar in market chart filters to Singapore", "PASS", "selection: Filtered: Singapore"],
         ["Click donut slice filters region", "PASS", "selection: Filtered: South Asia"],
         ["Drag on trend chart sets date range", "PASS", "Dec 2023 – Nov 2024 (12 months)"],
         ["Navigation: page 'markets' draws its charts", "PASS", "4/4 charts drawn"],
         ["Navigation: page 'season' draws its charts", "PASS", "3/3 charts drawn"],
         ["Navigation: page 'spending' draws its charts", "PASS", "3/3 charts drawn"],
         ["Navigation: page 'overview' draws its charts", "PASS", "3/3 charts drawn"],
         ["Click bar in state chart filters gateway", "PASS", "selection: Filtered: via Sarawak"],
         ["Spending year-range filter", "PASS", "2015-2019 spending = RM419.1bn, growth +4.6%"],
         ["Spending product filter (untick Shopping)", "PASS", "RM281.9bn without shopping"],
         ["Spending unit toggle (% share)", "PASS", "y-axis suffix = %"],
         ["Spending reset", "PASS", "RM1163.3bn"],
         ["Selection stored in URL hash", "PASS", "`#tab=spending&sfrom=2000&sto=2022`"],
         ["Download CSV produces a file", "PASS", "CSV blob created"],
         ["Total test time", "INFO", "4451 ms for all interactions"],
         ["Headless load + full test run", "INFO", "11.4 s wall-clock"],
         ["Dashboard file size", "INFO", "6.1 MB single HTML file"],
     ]))
add(("sub", "Task-based evaluation", "8.2"))
add(("p", "For the questions in Table 1, we determined how many clicks or keyboard actions were needed from the initial "
          "state of the dashboard to answer each question (Table 10). For every question in the study, three or "
          "fewer actions were required."))
add(("tab", "10", "Task-based evaluation of the decision questions", [0.6, 3.6, 6.2, 1.6],
     ["Q", "Steps on the dashboard", "Answer obtained", "Interactions"], [
         ["Q1", "Page 1, default view", "Monthly average 3.50M; Dec 2025 peak 4.08M; above pre-pandemic level since "
          "Dec 2023", "0"],
         ["Q2", "Page 2, growth bubbles", "China, India, Thailand large and growing; Brunei and South Korea declining "
          "(2025)", "1-2"],
         ["Q3", "Page 1: click China bar; Page 2", "China enters mainly via Selangor (56%) and Johor (28%)", "2"],
         ["Q4", "Page 3", "December peak; February and October troughs; January/February vary with Chinese New Year", "1"],
         ["Q5", "Page 4", "Shopping is the largest item (~34%); 2022 spending -63% vs 2019", "1"],
         ["Q6", "Page 1: From = Dec 2023, market = China (then India)", "China +40.2% vs a year earlier over Dec 2023 – "
          "Sep 2026; India and China both stepped up after Dec 2023", "3"],
     ]))
add(("sub", "Heuristic evaluation against design principles", "8.3"))
add(("p", "Table 11 examines the design principles. The majority of the principles are fulfilled. There is an "
          "exception for both the principles regarding the inability to undo, and the difficulty of differentiating "
          "some colours in the category for colour-blind users."))
add(("tab", "11", "Heuristic evaluation (Shneiderman, 1996; Few, 2006; Heer & Shneiderman, 2012; Bach et al., 2023)",
     [3.2, 7.0, 1.8], ["Principle", "How the dashboard meets it", "Rating"], [
         ["Overview first", "KPI cards, insight sentence, What stands out cards and full 2020-2026 trend on page 1", "Met"],
         ["Zoom and filter", "10 filters, drag-to-zoom, click-to-filter on 4 charts", "Met"],
         ["Details on demand", "Hover tooltips with exact values; CSV export", "Met"],
         ["Relate / linked views", "All charts on a page share one selection; sankey links markets to gateways", "Met"],
         ["History", "Selection stored in the URL; Reset buttons", "Partly (no undo)"],
         ["Single-screen glanceability (Few)", "KPIs, insight sentence and trend fit the first screen; detail moved "
          "to pages 2-4", "Met"],
         ["Data-ink and honest encoding", "Zero-based bars, labelled log scales, no 3-D, no decorative graphics", "Met"],
         ["Accessibility", "Text labels with every colour; high-contrast text; but some category colours are hard to "
          "separate for colour-blind users", "Partly"],
     ]))
add(("sub", "Strengths and limitations", "8.4"))
add(("p", "**Strengths:** The data used is authentic, and covers periods up to and including September 2026. The steps "
          "of cleaning are transparent and rules based. Cleaning, analysing and presenting the data of both arrivals "
          "and spending, is accomplished in a single tool, without any compromise on interactivity, even in the "
          "absence of an active internet connection."))
add(("p", "**Limitations:** We know some of the things that can be done to improve the tool, but at this time these "
          "items have not been included. These weaknesses include:"))
add(("ul", [
    "**The numbers being used.** We know that these immigration numbers are border crossing numbers and do not record "
    "how many individual people cross. We also know that there is no field for the purpose of a border crossing. "
    "This means that a Singaporean who crosses the border into Johor repeatedly will increase Singapore's numbers. "
    "There is no way to differentiate a tourist crossing the border for leisure from someone who is crossing the border "
    "for work.",
    "**How specific the information being provided is.** We know that arrival numbers can be broken down by market "
    "and state, but we also know that the spending numbers are only available at a national level, are annual and "
    "the published series ends in 2022. As a result, both sides of the dashboard cannot be filtered using the other, "
    "and there are no spending numbers available at a market or state level.",
    "**Entry states do not indicate the destination.** The data only tracks the state of border crossing. Air "
    "passengers arriving at KLIA, for instance, are included in the state of Selangor.",
    "**No causal relationship.** Our findings on the visa-free changes illustrate before-and-after cases and are "
    "lacking a control group or statistical tests, making it a correlational study only.",
    "**Structure:** the browser loads one file that contains both the application data and the charts. The data is "
    "then re-scanned in the browser every time a change is made to the filters. While this setup is great for "
    "working with monthly data, it would need to be moved to a server to work with larger datasets, like data at the "
    "level of a traveller.",
    "**Evaluation:** Functional testing only confirms the results that are shown on the dashboard, it does not take "
    "into account how easy the dashboard is to navigate. Our team did both the task-based and the heuristic "
    "evaluations. Real users, specifically tourism officers, were not used.",
]))

# ============================================================================ 9
add(("sec", "Interpretation of Major Findings", "9"))
add(("ol", [
    "**The markets have matured and there is no more room for recovery.** With record highs of 43.15M visitors in "
    "2025, it was up 10.4% compared to 2024. However, with slowing visitor growth for the months January to "
    "September 2026 at a rate of +3.7%, the Visit Malaysia 2026 strategy should concentrate on new target markets "
    "and increasing spending as visitor numbers have basically plateaued.",
    "**A major step forward occurred with visa-free travel.** Since Dec 1, 2023, China saw an increase in its "
    "citizens' arrivals in Malaysia from 1.66M in 2023 to 3.79M in 2024, with India experiencing a similar travel "
    "surge from 0.93M to 1.52M. That month was also when national total visitors exceeded their pre-pandemic levels. "
    "While we cannot say with 100% certainty, earlier studies have linked decreased visa restrictions to more travel, "
    "and post-pandemic visa waivers to a quicker recovery (Neumayer, 2010; Zheng et al., 2025).",
    "**Having only one market and only one point of access is dangerous.** With Singapore being the primary origin "
    "point, responsible for 48.3% of arrivals, and 94.5% of arrivals from Singapore crossing at Johor, a single "
    "disruption at the Johor-Singapore Causeway would affect approximately half of all visitors. Having other target "
    "countries, such as China, India, or European countries, would help diversify the customer base and lower the "
    "risk.",
    "**Every individual market will have their own specific entry point.** As an example, the airport in Selangor "
    "(KLIA) is used to serve the long haul travellers, and East Asian market. On the northern border, land entry is "
    "the standard method of transport for entry from Thailand. To get to and from Sarawak there is a border crossing "
    "from Brunei, and South Korea from Sabah. The combination of state and market must be used to plan the marketing "
    "and the building of infrastructure to support this market-gateway combination.",
    "**Managing the peaks and troughs of the tourism market is possible.** Most travellers are visiting during "
    "December and the middle of the year, while the low season for tourists falls in February and October. A good "
    "way to fill up the off season months is by marketing to countries like South Korea and Thailand.",
    "**Arrivals do not mean everything.** Spending increased by 23 percent per tourist between 2015 and 2019, yet "
    "visitor numbers were flat. In 2022, spending was still 63 percent lower than in 2019. If the spending data were "
    "available by market and by month, it would provide a much clearer view for policy decisions.",
]))

# ============================================================================ 10
add(("sec", "Conclusion", "10"))
add(("p", "For the project, we did all five stages: Stage A is for dataset collection (of five public datasets). For "
          "Stage B, we investigated six kinds of data-quality problems. For Stage C, we had to apply the seven EDA "
          "methods and we observed a market that has log-normal data, is highly concentrated, and has a seasonal cycle. "
          "For Stage D, we designed ten data visualisations. Finally, in Stage E, we created a dashboard with 13 data "
          "visualisations, 10 filters, and an interactivity that passed all of the tests we designed for it."))
add(("p", "For this part of the project, we created a tourism data dashboard that analyses 130,000+ records to find "
          "real-world tourism solutions such as which tourism market to focus on, what month and location to do it "
          "in, and what visitors spend on. For a future update of this project, we would connect the dashboard to "
          "the real-time data API of data.gov.my to allow data-driven forecasting of arrivals and real-time tourism "
          "spending data for the specific market. Finally, we would incorporate the findings of a formal user study "
          "on the tourism officers who would be the main end users of this project."))

# ============================================================================ References
add(("refs",))
for r in [
    "Bach, B., Freeman, E., Abdul-Rahman, A., Turkay, C., Khan, S., Fan, Y., & Chen, M. (2023). Dashboard design "
    "patterns. *IEEE Transactions on Visualization and Computer Graphics, 29*(1), 342–352. "
    "https://doi.org/10.1109/TVCG.2022.3209448",
    "Brooke, J. (1996). SUS: A \"quick and dirty\" usability scale. In P. W. Jordan, B. Thomas, B. A. Weerdmeester, & "
    "I. L. McClelland (Eds.), *Usability evaluation in industry* (pp. 189–194). Taylor & Francis.",
    "Cleveland, W. S., & McGill, R. (1984). Graphical perception: Theory, experimentation, and application to the "
    "development of graphical methods. *Journal of the American Statistical Association, 79*(387), 531–554. "
    "https://doi.org/10.1080/01621459.1984.10478080",
    "Department of Statistics Malaysia. (2022). *Inbound tourism expenditure of tourist by products, 2000–2021* [Data "
    "set]. data.gov.my. https://archive.data.gov.my/data/dataset/inbound-tourism-expenditure-of-tourist-by-products",
    "Department of Statistics Malaysia. (2023). *Inbound tourism expenditure of visitors by products (RM million), "
    "2000–2022* [Data set]. data.gov.my. "
    "https://archive.data.gov.my/data/dataset/inbound-tourism-expenditure-of-visitors-by-products-rm-million",
    "Few, S. (2006). *Information dashboard design: The effective visual communication of data*. O'Reilly Media.",
    "Heer, J., & Shneiderman, B. (2012). Interactive dynamics for visual analysis. *Communications of the ACM, 55*(4), "
    "45–54. https://doi.org/10.1145/2133806.2133821",
    "Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95. "
    "https://doi.org/10.1109/MCSE.2007.55",
    "Immigration Department of Malaysia. (2026a). *Monthly arrivals by nationality & sex* [Data set]. data.gov.my. "
    "https://data.gov.my/data-catalogue/arrivals",
    "Immigration Department of Malaysia. (2026b). *Monthly arrivals by state of entry, nationality & sex* [Data set]. "
    "data.gov.my. https://data.gov.my/data-catalogue/arrivals_soe",
    "McKinney, W. (2010). Data structures for statistical computing in Python. In S. van der Walt & J. Millman "
    "(Eds.), *Proceedings of the 9th Python in Science Conference* (pp. 56–61). "
    "https://doi.org/10.25080/Majora-92bf1922-00a",
    "Munzner, T. (2014). *Visualization analysis and design*. A K Peters/CRC Press.",
    "Neumayer, E. (2010). Visa restrictions and bilateral travel. *The Professional Geographer, 62*(2), 171–181. "
    "https://doi.org/10.1080/00330120903543714",
    "Plotly Technologies Inc. (2015). *Collaborative data science*. https://plot.ly",
    "Sarikaya, A., Correll, M., Bartram, L., Tory, M., & Fisher, D. (2019). What do we talk about when we talk about "
    "dashboards? *IEEE Transactions on Visualization and Computer Graphics, 25*(1), 682–692. "
    "https://doi.org/10.1109/TVCG.2018.2864903",
    "Shneiderman, B. (1996). The eyes have it: A task by data type taxonomy for information visualizations. In "
    "*Proceedings of the 1996 IEEE Symposium on Visual Languages* (pp. 336–343). IEEE. "
    "https://doi.org/10.1109/VL.1996.545307",
    "Tourism Malaysia. (2021). *Malaysia tourist arrivals and receipts, 2015–2020* [Data set]. data.gov.my. "
    "https://archive.data.gov.my/data/dataset/malaysia-tourist-arrival-and-reciepts",
    "Tukey, J. W. (1977). *Exploratory data analysis*. Addison-Wesley.",
    "United Nations, Eurostat, Organisation for Economic Co-operation and Development, & World Tourism Organization. "
    "(2010). *Tourism satellite account: Recommended methodological framework 2008* (Studies in Methods, Series F "
    "No. 80/Rev.1). United Nations.",
    "U.S. Department of Justice & Federal Trade Commission. (2010). *Horizontal merger guidelines*. "
    "https://www.justice.gov/atr/horizontal-merger-guidelines-08192010",
    "U.S. Department of Justice & Federal Trade Commission. (2023). *Merger guidelines*. "
    "https://www.justice.gov/atr/2023-merger-guidelines",
    "Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., Burovski, E., Peterson, P., "
    "Weckesser, W., Bright, J., van der Walt, S. J., Brett, M., Wilson, J., Millman, K. J., Mayorov, N., Nelson, A. "
    "R. J., Jones, E., Kern, R., Larson, E., ... SciPy 1.0 Contributors. (2020). SciPy 1.0: Fundamental algorithms "
    "for scientific computing in Python. *Nature Methods, 17*(3), 261–272. https://doi.org/10.1038/s41592-019-0686-2",
    "Zheng, C., Sun, X., & Wandelt, S. (2025). On the success of visa waiver policies: Post-pandemic evidence from "
    "China. *Transport Policy, 171*, 753–763. https://doi.org/10.1016/j.tranpol.2025.06.002",
]:
    add(("ref", r))

# ============================================================================ Appendices
add(("app", "Submission Contents and How to Run", "A"))
add(("tab", "A1", "Submission contents", [5.0, 7.0], ["Deliverable", "Location in the submission folder"], [
    ["Live dashboard (deployed online)", LIVE],
    ["Source code repository (GitHub)", REPO],
    ["Dataset links (online sources)", "Section 3.1 (files A-E of Table 3)"],
    ["Raw datasets (5 files, public)", "`data/raw/` (+ `data/reference/` ISO country codes)"],
    ["Cleaned data, data-quality report, EDA tables", "`data/processed/`"],
    ["Source code (Python + dashboard template)", "`src/` (`run_all.py` runs everything)"],
    ["EDA figures and 10 visualisations", "`figures/` (eda1-eda5 and v1-v10 PNG files)"],
    ["Interactive dashboard (offline copy, one file)", "`dashboard/Malaysia_Tourism_Dashboard.html`"],
    ["Dashboard screenshots", "`figures/dash_*.png`"],
    ["This report", "`report/CCS3133_Project_Report_Final.pdf` (LaTeX source: `report/latex/main.tex`)"],
]))
add(("p", "**To open the dashboard:** use the deployment link in Table A1, or double-click "
          "`dashboard/Malaysia_Tourism_Dashboard.html` to open the offline copy in Chrome, Edge or Firefox (no "
          "internet needed)."))
add(("p", "**To reproduce everything:** install Python 3 with pandas, numpy, scipy, matplotlib, plotly, pillow, "
          "python-docx and pypdf, then run `python src/run_all.py` from the project folder. This runs 01_preprocess, "
          "02_eda, 03_visualisations, 04_build_dashboard, 05_screenshots (which needs Google Chrome), "
          "06_test_dashboard, 07_build_report and 08_build_final_report, in that order."))
add(("app", "Planned User Evaluation (System Usability Scale)", "B"))
add(("p", "In our Section 8 evaluation, we provide some initial analysis, but this is only the beginning. Next, we will "
          "ask a small group of 5-10 people (students or staff) to perform tasks Q1-Q6 on the dashboard, and then "
          "rate each of the Table B1 statements on a scale of 1-5 (strongly disagree to strongly agree). The System Usability "
          "Scale (SUS) formula uses a score range of 0-100 and a score above 68 is above average. The score formula "
          "is 2.5 times the sum of the scores of the odd numbered statements (each statement score minus one) plus "
          "the sum of the scores of the even numbered statements (5 minus each statement score) (Brooke, 1996), as "
          "in Equation 1:"))
add(("eq",
     r"\mathrm{SUS} = 2.5 \times \Big[\sum_{i \in \{1,3,5,7,9\}} (s_i - 1) \;+\; \sum_{i \in \{2,4,6,8,10\}} (5 - s_i)\Big]",
     "SUS = 2.5 × [ Σ<sub><i>i</i> odd</sub> (<i>s<sub>i</sub></i> − 1) + Σ<sub><i>i</i> even</sub> "
     "(5 − <i>s<sub>i</sub></i>) ]"))
add(("tab", "B1", "System Usability Scale items used in the planned user evaluation", [0.8, 11.2], ["#", "Statement"], [
    ["1", "I think that I would like to use this dashboard frequently."],
    ["2", "I found the dashboard unnecessarily complex."],
    ["3", "I thought the dashboard was easy to use."],
    ["4", "I think that I would need the support of a technical person to be able to use this dashboard."],
    ["5", "I found the various functions in this dashboard were well integrated."],
    ["6", "I thought there was too much inconsistency in this dashboard."],
    ["7", "I would imagine that most people would learn to use this dashboard very quickly."],
    ["8", "I found the dashboard very cumbersome to use."],
    ["9", "I felt very confident using the dashboard."],
    ["10", "I needed to learn a lot of things before I could get going with this dashboard."],
]))
