# CCS3133 Information Visualisation – Project (P1)

**Design and Development of an Interactive Data Visualisation Dashboard for Data-Driven Decision Making**
Topic area: **Tourism – tourist arrivals and spending** (Malaysia, arrivals 2020–2026, spending 2000–2022)

## Group members
| Name | Student ID |
|---|---|
| Sadia Afrin Samia | AIU24102090 |
| Mahian Ibne Ferdous | AIU24102056 |
| Khandakar Jahanjeb Faheem | AIU24102353 |

## What to open
| Deliverable | File |
|---|---|
| Live dashboard (deployed on GitHub Pages) | https://sadiasamia121912.github.io/malaysia-tourism-dashboard/ |
| GitHub repository (all code, data and report) | https://github.com/sadiasamia121912/malaysia-tourism-dashboard |
| Interactive dashboard (double-click, works offline) | `dashboard/Malaysia_Tourism_Dashboard.html` |
| **Final project report (PDF)** | `report/CCS3133_Project_Report_Final.pdf` |
| LaTeX source of the final report | `report/latex/main.tex` (figures read from `figures/`) |
| Earlier draft report (Word + PDF) | `report/CCS3133_Project_Report.docx`, `report/CCS3133_Project_Report.pdf` |
| Raw datasets (5 public files) | `data/raw/` |
| Cleaned data, data-quality report, EDA tables, test results | `data/processed/` |
| EDA figures (stage c) | `figures/eda1…eda5*.png` |
| 10 visualisations (stage d) | `figures/v1…v10*.png` |
| Dashboard screenshots (stage e) | `figures/dash_*.png` |
| Source code | `src/` |

## Requirement → where it is done
| Question-paper stage | Script | Report section |
|---|---|---|
| Tool choice and justification | – | 2 |
| a. Dataset selection (source, records, variables, types, measurement levels) | `01_preprocess.py` (data dictionary) | 3 |
| b. Pre-processing (missing, duplicates, incorrect, formats, outliers, invalid) | `01_preprocess.py` → `data_quality_report.csv` | 4 |
| c. EDA (descriptive, frequency, histogram, box, scatter, correlation, distribution) | `02_eda.py` | 5 |
| d. ≥ 6 visualisations + why each was chosen | `03_visualisations.py` (10 charts) | 6 |
| e. Dashboard (≥ 5 charts, ≥ 2 filters, labels, legends, layout, navigation) | `dashboard_template.html`, `04_build_dashboard.py` (13 charts, 10 filters, 5 pages) | 7 |
| Evaluation of effectiveness | `06_test_dashboard.py` (automated test) | 8 |
| Interpretation of findings | – | 9 |

## Reproduce
Python 3 with `pandas numpy scipy matplotlib plotly pillow python-docx pypdf`, and Google Chrome (for screenshots, the test and the PDF).
`src/08_build_final_report.py` writes the LaTeX source and typesets the final PDF; to compile the LaTeX yourself, run `pdflatex main.tex` twice inside `report/latex/` (or upload that folder plus `figures/` to Overleaf).
```
python src/run_all.py
```
Dashboard views can be bookmarked, e.g. `Malaysia_Tourism_Dashboard.html#tab=overview&from=2023-12&market=CHN`.

## Data sources
- Immigration Department of Malaysia via data.gov.my (CC BY 4.0): monthly arrivals by nationality & sex; by state of entry.
- Department of Statistics Malaysia (Tourism Satellite Account): inbound tourism expenditure of visitors / tourists by products.
- Tourism Malaysia: Malaysia tourist arrivals and receipts 2015–2020.
- `data/reference/iso3_country_names.csv` was generated once from the `pycountry` package (ISO 3166).
