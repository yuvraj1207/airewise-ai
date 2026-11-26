import pytest

from app import create_app
from app.extensions import db
from app.models import User, UserProfile


@pytest.fixture
def auth_client():
    """Create a Flask test client with an in-memory SQLite DB."""
    app = create_app(
        test_config={
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "TESTING": True,
            "SECRET_KEY": "test-secret-key",
        }
    )
    with app.app_context():
        db.create_all()
        with app.test_client() as client:
            yield client, app
        db.session.remove()
        db.drop_all()


def test_home_has_navigation_links(auth_client):
    client, _ = auth_client
    response = client.get("/")
    assert response.status_code == 200
    assert b'href="/air-quality"' in response.data
    assert b'href="/tracker"' in response.data
    assert b'href="/login"' in response.data
    assert b'href="/signup"' in response.data


def test_signup_creates_user_and_profile_and_logs_in(auth_client):
    client, app = auth_client
    response = client.post(
        "/signup",
        data={
            "name": "Asha",
            "email": "Asha@Example.com",
            "password": "secret123",
            "confirm_password": "secret123",
            "asthma": "on",
            "cycles": "on",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Hi, Asha" in response.data
    assert b"Log out" in response.data

    with app.app_context():
        user = User.query.filter_by(email="asha@example.com").first()
        assert user is not None
        assert user.name == "Asha"
        assert user.password_hash != "secret123"
        assert user.has_asthma is True
        assert user.cycles_to_work is True

        profile = UserProfile.query.filter_by(user_id=user.id).first()
        assert profile is not None
        assert profile.display_name == "Asha"


def test_signup_validation_and_duplicate_email(auth_client):
    client, _ = auth_client
    bad_pw = client.post(
        "/signup",
        data={
            "name": "Asha",
            "email": "asha@example.com",
            "password": "secret123",
            "confirm_password": "different",
        },
    )
    assert bad_pw.status_code == 200
    assert b"Passwords do not match" in bad_pw.data

    client.post(
        "/signup",
        data={
            "name": "Asha",
            "email": "asha@example.com",
            "password": "secret123",
            "confirm_password": "secret123",
        },
    )
    client.get("/logout")
    dup = client.post(
        "/signup",
        data={
            "name": "Asha 2",
            "email": "asha@example.com",
            "password": "secret123",
            "confirm_password": "secret123",
        },
    )
    assert dup.status_code == 200
    assert b"An account with this email already exists" in dup.data


def test_login_logout_and_tracker_persistence(auth_client):
    client, _ = auth_client
    client.post(
        "/signup",
        data={
            "name": "Ravi",
            "email": "ravi@example.com",
            "password": "mypassword",
            "confirm_password": "mypassword",
            "outdoor": "on",
        },
    )
    client.get("/logout", follow_redirects=True)

    bad_login = client.post(
        "/login",
        data={"email": "ravi@example.com", "password": "wrongpassword"},
    )
    assert bad_login.status_code == 200
    assert b"Invalid email or password" in bad_login.data

    good_login = client.post(
        "/login",
        data={"email": "ravi@example.com", "password": "mypassword"},
        follow_redirects=True,
    )
    assert good_login.status_code == 200
    assert b"Hi, Ravi" in good_login.data

    tracker_resp = client.get("/tracker")
    assert tracker_resp.status_code == 200
    assert b"Your saved profiles" in tracker_resp.data
    assert b"Ravi" in tracker_resp.data

    aq_resp = client.get("/air-quality")
    assert aq_resp.status_code == 200
    assert b'name="outdoor" value="on" checked' in aq_resp.data
