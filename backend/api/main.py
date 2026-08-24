"""
Read-only FastAPI layer for the Pharma Sales dashboard.

Queries pharma_dw.db directly — never touches raw data or ETL logic.
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from api.database import query_all, query_one, get_db_path
from api.queries import (
    build_filter_clause,
    summary_sql,
    revenue_by_region_sql,
    rx_otc_split_sql,
    qoq_growth_sql,
    top_products_sql,
    pharmacy_performance_sql,
    FILTERS_SQL,
    CATEGORIES_SQL,
    DATE_RANGE_SQL,
)

app = FastAPI(title="Pharma Sales API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)


def _filters(region: str | None, category: str | None, start_date: str | None, end_date: str | None):
    where, params = build_filter_clause(region, category, start_date, end_date)
    return where, params


@app.get("/api/health")
def health():
    try:
        get_db_path()
        return {"status": "ok", "database": "connected"}
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/api/filters")
def get_filter_options():
    regions = [row["region"] for row in query_all(FILTERS_SQL)]
    categories = [row["category"] for row in query_all(CATEGORIES_SQL)]
    date_range = query_one(DATE_RANGE_SQL) or {}
    return {
        "regions": regions,
        "categories": categories,
        "dateRange": {
            "min": date_range.get("min_date"),
            "max": date_range.get("max_date"),
        },
    }


@app.get("/api/summary")
def get_summary(
    region: str | None = Query(None),
    category: str | None = Query(None),
    start_date: str | None = Query(None),
    end_date: str | None = Query(None),
):
    where, params = _filters(region, category, start_date, end_date)
    result = query_one(summary_sql(where), tuple(params))
    return result or {
        "total_revenue": 0,
        "total_units": 0,
        "num_transactions": 0,
        "num_regions": 0,
    }


@app.get("/api/revenue-by-region")
def get_revenue_by_region(
    region: str | None = Query(None),
    category: str | None = Query(None),
    start_date: str | None = Query(None),
    end_date: str | None = Query(None),
):
    where, params = _filters(region, category, start_date, end_date)
    return query_all(revenue_by_region_sql(where), tuple(params))


@app.get("/api/rx-otc-split")
def get_rx_otc_split(
    region: str | None = Query(None),
    category: str | None = Query(None),
    start_date: str | None = Query(None),
    end_date: str | None = Query(None),
):
    where, params = _filters(region, category, start_date, end_date)
    return query_all(rx_otc_split_sql(where), tuple(params))


@app.get("/api/qoq-growth")
def get_qoq_growth(
    region: str | None = Query(None),
    category: str | None = Query(None),
    start_date: str | None = Query(None),
    end_date: str | None = Query(None),
):
    where, params = _filters(region, category, start_date, end_date)
    return query_all(qoq_growth_sql(where), tuple(params))


@app.get("/api/top-products")
def get_top_products(
    region: str | None = Query(None),
    category: str | None = Query(None),
    start_date: str | None = Query(None),
    end_date: str | None = Query(None),
    limit: int = Query(10, ge=1, le=50),
):
    where, params = _filters(region, category, start_date, end_date)
    return query_all(top_products_sql(where, limit), tuple(params))


@app.get("/api/pharmacy-performance")
def get_pharmacy_performance(
    region: str | None = Query(None),
    category: str | None = Query(None),
    start_date: str | None = Query(None),
    end_date: str | None = Query(None),
    limit: int = Query(10, ge=1, le=50),
):
    where, params = _filters(region, category, start_date, end_date)
    return query_all(pharmacy_performance_sql(where, limit), tuple(params))
