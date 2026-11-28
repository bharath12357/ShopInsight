"""Authentication decorators (session based)."""
from functools import wraps

from flask import g, session

from errors import ApiError
from models import user as user_model


def load_current_user():
    uid = session.get("user_id")
    g.user = user_model.get_by_id(uid) if uid else None
    return g.user


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if load_current_user() is None:
            raise ApiError("Authentication required.", 401)
        return fn(*args, **kwargs)
    return wrapper


def roles_required(*roles):
    def decorator(fn):
        @wraps(fn)
        @login_required
        def wrapper(*args, **kwargs):
            if g.user["role"] not in roles:
                raise ApiError("You do not have permission to access this resource.", 403)
            return fn(*args, **kwargs)
        return wrapper
    return decorator
