from unittest.mock import patch

import pytest

from app import create_app
from app.dto.location_dto import LocationMatch
from app.extensions import db
from app.models import User


@pytest.fixture
def profile_client():
    app = create_app(
        test_config={
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "TESTING": True,
            "SECRET_KEY": "test-secret",
        }
    )
    with app.app_context():
        db.create_all()
        with app.test_client() as client:
            yield client, app
        db.session.remove()
        db.drop_all()


def test_profile_requires_login(profile_client):
    client, _ = profile_client
    resp = client.get("/account/profile", follow_redirects=False)
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_edit_profile_saves_all_health_fields(profile_client):
    client, app = profile_client
    client.post(
        "/signup",
        data={
            "name": "Meera",
            "email": "meera@example.com",
            "password": "password123",
            "confirm_password": "password123",
        },
    )

    match = LocationMatch(name="Bengaluru", country="India", latitude=12.97, longitude=77.59)
    with patch("app.services.auth_service.find_city", return_value=match):
        resp = client.post(
            "/account/profile",
            data={
                "home_city": "Bengaluru",
                "age_group": "adult",
                "commute_duration_mins": "35",
                "has_asthma": "on",
                "has_copd": "on",
                "has_heart_condition": "on",
                "has_diabetes": "on",
                "is_pregnant": "on",
                "is_smoker": "on",
                "has_children": "on",
                "cycles_to_work": "on",
                "exercises_outdoors": "on",
                "occupation_outdoor": "on",
                "health_notes": "Sensitive to morning smog",
            },
            follow_redirects=True,
        )

    assert resp.status_code == 200
    assert b"Your health profile has been updated" in resp.data

    with app.app_context():
        user = User.query.filter_by(email="meera@example.com").first()
        assert user.home_city == "Bengaluru"
        assert user.home_lat == pytest.approx(12.97)
        assert user.home_lon == pytest.approx(77.59)
        assert user.age_group == "adult"
        assert user.commute_duration_mins == 35
        assert user.has_asthma is True
        assert user.has_copd is True
        assert user.has_heart_condition is True
        assert user.has_diabetes is True
        assert user.is_pregnant is True
        assert user.is_smoker is True
        assert user.has_children is True
        assert user.cycles_to_work is True
        assert user.exercises_outdoors is True
        assert user.occupation_outdoor is True
        assert user.health_notes == "Sensitive to morning smog"


def test_edit_profile_rejects_invalid_commute_duration(profile_client):
    client, _ = profile_client
    client.post(
        "/signup",
        data={
            "name": "Meera",
            "email": "meera2@example.com",
            "password": "password123",
            "confirm_password": "password123",
        },
    )
    resp = client.post(
        "/account/profile",
        data={"commute_duration_mins": "abc"},
    )
    assert resp.status_code == 200
    assert b"whole number of minutes" in resp.data


def test_home_page_shows_only_two_feature_cards(profile_client):
    client, _ = profile_client
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.data.count(b"feature-card") == 2
    assert b"Air Quality Dashboard" in resp.data
    assert b"Sustainability Tracker" in resp.data
