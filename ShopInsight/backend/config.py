import os
from pathlib import Path
from dotenv import load_dotenv
BASE = Path(__file__).resolve().parent
load_dotenv(BASE.parent / ".env")

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY") or "dev-secret-change-me"
    DATABASE = os.getenv("DATABASE_PATH") or str(BASE / "shopinsight.db")
    FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_HTTPONLY = True
