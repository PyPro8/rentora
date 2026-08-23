from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user

from models.favorite import Favorite

seeker_bp = Blueprint("seeker", __name__, url_prefix="/seeker")


def _require_seeker():
    if not current_user.is_seeker:
        abort(403)


@seeker_bp.route("/dashboard")
@login_required
def dashboard():
    _require_seeker()

    favorites = (
        Favorite.query.filter_by(seeker_id=current_user.id)
        .order_by(Favorite.created_at.desc())
        .limit(6)
        .all()
    )

    return render_template("seeker/dashboard.html", favorites=favorites)
