from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(30), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    # 'seeker', 'lister', or 'admin'
    role = db.Column(db.String(20), nullable=False, default="seeker")

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    is_active_account = db.Column(db.Boolean, default=True, nullable=False)

    properties = db.relationship(
        "Property", backref="lister", lazy="dynamic", cascade="all, delete-orphan",
        foreign_keys="Property.lister_id",
    )
    favorites = db.relationship(
        "Favorite", backref="seeker", lazy="dynamic", cascade="all, delete-orphan",
        foreign_keys="Favorite.seeker_id",
    )
    reports = db.relationship(
        "Report", backref="reporter", lazy="dynamic", cascade="all, delete-orphan",
        foreign_keys="Report.reporter_id",
    )

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    # Flask-Login uses `is_active` — map it to our column so we can call the
    # column something explicit (is_active_account) without clashing with
    # UserMixin's property of the same name.
    @property
    def is_active(self):
        return self.is_active_account

    @property
    def is_seeker(self):
        return self.role == "seeker"

    @property
    def is_lister(self):
        return self.role == "lister"

    @property
    def is_admin(self):
        return self.role == "admin"

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"
