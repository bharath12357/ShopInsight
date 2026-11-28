from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db, query

def create_user(name, email, password, role="analyst"):
    db = get_db()
    cur = db.execute("INSERT INTO users (name,email,password_hash,role) VALUES (?,?,?,?)", (name, email.lower(), generate_password_hash(password), role))
    db.commit(); return cur.lastrowid

def find_by_email(email): return query("SELECT * FROM users WHERE email=?", (email.lower(),), one=True)
def find_by_id(uid): return query("SELECT id,name,email,role,created_at FROM users WHERE id=?", (uid,), one=True)
def verify(user, password): return bool(user) and check_password_hash(user["password_hash"], password)
