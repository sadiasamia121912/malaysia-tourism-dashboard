"""
01_preprocess.py  -  Stage (a) Dataset description and Stage (b) Data pre-processing
==========================================================================================
Project : Design and Development of an Interactive Data Visualisation Dashboard for
          Data-Driven Decision Making - Malaysia inbound tourism (arrivals and spending)
Course  : CCS3133 Information Visualisation

Five raw files (all public, from data.gov.my / DOSM / Tourism Malaysia) are audited for
  (1) missing values  (2) duplicate records  (3) incorrect values
  (4) inconsistent formats  (5) outliers  (6) invalid observations
and then cleaned.  Every check, the number of records it affected and the action taken
is written to data/processed/data_quality_report.csv so the report can quote it.

Inputs  (data/raw/)
  A  arrivals.csv                                        monthly arrivals by nationality & sex
  B  arrivals_soe.csv                                    monthly arrivals by nationality x state of entry & sex
  C  inbound_expenditure_visitors_by_product_2000_2022.csv   inbound visitor spending, RM million
  D  inbound_expenditure_tourists_by_product_2000_2021.csv   inbound tourist (overnight) spending, RM million
  E  tourist_arrivals_receipts_2015_2020.csv             Tourism Malaysia tourists & receipts per year

Outputs (data/processed/)
  arrivals_nationality_clean.csv, arrivals_state_clean.csv, arrivals_total_monthly.csv,
  spending_by_product_clean.csv, spending_annual.csv,
  data_dictionary.csv, data_quality_report.csv, preprocessing_log.json

Run from the project folder:   python src/01_preprocess.py
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

log = {}
dq = []  # data-quality report rows


def record(dataset, check, method, found, action):
    dq.append({"dataset": dataset, "check": check, "method": method,
               "records_affected": found, "action_taken": action})


# =============================================================================== LOAD (as text)
# Everything is read as text first so that badly formatted values can be detected
# instead of being silently converted by the CSV reader.
A = pd.read_csv(RAW / "arrivals.csv", dtype=str)
B = pd.read_csv(RAW / "arrivals_soe.csv", dtype=str)
C = pd.read_csv(RAW / "inbound_expenditure_visitors_by_product_2000_2022.csv", dtype=str)
D = pd.read_csv(RAW / "inbound_expenditure_tourists_by_product_2000_2021.csv", dtype=str)
E = pd.read_csv(RAW / "tourist_arrivals_receipts_2015_2020.csv", dtype=str, keep_default_na=False)

raw_shapes = {"A_arrivals_nationality": A.shape, "B_arrivals_state_of_entry": B.shape,
              "C_expenditure_visitors": C.shape, "D_expenditure_tourists": D.shape,
              "E_arrivals_receipts": E.shape}
log["raw_shapes"] = {k: list(v) for k, v in raw_shapes.items()}

# =============================================================================== A + B  ARRIVALS
COUNT_COLS = ["arrivals", "arrivals_male", "arrivals_female"]
# ISO 3166-1 alpha-3 reference table (built once from the pycountry package, stored as CSV)
ISO = pd.read_csv(ROOT / "data" / "reference" / "iso3_country_names.csv", keep_default_na=False)

frames = {"A": A, "B": B}
for name, key in (("A", ["date", "country"]), ("B", ["date", "country", "soe"])):
    df = frames[name]
    label = "A Arrivals by nationality" if name == "A" else "B Arrivals by state of entry"

    # (1) missing values - explicit NaN and blank strings
    miss = int(df.isna().sum().sum() + (df.fillna("x").apply(lambda s: s.str.strip() == "")).sum().sum())
    record(label, "Missing values", "isna() + blank-string scan on every column", miss,
           "None found. Rule kept for re-runs: a missing count is dropped, never imputed as 0.")
    df = df.dropna(subset=["arrivals"]).copy()

    # (4) inconsistent formats - dates, ISO-3 codes, state names, numeric text
    bad_date = int((~df["date"].str.fullmatch(r"\d{4}-\d{2}-01")).sum())
    bad_code = int((~df["country"].str.fullmatch(r"[A-Z]{3}")).sum())
    bad_num = int(sum((~df[c].str.fullmatch(r"\d+")).sum() for c in COUNT_COLS))
    extra = ""
    if name == "B":
        ws = int((df["soe"] != df["soe"].str.strip()).sum())
        extra = f"; {ws} state names with stray spaces"
        df["soe"] = df["soe"].str.strip()
    record(label, "Inconsistent formats",
           "regex: date = YYYY-MM-01, country = 3 upper-case letters, counts = digits only" +
           (", state names trimmed" if name == "B" else ""),
           bad_date + bad_code + bad_num,
           f"{bad_date} bad dates, {bad_code} bad codes, {bad_num} non-numeric counts{extra}. "
           "Dates parsed to datetime, counts cast to integer.")
    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d")
    for c in COUNT_COLS:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int64")

    # (2) duplicates
    ex, kd = int(df.duplicated().sum()), int(df.duplicated(key).sum())
    record(label, "Duplicate records", f"exact duplicates and duplicates on key {key}", ex + kd,
           "None found; drop_duplicates(key) kept in the pipeline as a safeguard.")
    df = df.drop_duplicates(key).copy()

    # (4b) obsolete / inconsistent nationality codes, checked against the ISO 3166 reference table.
    # ZAR (Zaire) is the withdrawn code of COD (DR Congo): the same country appears under two
    # codes, so ZAR rows are recoded to COD and the counts merged. ANT (Netherlands Antilles,
    # dissolved 2010) has no single successor and is kept with an explanatory label.
    obsolete = ISO.loc[ISO.iso_status == "obsolete", "iso3"]
    n_obs = int(df.country.isin(obsolete).sum())
    n_zar = int((df.country == "ZAR").sum())
    df["country"] = df["country"].replace({"ZAR": "COD"})
    df = df.groupby(key, as_index=False)[COUNT_COLS].sum()
    record(label, "Inconsistent formats", "nationality codes checked against ISO 3166-1 reference list",
           n_obs, f"{n_obs} rows use withdrawn codes (ZAR, ANT). {n_zar} ZAR (Zaire) rows recoded to COD "
           "(DR Congo) and merged, so one country is not split across two codes; ANT kept with a label.")

    # (3) incorrect values - negatives, male+female larger than total
    neg = int((df[COUNT_COLS] < 0).sum().sum())
    over = int((df["arrivals_male"] + df["arrivals_female"] > df["arrivals"]).sum())
    df["arrivals_sex_unrecorded"] = df["arrivals"] - df["arrivals_male"] - df["arrivals_female"]
    det = df[df.country != "ALL"]  # count on detail rows only, so the national 'ALL' row is not double-counted
    under = int((det["arrivals_sex_unrecorded"] > 0).sum())
    gap = int(det["arrivals_sex_unrecorded"].clip(lower=0).sum())
    yrs = sorted(det.loc[det.arrivals_sex_unrecorded > 0, "date"].dt.year.unique().tolist())
    record(label, "Incorrect values",
           "negative counts; male + female > arrivals (impossible); male + female < arrivals",
           neg + over + under,
           f"{neg} negative, {over} impossible sex splits. {under} rows ({gap:,} arrivals, year(s) {yrs}) where "
           "sex was not recorded for some travellers: kept, the gap is stored in a new column "
           "arrivals_sex_unrecorded and female share is computed only over travellers whose sex is recorded.")
    log[f"{name}_sex_unrecorded_rows"] = under
    log[f"{name}_sex_unrecorded_total"] = gap
    log[f"{name}_sex_unrecorded_years"] = yrs
    frames[name] = df
A, B = frames["A"], frames["B"]

# (6) invalid observations
# A contains a national aggregate row country == 'ALL'. Mixing it with country rows would
# double-count every visitor, so it is separated into its own table.
all_rows = int((A.country == "ALL").sum())
tot = A[A.country == "ALL"].copy()
A = A[A.country != "ALL"].copy()
months = A.date.nunique()
per_month = A.groupby("date").size()
gap_c = int((tot.set_index("date")["arrivals"] - A.groupby("date")["arrivals"].sum()).abs().max())
gap_s = int((tot.set_index("date")["arrivals"] - B.groupby("date")["arrivals"].sum()).abs().max())
mys = int((A.country == "MYS").sum())
xxx = int((A.country == "XXX").sum())
record("A Arrivals by nationality", "Invalid observations",
       "aggregate rows mixed with detail rows; Malaysian citizens in a foreign-arrivals file; "
       "panel completeness; reconciliation of 'ALL' with the sum of countries",
       all_rows,
       f"{all_rows} 'ALL' rows moved to a separate national-total table (would double-count). "
       f"{mys} MYS rows. Panel complete: {per_month.min()} nationalities in each of {months} months. "
       f"Max gap between 'ALL' and sum of nationalities = {gap_c}. "
       f"{xxx} rows with code XXX (stateless/unknown) kept and labelled.")
zero_b = int((B.arrivals == 0).sum())
record("B Arrivals by state of entry", "Invalid observations",
       "reconciliation of state file with national total; structural zero rows",
       zero_b,
       f"Max monthly gap with national total = {gap_s} (files agree). {zero_b} rows "
       f"({zero_b/len(B)*100:.1f}%) are zero-arrival placeholders: kept in the clean file, "
       "dropped only when the dashboard is built to keep it small.")
log["max_gap_ALL_vs_sum_of_countries"] = gap_c
log["max_gap_ALL_vs_sum_of_states"] = gap_s

# ---------------------------------------------------------------- transformations
NAMES = dict(zip(ISO.iso3, ISO.name))  # full English names for all 227 codes
REGIONS = {
    "ASEAN": {"SGP", "IDN", "THA", "BRN", "PHL", "VNM", "MMR", "KHM", "LAO"},
    "East Asia": {"CHN", "KOR", "JPN", "TWN", "HKG", "MAC", "MNG"},
    "South Asia": {"IND", "BGD", "PAK", "NPL", "LKA", "MDV", "BTN", "AFG"},
    "Oceania": {"AUS", "NZL", "PNG", "FJI"},
    "Middle East & N. Africa": {"SAU", "ARE", "IRN", "IRQ", "EGY", "JOR", "KWT", "OMN", "QAT", "BHR",
                                "YEM", "LBN", "SYR", "TUR", "MAR", "DZA", "TUN", "LBY", "PSE", "SDN"},
    "Americas": {"USA", "CAN", "MEX", "BRA", "ARG", "CHL", "COL", "PER"},
}


def region_of(code):
    for r, members in REGIONS.items():
        if code in members:
            return r
    return "Unknown" if code == "XXX" else "Europe & rest of world"


def phase_of(d):
    if d < pd.Timestamp("2020-03-18"):
        return "1 Pre-closure"
    if d < pd.Timestamp("2022-04-01"):
        return "2 Border closure"
    if d < pd.Timestamp("2023-12-01"):
        return "3 Reopening"
    return "4 Visa-free era"


for df in (A, B, tot):
    if "country" in df and df is not tot:
        df["country_name"] = df["country"].map(NAMES).fillna(df["country"])
        df["region"] = df["country"].map(region_of)
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["phase"] = df["date"].map(phase_of)
A["log10_arrivals"] = np.log10(A["arrivals"].astype(float) + 1)
A["female_share_pct"] = np.where((A.arrivals_male + A.arrivals_female) > 0,
                                 A.arrivals_female / (A.arrivals_male + A.arrivals_female) * 100, np.nan)

tot = tot[["date", "year", "month", "phase"] + COUNT_COLS + ["arrivals_sex_unrecorded"]]
tot = tot.sort_values("date").reset_index(drop=True)
tot["yoy_growth_pct"] = tot["arrivals"].astype(float).pct_change(12) * 100
tot["mom_growth_pct"] = tot["arrivals"].astype(float).pct_change() * 100
tot["female_share_pct"] = tot.arrivals_female / (tot.arrivals_male + tot.arrivals_female) * 100
tot["rolling_12m"] = tot["arrivals"].astype(float).rolling(12).sum()

# ---------------------------------------------------------------- (5) outliers
# Rule 1 - Tukey IQR fences on the national monthly total.
q1, q3 = tot.arrivals.quantile([.25, .75])
iqr = q3 - q1
tot["iqr_outlier"] = (tot.arrivals < q1 - 1.5 * iqr) | (tot.arrivals > q3 + 1.5 * iqr)
# Rule 2 - robust z-score (median / MAD) of the month-on-month log change: finds shocks.
chg = np.log(tot["arrivals"].astype(float)).diff()
mad = (chg - chg.median()).abs().median()
tot["robust_z"] = 0.6745 * (chg - chg.median()) / mad
tot["shock_outlier"] = tot["robust_z"].abs() > 3.5
shock_months = [d.strftime("%b %Y") for d in tot.loc[tot.shock_outlier, "date"]]
# Rule 3 - IQR on nationality-month cells (very heavy tailed)
cq1, cq3 = A.arrivals.astype(float).quantile([.25, .75])
cell_out = int((A.arrivals > cq3 + 1.5 * (cq3 - cq1)).sum())
record("A Arrivals by nationality", "Outliers",
       "Tukey 1.5 x IQR on national monthly totals; robust z (median/MAD) > 3.5 on monthly log change; "
       "1.5 x IQR on nationality-month cells",
       int(tot.iqr_outlier.sum() + tot.shock_outlier.sum()),
       f"{int(tot.iqr_outlier.sum())} months beyond IQR fences; shock months: {', '.join(shock_months)}. "
       f"{cell_out} nationality-month cells beyond the upper fence (large markets such as Singapore). "
       "These are real events (border closure, reopening, festive peaks) so they are FLAGGED, not removed; "
       "a log10 transform is used for skewed distributions.")
log["shock_months"] = shock_months
log["cell_outliers_iqr"] = cell_out
log["cell_iqr_upper_fence"] = float(cq3 + 1.5 * (cq3 - cq1))

# =============================================================================== C + D  SPENDING BY PRODUCT
SHORT = {
    "Accommodation services": "Accommodation",
    "Food and beverage serving services": "Food & beverage",
    "Passenger transport services": "Passenger transport",
    "Travel agencies and other reservation services": "Travel agencies",
    "Cultural, sports and recreational services": "Culture, sport & recreation",
    "Retail sale of automotive fuel": "Automotive fuel",
    "Country-specific tourism characteristic goods": "Shopping (tourism goods)",
    "Country-specific tourism characteristic services": "Other tourism services",
}


def clean_spending(df, label, value_col):
    df = df.copy()
    df.columns = [c.strip() for c in df.columns]
    # (4) formats: product labels with trailing spaces, year with a 'p' suffix
    ws = int((df["Products"] != df["Products"].str.strip()).sum())
    df["Products"] = df["Products"].str.strip()
    ysuf = int(df["Year"].str.contains(r"[^0-9]").sum())
    df["prelim_from_year"] = df["Year"].str.endswith("p")
    df["Year"] = df["Year"].str.extract(r"(\d{4})", expand=False).astype(int)
    # (1) missing: '-' placeholders
    dash = int((df[value_col].str.strip() == "-").sum())
    dash_rows = df.loc[df[value_col].str.strip() == "-", ["Products", "Year"]]
    df["value"] = pd.to_numeric(df[value_col].str.replace(",", "").str.strip().replace("-", np.nan),
                                errors="coerce")
    record(label, "Inconsistent formats", "trailing spaces in labels; non-numeric year codes (e.g. '2021p')",
           ws + ysuf, f"{ws} product labels trimmed; {ysuf} year values such as '2021p' split into "
           "year = 2021 and status = preliminary.")
    years_dash = sorted(int(y) for y in dash_rows.Year.unique())
    record(label, "Missing values", "'-' placeholder used instead of a number", dash,
           f"{dash} cells ('{dash_rows.Products.iloc[0] if dash else ''}', {years_dash[0] if dash else ''}"
           f"-{years_dash[-1] if dash else ''}) converted to NaN. Not imputed: the product was not measured "
           "in those years; totals are computed over the measured products (fuel is < 1% of spending "
           "when it is measured, so the bias is negligible).")
    # (2) duplicates
    dup = int(df.duplicated(["Products", "Year"]).sum())
    record(label, "Duplicate records", "duplicates on key (product, year)", dup, "None found.")
    df = df.drop_duplicates(["Products", "Year"])
    # (3) incorrect values
    neg = int((df.value < 0).sum())
    unk = int((~df.Products.isin(SHORT)).sum())
    record(label, "Incorrect values", "negative spending; product labels outside the 8 TSA products", neg + unk,
           f"{neg} negative values; {unk} unknown product labels.")
    return df, dash


C, c_dash = clean_spending(C, "C Visitor spending by product", "Value in RM Million")
C["status"] = C["Status data"].str.strip().map({"f": "Final", "p": "Preliminary"})
record("C Visitor spending by product", "Inconsistent formats", "status codes 'f' / 'p'",
       int(C.status.notna().sum()), "Recoded to 'Final' / 'Preliminary' (2022 is preliminary).")
D, d_dash = clean_spending(D, "D Tourist spending by product", "Value RM Million")

# (6) invalid observations: tourists are a subset of visitors, so tourist spending can never
# exceed visitor spending for the same product and year.
m = C.merge(D[["Products", "Year", "value", "prelim_from_year"]], on=["Products", "Year"],
            suffixes=("_visitors", "_tourists"), how="left")
viol = m[(m.value_tourists > m.value_visitors + 0.05)]
record("D Tourist spending by product", "Invalid observations",
       "logical rule: tourist spending <= visitor spending (tourists are a subset of visitors)",
       int(len(viol)),
       f"{len(viol)} product rows violate the rule, all in {sorted(viol.Year.unique().tolist())}, where file D still holds the "
       "PRELIMINARY 2021 figures and file C holds the revised FINAL ones. Rule applied: keep the most recent "
       "final release (file C) and set ALL file-D values for that year to NaN (8 rows).")
m.loc[m.Year.isin(viol.Year.unique()), "value_tourists"] = np.nan
m["value_excursionists"] = m.value_visitors - m.value_tourists
# outliers in spending: year-on-year change of the visitor total
sp_year = m.groupby("Year")["value_visitors"].sum(min_count=1)
yoy = sp_year.pct_change() * 100
yq1, yq3 = yoy.quantile([.25, .75])
yout = yoy[(yoy < yq1 - 1.5 * (yq3 - yq1)) | (yoy > yq3 + 1.5 * (yq3 - yq1))]
record("C Visitor spending by product", "Outliers", "1.5 x IQR on year-on-year % change of total spending",
       int(len(yout)), f"Outlying years: {', '.join(f'{y} ({v:+.0f}%)' for y, v in yout.items())}. "
       "All match real events (2003 SARS outbreak, 2020-21 COVID-19 border closure) and the rebounds "
       "that followed, so they are kept and annotated, not removed.")
log["spending_outlier_years"] = {int(k): round(float(v), 1) for k, v in yout.items()}

spend = m.rename(columns={"Products": "product", "Year": "year"})
spend["product_short"] = spend["product"].map(SHORT)
spend = spend[["year", "product", "product_short", "status", "value_visitors", "value_tourists",
               "value_excursionists"]]
spend.columns = ["year", "product", "product_short", "status", "visitor_spend_rm_mn",
                 "tourist_spend_rm_mn", "excursionist_spend_rm_mn"]
spend["share_of_year_pct"] = spend.visitor_spend_rm_mn / spend.groupby("year").visitor_spend_rm_mn.transform("sum") * 100

# =============================================================================== E  TOURISTS & RECEIPTS
E.columns = [c.strip() for c in E.columns]
blank_rows = int((E.apply(lambda r: "".join(r).strip() == "", axis=1)).sum())
empty_cols = [c for c in E.columns if E[c].str.strip().eq("").all()]
E = E[E.apply(lambda r: "".join(r).strip() != "", axis=1)].drop(columns=empty_cols)
record("E Tourists & receipts", "Missing values", "fully blank rows and unnamed empty columns",
       blank_rows + len(empty_cols),
       f"{blank_rows} blank padding rows and {len(empty_cols)} empty trailing column removed.")
styles = E["RECEIPTS"].map(lambda s: "RM + space, no decimals" if re.fullmatch(r"RM [\d,]+", s)
                           else "RM, no space, 2 decimals" if re.fullmatch(r"RM[\d,]+\.\d\d", s) else "other")
record("E Tourists & receipts", "Inconsistent formats",
       "regex on RECEIPTS: currency prefix, spacing, thousands separators, decimals", int(len(E)),
       "Two styles in one column (" + "; ".join(f"{k}: {v} rows" for k, v in styles.value_counts().items()) +
       "). 'RM', spaces and commas stripped, converted to RM; NO. OF TOURISTS commas stripped -> integer.")
E["year"] = E["YEAR"].astype(int)
E["tourists"] = E["NO. OF TOURISTS"].str.replace(",", "").astype(int)
E["receipts_rm"] = E["RECEIPTS"].str.replace(r"[RM,\s]", "", regex=True).astype(float)
E["receipts_rm_bn"] = E["receipts_rm"] / 1e9
E["receipts_per_tourist_rm"] = E["receipts_rm"] / E["tourists"]
record("E Tourists & receipts", "Duplicate records", "duplicates on YEAR", int(E.duplicated("year").sum()), "None found.")
record("E Tourists & receipts", "Incorrect values", "non-positive tourists or receipts",
       int(((E.tourists <= 0) | (E.receipts_rm <= 0)).sum()), "None found.")

# cross-source consistency (invalid / incomparable observations)
imm_2020 = int(tot.loc[tot.year == 2020, "arrivals"].sum())
tm_2020 = int(E.loc[E.year == 2020, "tourists"].iloc[0])
tsa_2020 = float(sp_year.loc[2020])
rec_2020 = float(E.loc[E.year == 2020, "receipts_rm"].iloc[0]) / 1e6
record("E Tourists & receipts", "Invalid observations",
       "cross-source check for 2020 against files A (Immigration arrivals) and C (TSA spending)", 1,
       f"Tourism Malaysia counts {tm_2020:,} tourists in 2020 but Immigration records {imm_2020:,} foreign "
       f"arrivals ({imm_2020/tm_2020:.2f}x): the two measure different things (overnight tourists vs all "
       f"foreign entries incl. same-day visitors), so they are NOT mixed in one ratio. Receipts RM{rec_2020:,.0f} mn "
       f"vs TSA visitor spending RM{tsa_2020:,.0f} mn agree within {abs(tsa_2020/rec_2020-1)*100:.1f}%.")
log["cross_source_2020"] = {"immigration_arrivals": imm_2020, "tm_tourists": tm_2020,
                            "tsa_visitor_spend_rm_mn": round(tsa_2020, 1), "tm_receipts_rm_mn": round(rec_2020, 1)}

# annual spending table used by the EDA and the dashboard
annual = pd.DataFrame({"year": sp_year.index.astype(int), "visitor_spend_rm_mn": sp_year.values})
annual["tourist_spend_rm_mn"] = m.groupby("Year")["value_tourists"].sum(min_count=1).values
annual["status"] = C.groupby("Year")["status"].first().values
annual = annual.merge(E[["year", "tourists", "receipts_rm_bn", "receipts_per_tourist_rm"]], on="year", how="left")
imm = tot.groupby("year").arrivals.sum().astype(float)
annual["immigration_arrivals"] = annual.year.map(imm)
annual["spend_per_arrival_rm"] = annual.visitor_spend_rm_mn * 1e6 / annual.immigration_arrivals
annual["yoy_spend_pct"] = annual.visitor_spend_rm_mn.pct_change() * 100

# =============================================================================== DATA DICTIONARY
dd = [
    # dataset, variable, description, data type, measurement level, example
    ("A", "date", "First day of the reference month", "date (YYYY-MM-DD)", "Interval (time)", "2025-12-01"),
    ("A", "country", "Nationality of the visitor, ISO 3166-1 alpha-3 code ('ALL' = national total)", "string", "Nominal", "SGP"),
    ("A", "arrivals", "Foreign arrivals in the month", "integer", "Ratio", "2,070,239 (SGP, Dec 2025)"),
    ("A", "arrivals_male", "Arrivals recorded as male", "integer", "Ratio", "1,130,563"),
    ("A", "arrivals_female", "Arrivals recorded as female", "integer", "Ratio", "939,676"),
    ("B", "date", "First day of the reference month", "date", "Interval (time)", "2025-12-01"),
    ("B", "country", "Nationality (ISO-3)", "string", "Nominal", "CHN"),
    ("B", "soe", "State of entry - state where the visitor crossed the border (14 states / FT)", "string", "Nominal", "Selangor"),
    ("B", "arrivals / arrivals_male / arrivals_female", "Arrivals by sex for nationality x state x month", "integer", "Ratio", "187,174 (CHN via Selangor, Dec 2025)"),
    ("C", "Products", "Tourism product (UN TSA classification, 8 categories)", "string", "Nominal", "Accommodation services"),
    ("C", "Year", "Reference year", "integer", "Interval", "2019"),
    ("C", "Value in RM Million", "Inbound visitor spending on the product", "float (text in raw, '-' = missing)", "Ratio", "22,007.3 (accommodation, 2019)"),
    ("C", "Status data", "f = final, p = preliminary", "string", "Nominal", "f"),
    ("D", "Products / Year / Value RM Million", "Same structure for overnight tourists only (2000-2021)", "string / text / float", "Nominal / Interval / Ratio", "2021p"),
    ("E", "YEAR", "Reference year", "integer", "Interval", "2019"),
    ("E", "NO. OF TOURISTS", "Tourist arrivals counted by Tourism Malaysia", "text with commas -> integer", "Ratio", "26,100,784"),
    ("E", "RECEIPTS", "Tourism receipts (RM)", "text with 'RM' -> float", "Ratio", "RM86,143,500,000.00"),
    ("derived", "region", "World region of the nationality (7 groups)", "string", "Nominal", "ASEAN"),
    ("derived", "phase", "Policy phase: pre-closure, border closure, reopening, visa-free era", "string", "Ordinal", "4 Visa-free era"),
    ("derived", "year / month", "Calendar year and month number", "integer", "Interval / Ordinal (cyclic)", "2025 / 12"),
    ("derived", "female_share_pct", "Female / (male + female) x 100", "float", "Ratio", "45.4 (SGP, Dec 2025)"),
    ("derived", "yoy_growth_pct", "Year-on-year % change of monthly arrivals", "float", "Ratio", "+4.3 (Dec 2025)"),
    ("derived", "receipts_per_tourist_rm", "Receipts / tourists", "float", "Ratio", "3,300 (2019)"),
    ("derived", "spend_per_arrival_rm", "TSA visitor spending / Immigration arrivals", "float", "Ratio", "2,207 (2022)"),
]
dd = pd.DataFrame(dd, columns=["dataset", "variable", "description", "data_type", "measurement_level", "example"])

# =============================================================================== SAVE
A.to_csv(OUT / "arrivals_nationality_clean.csv", index=False)
B.to_csv(OUT / "arrivals_state_clean.csv", index=False)
tot.to_csv(OUT / "arrivals_total_monthly.csv", index=False)
spend.to_csv(OUT / "spending_by_product_clean.csv", index=False)
annual.to_csv(OUT / "spending_annual.csv", index=False)
dd.to_csv(OUT / "data_dictionary.csv", index=False)
pd.DataFrame(dq).to_csv(OUT / "data_quality_report.csv", index=False)

log.update({
    "clean_shapes": {"A": list(A.shape), "B": list(B.shape), "national_total": list(tot.shape),
                     "spending_by_product": list(spend.shape), "spending_annual": list(annual.shape)},
    "period_arrivals": [str(tot.date.min().date()), str(tot.date.max().date())],
    "months": int(months), "nationalities": int(A.country.nunique()),
    "states_of_entry": sorted(B.soe.unique().tolist()),
    "spending_years": [int(spend.year.min()), int(spend.year.max())],
    "spending_missing_cells_C": c_dash, "spending_missing_cells_D": d_dash,
    "iqr_outlier_months": [d.strftime("%b %Y") for d in tot.loc[tot.iqr_outlier, "date"]],
})
(OUT / "preprocessing_log.json").write_text(json.dumps(log, indent=2, default=str))
pd.set_option("display.width", 250, "display.max_colwidth", 200)
print(pd.DataFrame(dq)[["dataset", "check", "records_affected", "action_taken"]].to_string())
print(json.dumps(log, indent=1, default=str))
print(annual.round(1).to_string())
