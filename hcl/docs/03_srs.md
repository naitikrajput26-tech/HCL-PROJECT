# Software Requirements Specification (SRS)

## 1. Purpose & Scope
This document specifies the functional, data-quality, and verification requirements for the **IPL / Cricket Player Performance Dashboard** analytics pipeline.

## 2. Functional Requirements
- **FR-1 Dataset Generation:** System shall generate a deterministic synthetic Excel workbook (`data/raw/ipl_cricket_raw.xlsx`) and CSVs covering 3 seasons, 8 teams, 40 players, and 90 matches.
- **FR-2 Auditable Data Cleaning:** `src/clean_data.py` shall clean whitespace, casing, mixed date formats, boolean `not_out` encodings, placeholder strings, negative anomalies, missing `balls_faced`/`balls_bowled`, and duplicate natural keys, logging exact `rows_affected` to `data/clean/data_quality_log.csv` without silently dropping records.
- **FR-3 Relational Star Schema:** `sql/schema.sql` (SQLite) and `sql/oracle_schema.sql` (Oracle) shall enforce PK, FK, `UNIQUE`, and `CHECK` constraints across all 4 dimension and 2 fact tables.
- **FR-4 Analytical SQL Queries & Views:** System shall execute 7 business queries covering `JOIN`, `GROUP BY`, `CASE`, `LAG()`, `RANK()`, and `DENSE_RANK()`, exporting each result to `reports/sql_results/*.csv`.
- **FR-5 KPI Computation & Visualization:** `src/analyze_and_plot.py` shall write `reports/kpis.json` and 4 PNG charts (`reports/charts/*.png`) with titles and axis labels.
- **FR-6 Interactive Dashboards & Reporting:** `app/streamlit_app.py` shall filter by Season, Team, and Role, display 4 KPI tiles, 3 charts, and a 2-player comparison card. Power BI Desktop (`powerbi/`) and Excel guides shall provide equivalent BI workflows.

## 3. Non-Functional Requirements
- **NFR-1 Reproducibility:** Fixed random seed (`42`) ensures identical dataset generation across runs.
- **NFR-2 Accuracy & Reconciliation:** Python KPI totals and SQLite query totals must match to 0 variance for the entire dataset and all 5 benchmark players.
- **NFR-3 Portability:** SQL DDL and analytical queries are provided for both SQLite (local execution) and Oracle Database (enterprise deployment).

## 4. Acceptance Criteria (How We Know It Works)
1. `data/clean/data_quality_log.csv` logs every fix with non-zero `rows_affected` and zero silent row drops.
2. `tests/test_pipeline.py` prints `PASS` for every test case (no duplicate keys, no missing required fields, valid ranges, referential integrity, Python == SQL totals, and 5-player benchmark verification) and writes `reports/test_results.csv`.
3. Jupyter notebook (`notebooks/ipl_player_analysis.ipynb`) executes top-to-bottom without errors.
4. Streamlit app (`app/streamlit_app.py`) passes syntax verification and renders filtered KPIs and charts.
