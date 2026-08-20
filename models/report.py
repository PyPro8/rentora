from datetime import datetime, timezone

from extensions import db

REPORT_REASONS = [
    "Fake property",
    "Wrong information",
    "Incorrect price",
    "Already rented",
    "Suspicious listing",
    "Other",
]

REPORT_STATUSES = ["Open", "Reviewed", "Dismissed"]


class Report(db.Model):
    __tablename__ = "reports"

    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey("properties.id"), nullable=False, index=True)
    reporter_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    reason = db.Column(db.String(50), nullable=False)
    details = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    status = db.Column(db.String(20), nullable=False, default="Open")
