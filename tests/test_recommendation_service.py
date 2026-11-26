from datetime import datetime
from unittest.mock import patch

from app.dto.air_quality_dto import AirQualityDashboard, ForecastHour, HourlyAirQuality
from app.dto.user_profile_dto import UserProfileDto
from app.services.recommendation_service import build_prompt, get_daily_recommendations


def sample_dashboard():
    hour = HourlyAirQuality(
        observed_at=datetime(2026, 11, 25, 12, 0),
        pm2_5=60.0, pm10=20.0, no2=20.0, o3=20.0, so2=10.0, co=500.0,
    )
    return AirQualityDashboard(
        latitude=28.61, longitude=77.23,
        observed_at=hour.observed_at, latest=hour,
        aqi=100, category="Satisfactory", prominent_pollutant="pm2_5",
        history=[hour],
        best_hours=[ForecastHour(datetime(2026, 11, 26, 6, 0), 45, "Good")],
        worst_hours=[ForecastHour(datetime(2026, 11, 26, 18, 0), 210, "Poor")],
    )


def make_profile(**overrides):
    values = dict(
        display_name="Asha", has_asthma=False, has_children=False,
        cycles_to_work=False, exercises_outdoors=False,
    )
    values.update(overrides)
    return UserProfileDto(**values)


def test_prompt_includes_air_quality_and_profile():
    prompt = build_prompt(sample_dashboard(), make_profile(has_asthma=True), "Delhi, India")
    assert "Current AQI: 100 (Satisfactory)" in prompt
    assert "Delhi, India" in prompt
    assert "has asthma" in prompt


def test_prompt_includes_expanded_health_fields():
    profile = make_profile(
        age_group="senior",
        has_copd=True,
        has_heart_condition=True,
        has_diabetes=True,
        is_pregnant=True,
        is_smoker=True,
        occupation_outdoor=True,
        commute_duration_mins=45,
        health_notes="Dust allergy in winter",
    )
    prompt = build_prompt(sample_dashboard(), profile, "Delhi, India")
    assert "age group: senior" in prompt
    assert "has COPD" in prompt
    assert "has a heart condition" in prompt
    assert "has diabetes" in prompt
    assert "is currently pregnant" in prompt
    assert "is a smoker" in prompt
    assert "works outdoors" in prompt
    assert "daily commute: 45 minutes" in prompt
    assert "Dust allergy in winter" in prompt


def test_prompt_leaves_out_the_name():
    prompt = build_prompt(sample_dashboard(), make_profile(), "Delhi, India")
    assert "Asha" not in prompt


def test_prompt_lists_best_and_worst_hours():
    prompt = build_prompt(sample_dashboard(), make_profile(), "Delhi, India")
    assert "AQI 45" in prompt
    assert "AQI 210" in prompt


def test_recommendations_call_gemini_and_return_its_reply():
    with patch("app.services.recommendation_service.ask_gemini", return_value="- Walk early.") as fake:
        result = get_daily_recommendations(
            sample_dashboard(), make_profile(cycles_to_work=True), "Delhi, India"
        )
    assert result == "- Walk early."
    sent_prompt = fake.call_args[0][0]
    assert "cycles to work" in sent_prompt
