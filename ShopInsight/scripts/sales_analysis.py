import pandas as pd
from common import load_master, REPORTS, PROC

def run(m=None):
    m = load_master() if m is None else m
    r = m[m.is_revenue == 1]
    orders = m.drop_duplicates("order_id")
    rev_orders = r.order_id.nunique()
    res = {"total_revenue": round(r.revenue.sum(), 2), "total_orders": len(pd.read_csv(PROC / "orders.csv")),
           "avg_order_value": round(r.revenue.sum() / rev_orders, 2)}
    monthly = r.groupby("order_month").revenue.sum().round(2).to_frame("revenue")
    monthly["growth_pct"] = (monthly.revenue.pct_change() * 100).round(2)
    daily = r.groupby(r.order_purchase_date.dt.date).revenue.sum().round(2).to_frame("revenue")
    cat = r.groupby("product_category").revenue.sum().round(2).sort_values(ascending=False).to_frame("revenue")
    city = r.groupby("customer_city").revenue.sum().round(2).sort_values(ascending=False).to_frame("revenue")
    return res, monthly, daily, cat, city

if __name__ == "__main__":
    res, monthly, daily, cat, city = run()
    print(res); print(monthly.tail(6)); print(cat.head()); print(city.head())
    monthly.to_csv(REPORTS / "monthly_revenue.csv"); daily.to_csv(REPORTS / "daily_sales.csv")
    cat.to_csv(REPORTS / "category_revenue.csv"); city.to_csv(REPORTS / "city_revenue.csv")
