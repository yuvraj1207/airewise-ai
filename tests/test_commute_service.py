from datetime import datetime, timedelta

from app.dto.air_quality_dto import ForecastHour
from app.services.commute_service import plan_commute, recommend_mode


def make_day(aqi_by_hour, default=150):
    """A 24-hour forecast starting at midnight, with AQI values set per hour."""
    start = datetime(2026, 11, 26, 0, 0)
    return [
        ForecastHour(start + timedelta(hours=hour), aqi_by_hour.get(hour, default), "Moderate")
        for hour in range(24)
    ]


def test_morning_and_evening_pick_the_cleanest_hour():
    plan = plan_commute(make_day({8: 40, 18: 60}))
    assert plan[0].window == "Morning"
    assert plan[0].best_hour.observed_at.hour == 8
    assert plan[0].mode == "Cycling or walking"
    assert plan[1].best_hour.observed_at.hour == 18


def test_asthma_changes_the_mode_for_moderate_air():
    plan = plan_commute(make_day({}), has_asthma=True)
    assert plan[0].mode.startswith("Covered transport")


def test_poor_air_recommends_enclosed_transport():
    plan = plan_commute(make_day({hour: 250 for hour in range(24)}))
    assert plan[0].mode.startswith("Enclosed")


def test_no_commute_hours_in_the_forecast_gives_no_advice():
    # Only midnight to 5am is available, which is outside both commute windows.
    assert plan_commute(make_day({})[:6]) == []


def test_recommend_mode_thresholds():
    assert recommend_mode(100)[0] == "Cycling or walking"
    assert recommend_mode(101)[0].startswith("Walking or cycling")