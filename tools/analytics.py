import sqlite3
from pathlib import Path
import pandas as pd

# Locate database relative to the project folder
DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "data" / "sales.db"
)

def execute_query(sql, params=()):
    """Execute a predefined read-only SQL query."""
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query(sql, conn, params=params)
    return df.to_dict(orient="records")


def analyze_revenue(group_by="product"):
    """Calculate total revenue by product or region."""

    allowed = ["product", "region"]

    if group_by not in allowed:
        raise ValueError("Invalid grouping")

    sql = f"""
        SELECT
            {group_by},
            ROUND(SUM(revenue), 2) AS total_revenue,
            SUM(quantity) AS units_sold,
            COUNT(*) AS transactions
        FROM sales
        GROUP BY {group_by}
        ORDER BY total_revenue DESC
    """

    return execute_query(sql)


def compare_months(month1, month2):
    """Compare revenue between two YYYY-MM periods."""

    import re

    pattern = r"^\d{4}-(0[1-9]|1[0-2])$"

    if not re.fullmatch(pattern, month1):
        raise ValueError("Invalid first month")

    if not re.fullmatch(pattern, month2):
        raise ValueError("Invalid second month")

    sql = """
        SELECT
            SUBSTR(order_date, 1, 7) AS month,
            ROUND(SUM(revenue), 2) AS total_revenue,
            COUNT(*) AS transactions
        FROM sales
        WHERE SUBSTR(order_date, 1, 7) IN (?, ?)
        GROUP BY SUBSTR(order_date, 1, 7)
        ORDER BY month
    """

    return execute_query(sql, (month1, month2))


def get_sales_summary():
    """Return overall sales statistics."""

    sql = """
        SELECT
            COUNT(*) AS total_transactions,
            SUM(quantity) AS total_units_sold,
            ROUND(SUM(revenue), 2) AS total_revenue,
            ROUND(AVG(revenue), 2) AS average_order_revenue,
            MIN(order_date) AS first_sale,
            MAX(order_date) AS last_sale
        FROM sales
    """

    return execute_query(sql)
