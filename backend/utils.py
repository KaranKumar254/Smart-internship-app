import re
from functools import wraps
from flask import session, redirect, url_for, flash, request
from werkzeug.security import generate_password_hash, check_password_hash
from bson import ObjectId


def hash_password(password: str) -> str:
    return generate_password_hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return check_password_hash(password_hash, password)


def current_user(app):
    uid = session.get("user_id")
    if not uid:
        return None
    try:
        user = app.mongo["users"].find_one({"_id": ObjectId(uid)})
        return user
    except Exception:
        return None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please login to continue.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        from flask import current_app

        user = current_user(current_app)
        if not user:
            flash("Please login to continue.", "warning")
            return redirect(url_for("auth.login"))
        if user.get("role") != "admin":
            flash("Admin access required.", "danger")
            return redirect(url_for("main.dashboard"))
        return view(*args, **kwargs)

    return wrapped


def normalize_skills(raw: str):
    if not raw:
        return []
    # Split by commas or newlines
    parts = re.split(r"[,\n]", raw)
    skills = [p.strip() for p in parts if p.strip()]
    # Deduplicate (case-insensitive) while preserving order
    seen = set()
    out = []
    for s in skills:
        k = s.lower()
        if k not in seen:
            seen.add(k)
            out.append(s)
    return out
