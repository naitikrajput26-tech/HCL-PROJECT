"""Create SQLite database from sql/schema.sql, load cleaned CSVs, and execute sql/queries.sql."""

from __future__ import annotations

import os
import re
import sqlite3
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = BASE_DIR / "data" / "clean"
DB_PATH = BASE_DIR / "data" / "ipl_cricket.db"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"
QUERIES_PATH = BASE_DIR / "sql" / "queries.sql"
RESULTS_DIR = BASE_DIR / "reports" / "sql_results"

LOAD_ORDER = [
    "dim_date",
    "dim_teams",
    "dim_players",
    "dim_matches",
    "fact_batting_innings",
    "fact_bowling_innings",
]


def parse_named_queries(sql_text: str) -> list[tuple[str, str]]:
    """Split queries.sql into (query_name, sql_statement) tuples using `-- @query:` markers."""
    pattern = re.compile(r"^--\s*@query:\s*([A-Za-z0-9_]+)\s*$", re.MULTILINE)
    matches = list(pattern.finditer(sql_text))
    queries: list[tuple[str, str]] = []
    for i, m in enumerate(matches):
        name = m.group(1)
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(sql_text)
        stmt = sql_text[start:end].strip().rstrip(";")
        if stmt:
            queries.append((name, stmt))
    return queries


def main() -> None:
    os.makedirs(RESULTS_DIR, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")

    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema_sql)

    for table in LOAD_ORDER:
        csv_path = CLEAN_DIR / f"{table}.csv"
        df = pd.read_csv(csv_path, keep_default_na=(table != "dim_players"))
        df.to_sql(table, conn, if_exists="append", index=False)
        print(f"Loaded {len(df):>4} rows into {table}")

    queries_sql = QUERIES_PATH.read_text(encoding="utf-8")
    named_queries = parse_named_queries(queries_sql)
    print(f"\nExecuting {len(named_queries)} queries from {QUERIES_PATH.name}...")

    for name, stmt in named_queries:
        res_df = pd.read_sql_query(stmt, conn)
        out_path = RESULTS_DIR / f"{name}.csv"
        res_df.to_csv(out_path, index=False)
        print(f"  Saved {name}.csv ({len(res_df)} rows)")

    conn.commit()
    conn.close()
    print(f"\nSQLite database ready at {DB_PATH}")


if __name__ == "__main__":
    main()
