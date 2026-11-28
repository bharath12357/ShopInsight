import os, sys, shutil, sqlite3, pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app
from config import BASE
import pandas as pd

@pytest.fixture()
def client(tmp_path):
    db = tmp_path / "t.db"; shutil.copy(BASE / "shopinsight.db", db)
    app = create_app({"DATABASE": str(db), "TESTING": True, "SECRET_KEY": "t"})
    return app.test_client()

def reg(c, email="a@b.com", pw="Passw0rdX"): return c.post("/api/auth/register", json={"name": "Test", "email": email, "password": pw})

def test_health(client): assert client.get("/api/health").json["status"] == "ok"
def test_protected_requires_login(client):
    for u in ["/api/dashboard/summary", "/api/orders", "/api/customers", "/api/products", "/api/analytics/delivery"]:
        assert client.get(u).status_code == 401
def test_register_login_logout(client):
    assert reg(client).status_code == 201
    assert client.get("/api/auth/me").json["user"]["role"] == "analyst"
    assert client.post("/api/auth/logout").status_code == 200
    assert client.get("/api/auth/me").status_code == 401
    assert client.post("/api/auth/login", json={"email": "a@b.com", "password": "Passw0rdX"}).status_code == 200
def test_wrong_password(client):
    reg(client); client.post("/api/auth/logout")
    assert client.post("/api/auth/login", json={"email": "a@b.com", "password": "wrong"}).status_code == 401
def test_duplicate_registration(client):
    reg(client); assert reg(client).status_code == 409
def test_validation(client):
    assert client.post("/api/auth/register", json={"name": "x", "email": "bad", "password": "1"}).status_code == 400
def test_password_hashed(client):
    reg(client)
    with client.application.app_context():
        from database import query
        h = query("SELECT password_hash FROM users", one=True)["password_hash"]
    assert h != "Passw0rdX" and h.startswith(("scrypt", "pbkdf2"))
def test_summary_matches_pandas(client):
    reg(client); s = client.get("/api/dashboard/summary").json
    root = BASE.parent / "data" / "processed"
    it, o = pd.read_csv(root / "order_items.csv"), pd.read_csv(root / "orders.csv")
    ok = o[~o.order_status.isin(["canceled", "unavailable"])].order_id
    expected = round((it[it.order_id.isin(ok)].eval("quantity*price")).sum(), 2)
    assert abs(s["total_revenue"] - expected) < 0.05
    assert s["total_orders"] == len(o)
    assert s["cancelled_orders"] == int((o.order_status == "canceled").sum())
def test_filters(client):
    reg(client)
    full = client.get("/api/dashboard/summary").json["total_revenue"]
    cat = client.get("/api/dashboard/summary?category=Electronics").json["total_revenue"]
    dated = client.get("/api/dashboard/summary?start=2024-01-01&end=2024-06-30").json["total_revenue"]
    assert 0 < cat < full and 0 < dated < full
def test_endpoints_ok(client):
    reg(client)
    for u in ["/api/dashboard/monthly-sales", "/api/dashboard/category-sales", "/api/dashboard/payment-methods", "/api/dashboard/city-sales",
              "/api/dashboard/status-distribution", "/api/dashboard/review-distribution", "/api/dashboard/categories",
              "/api/analytics/top-products", "/api/analytics/delivery", "/api/analytics/customer-insights"]:
        r = client.get(u); assert r.status_code == 200, u
def test_pagination_search(client):
    reg(client)
    r = client.get("/api/orders?page=2&page_size=5").json
    assert len(r["items"]) == 5 and r["page"] == 2 and r["total"] == 2500
    assert client.get("/api/orders?search=O000001").json["total"] == 1
    assert client.get("/api/orders?status=canceled").json["total"] == 107
    assert client.get("/api/products?search=Toys").json["total"] > 0
    assert client.get("/api/customers?page_size=3").json["items"].__len__() == 3
def test_sql_injection_safe(client):
    reg(client); r = client.get("/api/orders?search=' OR 1=1 --"); assert r.status_code == 200 and r.json["total"] == 0
def test_aov_matches_pandas(client):
    reg(client); s = client.get("/api/dashboard/summary").json
    root = BASE.parent / "data" / "processed"
    it, o = pd.read_csv(root / "order_items.csv"), pd.read_csv(root / "orders.csv")
    ok = o[~o.order_status.isin(["canceled", "unavailable"])].order_id
    sub = it[it.order_id.isin(ok)]
    assert abs(s["avg_order_value"] - sub.eval("quantity*price").sum() / sub.order_id.nunique()) < 0.01
