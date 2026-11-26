from datetime import date

import pytest

from app.models import SustainableAction
from app.services.tracker_service import (
    create_profile,
    daily_chart,
    log_action,
    total_co2,
    totals_by_type,
)


def make_action(action_type, co2, day):
    return SustainableAction(action_type=action_type, co2_saved_kg=co2, performed_on=day)


def test_blank_name_is_rejected():
    with pytest.raises(ValueError, match="Please enter a name"):
        create_profile("   ")


def test_non_number_distance_is_rejected():
    with pytest.raises(ValueError, match="must be a number"):
        log_action(1, "cycled", "far")


def test_unknown_action_is_rejected():
    with pytest.raises(ValueError, match="Unknown action type"):
        log_action(1, "flew", "10")


def test_totals_by_type_adds_up_each_action_type():
    actions = [make_action("cycled", 1.5, date(2026, 11, 24)), make_action("cycled", 2.0, date(2026, 11, 25))]
    assert totals_by_type(actions) == {"Cycled instead of driving": 3.5}


def test_daily_chart_gives_a_running_total():
    actions = [make_action("cycled", 1.0, date(2026, 11, 24)), make_action("bus", 2.0, date(2026, 11, 25))]
    chart = daily_chart(actions)
    assert chart["labels"] == ["24 Nov", "25 Nov"]
    assert chart["totals"] == [1.0, 3.0]


def test_total_co2_adds_all_actions():
    actions = [make_action("cycled", 1.25, date(2026, 11, 24)), make_action("rail", 0.5, date(2026, 11, 24))]
    assert total_co2(actions) == 1.75