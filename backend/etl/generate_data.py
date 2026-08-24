"""
Generates synthetic raw pharmaceutical sales & prescription data
to simulate the messy source feed this pipeline ingests.
Intentionally includes nulls, duplicates, and bad rows to exercise
the validation logic in pyspark_etl.py.
"""
import csv
import random
from datetime import date, timedelta

random.seed(42)

REGIONS = ["North", "South", "East", "West", "Central"]
PRODUCTS = [
    ("MED-001", "Amoxicillin 500mg", "Antibiotic"),
    ("MED-002", "Metformin 500mg", "Diabetes"),
    ("MED-003", "Atorvastatin 20mg", "Cardiac"),
    ("MED-004", "Losartan 50mg", "Cardiac"),
    ("MED-005", "Omeprazole 20mg", "Gastro"),
    ("MED-006", "Cetirizine 10mg", "Allergy"),
    ("MED-007", "Ibuprofen 400mg", "Pain Relief"),
    ("MED-008", "Insulin Glargine", "Diabetes"),
]
PHARMACIES = [f"PH-{i:03d}" for i in range(1, 21)]

import os

def generate(n_rows=5000, out_path=None):
    if out_path is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        out_path = os.path.join(base_dir, "data", "raw_sales.csv")
    start_date = date(2024, 1, 1)
    rows = []
    for i in range(n_rows):
        prod = random.choice(PRODUCTS)
        row = {
            "transaction_id": f"TXN{i:06d}",
            "sale_date": (start_date + timedelta(days=random.randint(0, 545))).isoformat(),
            "region": random.choice(REGIONS),
            "pharmacy_id": random.choice(PHARMACIES),
            "product_id": prod[0],
            "product_name": prod[1],
            "category": prod[2],
            "units_sold": random.randint(1, 200),
            "unit_price": round(random.uniform(2.5, 85.0), 2),
            "prescription_flag": random.choice(["Y", "N"]),
        }
        rows.append(row)

    # Inject data quality issues the ETL must catch
    for _ in range(150):
        r = random.choice(rows).copy()
        r["units_sold"] = -abs(r["units_sold"])  # invalid negative units
        rows.append(r)
    for _ in range(100):
        r = random.choice(rows).copy()
        r["unit_price"] = ""  # missing price
        rows.append(r)
    for _ in range(80):
        r = random.choice(rows).copy()
        r["region"] = ""  # missing region
        rows.append(r)
    # exact duplicates
    for _ in range(120):
        rows.append(random.choice(rows[:n_rows]).copy())

    random.shuffle(rows)
    fieldnames = list(rows[0].keys())
    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Generated {len(rows)} raw rows -> {out_path}")

if __name__ == "__main__":
    generate()
