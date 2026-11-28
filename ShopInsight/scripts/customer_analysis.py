import pandas as pd
from common import load_master, REPORTS

def run(m=None):
    m = load_master() if m is None else m
    o = m.drop_duplicates("order_id")
    freq = o.groupby("customer_id").order_id.nunique().rename("orders")
    spend = m[m.is_revenue == 1].groupby("customer_id").revenue.sum().rename("spend")
    c = pd.concat([freq, spend], axis=1).fillna(0).reset_index()
    c["segment"] = pd.cut(c.spend, [-1, 0, 200, 1000, float("inf")], labels=["Inactive", "Bronze", "Silver", "Gold"]) 
    first = o.groupby("customer_id").order_month.min()
    res = {"total_customers": len(c), "repeat_customers": int((c.orders > 1).sum()),
           "one_time_customers": int((c.orders == 1).sum()), "new_customers_per_month": first.value_counts().sort_index().to_dict()}
    return res, c.sort_values("spend", ascending=False)

if __name__ == "__main__":
    res, c = run()
    print({k: v for k, v in res.items() if k != "new_customers_per_month"})
    print(c.head(10)); print(c.segment.value_counts())
    c.to_csv(REPORTS / "customer_segments.csv", index=False)
