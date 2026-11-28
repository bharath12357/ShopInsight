import pandas as pd
from common import load_master, REPORTS

def run(m=None):
    m = load_master() if m is None else m
    o = m.drop_duplicates("order_id")
    d = o[o.order_status == "delivered"]
    res = {"avg_delivery_days": round(d.delivery_days.mean(), 2), "late_pct": round(d.is_late.mean() * 100, 2),
           "on_time_pct": round((1 - d.is_late.mean()) * 100, 2), "cancelled_orders": int((o.order_status == "canceled").sum()),
           "avg_review": round(o.review_score.mean(), 2), "status_counts": o.order_status.value_counts().to_dict(),
           "review_distribution": o.review_score.round().value_counts().sort_index().to_dict(),
           "review_by_late": d.groupby("is_late").review_score.mean().round(2).to_dict()}
    rating_cat = m.drop_duplicates(["order_id", "product_category"]).groupby("product_category").review_score.mean().round(2).sort_values()
    return res, rating_cat

if __name__ == "__main__":
    res, rc = run(); print(res); print(rc)
    rc.to_csv(REPORTS / "rating_by_category.csv")
