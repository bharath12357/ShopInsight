import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import REPORTS
import sales_analysis, delivery_analysis, product_analysis, customer_analysis
BLUE, GREY = "#1d4ed8", "#94a3b8"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110, "font.size": 10})

def save(name): plt.tight_layout(); plt.savefig(REPORTS / name); plt.close()

def main():
    res, monthly, daily, cat, city = sales_analysis.run()
    plt.figure(figsize=(10, 4)); plt.plot(monthly.index, monthly.revenue, color=BLUE, marker="o"); plt.xticks(rotation=70, fontsize=7)
    plt.title("Monthly Revenue"); plt.ylabel("Revenue"); save("monthly_revenue.png")
    plt.figure(figsize=(8, 5)); cat.sort_values("revenue").plot.barh(legend=False, color=BLUE, ax=plt.gca()); plt.title("Revenue by Category"); save("category_revenue.png")
    plt.figure(figsize=(8, 5)); city.head(10).sort_values("revenue").plot.barh(legend=False, color=BLUE, ax=plt.gca()); plt.title("Top 10 Cities by Revenue"); save("city_revenue.png")
    d, rc = delivery_analysis.run()
    plt.figure(figsize=(6, 4)); plt.bar([str(int(k)) for k in d["review_distribution"]], d["review_distribution"].values(), color=BLUE); plt.title("Review Score Distribution"); save("review_distribution.png")
    plt.figure(figsize=(6, 4)); plt.pie(d["status_counts"].values(), labels=d["status_counts"].keys(), autopct="%1.1f%%", colors=plt.cm.Blues_r([i / 7 for i in range(len(d["status_counts"]))])); plt.title("Order Status"); save("order_status.png")
    p, _ = product_analysis.run()
    plt.figure(figsize=(8, 5)); t = p.sort_values("revenue", ascending=False).head(10); plt.barh(t.product_name[::-1], t.revenue[::-1], color=BLUE); plt.title("Top 10 Products by Revenue"); save("top_products.png")
    _, c = customer_analysis.run(); s = c.segment.value_counts()
    plt.figure(figsize=(6, 4)); plt.bar(s.index.astype(str), s.values, color=GREY); plt.title("Customer Segments"); save("customer_segments.png")
    print("Charts saved to reports/")
if __name__ == "__main__": main()
