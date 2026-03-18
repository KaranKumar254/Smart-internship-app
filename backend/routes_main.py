from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, send_from_directory
from bson import ObjectId
from werkzeug.utils import secure_filename
import os

from .utils import login_required, current_user, normalize_skills

bp = Blueprint("main", __name__)

ALLOWED_EXTENSIONS = {"pdf"}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@bp.get("/")
def home():
    # Show a few internships on landing
    internships = list(current_app.mongo["internships"].find({}).sort("posted_date", -1).limit(6))
    return render_template("home.html", internships=internships)


@bp.get("/dashboard")
@login_required
def dashboard():
    user = current_user(current_app)
    skills = user.get("skills", [])

    recommended = recommend_internships(skills)

    applied = list(
        current_app.mongo["applications"].aggregate(
            [
                {"$match": {"user_id": ObjectId(user["_id"]) }},
                {
                    "$lookup": {
                        "from": "internships",
                        "localField": "internship_id",
                        "foreignField": "_id",
                        "as": "internship",
                    }
                },
                {"$unwind": "$internship"},
                {"$sort": {"applied_date": -1}},
            ]
        )
    )

    return render_template(
        "dashboard.html",
        user=user,
        recommended=recommended,
        applied=applied,
    )


def recommend_internships(user_skills):
    if not user_skills:
        return list(current_app.mongo["internships"].find({}).sort("posted_date", -1).limit(8))

    # MongoDB $in to get relevant internships
    cursor = current_app.mongo["internships"].find({"skills_required": {"$in": user_skills}})
    items = list(cursor)

    # Score by overlap count (more relevant on top)
    user_set = set(s.lower() for s in user_skills)

    def score(it):
        req = it.get("skills_required", [])
        return sum(1 for s in req if str(s).lower() in user_set)

    items.sort(key=lambda x: (score(x), x.get("posted_date", datetime.min)), reverse=True)
    return items[:10]


@bp.get("/profile")
@login_required
def profile():
    user = current_user(current_app)
    return render_template("profile.html", user=user)


@bp.post("/profile")
@login_required
def profile_post():
    user = current_user(current_app)

    name = (request.form.get("name") or "").strip()
    skills_raw = request.form.get("skills") or ""
    skills = normalize_skills(skills_raw)

    update = {"name": name, "skills": skills}

    # Resume upload
    file = request.files.get("resume")
    if file and file.filename:
        if not allowed_file(file.filename):
            flash("Only PDF resumes are supported.", "danger")
            return redirect(url_for("main.profile"))

        filename = secure_filename(file.filename)
        ext = filename.rsplit(".", 1)[1].lower()

        upload_dir = os.path.join(current_app.root_path, "..", current_app.config["UPLOAD_FOLDER"])
        os.makedirs(upload_dir, exist_ok=True)

        stored_name = f"resume_{str(user['_id'])}_{int(datetime.utcnow().timestamp())}.{ext}"
        save_path = os.path.join(upload_dir, stored_name)
        file.save(save_path)

        update["resume"] = stored_name

    current_app.mongo["users"].update_one({"_id": ObjectId(user["_id"])}, {"$set": update})
    flash("Profile updated.", "success")
    return redirect(url_for("main.profile"))


@bp.get("/resume/<filename>")
@login_required
def resume_download(filename):
    # Basic secure serving: only allow if it matches current user's resume
    user = current_user(current_app)
    if user.get("resume") != filename and user.get("role") != "admin":
        flash("Not authorized to access that file.", "danger")
        return redirect(url_for("main.profile"))

    upload_dir = os.path.join(current_app.root_path, "..", current_app.config["UPLOAD_FOLDER"])
    return send_from_directory(upload_dir, filename, as_attachment=True)


@bp.get("/internships")
@login_required
def internships():
    q = (request.args.get("q") or "").strip()
    skill = (request.args.get("skill") or "").strip()
    location = (request.args.get("location") or "").strip()
    company = (request.args.get("company") or "").strip()

    query = {}
    if q:
        # match title or company
        query["$or"] = [
            {"title": {"$regex": q, "$options": "i"}},
            {"company": {"$regex": q, "$options": "i"}},
        ]
    if skill:
        query["skills_required"] = {"$in": [skill]}
    if location:
        query["location"] = {"$regex": location, "$options": "i"}
    if company:
        query["company"] = {"$regex": company, "$options": "i"}

    items = list(current_app.mongo["internships"].find(query).sort("posted_date", -1))

    return render_template(
        "internships.html",
        internships=items,
        filters={"q": q, "skill": skill, "location": location, "company": company},
    )


@bp.post("/internships/apply/<internship_id>")
@login_required
def apply(internship_id):
    user = current_user(current_app)

    try:
        iid = ObjectId(internship_id)
    except Exception:
        flash("Invalid internship.", "danger")
        return redirect(url_for("main.internships"))

    internship = current_app.mongo["internships"].find_one({"_id": iid})
    if not internship:
        flash("Internship not found.", "danger")
        return redirect(url_for("main.internships"))

    app_doc = {
        "user_id": ObjectId(user["_id"]),
        "internship_id": iid,
        "status": "Applied",
        "applied_date": datetime.utcnow(),
    }

    try:
        current_app.mongo["applications"].insert_one(app_doc)
        flash("Application submitted successfully.", "success")
    except Exception:
        flash("You have already applied for this internship.", "warning")

    return redirect(url_for("main.applications"))


@bp.get("/applications")
@login_required
def applications():
    user = current_user(current_app)

    apps = list(
        current_app.mongo["applications"].aggregate(
            [
                {"$match": {"user_id": ObjectId(user["_id"]) }},
                {
                    "$lookup": {
                        "from": "internships",
                        "localField": "internship_id",
                        "foreignField": "_id",
                        "as": "internship",
                    }
                },
                {"$unwind": "$internship"},
                {"$sort": {"applied_date": -1}},
            ]
        )
    )

    return render_template("applications.html", apps=apps, user=user)
