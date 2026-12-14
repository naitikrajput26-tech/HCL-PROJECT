# Excel Power Query & Pivot Dashboard Route (P14)

Use this guide if demonstrating the Excel cleaning & Pivot Dashboard workflow alongside Python/Power BI using `data/raw/ipl_cricket_raw.xlsx`.

## Part A: Clean Data in Excel Power Query
1. Open `data/raw/ipl_cricket_raw.xlsx` in Excel -> **Data** tab -> **Get Data -> From File -> From Excel Workbook**.
2. Select `fact_batting_innings` and click **Transform Data** to open Power Query Editor:
   - **Remove Duplicates:** Select `match_id`, `player_id`, `innings_no` -> **Home -> Remove Rows -> Remove Duplicates**.
   - **Fix Text:** Select `dismissal_type` -> **Transform -> Format -> Trim**, then **Transform -> Format -> Capitalize Each Word**.
   - **Normalize `not_out`:** Replace `"Yes"` and `"TRUE"` with `1`, `"no"` and `"FALSE"` with `0`, and `null` with `1` (where `dismissal_type = "Not Out"`). Set column type to **Whole Number**.
   - **Replace Errors / Placeholders:** Select `fours` and `sixes` -> **Transform -> Replace Values** (`"-"` -> `"0"`, `"NA"` -> `"0"`), then change type to **Whole Number**.
   - **Fix Negative Runs:** Add Custom Column `= Number.Abs([runs_scored])`, remove original, and rename back to `runs_scored`.
   - **Preserve Missing `balls_faced`:** Keep `null` values in `balls_faced` (do not replace with `0`), and add a Conditional Column `balls_data_missing_flag` (`if [balls_faced] = null then 1 else 0`).
3. Repeat whitespace/casing cleanup for `dim_players` (`Text.Trim` on `player_name`, `Text.Proper` on `role`) and date parsing (`Using Locale` / `Date.FromText`) for `dim_matches[match_date]`.
4. Click **Close & Load To... -> Only Create Connection** (or load each cleaned sheet to a table).

## Part B: Build Pivot Tables & Dashboard Sheet with Slicers
1. Create a sheet named `Dashboard`.
2. Insert **PivotTable 1 (Top Batters):** Rows = `player_name`, Values = `Sum of runs_scored`, `Count of batting_id`, `Sum of not_out`. Add Calculated Field `Batting Average = runs_scored / (innings - not_out)`.
3. Insert **PivotTable 2 (Season Trend):** Rows = `season_year`, Columns = `team_id`, Values = `Sum of runs_scored`.
4. Insert **PivotTable 3 (Bowling Economy Risk):** Rows = `team_id`, Values = `Sum of wickets_taken`, `Sum of runs_conceded`, `Sum of balls_bowled`.
5. Click any PivotTable -> **PivotTable Analyze -> Insert Slicer** for `season_year` and `team_id`. Right-click each slicer -> **Report Connections** -> check all 3 PivotTables so every chart updates together.

## Part C: Cross-Check Formulas
Use these Excel formulas on a `QA_Checks` tab to reconcile totals against `reports/kpis.json` (`20,251` total runs, `223` not-outs, `763` wickets):

```excel
=SUM(fact_batting_innings[runs_scored])          // Expected: 20251
=SUM(fact_batting_innings[not_out])              // Expected: 223
=COUNTIFS(fact_batting_innings[not_out], 0)      // Expected Dismissals: 677
=SUM(fact_batting_innings[runs_scored]) / COUNTIFS(fact_batting_innings[not_out], 0)  // Expected Avg: 29.91
=SUMIFS(fact_batting_innings[runs_scored], fact_batting_innings[balls_faced], ">0") * 100 / SUM(fact_batting_innings[balls_faced])  // Expected SR: 140.43
=SUM(fact_bowling_innings[wickets_taken])        // Expected: 763
```
