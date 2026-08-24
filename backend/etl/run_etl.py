"""
Pharma Sales & KPI Data Pipeline - Simple Edition (no Docker/Spark/Postgres)

Ingests raw pharmacy sales data, applies business validation rules,
builds a star-schema (fact + dimension tables), and loads it into a
local SQLite database file. Runs with plain Python - nothing to install
or configure beyond `pip install -r requirements.txt`.

Usage:
    python etl/run_etl.py
"""
import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_CSV = os.path.join(BASE_DIR, "data", "raw_sales.csv")
DB_PATH = os.path.join(BASE_DIR, "pharma_dw.db")
SCHEMA_SQL = os.path.join(BASE_DIR, "sql", "schema.sql")


def extract():
    return pd.read_csv(RAW_CSV)


def validate_and_clean(df):
    """Apply business validation rules; drop bad rows, dedupe good ones."""
    total = len(df)

    required_cols = ["transaction_id", "sale_date", "region", "pharmacy_id",
                      "product_id", "units_sold", "unit_price"]

    # Rule 1: required fields must not be null/empty
    for c in required_cols:
        df = df[df[c].notna()]
        df = df[df[c].astype(str).str.strip() != ""]

    # Rule 2: units_sold and unit_price must be positive
    df["units_sold"] = pd.to_numeric(df["units_sold"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df = df[(df["units_sold"] > 0) & (df["unit_price"] > 0)]

    # Rule 3: sale_date must parse to a real date
    df["sale_date"] = pd.to_datetime(df["sale_date"], errors="coerce")
    df = df[df["sale_date"].notna()]

    # Rule 4: drop exact duplicate transaction_ids, keep first occurrence
    df = df.drop_duplicates(subset="transaction_id", keep="first")

    # Derived business column
    df["total_sale_amount"] = (df["units_sold"] * df["unit_price"]).round(2)

    kept = len(df)
    print(f"Validation: {kept}/{total} rows passed quality rules "
          f"({total - kept} rejected: nulls, non-positive qty/price, bad dates, or dupes)")
    return df.reset_index(drop=True)


def build_dimensions(df):
    dim_product = (
        df[["product_id", "product_name", "category"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    dim_product["product_key"] = dim_product.index + 1

    dim_region = df[["region"]].drop_duplicates().reset_index(drop=True)
    dim_region["region_key"] = dim_region.index + 1

    dim_pharmacy = df[["pharmacy_id"]].drop_duplicates().reset_index(drop=True)
    dim_pharmacy["pharmacy_key"] = dim_pharmacy.index + 1

    dim_date = df[["sale_date"]].drop_duplicates().reset_index(drop=True)
    dim_date["date_key"] = dim_date["sale_date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["year"] = dim_date["sale_date"].dt.year
    dim_date["quarter"] = dim_date["sale_date"].dt.quarter
    dim_date["month"] = dim_date["sale_date"].dt.month
    dim_date["day"] = dim_date["sale_date"].dt.day
    dim_date = dim_date.rename(columns={"sale_date": "full_date"})

    return dim_product, dim_region, dim_pharmacy, dim_date


def build_fact(df, dim_product, dim_region, dim_pharmacy, dim_date):
    fact = df.merge(dim_product, on=["product_id", "product_name", "category"], how="left")
    fact = fact.merge(dim_region, on="region", how="left")
    fact = fact.merge(dim_pharmacy, on="pharmacy_id", how="left")
    fact["date_key"] = fact["sale_date"].dt.strftime("%Y%m%d").astype(int)

    return fact[[
        "transaction_id", "date_key", "product_key", "region_key", "pharmacy_key",
        "units_sold", "unit_price", "total_sale_amount", "prescription_flag",
    ]]


def load(conn):
    with open(SCHEMA_SQL) as f:
        conn.executescript(f.read())


def main():
    print(f"Reading raw data from {RAW_CSV}")
    raw = extract()
    print(f"Raw rows: {len(raw)}")

    clean = validate_and_clean(raw)

    dim_product, dim_region, dim_pharmacy, dim_date = build_dimensions(clean)
    fact_sales = build_fact(clean, dim_product, dim_region, dim_pharmacy, dim_date)

    conn = sqlite3.connect(DB_PATH)
    load(conn)  # creates tables (idempotent, IF NOT EXISTS)

    dim_product.drop(columns=["product_id"]).to_sql("dim_product", conn, if_exists="replace", index=False)
    dim_region.to_sql("dim_region", conn, if_exists="replace", index=False)
    dim_pharmacy.to_sql("dim_pharmacy", conn, if_exists="replace", index=False)
    dim_date.assign(full_date=dim_date["full_date"].dt.strftime("%Y-%m-%d")).to_sql(
        "dim_date", conn, if_exists="replace", index=False
    )
    fact_sales.to_sql("fact_sales", conn, if_exists="replace", index=False)

    conn.commit()
    conn.close()

    print(f"\nLoaded star schema into {DB_PATH}")
    print(f"  dim_product:  {len(dim_product)} rows")
    print(f"  dim_region:   {len(dim_region)} rows")
    print(f"  dim_pharmacy: {len(dim_pharmacy)} rows")
    print(f"  dim_date:     {len(dim_date)} rows")
    print(f"  fact_sales:   {len(fact_sales)} rows")


if __name__ == "__main__":
    main()
