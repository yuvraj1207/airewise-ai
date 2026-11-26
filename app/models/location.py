from datetime import datetime

from app.extensions import db


class Location(db.Model):
    """A place that someone has searched for. Each place is stored once."""

    __tablename__ = "location"
    __table_args__ = (
        db.UniqueConstraint("latitude", "longitude", name="uq_location_coordinates"),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    country = db.Column(db.String(120), nullable=False, default="")
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)