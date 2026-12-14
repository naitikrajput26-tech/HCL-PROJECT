# Insights & Recommendations Summary

All figures below are verified directly from `reports/kpis.json` and `reports/sql_results/*.csv`.

## 1. Executive Summary
- **Scope:** 90 matches, 8 franchises, 40 players, 900 cleaned batting innings, and 720 cleaned bowling innings across seasons **2022–2024**.
- **League Batting Output:** **20,251 total runs**, **1,521 fours**, **876 sixes**, and **223 not-out innings**, yielding a true not-out-adjusted league batting average of **29.91** and an observed-balls strike rate of **140.43**.
- **League Bowling Output:** **763 wickets** at an overall economy rate of **8.71**.

## 2. Top Performers & Season Leaders
- **Overall Top Batter:** **David Warner-J (`PL022`, DC)** with **1,022 runs** (Batting Avg **48.67**, SR **141.75**), winning the Orange Cap in both **2022 (356 runs)** and **2024 (443 runs)**.
- **2023 Orange Cap Leader:** **Surya Bhosale (`PL003`, MT)** with **373 runs** (Avg **53.29**, SR **149.20**).
- **Overall Top Bowler:** **Mohammed Siraj-Ali (`PL015`, BC)** with **34 career wickets** at **7.77 economy**.
- **2024 Purple Cap Leader:** **Arshdeep Singh-T (`PL035`, PL)** with **14 wickets** (Avg **13.36**, Economy **7.63**).

## 3. Five Benchmark Players Verification (Python == SQLite)
| Player ID | Player Name | Team | Innings | Not Outs | Total Runs | Batting Avg | Strike Rate |
|---|---|---|---:|---:|---:|---:|---:|
| `PL003` | Surya Bhosale | MT | 22 | 5 | 830 | 48.82 | 145.61 |
| `PL006` | Ruturaj Nair | CK | 21 | 6 | 746 | 49.73 | 139.44 |
| `PL026` | Yashasvi Jaiswal-K | RR | 21 | 2 | 699 | 36.79 | 136.52 |
| `PL011` | Aarav Kohli | BC | 23 | 2 | 672 | 32.00 | 148.02 |
| `PL001` | Rohan Deshmukh | MT | 22 | 2 | 639 | 31.95 | 142.00 |

## 4. Team Standings & Problem Areas
- **Playoff Contenders:** **Hyderabad Sunrisers (`HS`)** led with a **65.22% win rate** (15W–8L), followed by **Chennai Kings (`CK`)** at **61.90%** (13W–8L).
- **Bottom Table:** **Kolkata Knights (`KK`)** finished 8th at **39.13%** (9W–14L), just behind **Delhi Capitals (`DC`)** at **43.48%**.
- **Telemetry & Bowling Risk:** **25 batting innings** lacked `balls_faced` tracking and **18 bowling spells** lacked raw `balls_bowled` counts (reconstructed from `overs_bowled`). Franchises with the highest share of `>9.0` economy spells should prioritize restrictive bowlers (`<7.5` economy) like `Pat Cummins-Rao` and `Ravindra Jadeja-Sen`.
