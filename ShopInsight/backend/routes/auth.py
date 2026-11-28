import re
from functools import wraps
from flask import Blueprint, request, jsonify, session
from models import user as U
auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def login_required(f):
    @wraps(f)
    def w(*a, **k):
        if not session.get("user_id"): return jsonify(error="Authentication required"), 401
        return f(*a, **k)
    return w

def admin_required(f):
    @wraps(f)
    @login_required
    def w(*a, **k):
        if session.get("role") != "admin": return jsonify(error="Admin access required"), 403
        return f(*a, **k)
    return w

@auth_bp.post("/register")
def register():
    d = request.get_json(silent=True) or {}
    name, email, pw = (d.get("name") or "").strip(), (d.get("email") or "").strip(), d.get("password") or ""
    errs = {}
    if len(name) < 2: errs["name"] = "Name must be at least 2 characters"
    if not EMAIL.match(email): errs["email"] = "Invalid email address"
    if len(pw) < 8 or not re.search(r"\d", pw) or not re.search(r"[A-Za-z]", pw): errs["password"] = "Password needs 8+ characters with letters and numbers"
    if errs: return jsonify(error="Validation failed", fields=errs), 400
    if U.find_by_email(email): return jsonify(error="Email already registered"), 409
    uid = U.create_user(name, email, pw, "analyst")  # public signup is always analyst
    session["user_id"], session["role"] = uid, "analyst"
    return jsonify(user=U.find_by_id(uid)), 201

@auth_bp.post("/login")
def login():
    d = request.get_json(silent=True) or {}
    u = U.find_by_email((d.get("email") or "").strip())
    if not U.verify(u, d.get("password") or ""): return jsonify(error="Invalid email or password"), 401
    session.clear(); session["user_id"], session["role"] = u["id"], u["role"]
    return jsonify(user=U.find_by_id(u["id"]))

@auth_bp.post("/logout")
def logout():
    session.clear(); return jsonify(message="Logged out")

@auth_bp.get("/me")
@login_required
def me():
    u = U.find_by_id(session["user_id"])
    if not u: session.clear(); return jsonify(error="User not found"), 401
    return jsonify(user=u)
