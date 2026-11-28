from flask import Blueprint, request, jsonify
from routes.auth import login_required
from services import analytics_service as S
dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")

def _route(path, fn):
    @dashboard_bp.get(path, endpoint=fn.__name__)
    @login_required
    def h(): return jsonify(fn(request.args))

_route("/summary", S.summary); _route("/monthly-sales", S.monthly_sales); _route("/category-sales", S.category_sales)
_route("/payment-methods", S.payment_methods); _route("/city-sales", S.city_sales)
_route("/status-distribution", S.status_distribution); _route("/review-distribution", S.review_distribution)

@dashboard_bp.get("/categories")
@login_required
def categories(): return jsonify(S.list_categories())
