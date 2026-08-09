# Hospital Operations & Patient Outcomes Analytics Dashboard

An end-to-end healthcare analytics project simulating a real hospital operations
reporting workflow: synthetic patient admissions data → SQL database → Python
data cleaning & validation → KPI queries → interactive dashboard.

**Live dashboard:** open `dashboard/index.html` in any browser (no server needed).

## Project Overview

This project analyzes hospital admissions data to answer the kinds of
operational questions hospital leadership tracks daily:

- What is our patient volume trend month over month?
- Which departments have the highest 30-day readmission rates?
- What is the average length of stay (LOS) by department?
- How do charges break down by insurance type (revenue cycle)?
- Which diagnoses drive the longest hospital stays?

> **Note on data:** This project uses a fully **synthetic** dataset (4,000
> generated admission records) — no real patient data is used anywhere.
> The data generation logic is designed to reflect realistic hospital
> operations patterns (department-level LOS differences, age-correlated
> readmission risk, insurance mix, etc.) and intentionally includes data
> quality issues (duplicates, missing values, inconsistent labels, invalid
> entries) so the cleaning step reflects real-world EHR data work.

## Tech Stack

| Layer | Tool |
|---|---|
| Data generation | Python (pandas, numpy) |
| Data cleaning & validation | Python (pandas) |
| Database | SQL (SQLite) |
| KPI queries | SQL (window functions, aggregations) |
| Dashboard | HTML/JS (Chart.js) — Power BI–style layout |

## Pipeline

```
01_generate_data.py   → data/hospital_admissions_raw.csv    (synthetic, intentionally messy)
02_clean_data.py      → data/hospital_admissions_clean.csv  (validated & cleaned)
03_load_to_sql.py     → data/hospital_analytics.db          (SQLite database)
04_run_kpis.py        → dashboard/kpi_data.json             (KPI query results)
```

Run the full pipeline:
```bash
python notebooks/01_generate_data.py
python notebooks/02_clean_data.py
python notebooks/03_load_to_sql.py
python notebooks/04_run_kpis.py
```

Then open `dashboard/index.html` in a browser.

## Data Cleaning Highlights

- Removed duplicate records from simulated multi-source ingestion
- Standardized inconsistent categorical labels (e.g., "M"/"F" vs "Male"/"Female" — common when merging Epic/Cerner-style exports)
- Handled missing values (`insurance_type` → flagged "Unknown" rather than dropped, to preserve record completeness)
- Identified and removed invalid entries (negative `length_of_stay`)
- Automated validation checks (age range, null charge values) that would trigger alerts in a production pipeline

## Key SQL Queries (see `sql/kpi_queries.sql`)

- Monthly patient volume trend (with month-over-month growth % via `LAG()` window function)
- 30-day readmission rate by department
- Average length of stay (LOS) by department
- Revenue cycle breakdown by insurance type
- High-risk readmission segment (age 65+, short stays)
- Top diagnoses driving length of stay

## Dashboard

The dashboard mirrors a Power BI–style operational report:
- KPI summary cards (total admissions, avg LOS, readmission rate, total charges)
- Monthly patient volume trend line
- Readmission rate by department
- LOS by department
- Charges by insurance type
- Top diagnoses table

## To Rebuild in Power BI Desktop

The cleaned dataset (`data/hospital_admissions_clean.csv`) or the SQLite
database (`data/hospital_analytics.db`) can be imported directly into Power BI
Desktop (Get Data → Text/CSV or ODBC/SQLite connector) to recreate this report
natively with the same KPIs and visuals described above.

## Author

Swapnika Nimmala — [linkedin.com/in/swapnika27](https://www.linkedin.com/in/swapnika27/)
