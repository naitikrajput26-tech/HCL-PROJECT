# Power BI Report Layout & Design Guide (P13)

## 3-Page Report Architecture

### Page 1: Tournament Overview
- **Top Slicers (Horizontal):** `dim_matches[season_year]`, `dim_teams[team_name]`, `dim_players[role]`
- **KPI Cards (4 across top):** `Total Runs`, `Batting Average`, `Strike Rate`, `Total Wickets`
- **Visual 1 (Line Chart):** Monthly Runs Trend (`dim_date[year_month]` on X-axis, `Total Runs` on Y-axis)
- **Visual 2 (Clustered Bar Chart):** Top 10 Run Scorers (`dim_players[player_name]` vs `Total Runs`, sorted descending)
- **Visual 3 (Stacked Column Chart):** Total Runs vs Boundary Runs by `dim_players[role]`
- **Visual 4 (Donut Chart):** Dismissals Breakdown (`fact_batting_innings[dismissal_type]`)

### Page 2: Team & Player Comparison
- **Slicers:** `season_year`, `team_name`, `player_name` (multi-select for side-by-side comparison)
- **Visual 1 (Scatter Chart):** `Batting Average` (X) vs `Strike Rate` (Y), bubble size = `Total Runs`, Legend = `role`
- **Visual 2 (Matrix / Table):** Player Comparison Scorecard (`player_name`, `team_code`, `Total Runs`, `Not Out Innings`, `Batting Average`, `Strike Rate`, `Season Run Rank`, `Total Wickets`)
- **Visual 3 (Clustered Bar Chart):** Runs & Wickets by Franchise City (`dim_teams[home_city]`)

### Page 3: Bowling Economy & Data Quality Audit
- **Slicers:** `season_year`, `team_name`, `balls_data_missing_flag`
- **Visual 1 (Clustered Column Chart):** Top Bowlers by `Total Wickets` with `Bowling Economy` tooltip
- **Visual 2 (100% Stacked Bar Chart):** Share of Expensive Bowling Spells (`economy_rate > 9.0`) by `team_code`
- **Visual 3 (Table):** `data_quality_log` summary table showing every cleaning rule and `rows_affected`

---

## Drill-Through Page: `Player Profile Card`
1. Create a 4th hidden page named **Player Profile Card**.
2. Drag `dim_players[player_name]` into the **Drill through** fields well on the Visualizations pane.
3. Add **Multi-row Card** (Role, Batting Style, Bowling Style, Nationality, Team), **4 KPI Cards** (Career Runs, Batting Avg, Strike Rate, Career Wickets), and a **Line & Clustered Column Chart** showing season-by-season Runs and Strike Rate (`dim_matches[season_year]`).
4. On Pages 1 & 2, right-clicking any player bar/row -> **Drill through -> Player Profile Card** opens that player's dedicated card!

---

## Accessible Color Palette & Formatting Tips
- **Primary Navy:** `#1F4E78` (titles, primary bars, trend line)
- **Accent Teal:** `#2A9D8F` (secondary bars, positive KPIs)
- **Highlight Gold:** `#E9C46A` (boundary runs / milestones)
- **Alert Coral:** `#E76F51` (high-economy `>9.0` risk spells)
- **Neutral Slate Background:** `#F8FAFC` canvas with `#FFFFFF` cards and `1px #E2E8F0` borders
- **Typography:** `Segoe UI` Bold `14pt` for visual titles, `24pt` for KPI callouts, `10pt` for axis labels; turn off unnecessary Y-axis gridlines or set transparency to `80%`.
