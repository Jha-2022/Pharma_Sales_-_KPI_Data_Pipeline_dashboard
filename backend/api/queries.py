"""Dashboard SQL queries with optional filter support."""

FILTER_JOINS = """
FROM fact_sales f
JOIN dim_date d ON f.date_key = d.date_key
JOIN dim_product p ON f.product_key = p.product_key
JOIN dim_region r ON f.region_key = r.region_key
JOIN dim_pharmacy ph ON f.pharmacy_key = ph.pharmacy_key
"""


def build_filter_clause(region: str | None, category: str | None, start_date: str | None, end_date: str | None) -> tuple[str, list]:
    clauses: list[str] = []
    params: list = []

    if region:
        clauses.append("r.region = ?")
        params.append(region)
    if category:
        clauses.append("p.category = ?")
        params.append(category)
    if start_date:
        clauses.append("d.full_date >= ?")
        params.append(start_date)
    if end_date:
        clauses.append("d.full_date <= ?")
        params.append(end_date)

    if not clauses:
        return "", params
    return "WHERE " + " AND ".join(clauses), params


def summary_sql(where: str) -> str:
    return f"""
        SELECT
            ROUND(SUM(f.total_sale_amount), 2) AS total_revenue,
            SUM(f.units_sold) AS total_units,
            COUNT(DISTINCT f.transaction_id) AS num_transactions,
            COUNT(DISTINCT r.region) AS num_regions
        {FILTER_JOINS}
        {where}
    """


def revenue_by_region_sql(where: str) -> str:
    return f"""
        SELECT
            r.region,
            ROUND(SUM(f.total_sale_amount), 2) AS total_revenue
        {FILTER_JOINS}
        {where}
        GROUP BY r.region
        ORDER BY total_revenue DESC
    """


def rx_otc_split_sql(where: str) -> str:
    return f"""
        SELECT
            f.prescription_flag,
            ROUND(SUM(f.total_sale_amount), 2) AS total_revenue,
            SUM(f.units_sold) AS total_units
        {FILTER_JOINS}
        {where}
        GROUP BY f.prescription_flag
    """


def qoq_growth_sql(where: str) -> str:
    return f"""
        WITH filtered AS (
            SELECT
                r.region,
                d.year,
                d.quarter,
                f.total_sale_amount
            {FILTER_JOINS}
            {where}
        ),
        quarterly AS (
            SELECT
                region,
                year,
                quarter,
                ROUND(SUM(total_sale_amount), 2) AS revenue
            FROM filtered
            GROUP BY region, year, quarter
        ),
        with_lag AS (
            SELECT
                *,
                LAG(revenue) OVER (PARTITION BY region ORDER BY year, quarter) AS prev_revenue
            FROM quarterly
        )
        SELECT
            region,
            year,
            quarter,
            revenue,
            prev_revenue,
            CASE
                WHEN prev_revenue IS NULL OR prev_revenue = 0 THEN NULL
                ELSE ROUND(100.0 * (revenue - prev_revenue) / prev_revenue, 2)
            END AS qoq_growth_pct
        FROM with_lag
        ORDER BY region, year, quarter
    """


def top_products_sql(where: str, limit: int = 10) -> str:
    return f"""
        SELECT
            p.product_name,
            p.category,
            ROUND(SUM(f.total_sale_amount), 2) AS total_revenue,
            SUM(f.units_sold) AS total_units,
            ROUND(AVG(f.unit_price), 2) AS avg_unit_price
        {FILTER_JOINS}
        {where}
        GROUP BY p.product_name, p.category
        ORDER BY total_revenue DESC
        LIMIT {limit}
    """


def pharmacy_performance_sql(where: str, limit: int = 10) -> str:
    return f"""
        SELECT
            ph.pharmacy_id,
            r.region,
            ROUND(SUM(f.total_sale_amount), 2) AS total_revenue,
            COUNT(DISTINCT f.transaction_id) AS num_transactions,
            ROUND(SUM(f.total_sale_amount) * 1.0 / COUNT(DISTINCT f.transaction_id), 2) AS avg_transaction_value,
            RANK() OVER (ORDER BY SUM(f.total_sale_amount) DESC) AS revenue_rank
        {FILTER_JOINS}
        {where}
        GROUP BY ph.pharmacy_id, r.region
        ORDER BY revenue_rank
        LIMIT {limit}
    """


FILTERS_SQL = """
    SELECT DISTINCT r.region FROM dim_region r ORDER BY r.region;
"""

CATEGORIES_SQL = """
    SELECT DISTINCT p.category FROM dim_product p ORDER BY p.category;
"""

DATE_RANGE_SQL = """
    SELECT MIN(full_date) AS min_date, MAX(full_date) AS max_date FROM dim_date;
"""
