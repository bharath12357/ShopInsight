"""Creates backend/shopinsight.db from sql/schema.sql + data/processed CSVs. Run: python scripts/build_database.py"""
import sqlite3, pandas as pd
from common import ROOT, PROC
DB = ROOT / "backend" / "shopinsight.db"

def main():
    if DB.exists(): DB.unlink()
    con = sqlite3.connect(DB); con.execute("PRAGMA foreign_keys=ON")
    con.executescript((ROOT / "sql" / "schema.sql").read_text())
    cols = {"product_categories": ["category_id", "category_name"], "customers": ["customer_id", "customer_name", "customer_city", "customer_state"],
            "sellers": ["seller_id", "seller_name", "seller_city", "seller_state"], "products": ["product_id", "product_name", "product_category", "base_price", "weight_kg"],
            "orders": ["order_id", "customer_id", "order_status", "order_purchase_date", "order_delivered_date", "order_estimated_date", "delivery_days", "is_late"],
            "order_items": ["order_id", "order_item_id", "product_id", "seller_id", "quantity", "price", "freight_value"],
            "payments": ["order_id", "payment_sequential", "payment_type", "payment_installments", "payment_value"],
            "reviews": ["review_id", "order_id", "review_score", "review_date"]}
    for t, c in cols.items():
        df = pd.read_csv(PROC / f"{t}.csv")[c]
        for col in df.columns:
            if "date" in col and col.startswith("order"): df[col] = pd.to_datetime(df[col]).dt.strftime("%Y-%m-%d %H:%M:%S")
        df = df.astype(object).where(df.notna(), None)
        con.executemany(f"INSERT INTO {t} ({','.join(c)}) VALUES ({','.join('?' * len(c))})", df.values.tolist())
        print(f"{t:20s} {len(df)} rows")
    con.commit(); con.close(); print("Database ->", DB)
if __name__ == "__main__": main()
