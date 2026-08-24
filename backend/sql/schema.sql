-- Pharma Sales & KPI Data Warehouse: Star Schema DDL (SQLite)

CREATE TABLE IF NOT EXISTS dim_product (
    product_key    INTEGER PRIMARY KEY,
    product_name   TEXT NOT NULL,
    category       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_region (
    region_key     INTEGER PRIMARY KEY,
    region         TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_pharmacy (
    pharmacy_key   INTEGER PRIMARY KEY,
    pharmacy_id    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_key       INTEGER PRIMARY KEY,
    full_date      TEXT NOT NULL,
    year           INTEGER NOT NULL,
    quarter        INTEGER NOT NULL,
    month          INTEGER NOT NULL,
    day            INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_sales (
    transaction_id      TEXT PRIMARY KEY,
    date_key             INTEGER REFERENCES dim_date(date_key),
    product_key          INTEGER REFERENCES dim_product(product_key),
    region_key           INTEGER REFERENCES dim_region(region_key),
    pharmacy_key          INTEGER REFERENCES dim_pharmacy(pharmacy_key),
    units_sold             INTEGER NOT NULL CHECK (units_sold > 0),
    unit_price              REAL NOT NULL CHECK (unit_price > 0),
    total_sale_amount        REAL NOT NULL,
    prescription_flag        TEXT
);

CREATE INDEX IF NOT EXISTS idx_fact_sales_date ON fact_sales(date_key);
CREATE INDEX IF NOT EXISTS idx_fact_sales_region ON fact_sales(region_key);
CREATE INDEX IF NOT EXISTS idx_fact_sales_product ON fact_sales(product_key);
