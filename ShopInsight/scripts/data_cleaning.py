"""Cleans raw CSVs -> data/processed. Run: python scripts/data_cleaning.py"""
import numpy as np, pandas as pd
from common import RAW, PROC, VALID_STATUS, REPORTS

def load():
    return {n: pd.read_csv(RAW / f"{n}.csv") for n in
            ["customers", "orders", "products", "order_items", "payments", "reviews", "sellers", "product_categories"]}

def main():
    d = load(); log = []
    for n, df in d.items():
        log.append(f"{n}: {len(df)} rows, missing={int(df.isna().sum().sum())}, duplicates={int(df.duplicated().sum())}")
    # duplicates
    for n in d: d[n] = d[n].drop_duplicates().reset_index(drop=True)
    d["orders"] = d["orders"].drop_duplicates("order_id")
    # missing values
    c = d["customers"]; c["customer_city"] = c["customer_city"].fillna("Unknown"); d["customers"] = c
    # types / dates
    o = d["orders"]
    for col in ["order_purchase_date", "order_delivered_date", "order_estimated_date"]:
        o[col] = pd.to_datetime(o[col], errors="coerce")
    o["order_status"] = o["order_status"].str.strip().str.lower()
    o = o.dropna(subset=["order_purchase_date"])
    o.loc[o.order_delivered_date < o.order_purchase_date, "order_delivered_date"] = pd.NaT
    o["delivery_days"] = (o.order_delivered_date - o.order_purchase_date).dt.total_seconds() / 86400
    o["delivery_days"] = o["delivery_days"].round(1)
    o["is_late"] = ((o.order_delivered_date > o.order_estimated_date) & o.order_delivered_date.notna()).astype(int)
    o["order_month"] = o.order_purchase_date.dt.to_period("M").astype(str)
    d["orders"] = o
    # invalid values + outliers
    it = d["order_items"]
    bad = (it.price <= 0) | (it.quantity <= 0)
    log.append(f"invalid items removed: {int(bad.sum())}")
    it = it[~bad]
    med = it.groupby("product_id").price.transform("median")
    out = it.price > med * 10
    log.append(f"price outliers (>10x product median) corrected to median: {int(out.sum())}")
    it = it.assign(price=np.where(out, med, it.price))
    q1, q3 = it.price.quantile([.25, .75]); log.append(f"IQR upper fence price: {q3 + 1.5 * (q3 - q1):.2f} (informational)")
    it["revenue"] = (it.quantity * it.price).round(2)
    d["order_items"] = it[it.order_id.isin(o.order_id)]
    for k in ["payments", "reviews"]: d[k] = d[k][d[k].order_id.isin(o.order_id)]
    d["reviews"] = d["reviews"][d["reviews"].review_score.between(1, 5)]
    d["payments"] = d["payments"][d["payments"].payment_value >= 0]
    # export
    for n, df in d.items(): df.to_csv(PROC / f"{n}.csv", index=False)
    m = (d["order_items"].merge(o, on="order_id").merge(d["customers"], on="customer_id")
         .merge(d["products"], on="product_id").merge(d["sellers"], on="seller_id"))
    rv = d["reviews"].groupby("order_id").review_score.mean().rename("review_score")
    m = m.merge(rv, on="order_id", how="left")
    m["is_revenue"] = m.order_status.isin(VALID_STATUS).astype(int)
    m.to_csv(PROC / "master_sales.csv", index=False)
    log.append(f"master_sales rows: {len(m)}")
    (REPORTS / "cleaning_log.txt").write_text("\n".join(log))
    print("\n".join(log))

if __name__ == "__main__": main()
