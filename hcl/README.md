# IPL & Cricket Player Performance Dashboard

**Project #21 — Sports & Entertainment Analytics**  
End-to-end analytics pipeline built over a **100% synthetic, agent-generated 3-season IPL dataset (2022–2024)** in Excel & CSV formats, featuring auditable Python (`pandas`) cleaning, SQLite & Oracle star-schema SQL (including `RANK()`, `DENSE_RANK()`, `LAG()`, `CASE`), executed Jupyter Notebook analysis, an interactive Streamlit dashboard, Power BI Desktop & Excel guides, and automated verification tests.

---

## Folder Structure

```text
hcl/
├── app/
│   └── streamlit_app.py              # Interactive Streamlit dashboard (filters, 4 KPIs, 3 charts, player comparison)
├── data/
│   ├── raw/                          # Synthetic raw Excel workbook (ipl_cricket_raw.xlsx) & dirty CSVs
│   ├── clean/                        # Cleaned CSVs, ipl_cricket_clean.xlsx, dim_date.csv, data_quality_log.csv
│   └── ipl_cricket.db                # SQLite star-schema database
├── docs/
│   ├── 01_problem_and_kpis.md        # 3-sentence problem statement & exact KPI definitions
│   ├── 02_synopsis.md                # 1-page project synopsis
│   ├── 03_srs.md                     # Software Requirements Specification
│   ├── 04_data_dictionary.md         # Excel-ready data dictionary for all 6 tables
│   └── step_by_step_prompts.md       # P1–P15 prompt playbook & submission checklist
├── notebooks/
│   └── ipl_player_analysis.ipynb     # Executed Jupyter Notebook with markdown explanations & insights
├── powerbi/
│   ├── powerbi_modeling_and_dax.md   # Click-by-click Power BI model setup + DAX measures
│   ├── powerbi_report_layout.md      # 3-page layout + Player Profile drill-through + color palette
│   └── excel_powerquery_guide.md     # Excel Power Query cleaning, PivotTables, Slicers, QA formulas
├── reports/
│   ├── charts/                       # 4 PNG analytical charts
│   ├── sql_results/                  # 7 SQLite query CSV outputs
│   ├── data_quality_report.md        # Human-readable cleaning audit summary
│   ├── er_star_schema.md             # Mermaid ER diagram + draw.io guide + Oracle diffs
│   ├── insights_summary.md           # Verified insights & recommendations
│   ├── kpis.json                     # Computed KPIs & 5-player verification JSON
│   └── test_results.csv              # Automated test suite PASS/FAIL report
├── sql/
│   ├── schema.sql                    # SQLite star-schema DDL (PK, FK, CHECK)
│   ├── queries.sql                   # 7 analytical SQLite queries
│   ├── oracle_schema.sql             # Oracle 19c/21c+ star-schema DDL
│   ├── oracle_queries.sql            # Oracle analytical queries
│   ├── oracle_views.sql              # Oracle reporting views
│   └── oracle_load_guide.md          # SQL*Loader & SQL Developer load guide
├── src/
│   ├── generate_dataset.py           # Synthetic Excel & CSV generator (seed=42)
│   ├── clean_data.py                 # Pandas cleaning script + data_quality_log.csv
│   ├── load_and_query.py             # SQLite loader & query runner
│   ├── analyze_and_plot.py           # KPI calculator & 4 PNG chart generator
│   └── build_notebook.py             # Programmatic Jupyter notebook builder & executor
├── tests/
│   └── test_pipeline.py              # Automated data-quality & Python-vs-SQL reconciliation suite
├── requirements.txt
└── README.md
```

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the full data pipeline
python src/generate_dataset.py
python src/clean_data.py
python src/load_and_query.py
python src/analyze_and_plot.py

# 3. Run verification tests
python tests/test_pipeline.py

# 4. Launch the interactive dashboard
streamlit run app/streamlit_app.py
```

---

## Key Verified Metrics (2022–2024)
- **Scope:** 90 matches, 8 teams, 40 players, 900 batting innings, 720 bowling innings.
- **Batting Totals:** **20,251 runs**, **223 not-outs**, **29.91** not-out-adjusted batting average, **140.43** strike rate (computed over observed-balls innings while preserving all 25 missing-balls innings).
- **Bowling Totals:** **763 wickets** at **8.71** overall economy rate.
- **Top Performers:** **David Warner-J (`PL022`, DC)** with **1,022 runs** (Avg 48.67, SR 141.75); **Mohammed Siraj-Ali (`PL015`, BC)** with **34 wickets** (Econ 7.77).
- **Benchmark Verification:** All 5 sample players (`PL003`, `PL006`, `PL026`, `PL011`, `PL001`) reconcile with zero difference across Python (`reports/kpis.json`) and SQLite (`reports/sql_results/q7_sample_5_players_verification.csv`).
