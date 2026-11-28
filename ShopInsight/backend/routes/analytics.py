from flask import Blueprint, request, jsonify
from routes.auth import login_required
from services import analytics_service as S
analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")

@analytics_bp.get("/top-products")
@login_required
def top():
    try: limit = max(1, min(int(request.args.get("limit", 10)), 100))
    except ValueError: return jsonify(error="limit must be an integer"), 400
    return jsonify(S.top_products(request.args, limit))

@analytics_bp.get("/delivery")
@login_required
def delivery(): return jsonify(S.delivery(request.args))

@analytics_bp.get("/customer-insights")
@login_required
def insights(): return jsonify(S.customer_insights(request.args))
