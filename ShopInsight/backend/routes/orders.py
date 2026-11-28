from flask import Blueprint, request, jsonify
from routes.auth import login_required
from routes._paging import page_args, envelope
from database import query
orders_bp = Blueprint("orders", __name__, url_prefix="/api/orders")

@orders_bp.get("")
@login_required
def list_orders():
    page, size = page_args(); cl, pr = [], []
    a = request.args
    if a.get("search"): cl.append("(o.order_id LIKE ? OR c.customer_name LIKE ? OR c.customer_city LIKE ?)"); pr += [f"%{a['search']}%"] * 3
    if a.get("status"): cl.append("o.order_status=?"); pr.append(a["status"])
    if a.get("start"): cl.append("date(o.order_purchase_date)>=date(?)"); pr.append(a["start"])
    if a.get("end"): cl.append("date(o.order_purchase_date)<=date(?)"); pr.append(a["end"])
    if a.get("category"): cl.append("o.order_id IN (SELECT oi2.order_id FROM order_items oi2 JOIN products p2 ON p2.product_id=oi2.product_id WHERE p2.product_category=?)"); pr.append(a["category"])
    w = " WHERE " + " AND ".join(cl) if cl else ""
    base = "FROM orders o JOIN customers c ON c.customer_id=o.customer_id"
    total = query(f"SELECT COUNT(*) n {base}{w}", pr, one=True)["n"]
    rows = query(f"SELECT o.order_id, o.order_status, substr(o.order_purchase_date,1,10) order_date, o.delivery_days, o.is_late, c.customer_name, c.customer_city, "
                 f"(SELECT ROUND(SUM(quantity*price),2) FROM order_items WHERE order_id=o.order_id) order_value "
                 f"{base}{w} ORDER BY o.order_purchase_date DESC LIMIT ? OFFSET ?", pr + [size, (page - 1) * size])
    return jsonify(envelope(rows, total, page, size))
