from flask import Blueprint, render_template, redirect, url_for, flash, abort, request
from flask_login import login_required, current_user

from extensions import db
from models.user import User
from models.property import Property
from models.report import Report
from utils.storage import delete_file

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _require_admin():
    if not current_user.is_admin:
        abort(403)


@admin_bp.route("/")
@login_required
def dashboard():
    _require_admin()

    total_users = User.query.count()
    total_seekers = User.query.filter_by(role="seeker").count()
    total_listers = User.query.filter_by(role="lister").count()
    total_properties = Property.query.count()
    available_properties = Property.query.filter_by(status="Available").count()
    rented_properties = Property.query.filter_by(status="Rented").count()
    open_reports = Report.query.filter_by(status="Open").count()

    return render_template(
        "admin/dashboard.html",
        total_users=total_users, total_seekers=total_seekers, total_listers=total_listers,
        total_properties=total_properties, available_properties=available_properties,
        rented_properties=rented_properties, open_reports=open_reports,
    )


@admin_bp.route("/users")
@login_required
def users():
    _require_admin()
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=all_users)


@admin_bp.route("/users/<int:user_id>/suspend", methods=["POST"])
@login_required
def suspend_user(user_id):
    _require_admin()
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You cannot suspend your own account.", "error")
        return redirect(url_for("admin.users"))

    user.is_active_account = False
    db.session.commit()
    flash(f"{user.full_name} has been suspended.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/reactivate", methods=["POST"])
@login_required
def reactivate_user(user_id):
    _require_admin()
    user = User.query.get_or_404(user_id)
    user.is_active_account = True
    db.session.commit()
    flash(f"{user.full_name} has been reactivated.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/properties")
@login_required
def properties():
    _require_admin()
    all_properties = Property.query.order_by(Property.created_at.desc()).all()
    return render_template("admin/properties.html", properties=all_properties)


@admin_bp.route("/properties/<int:property_id>/delete", methods=["POST"])
@login_required
def delete_property(property_id):
    _require_admin()
    prop = Property.query.get_or_404(property_id)

    for image in prop.images:
        delete_file(image.image_url)
    for video in prop.videos:
        delete_file(video.video_url)

    db.session.delete(prop)
    db.session.commit()
    flash("Property removed.", "success")
    return redirect(url_for("admin.properties"))


@admin_bp.route("/reports")
@login_required
def reports():
    _require_admin()
    all_reports = Report.query.order_by(Report.created_at.desc()).all()
    return render_template("admin/reports.html", reports=all_reports)


@admin_bp.route("/reports/<int:report_id>/status", methods=["POST"])
@login_required
def update_report_status(report_id):
    _require_admin()
    report = Report.query.get_or_404(report_id)
    new_status = request.form.get("status")

    if new_status not in ("Open", "Reviewed", "Dismissed"):
        flash("Invalid status.", "error")
        return redirect(url_for("admin.reports"))

    report.status = new_status
    db.session.commit()
    flash("Report status updated.", "success")
    return redirect(url_for("admin.reports"))
