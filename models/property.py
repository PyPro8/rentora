from datetime import datetime, timezone

from extensions import db

PROPERTY_TYPES = [
    "Apartment",
    "Flat",
    "Self-contained",
    "Duplex",
    "Bungalow",
    "House",
    "Room",
    "Studio",
    "Shop",
    "Office",
    "Other",
]

PROPERTY_STATUSES = ["Available", "Rented"]


class Property(db.Model):
    __tablename__ = "properties"

    id = db.Column(db.Integer, primary_key=True)
    lister_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)

    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    property_type = db.Column(db.String(40), nullable=False)
    location = db.Column(db.String(150), nullable=False, index=True)
    price = db.Column(db.Float, nullable=False)
    bedrooms = db.Column(db.Integer, nullable=False, default=0)
    bathrooms = db.Column(db.Integer, nullable=False, default=0)

    status = db.Column(db.String(20), nullable=False, default="Available")

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    images = db.relationship(
        "PropertyImage", backref="property", lazy="joined", cascade="all, delete-orphan",
        order_by="PropertyImage.id",
    )
    videos = db.relationship(
        "PropertyVideo", backref="property", lazy="joined", cascade="all, delete-orphan",
    )
    favorited_by = db.relationship(
        "Favorite", backref="property", lazy="dynamic", cascade="all, delete-orphan",
    )
    reports = db.relationship(
        "Report", backref="property", lazy="dynamic", cascade="all, delete-orphan",
    )

    @property
    def main_image(self):
        return self.images[0].image_url if self.images else None

    @property
    def is_available(self):
        return self.status == "Available"

    def __repr__(self):
        return f"<Property {self.id} {self.title}>"


class PropertyImage(db.Model):
    __tablename__ = "property_images"

    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey("properties.id"), nullable=False, index=True)
    image_url = db.Column(db.String(300), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class PropertyVideo(db.Model):
    __tablename__ = "property_videos"

    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey("properties.id"), nullable=False, index=True)
    video_url = db.Column(db.String(300), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
