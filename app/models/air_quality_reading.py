from datetime import datetime

from app.extensions import db


class AirQualityReading(db.Model):
    """One hour of air-quality data for one location. Each hour is stored once per location."""

    __tablename__ = "air_quality_reading"
    __table_args__ = (
        db.UniqueConstraint("location_id", "observed_at", name="uq_reading_location_hour"),
    )

    id = db.Column(db.Integer, primary_key=True)
    location_id = db.Column(db.Integer, db.ForeignKey("location.id"), nullable=False)
    observed_at = db.Column(db.DateTime, nullable=False)
    pm2_5 = db.Column(db.Float)
    pm10 = db.Column(db.Float)
    no2 = db.Column(db.Float)
    o3 = db.Column(db.Float)
    so2 = db.Column(db.Float)
    co = db.Column(db.Float)
    indian_aqi = db.Column(db.Integer)
    fetched_at = db.Column(db.DateTime, nullable=False, default=datetime.now)