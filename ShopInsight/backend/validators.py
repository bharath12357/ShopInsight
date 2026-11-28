"""Input validation for authentication payloads."""
import re

from errors import ApiError

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")


def validate_registration(data) -> dict:
    if not isinstance(data, dict):
        raise ApiError("Request body must be JSON.", 400)
    name = str(data.get("full_name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    errors = {}
    if not 2 <= len(name) <= 60:
        errors["full_name"] = "Full name must be 2-60 characters."
    if not EMAIL_RE.match(email) or len(email) > 120:
        errors["email"] = "Enter a valid email address."
    if len(password) < 8 or len(password) > 72:
        errors["password"] = "Password must be 8-72 characters."
    elif not (re.search(r"[A-Za-z]", password) and re.search(r"\d", password)):
        errors["password"] = "Password must contain at least one letter and one number."
    if errors:
        raise ApiError("Validation failed.", 400, errors)
    return {"full_name": name, "email": email, "password": password}


def validate_login(data) -> tuple[str, str]:
    if not isinstance(data, dict):
        raise ApiError("Request body must be JSON.", 400)
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    if not email or not password:
        raise ApiError("Email and password are required.", 400)
    return email, password
