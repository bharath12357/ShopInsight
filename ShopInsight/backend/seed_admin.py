"""Creates demo admin (admin@shopinsight.com / Admin@123) and analyst. Run: python backend/seed_admin.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from app import create_app
from models import user as U
app = create_app()
with app.app_context():
    for n, e, p, r in [("Admin User", "admin@shopinsight.com", "Admin@123", "admin"), ("Demo Analyst", "analyst@shopinsight.com", "Analyst@123", "analyst")]:
        if U.find_by_email(e): print("exists:", e)
        else: U.create_user(n, e, p, r); print("created:", e, "/", p)
