from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, current_app
from flask_login import login_required, current_user

from extensions import db
from models.property import Property, PropertyImage, PropertyVideo, PROPERTY_TYPES
from utils.storage import save_image, save_video, delete_file, is_allowed_image, is_allowed_video

lister_bp = Blueprint("lister", __name__, url_prefix="/lister")


def _require_lister():
    if not current_user.is_lister:
        abort(403)


def _own_property_or_404(property_id):
    prop = Property.query.get_or_404(property_id)
    if prop.lister_id != current_user.id:
        abort(403)
    return prop


@lister_bp.route("/dashboard")
@login_required
def dashboard():
    _require_lister()

    listings = (
        Property.query.filter_by(lister_id=current_user.id)
        .order_by(Property.created_at.desc())
        .all()
    )
    total = len(listings)
    available = sum(1 for p in listings if p.status == "Available")
    rented = sum(1 for p in listings if p.status == "Rented")

    return render_template(
        "lister/dashboard.html",
        listings=listings, total=total, available=available, rented=rented,
    )


def _validate_property_form(form):
    errors = []
    title = form.get("title", "").strip()
    description = form.get("description", "").strip()
    property_type = form.get("property_type", "")
    location = form.get("location", "").strip()
    price = form.get("price", "").strip()
    bedrooms = form.get("bedrooms", "").strip()
    bathrooms = form.get("bathrooms", "").strip()

    if not title:
        errors.append("Title is required.")
    if not description:
        errors.append("Description is required.")
    if property_type not in PROPERTY_TYPES:
        errors.append("Please select a valid property type.")
    if not location:
        errors.append("Location is required.")

    try:
        price_val = float(price)
        if price_val <= 0:
            errors.append("Price must be a positive number.")
    except ValueError:
        errors.append("Price must be a valid number.")
        price_val = None

    try:
        bedrooms_val = int(bedrooms)
        if bedrooms_val < 0:
            errors.append("Bedrooms cannot be negative.")
    except ValueError:
        errors.append("Bedrooms must be a valid number.")
        bedrooms_val = None

    try:
        bathrooms_val = int(bathrooms)
        if bathrooms_val < 0:
            errors.append("Bathrooms cannot be negative.")
    except ValueError:
        errors.append("Bathrooms must be a valid number.")
        bathrooms_val = None

    cleaned = {
        "title": title,
        "description": description,
        "property_type": property_type,
        "location": location,
        "price": price_val,
        "bedrooms": bedrooms_val,
        "bathrooms": bathrooms_val,
    }
    return errors, cleaned


@lister_bp.route("/add-property", methods=["GET", "POST"])
@login_required
def add_property():
    _require_lister()

    if request.method == "POST":
        errors, cleaned = _validate_property_form(request.form)

        images = [f for f in request.files.getlist("images") if f and f.filename]
        video = request.files.get("video")

        if not images:
            errors.append("At least one image is required.")
        else:
            if len(images) > current_app.config["MAX_IMAGES_PER_PROPERTY"]:
                errors.append(f"You can upload at most {current_app.config['MAX_IMAGES_PER_PROPERTY']} images.")
            for img in images:
                if not is_allowed_image(img.filename):
                    errors.append(f"'{img.filename}' is not a supported image type (jpg, jpeg, png, webp).")

        if video and video.filename and not is_allowed_video(video.filename):
            errors.append(f"'{video.filename}' is not a supported video type (mp4, webm).")

        if errors:
            for e in errors:
                flash(e, "error")
            return render_template(
                "lister/add_property.html", property_types=PROPERTY_TYPES, form_data=request.form,
            )

        prop = Property(
            lister_id=current_user.id,
            title=cleaned["title"],
            description=cleaned["description"],
            property_type=cleaned["property_type"],
            location=cleaned["location"],
            price=cleaned["price"],
            bedrooms=cleaned["bedrooms"],
            bathrooms=cleaned["bathrooms"],
            status="Available",
        )
        db.session.add(prop)
        db.session.flush()  # get prop.id before commit

        for img in images:
            url = save_image(img)
            db.session.add(PropertyImage(property_id=prop.id, image_url=url))

        if video and video.filename:
            url = save_video(video)
            db.session.add(PropertyVideo(property_id=prop.id, video_url=url))

        db.session.commit()
        flash("Property listed successfully!", "success")
        return redirect(url_for("lister.dashboard"))

    return render_template("lister/add_property.html", property_types=PROPERTY_TYPES, form_data={})


@lister_bp.route("/edit-property/<int:property_id>", methods=["GET", "POST"])
@login_required
def edit_property(property_id):
    _require_lister()
    prop = _own_property_or_404(property_id)

    if request.method == "POST":
        errors, cleaned = _validate_property_form(request.form)

        new_images = [f for f in request.files.getlist("images") if f and f.filename]
        video = request.files.get("video")
        remove_image_ids = set(request.form.getlist("remove_images"))

        remaining_after_removal = len(prop.images) - len(remove_image_ids)
        if remaining_after_removal + len(new_images) < 1:
            errors.append("A property must have at least one image.")

        for img in new_images:
            if not is_allowed_image(img.filename):
                errors.append(f"'{img.filename}' is not a supported image type (jpg, jpeg, png, webp).")

        if video and video.filename and not is_allowed_video(video.filename):
            errors.append(f"'{video.filename}' is not a supported video type (mp4, webm).")

        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("lister/edit_property.html", property=prop, property_types=PROPERTY_TYPES)

        prop.title = cleaned["title"]
        prop.description = cleaned["description"]
        prop.property_type = cleaned["property_type"]
        prop.location = cleaned["location"]
        prop.price = cleaned["price"]
        prop.bedrooms = cleaned["bedrooms"]
        prop.bathrooms = cleaned["bathrooms"]

        for image in list(prop.images):
            if str(image.id) in remove_image_ids:
                delete_file(image.image_url)
                db.session.delete(image)

        for img in new_images:
            url = save_image(img)
            db.session.add(PropertyImage(property_id=prop.id, image_url=url))

        if video and video.filename:
            for old_video in list(prop.videos):
                delete_file(old_video.video_url)
                db.session.delete(old_video)
            url = save_video(video)
            db.session.add(PropertyVideo(property_id=prop.id, video_url=url))

        db.session.commit()
        flash("Property updated successfully.", "success")
        return redirect(url_for("lister.dashboard"))

    return render_template("lister/edit_property.html", property=prop, property_types=PROPERTY_TYPES)


@lister_bp.route("/delete-property/<int:property_id>", methods=["POST"])
@login_required
def delete_property(property_id):
    _require_lister()
    prop = _own_property_or_404(property_id)

    for image in prop.images:
        delete_file(image.image_url)
    for video in prop.videos:
        delete_file(video.video_url)

    db.session.delete(prop)
    db.session.commit()
    flash("Property deleted.", "success")
    return redirect(url_for("lister.dashboard"))


@lister_bp.route("/toggle-status/<int:property_id>", methods=["POST"])
@login_required
def toggle_status(property_id):
    _require_lister()
    prop = _own_property_or_404(property_id)

    prop.status = "Rented" if prop.status == "Available" else "Available"
    db.session.commit()
    flash(f"Marked as {prop.status}.", "success")
    return redirect(url_for("lister.dashboard"))


@lister_bp.route("/property/<int:property_id>")
@login_required
def view_property(property_id):
    _require_lister()
    prop = _own_property_or_404(property_id)
    return redirect(url_for("main.property_detail", property_id=prop.id))
