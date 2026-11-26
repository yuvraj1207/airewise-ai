import pytest

from app.models import SustainableAction, UserProfile
from app.services.sustainability_service import ACTION_TYPES, co2_saved, describe_action


def test_cycling_10km_saves_the_full_car_figure():
    assert co2_saved("cycled", 10) == pytest.approx(1.67, abs=0.001)


def test_bus_10km_saves_the_difference_from_driving():
    assert co2_saved("bus", 10) == pytest.approx(0.85, abs=0.001)


def test_rail_10km_saves_the_difference_from_driving():
    assert co2_saved("rail", 10) == pytest.approx(1.39, abs=0.001)


def test_zero_distance_is_rejected():
    with pytest.raises(ValueError, match="more than 0 km"):
        co2_saved("cycled", 0)


def test_unknown_action_is_rejected():
    with pytest.raises(ValueError, match="Unknown action type"):
        describe_action("flew")


def test_very_long_distance_is_rejected():
    with pytest.raises(ValueError, match="too large"):
        co2_saved("cycled", 501)


def test_every_action_saves_some_co2():
    assert all(saving > 0 for _, saving in ACTION_TYPES.values())


def test_tables_are_named_correctly():
    assert UserProfile.__tablename__ == "user_profile"
    assert SustainableAction.__tablename__ == "sustainable_action"
