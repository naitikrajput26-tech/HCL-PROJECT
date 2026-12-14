# Problem Statement & KPI Definitions

## Problem Statement (3 Sentences)
Franchise cricket analysts and team selectors struggle to evaluate T20 players accurately when raw match logs contain duplicate entries, inconsistent not-out flags, mixed date formats, and missing ball-tracking telemetry. Without standardized cleaning rules and not-out-aware SQL aggregations, player leaderboards miscalculate batting averages, distort strike rates, and mishandle tied season rankings. This project builds an end-to-end Python, SQL (SQLite & Oracle), Excel, and Power BI/Streamlit analytics pipeline over a synthetic 3-season IPL dataset (2022–2024) to produce verified player performance cards, season leaderboards, and team comparisons.

---

## Core KPI Definitions

| KPI Name | Exact Formula | Edge-Case Handling |
|---|---|---|
| **Total Runs** | $\sum \text{runs\_scored}$ | Negative sign-entry errors converted via `ABS()` and logged. |
| **Dismissals** | $\sum \mathbb{I}(\text{not\_out} = 0)$ | Mixed encodings (`Yes`/`no`/`TRUE`/`FALSE`/`NULL`) normalized to `0`/`1`. |
| **Batting Average** | $\frac{\sum \text{runs\_scored}}{\text{Dismissals}}$ | Uses `NULLIF(dismissals, 0)` to prevent divide-by-zero when a player has 0 dismissals. |
| **Strike Rate** | $\frac{\sum_{\text{balls\_faced} > 0} \text{runs\_scored}}{\sum \text{balls\_faced}} \times 100$ | Rows with missing `balls_faced` are retained for run totals (`balls_data_missing_flag = 1`) but excluded from both numerator and denominator of strike rate. |
| **Boundary %** | $\frac{\sum (4 \times \text{fours} + 6 \times \text{sixes})}{\sum \text{runs\_scored}} \times 100$ | Placeholder strings (`'-'`, `'NA'`) in boundaries coerced to `0` and logged. |
| **Total Wickets** | $\sum \text{wickets\_taken}$ | Validated in range `[0, 10]`. |
| **Bowling Average** | $\frac{\sum \text{runs\_conceded}}{\sum \text{wickets\_taken}}$ | Uses `NULLIF(wickets, 0)` when a bowler has 0 wickets. |
| **Economy Rate** | $\frac{\sum \text{runs\_conceded}}{\sum \text{balls\_bowled} / 6}$ | Missing `balls_bowled` derived from `overs_bowled` notation (`whole * 6 + remainder`). |
| **Season Rank / Dense Rank** | `RANK()` / `DENSE_RANK() OVER (PARTITION BY season_year ORDER BY runs DESC)` | Preserves true ties instead of arbitrary `ROW_NUMBER()` ordering. |
