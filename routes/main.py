from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from extensions import db
from models.property import Property, PROPERTY_TYPES
from models.favorite import Favorite
from models.report import Report, REPORT_REASONS
from utils.helpers import build_whatsapp_link

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    featured = (
        Property.query.filter_by(status="Available")
        .order_by(Property.created_at.desc())
        .limit(6)
        .all()
    )
    recent = (
        Property.query.filter_by(status="Available")
        .order_by(Property.created_at.desc())
        .limit(8)
        .all()
    )

    location_rows = (
        db.session.query(Property.location, db.func.count(Property.id))
        .filter_by(status="Available")
        .group_by(Property.location)
        .order_by(db.func.count(Property.id).desc())
        .limit(6)
        .all()
    )

    favorite_ids = set()
    if current_user.is_authenticated and current_user.is_seeker:
        favorite_ids = {
            f.property_id for f in Favorite.query.filter_by(seeker_id=current_user.id).all()
        }

    return render_template(
        "index.html",
        featured=featured,
        recent=recent,
        locations=location_rows,
        property_types=PROPERTY_TYPES,
        favorite_ids=favorite_ids,
    )


@main_bp.route("/properties")
def properties():
    query = Property.query

    location = request.args.get("location", "").strip()
    min_price = request.args.get("min_price", "").strip()
    max_price = request.args.get("max_price", "").strip()
    property_type = request.args.get("property_type", "").strip()
    bedrooms = request.args.get("bedrooms", "").strip()
    bathrooms = request.args.get("bathrooms", "").strip()
    show_all = request.args.get("show_all", "")

    if not show_all:
        query = query.filter(Property.status == "Available")

    if location:
        query = query.filter(Property.location.ilike(f"%{location}%"))
    if property_type:
        query = query.filter(Property.property_type == property_type)
    if bedrooms.isdigit():
        query = query.filter(Property.bedrooms >= int(bedrooms))
    if bathrooms.isdigit():
        query = query.filter(Property.bathrooms >= int(bathrooms))
    if min_price.replace(".", "", 1).isdigit():
        query = query.filter(Property.price >= float(min_price))
    if max_price.replace(".", "", 1).isdigit():
        query = query.filter(Property.price <= float(max_price))

    results = query.order_by(Property.created_at.desc()).all()

    favorite_ids = set()
    if current_user.is_authenticated and current_user.is_seeker:
        favorite_ids = {
            f.property_id for f in Favorite.query.filter_by(seeker_id=current_user.id).all()
        }

    return render_template(
        "properties.html",
        properties=results,
        count=len(results),
        property_types=PROPERTY_TYPES,
        filters=request.args,
        favorite_ids=favorite_ids,
    )


@main_bp.route("/property/<int:property_id>")
def property_detail(property_id):
    prop = Property.query.get_or_404(property_id)

    is_favorited = False
    if current_user.is_authenticated and current_user.is_seeker:
        is_favorited = (
            Favorite.query.filter_by(seeker_id=current_user.id, property_id=prop.id).first()
            is not None
        )

    whatsapp_link = build_whatsapp_link(prop.lister.phone, prop.title)

    return render_template(
        "property_detail.html",
        property=prop,
        is_favorited=is_favorited,
        whatsapp_link=whatsapp_link,
        report_reasons=REPORT_REASONS,
    )


@main_bp.route("/favorite/<int:property_id>", methods=["POST"])
@login_required
def toggle_favorite(property_id):
    if not current_user.is_seeker:
        flash("Only seekers can save properties.", "error")
        return redirect(url_for("main.property_detail", property_id=property_id))

    prop = Property.query.get_or_404(property_id)
    existing = Favorite.query.filter_by(seeker_id=current_user.id, property_id=prop.id).first()

    if existing:
        db.session.delete(existing)
        db.session.commit()
        flash("Removed from favorites.", "success")
    else:
        favorite = Favorite(seeker_id=current_user.id, property_id=prop.id)
        db.session.add(favorite)
        db.session.commit()
        flash("Saved to favorites.", "success")

    next_page = request.form.get("next") or url_for("main.property_detail", property_id=property_id)
    return redirect(next_page)


@main_bp.route("/favorites")
@login_required
def favorites():
    if not current_user.is_seeker:
        abort(403)

    favs = (
        Favorite.query.filter_by(seeker_id=current_user.id)
        .order_by(Favorite.created_at.desc())
        .all()
    )
    return render_template("seeker/favorites.html", favorites=favs)


@main_bp.route("/report/<int:property_id>", methods=["POST"])
@login_required
def report_listing(property_id):
    prop = Property.query.get_or_404(property_id)

    reason = request.form.get("reason", "")
    details = request.form.get("details", "").strip()

    if reason not in REPORT_REASONS:
        flash("Please select a valid reason.", "error")
        return redirect(url_for("main.property_detail", property_id=property_id))

    report = Report(
        property_id=prop.id, reporter_id=current_user.id, reason=reason, details=details or None,
    )
    db.session.add(report)
    db.session.commit()

    flash("Thanks — this listing has been reported to our team.", "success")
    return redirect(url_for("main.property_detail", property_id=property_id))


@main_bp.route("/dashboard")
@login_required
def dashboard():
    if current_user.is_admin:
        return redirect(url_for("admin.dashboard"))
    if current_user.is_lister:
        return redirect(url_for("lister.dashboard"))
    return redirect(url_for("seeker.dashboard"))
