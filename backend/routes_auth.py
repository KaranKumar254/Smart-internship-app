from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from bson import ObjectId

from .utils import hash_password, verify_password, normalize_skills

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.get("/login")
def login():
    return render_template("auth/login.html")


@bp.post("/login")
def login_post():
    email = (request.form.get("email") or "").strip().lower()
    password = request.form.get("password") or ""

    user = current_app.mongo["users"].find_one({"email": email})
    if not user or not verify_password(password, user.get("password", "")):
        flash("Invalid email or password.", "danger")
        return redirect(url_for("auth.login"))

    session["user_id"] = str(user["_id"])
    flash("Welcome back!", "success")
    next_url = request.args.get("next")
    return redirect(next_url or url_for("main.dashboard"))


@bp.get("/register")
def register():
    return render_template("auth/register.html")


@bp.post("/register")
def register_post():
    name = (request.form.get("name") or "").strip()
    email = (request.form.get("email") or "").strip().lower()
    password = request.form.get("password") or ""
    skills_raw = request.form.get("skills") or ""

    if not name or not email or not password:
        flash("Please fill all required fields.", "warning")
        return redirect(url_for("auth.register"))

    if current_app.mongo["users"].find_one({"email": email}):
        flash("Email already registered. Please login.", "warning")
        return redirect(url_for("auth.login"))

    skills = normalize_skills(skills_raw)

    result = current_app.mongo["users"].insert_one(
        {
            "name": name,
            "email": email,
            "password": hash_password(password),
            "skills": skills,
            "resume": None,
            "role": "user",
            "created_at": datetime.utcnow(),
        }
    )

    session["user_id"] = str(result.inserted_id)
    flash("Account created successfully.", "success")
    return redirect(url_for("main.dashboard"))


@bp.get("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("main.home"))
