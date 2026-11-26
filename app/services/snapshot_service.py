from datetime import datetime

from app.extensions import db
from app.repositories.air_quality_reading_repository import upsert_readings
from app.repositories.location_repository import get_or_create_location


def save_dashboard_snapshot(name, country, dashboard):
    """Save the dashboard's 24-hour history for its location, then commit to MySQL."""
    location = get_or_create_location(name, country, dashboard.latitude, dashboard.longitude)
    upsert_readings(location, dashboard.history, dashboard.history_aqi, fetched_at=datetime.now())
    db.session.commit()