import sqlite3
from pathlib import Path
import pandas as pd

DATABASE_PATH = Path(__file__).resolve().parent / "data" / "sales.db"
CSV_PATH = Path(__file__).resolve().parent / "data" / "sales.csv"

def initialize_database():
    df = pd.read_csv(CSV_PATH)

    with sqlite3.connect(DATABASE_PATH) as conn:
        df.to_sql(
            "sales",
            conn,
            if_exists="replace",
            index=False
        )

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_order_date
            ON sales(order_date)
        """)

    print("Senku database created successfully!")
    print(f"Total transactions: {len(df)}")

if __name__ == "__main__":
    initialize_database()
