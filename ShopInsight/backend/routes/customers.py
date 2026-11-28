from flask import Blueprint, request, jsonify
from routes.auth import login_required
from routes._paging import page_args, envelope
from database import query
customers_bp = Blueprint("customers", __name__, url_prefix="/api/customers")

@customers_bp.get("")
@login_required
def list_customers():
    page, size = page_args(); s = request.args.get("search"); w, pr = "", []
    if s: w = " WHERE c.customer_name LIKE ? OR c.customer_city LIKE ? OR c.customer_id LIKE ?"; pr = [f"%{s}%"] * 3
    total = query(f"SELECT COUNT(*) n FROM customers c{w}", pr, one=True)["n"]
    rows = query("SELECT c.customer_id, c.customer_name, c.customer_city, c.customer_state, COUNT(DISTINCT o.order_id) orders, "
                 "ROUND(COALESCE(SUM(CASE WHEN o.order_status NOT IN ('canceled','unavailable') THEN oi.quantity*oi.price END),0),2) total_spent "
                 f"FROM customers c LEFT JOIN orders o ON o.customer_id=c.customer_id LEFT JOIN order_items oi ON oi.order_id=o.order_id{w} "
                 "GROUP BY c.customer_id ORDER BY total_spent DESC LIMIT ? OFFSET ?", pr + [size, (page - 1) * size])
    return jsonify(envelope(rows, total, page, size))
