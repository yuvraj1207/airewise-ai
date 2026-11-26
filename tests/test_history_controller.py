from datetime import datetime, timedelta

import pytest

from app import create_app
from app.extensions import db
from app.models import AirQualityReading, Location


@pytest.fixture
def history_client():
    app = create_app(test_config={"SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", "TESTING": True})
    with app.app_context():
        db.create_all()
        with app.test_client() as client:
            yield client, app
        db.session.remove()
        db.drop_all()


def test_history_page_loads_empty(history_client):
    client, _ = history_client
    resp = client.get("/history")
    assert resp.status_code == 200
    assert b"7-Day AQI History" in resp.data


def test_history_unknown_city_shows_friendly_message(history_client):
    client, _ = history_client
    resp = client.get("/history?city=Atlantis")
    assert resp.status_code == 200
    assert b'No saved history for "Atlantis"' in resp.data


def test_history_shows_daily_averages_for_saved_city(history_client):
    client, app = history_client
    now = datetime.now().replace(minute=0, second=0, microsecond=0)
    with app.app_context():
        loc = Location(name="Delhi", country="India", latitude=28.61, longitude=77.23)
        db.session.add(loc)
        db.session.flush()

        db.session.add_all([
            AirQualityReading(location_id=loc.id, observed_at=now - timedelta(days=1, hours=2), indian_aqi=120),
            AirQualityReading(location_id=loc.id, observed_at=now - timedelta(days=1, hours=1), indian_aqi=140),
            AirQualityReading(location_id=loc.id, observed_at=now - timedelta(hours=1), indian_aqi=90),
        ])
        db.session.commit()

    resp = client.get("/history?city=Delhi")
    assert resp.status_code == 200
    assert b"Delhi, India" in resp.data
    assert b"130" in resp.data  # avg of 120 and 140
    assert b"90" in resp.data
    assert b"sevenDayHistoryChart" in resp.data
