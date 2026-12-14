# Step-by-Step Prompts & Submission Playbook (P1–P15)

Below are the exact **P1–P15 prompts** customized for **Project #21: IPL / Cricket Player Performance Dashboard** using our synthetic Excel dataset (`data/raw/ipl_cricket_raw.xlsx`)—no Kaggle files required.

---

## Step-by-Step Prompts (P1 to P15)

### P1 — Choose & Define
> **Prompt:** "Pick Project #21 (IPL or Cricket Player Performance Dashboard, Sports & Entertainment). Define the problem in 3 concise sentences covering raw data issues (not-out innings, tied rankings, missing ball-tracking data), SQL/Python KPI accuracy, and Power BI/Streamlit player comparison."
- **Output file:** `docs/01_problem_and_kpis.md`

### P2 — Synopsis
> **Prompt:** "Write a 1-page project synopsis for the IPL / Cricket Player Performance Dashboard covering domain, synthetic Excel dataset scope (2022–2024, 8 teams, 40 players, 90 matches), tech stack (Python, SQLite/Oracle SQL, Power BI, Streamlit), and expected business outcomes."
- **Output file:** `docs/02_synopsis.md`

### P3 — SRS (Software Requirements Specification)
> **Prompt:** "Write an SRS for the IPL Player Performance Dashboard listing functional requirements (dataset generation, auditable cleaning, star schema DDL, 7 SQL queries, KPI JSON + charts, dashboard), non-functional requirements, and measurable acceptance criteria."
- **Output file:** `docs/03_srs.md`

### P4 — Synthetic Dataset Generation (Excel + CSV)
> **Prompt:** "Generate a realistic, deterministic (seed=42) 3-season synthetic IPL dataset in multi-sheet Excel format (`data/raw/ipl_cricket_raw.xlsx`) and CSVs (`dim_teams`, `dim_players`, `dim_matches`, `fact_batting_innings`, `fact_bowling_innings`). Inject realistic raw issues: duplicate innings rows, mixed date formats, inconsistent `not_out` encodings (`Yes`/`no`/`TRUE`/`NULL`), whitespace/casing errors, placeholder strings (`-`, `NA`), negative run typos, and missing `balls_faced`/`balls_bowled`."
- **Script & Output:** `src/generate_dataset.py` -> `data/raw/ipl_cricket_raw.xlsx`

### P5 — Data Dictionary
> **Prompt:** "Here are the headers and sample rows from `dim_date`, `dim_teams`, `dim_players`, `dim_matches`, `fact_batting_innings`, and `fact_bowling_innings`. Create an Excel-pasteable data dictionary table with columns: `table`, `column`, `type`, `description`, `example/rule`."
- **Output file:** `docs/04_data_dictionary.md`

### P6 — Python Cleaning & Data Quality Log
> **Prompt:** "Write a Python (pandas) script `src/clean_data.py` that reads `data/raw/*.csv`, fixes whitespace/casing, mixed dates, duplicate keys, mixed `not_out` encodings, placeholder strings, negative runs, and missing `balls_faced`/`balls_bowled` without silently dropping rows. Count `rows_affected` per rule, save `data/clean/data_quality_log.csv` (`issue,rule_applied,rows_affected`), and write cleaned CSVs + `data/clean/ipl_cricket_clean.xlsx`."
- **Script & Output:** `src/clean_data.py` -> `data/clean/`, `reports/data_quality_report.md`

### P7 — Star Schema & ER Diagram (SQLite + Oracle)
> **Prompt:** "Design a star schema for `dim_date`, `dim_teams`, `dim_players`, `dim_matches`, `fact_batting_innings`, and `fact_bowling_innings`. Provide `CREATE TABLE` DDL with PKs, FKs, `UNIQUE`, and `CHECK` constraints for SQLite (`sql/schema.sql`) and Oracle (`sql/oracle_schema.sql`), document the SQLite-to-Oracle differences, and write a Mermaid ER diagram plus draw.io instructions."
- **Output files:** `sql/schema.sql`, `sql/oracle_schema.sql`, `reports/er_star_schema.md`

### P8 — Load + Analytical SQL Queries & Views
> **Prompt:** "Write `src/load_and_query.py` to create `data/ipl_cricket.db` from `sql/schema.sql`, load all cleaned CSVs, and execute 7 business queries in `sql/queries.sql` saving each result as CSV in `reports/sql_results/`. Include `JOIN`, `GROUP BY`, `CASE`, `LAG()`, `RANK()`, `DENSE_RANK()`, not-out-aware batting average, missing-balls-safe strike rate, and 5-player verification totals. Also provide `sql/oracle_queries.sql`, `sql/oracle_views.sql`, and `sql/oracle_load_guide.md`."
- **Output files:** `src/load_and_query.py`, `sql/queries.sql`, `sql/oracle_queries.sql`, `sql/oracle_views.sql`, `sql/oracle_load_guide.md`

### P9 — KPI Computation & Charts
> **Prompt:** "Write `src/analyze_and_plot.py` to compute batting & bowling KPIs on `data/clean/`, save `reports/kpis.json`, and generate 4 PNG charts in `reports/charts/` (monthly runs trend, franchise city performance, runs by player role category, and problem area: expensive bowling spells `>9.0` economy) with clear titles, axis labels, and assumption comments."
- **Script & Output:** `src/analyze_and_plot.py` -> `reports/kpis.json`, `reports/charts/*.png`

### P10 — Executed Jupyter Notebook
> **Prompt:** "Convert the analysis into `notebooks/ipl_player_analysis.ipynb` with a Markdown cell explaining *what* and *why* before every code cell, execute all cells cleanly, verify the 5 benchmark players against SQLite CSVs, and end with insights & recommendations citing exact numbers."
- **Notebook:** `notebooks/ipl_player_analysis.ipynb`

### P11 — Streamlit Interactive Dashboard
> **Prompt:** "Write `app/streamlit_app.py` reading `data/clean/fact_batting_innings.csv` (and related dims/bowling), with sidebar filters for Season, Team, and Player Role, 4 KPI tiles, 3 reactive charts, a 2-player comparison card, and a data-source caption."
- **App:** `app/streamlit_app.py` (`streamlit run app/streamlit_app.py`)

### P12 — Power BI Data Model & DAX
> **Prompt:** "Give click-by-click Power BI Desktop steps to load `data/clean/*.csv`, configure 1:* star-schema relationships, mark `dim_date` as the Date Table, and write DAX measures for Total Runs, Dismissals, Not-Out Innings, Batting Average, Strike Rate, Boundary %, Total Wickets, Bowling Economy, and Season Run Rank with one-line explanations."
- **Guide:** `powerbi/powerbi_modeling_and_dax.md`

### P13 — Power BI 3-Page Report Layout
> **Prompt:** "Design a 3-page Power BI report (Overview, Team & Player Comparison, Bowling Economy & Data Quality Audit) plus a hidden drill-through `Player Profile Card` page, specifying visual types, slicers, and an accessible color palette."
- **Guide:** `powerbi/powerbi_report_layout.md`

### P14 — Excel Power Query & Pivot Route
> **Prompt:** "Provide step-by-step Excel Power Query cleaning instructions for `data/raw/ipl_cricket_raw.xlsx`, PivotTables + linked Slicers for a Dashboard sheet, and Excel QA cross-check formulas matching `reports/kpis.json`."
- **Guide:** `powerbi/excel_powerquery_guide.md`

### P15 — Automated Verification Tests
> **Prompt:** "Write `tests/test_pipeline.py` checking: no duplicate keys, no missing required fields, valid value ranges, referential integrity (every fact row matches a dimension row), Python total equals SQL total across the full dataset and all 5 sample players, printing `PASS`/`FAIL` per test case and saving `reports/test_results.csv`."
- **Script & Output:** `tests/test_pipeline.py` -> `reports/test_results.csv`

---

## Final Manual Submission Checklist (For You to Complete)
1. **Power BI `.pbix` File:** Open Power BI Desktop and follow `powerbi/powerbi_modeling_and_dax.md` + `powerbi/powerbi_report_layout.md` using the CSVs in `data/clean/`, then save as `powerbi/ipl_player_dashboard.pbix`.
2. **draw.io Diagram Image:** Export your ER / Star Schema diagram from draw.io using `reports/er_star_schema.md` as `reports/er_star_schema.png`.
3. **GitHub Push:** Create an empty repository on GitHub and run:
   ```bash
   git remote add origin https://github.com/<your-username>/ipl-player-performance-dashboard.git
   git branch -M main
   git push -u origin main
   ```
4. **Demo Video (2–4 minutes):** Record your screen walking through:
   - Raw vs. Cleaned Excel files & `data_quality_log.csv`
   - Running `python tests/test_pipeline.py` (all `PASS`)
   - SQL ranking query results (`q1`, `q2`, `q7`) & Oracle SQL scripts
   - Interactive Streamlit dashboard (`streamlit run app/streamlit_app.py`) and your Power BI `.pbix` player cards & drill-through.
