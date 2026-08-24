"""
Builds all 5 KPI marts by running kpi_queries.sql against pharma_dw.db
and saving each result as a CSV in kpi/output/.

Usage:
    python kpi/run_kpis.py
"""
import os
import re
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "pharma_dw.db")
SQL_FILE = os.path.join(BASE_DIR, "kpi", "kpi_queries.sql")
OUTPUT_DIR = os.path.join(BASE_DIR, "kpi", "output")


def load_named_queries():
    """Split kpi_queries.sql into individual queries using '-- name: X' markers."""
    with open(SQL_FILE) as f:
        content = f.read()

    blocks = re.split(r"-- name:\s*(\w+)", content)
    queries = {}
    # blocks[0] is preamble/comments before first '-- name:'; pairs follow after
    for i in range(1, len(blocks), 2):
        name = blocks[i].strip()
        sql = blocks[i + 1].strip()
        queries[name] = sql
    return queries


def main():
    if not os.path.exists(DB_PATH):
        raise SystemExit(
            f"Database not found at {DB_PATH}. Run `python etl/run_etl.py` first."
        )

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    queries = load_named_queries()

    for name, sql in queries.items():
        df = pd.read_sql_query(sql, conn)
        out_path = os.path.join(OUTPUT_DIR, f"{name}.csv")
        df.to_csv(out_path, index=False)
        print(f"\n{name}  ({len(df)} rows) -> {out_path}")
        print(df.head(5).to_string(index=False))

    conn.close()
    print(f"\nAll KPI marts written to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
