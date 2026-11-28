"""EDA: shapes, missing values, describe, outliers. Run: python scripts/exploratory_analysis.py"""
import pandas as pd
from common import PROC, REPORTS
out = []
for n in ["customers", "orders", "products", "order_items", "payments", "reviews", "sellers"]:
    df = pd.read_csv(PROC / f"{n}.csv")
    out.append(f"=== {n} {df.shape} ===\nmissing: {int(df.isna().sum().sum())}\n{df.describe(include='all').T.head(12).to_string()}\n")
it = pd.read_csv(PROC / "order_items.csv")
q1, q3 = it.price.quantile([.25, .75]); f = q3 + 1.5 * (q3 - q1)
out.append(f"Price outliers above IQR fence ({f:.2f}): {(it.price > f).sum()} items")
(REPORTS / "eda_summary.txt").write_text("\n".join(out)); print("\n".join(out)[:1500]); print("...saved reports/eda_summary.txt")
