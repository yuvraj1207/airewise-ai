import pytest
from datetime import datetime, timedelta
from collections import namedtuple

from app import create_app
from app.extensions import db
from app.repositories.location_repository import get_or_create_location
from app.repositories.air_quality_reading_repository import upsert_readings
from app.models import Location, AirQualityReading

# Simple hour DTO mimicking what service would pass
Hour = namedtuple('Hour', ['observed_at', 'pm2_5', 'pm10', 'no2', 'o3', 'so2', 'co'])

@pytest.fixture
def app_context():
    # Use in‑memory SQLite for isolation
    app = create_app(test_config={"SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", "TESTING": True})
    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        db.drop_all()

def test_get_or_create_location_is_idempotent(app_context):
    loc1 = get_or_create_location("Test City", "TC", 12.34, 56.78)
    db.session.commit()
    loc1_id = loc1.id
    db.session.expunge_all()
    loc2 = get_or_create_location("Test City", "TC", 12.34, 56.78)
    db.session.commit()
    assert loc1_id == loc2.id
    assert loc1 is not loc2  # different Python objects but same DB row

def test_upsert_readings_no_duplicate_rows(app_context):
    # Prepare a location first
    location = get_or_create_location("Dup City", "DC", 1.23, 4.56)
    db.session.commit()

    # Build two hour entries
    now = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
    hour1 = Hour(observed_at=now - timedelta(hours=1), pm2_5=10, pm10=20, no2=30, o3=40, so2=50, co=60)
    hour2 = Hour(observed_at=now, pm2_5=11, pm10=21, no2=31, o3=41, so2=51, co=61)
    history = [hour1, hour2]
    aqi_vals = [50, 55]
    fetched = datetime.utcnow()

    # First upsert
    upsert_readings(location, history, aqi_vals, fetched)
    db.session.commit()
    first_count = AirQualityReading.query.filter_by(location_id=location.id).count()
    assert first_count == 2

    # Second upsert with same hour data (should update, not add)
    upsert_readings(location, history, aqi_vals, fetched)
    db.session.commit()
    second_count = AirQualityReading.query.filter_by(location_id=location.id).count()
    assert second_count == 2
    # Verify values were updated (they are the same, but we can change them to ensure update works)
    # Change a value and upsert again
    hour1_mod = Hour(observed_at=hour1.observed_at, pm2_5=99, pm10=20, no2=30, o3=40, so2=50, co=60)
    upsert_readings(location, [hour1_mod, hour2], aqi_vals, fetched)
    db.session.commit()
    updated = AirQualityReading.query.filter_by(observed_at=hour1_mod.observed_at, location_id=location.id).first()
    assert updated.pm2_5 == 99
