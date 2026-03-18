from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from bson import ObjectId

from .utils import admin_required

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.get("/")
@admin_required
def panel():
    internships = list(current_app.mongo["internships"].find({}).sort("posted_date", -1))
    users = list(current_app.mongo["users"].find({}).sort("created_at", -1))

    applications = list(
        current_app.mongo["applications"].aggregate(
            [
                {
                    "$lookup": {
                        "from": "users",
                        "localField": "user_id",
                        "foreignField": "_id",
                        "as": "user",
                    }
                },
                {"$unwind": "$user"},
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
        "admin/panel.html",
        internships=internships,
        users=users,
        applications=applications,
    )


@bp.get("/internships/new")
@admin_required
def internship_new():
    return render_template("admin/internship_form.html", mode="new", internship=None)


@bp.post("/internships/new")
@admin_required
def internship_new_post():
    title = (request.form.get("title") or "").strip()
    company = (request.form.get("company") or "").strip()
    location = (request.form.get("location") or "").strip()
    stipend = (request.form.get("stipend") or "").strip()
    skills_required = [s.strip() for s in (request.form.get("skills_required") or "").split(",") if s.strip()]
    description = (request.form.get("description") or "").strip()

    if not title or not company:
        flash("Title and company are required.", "warning")
        return redirect(url_for("admin.internship_new"))

    current_app.mongo["internships"].insert_one(
        {
            "title": title,
            "company": company,
            "skills_required": skills_required,
            "location": location or "—",
            "stipend": stipend or "—",
            "posted_date": datetime.utcnow(),
            "description": description,
        }
    )
    flash("Internship created.", "success")
    return redirect(url_for("admin.panel"))


@bp.get("/internships/edit/<internship_id>")
@admin_required
def internship_edit(internship_id):
    internship = current_app.mongo["internships"].find_one({"_id": ObjectId(internship_id)})
    if not internship:
        flash("Internship not found.", "danger")
        return redirect(url_for("admin.panel"))

    return render_template("admin/internship_form.html", mode="edit", internship=internship)


@bp.post("/internships/edit/<internship_id>")
@admin_required
def internship_edit_post(internship_id):
    title = (request.form.get("title") or "").strip()
    company = (request.form.get("company") or "").strip()
    location = (request.form.get("location") or "").strip()
    stipend = (request.form.get("stipend") or "").strip()
    skills_required = [s.strip() for s in (request.form.get("skills_required") or "").split(",") if s.strip()]
    description = (request.form.get("description") or "").strip()

    current_app.mongo["internships"].update_one(
        {"_id": ObjectId(internship_id)},
        {
            "$set": {
                "title": title,
                "company": company,
                "location": location,
                "stipend": stipend,
                "skills_required": skills_required,
                "description": description,
            }
        },
    )
    flash("Internship updated.", "success")
    return redirect(url_for("admin.panel"))


@bp.post("/internships/delete/<internship_id>")
@admin_required
def internship_delete(internship_id):
    current_app.mongo["internships"].delete_one({"_id": ObjectId(internship_id)})
    current_app.mongo["applications"].delete_many({"internship_id": ObjectId(internship_id)})
    flash("Internship deleted.", "success")
    return redirect(url_for("admin.panel"))


@bp.post("/applications/status/<application_id>")
@admin_required
def application_status(application_id):
    status = request.form.get("status") or "Applied"
    current_app.mongo["applications"].update_one({"_id": ObjectId(application_id)}, {"$set": {"status": status}})
    flash("Application status updated.", "success")
    return redirect(url_for("admin.panel"))
