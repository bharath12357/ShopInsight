from flask import Blueprint, request, jsonify
from routes.auth import login_required
from routes._paging import page_args, envelope
from database import query
products_bp = Blueprint("products", __name__, url_prefix="/api/products")

@products_bp.get("")
@login_required
def list_products():
    page, size = page_args(); a = request.args; cl, pr = [], []
    if a.get("search"): cl.append("(p.product_name LIKE ? OR p.product_id LIKE ?)"); pr += [f"%{a['search']}%"] * 2
    if a.get("category"): cl.append("p.product_category=?"); pr.append(a["category"])
    w = " WHERE " + " AND ".join(cl) if cl else ""
    total = query(f"SELECT COUNT(*) n FROM products p{w}", pr, one=True)["n"]
    rows = query("SELECT p.product_id, p.product_name, p.product_category, p.base_price, COALESCE(SUM(oi.quantity),0) units_sold, "
                 "ROUND(COALESCE(SUM(oi.quantity*oi.price),0),2) revenue FROM products p LEFT JOIN order_items oi ON oi.product_id=p.product_id "
                 f"LEFT JOIN orders o ON o.order_id=oi.order_id AND o.order_status NOT IN ('canceled','unavailable'){w} GROUP BY p.product_id ORDER BY revenue DESC LIMIT ? OFFSET ?", pr + [size, (page - 1) * size])
    return jsonify(envelope(rows, total, page, size))
