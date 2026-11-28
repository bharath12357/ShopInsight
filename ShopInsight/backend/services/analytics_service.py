"""All analytics SQL. Revenue = quantity*price on orders not canceled/unavailable. Parameterized queries only."""
from database import query

REV = "CASE WHEN o.order_status NOT IN ('canceled','unavailable') THEN oi.quantity*oi.price ELSE 0 END"
FROM = "FROM orders o LEFT JOIN order_items oi ON oi.order_id=o.order_id LEFT JOIN products p ON p.product_id=oi.product_id LEFT JOIN customers c ON c.customer_id=o.customer_id"

def where(args):
    cl, pr = [], []
    if args.get("start"): cl.append("date(o.order_purchase_date)>=date(?)"); pr.append(args["start"])
    if args.get("end"): cl.append("date(o.order_purchase_date)<=date(?)"); pr.append(args["end"])
    if args.get("category"): cl.append("p.product_category=?"); pr.append(args["category"])
    return (" WHERE " + " AND ".join(cl) if cl else ""), pr

def _and(w, extra): return (w + " AND " if w else " WHERE ") + extra

def summary(a):
    w, p = where(a)
    k = query(f"SELECT ROUND(SUM({REV}),2) revenue, COUNT(DISTINCT o.order_id) orders, COUNT(DISTINCT o.customer_id) customers, "
              f"COUNT(DISTINCT CASE WHEN o.order_status='delivered' THEN o.order_id END) delivered, "
              f"COUNT(DISTINCT CASE WHEN o.order_status='canceled' THEN o.order_id END) cancelled, "
              f"COUNT(DISTINCT CASE WHEN o.order_status NOT IN ('canceled','unavailable') AND oi.order_id IS NOT NULL THEN o.order_id END) rev_orders {FROM}{w}", p, one=True)
    d = query(f"SELECT ROUND(100.0*COUNT(DISTINCT CASE WHEN o.is_late=1 THEN o.order_id END)/NULLIF(COUNT(DISTINCT o.order_id),0),2) late_pct, "
              f"ROUND(AVG(o.delivery_days),2) avg_days {FROM}{_and(w, chr(111)+'.order_status=?')}", p + ["delivered"], one=True)
    r = query(f"SELECT ROUND(AVG(rv.review_score),2) avg_review FROM reviews rv WHERE rv.order_id IN (SELECT DISTINCT o.order_id {FROM}{w})", p, one=True)
    rev = k["revenue"] or 0
    return {"total_revenue": rev, "total_orders": k["orders"], "total_customers": k["customers"],
            "avg_order_value": round(rev / k["rev_orders"], 2) if k["rev_orders"] else 0, "delivered_orders": k["delivered"],
            "cancelled_orders": k["cancelled"], "late_delivery_pct": d["late_pct"] or 0, "avg_delivery_days": d["avg_days"] or 0, "avg_review_score": r["avg_review"] or 0}

def monthly_sales(a):
    w, p = where(a)
    rows = query(f"SELECT substr(o.order_purchase_date,1,7) month, ROUND(SUM({REV}),2) revenue, COUNT(DISTINCT o.order_id) orders {FROM}{w} GROUP BY month ORDER BY month", p)
    prev = None
    for r in rows:
        r["growth_pct"] = round((r["revenue"] - prev) / prev * 100, 2) if prev else None; prev = r["revenue"]
    return rows

def category_sales(a):
    w, p = where(a)
    return query(f"SELECT p.product_category category, ROUND(SUM({REV}),2) revenue, SUM(oi.quantity) units {FROM}{_and(w,'p.product_category IS NOT NULL')} GROUP BY 1 ORDER BY revenue DESC", p)

def city_sales(a):
    w, p = where(a)
    return query(f"SELECT c.customer_city city, ROUND(SUM({REV}),2) revenue {FROM}{w} GROUP BY 1 ORDER BY revenue DESC LIMIT 10", p)

def payment_methods(a):
    w, p = where(a)
    return query(f"SELECT pay.payment_type type, COUNT(*) count, ROUND(SUM(pay.payment_value),2) value FROM payments pay WHERE pay.order_id IN (SELECT DISTINCT o.order_id {FROM}{w}) GROUP BY 1 ORDER BY count DESC", p)

def status_distribution(a):
    w, p = where(a)
    return query(f"SELECT o.order_status status, COUNT(DISTINCT o.order_id) count {FROM}{w} GROUP BY 1 ORDER BY count DESC", p)

def review_distribution(a):
    w, p = where(a)
    return query(f"SELECT rv.review_score score, COUNT(*) count FROM reviews rv WHERE rv.order_id IN (SELECT DISTINCT o.order_id {FROM}{w}) GROUP BY 1 ORDER BY 1", p)

def top_products(a, limit=10):
    w, p = where(a)
    return query(f"SELECT p.product_id, p.product_name name, p.product_category category, SUM(oi.quantity) units, ROUND(SUM({REV}),2) revenue "
                 f"{FROM}{_and(w,'p.product_id IS NOT NULL')} GROUP BY p.product_id ORDER BY revenue DESC LIMIT ?", p + [limit])

def delivery(a):
    w, p = where(a)
    s = summary(a)
    by_month = query(f"SELECT substr(o.order_purchase_date,1,7) month, ROUND(100.0*SUM(o.is_late)/COUNT(*),2) late_pct, ROUND(AVG(o.delivery_days),2) avg_days "
                     f"FROM orders o WHERE o.order_status='delivered' GROUP BY 1 ORDER BY 1")
    return {"avg_delivery_days": s["avg_delivery_days"], "late_pct": s["late_delivery_pct"],
            "on_time_pct": round(100 - s["late_delivery_pct"], 2), "cancelled": s["cancelled_orders"], "by_month": by_month}

def customer_insights(a):
    w, p = where(a)
    base = f"SELECT o.customer_id, COUNT(DISTINCT o.order_id) n, SUM({REV}) spend {FROM}{w} GROUP BY o.customer_id"
    seg = query(f"SELECT CASE WHEN spend>1000 THEN 'Gold' WHEN spend>200 THEN 'Silver' WHEN spend>0 THEN 'Bronze' ELSE 'Inactive' END segment, COUNT(*) customers, ROUND(SUM(spend),2) revenue FROM ({base}) GROUP BY 1 ORDER BY revenue DESC", p)
    rep = query(f"SELECT SUM(n>1) repeat_customers, SUM(n=1) one_time_customers FROM ({base})", p, one=True)
    top = query(f"SELECT c.customer_id, c.customer_name name, c.customer_city city, b.n orders, ROUND(b.spend,2) spend FROM ({base}) b JOIN customers c ON c.customer_id=b.customer_id ORDER BY b.spend DESC LIMIT 10", p)
    freq = query(f"SELECT n orders, COUNT(*) customers FROM ({base}) GROUP BY n ORDER BY n", p)
    new = query(f"SELECT m month, COUNT(*) new_customers FROM (SELECT customer_id, MIN(substr(order_purchase_date,1,7)) m FROM orders GROUP BY 1) GROUP BY m ORDER BY m")
    return {"segments": seg, "repeat_customers": rep["repeat_customers"] or 0, "one_time_customers": rep["one_time_customers"] or 0, "top_customers": top, "frequency": freq, "new_customers": new}

def list_categories(): return [r["category_name"] for r in query("SELECT category_name FROM product_categories ORDER BY 1")]
