from app.extensions import db
from app.models import AirQualityReading


def upsert_readings(location, history, history_aqi, fetched_at):
    """Save each hour for this location. Hours already stored are updated, not duplicated."""
    for hour, aqi in zip(history, history_aqi):
        reading = AirQualityReading.query.filter_by(
            location_id=location.id,
            observed_at=hour.observed_at,
        ).first()
        if reading is None:
            reading = AirQualityReading(location_id=location.id, observed_at=hour.observed_at)
            db.session.add(reading)

        reading.pm2_5 = hour.pm2_5
        reading.pm10 = hour.pm10
        reading.no2 = hour.no2
        reading.o3 = hour.o3
        reading.so2 = hour.so2
        reading.co = hour.co
        reading.indian_aqi = aqi
        reading.fetched_at = fetched_at