# Project Synopsis: IPL & Cricket Player Performance Dashboard

## 1. Title & Domain
- **Project #21:** IPL / Cricket Player Performance Dashboard
- **Domain:** Sports and Entertainment Analytics
- **Tech Stack:** Python (`pandas`, `matplotlib`, `openpyxl`, `pytest`), SQL (SQLite & Oracle SQL DDL/DML/Views), Jupyter Notebook, Streamlit, Microsoft Excel, and Power BI Desktop.

## 2. Background & Motivation
Modern T20 franchises rely on granular batting and bowling metrics to guide squad selection, auction valuation, and match-up strategy. Raw sports telemetry often suffers from duplicate feed records, inconsistent boolean flags for not-out innings, mixed date formats, and missing ball-by-ball counts. Standardizing these records before computing ranked leaderboards ensures selectors compare players fairly across seasons.

## 3. Objectives
1. Generate a realistic, reproducible 3-season (2022–2024) synthetic IPL dataset in Excel (`.xlsx`) and CSV formats containing 8 franchises, 40 players, 90 matches, 900 cleaned batting innings, and 720 cleaned bowling innings, seeded with realistic data-quality defects.
2. Build an auditable Python cleaning pipeline (`src/clean_data.py`) that repairs every defect without silently dropping rows and exports `data/clean/data_quality_log.csv`.
3. Design and implement a normalized Star Schema (`dim_date`, `dim_teams`, `dim_players`, `dim_matches`, `fact_batting_innings`, `fact_bowling_innings`) in both SQLite and Oracle SQL with primary keys, foreign keys, `CHECK` constraints, views, and analytical ranking queries (`JOIN`, `GROUP BY`, `CASE`, `LAG()`, `RANK()`, `DENSE_RANK()`).
4. Compute core KPIs (`reports/kpis.json`), generate 4 publication-ready charts, build an executed Jupyter notebook and interactive Streamlit dashboard, and provide complete Power BI Desktop and Excel Power Query guides.
5. Verify pipeline correctness via automated tests (`tests/test_pipeline.py`), confirming exact Python-to-SQL parity for the full dataset and 5 benchmark players.

## 4. Expected Outcomes
Stakeholders obtain a single source of truth for player career cards, season Orange/Purple Cap rankings, team win-rate tiers, and bowling economy risk areas—backed by 100% automated reconciliation tests.
