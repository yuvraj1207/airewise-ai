from datetime import date
from unittest.mock import patch

import pytest

from app import create_app
from app.models import SustainableAction, UserProfile

GET_PROFILE = "app.controllers.tracker_controller.get_profile_with_actions"


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_index_shows_the_create_form(client):
    response = client.get("/tracker")
    assert response.status_code == 200
    assert b"Create profile" in response.data


def test_blank_name_shows_a_message(client):
    response = client.post("/tracker/profiles", data={"display_name": "   "})
    assert b"Please enter a name" in response.data


def test_bad_distance_goes_back_with_an_error(client):
    response = client.post("/tracker/1/actions", data={"action_type": "cycled", "distance": "far"})
    assert response.status_code == 302
    assert "error=" in response.headers["Location"]


def test_unknown_profile_shows_a_message(client):
    with patch(GET_PROFILE, side_effect=ValueError("That profile does not exist.")):
        response = client.get("/tracker/99999")
    assert b"That profile does not exist" in response.data


def test_profile_page_shows_totals_and_history(client):
    profile = UserProfile(id=1, display_name="Asha", has_asthma=False, has_children=False,
                          cycles_to_work=True, exercises_outdoors=False)
    actions = [SustainableAction(action_type="cycled", description="Cycled instead of driving",
                                 co2_saved_kg=1.87, performed_on=date(2026, 11, 24))]
    with patch(GET_PROFILE, return_value=(profile, actions)):
        response = client.get("/tracker/1")
    assert response.status_code == 200
    assert b"Asha" in response.data
    assert b"1.87" in response.data
    assert b"Cycled instead of driving" in response.data