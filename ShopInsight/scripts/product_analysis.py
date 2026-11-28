import pandas as pd
from common import load_master, REPORTS

def run(m=None):
    m = load_master() if m is None else m
    r = m[m.is_revenue == 1]
    p = r.groupby(["product_id", "product_name", "product_category"]).agg(quantity=("quantity", "sum"), revenue=("revenue", "sum")).round(2).reset_index()
    cat = r.groupby("product_category").agg(quantity=("quantity", "sum"), revenue=("revenue", "sum")).round(2).sort_values("revenue", ascending=False)
    return p.sort_values("quantity", ascending=False), cat

if __name__ == "__main__":
    p, cat = run()
    print("Best sellers\n", p.head(10)); print("Least sold\n", p.tail(5)); print(cat)
    p.to_csv(REPORTS / "product_performance.csv", index=False)
