import pytest

from app.services.indian_aqi_calculator import IndianAqiCalculator

calculator = IndianAqiCalculator()


def test_pm25_good_upper_edge_is_50():
    assert calculator.sub_index("pm2_5", 30) == pytest.approx(50)


def test_pm25_satisfactory_upper_edge_is_100():
    assert calculator.sub_index("pm2_5", 60) == pytest.approx(100)


def test_pm10_poor_upper_edge_is_300():
    assert calculator.sub_index("pm10", 350) == pytest.approx(300)


def test_co_uses_mg_per_m3():
    # 1.0 mg/m³ is the top of the Good band for CO.
    assert calculator.sub_index("co", 1.0) == pytest.approx(50)


def test_overall_aqi_is_the_worst_pollutant():
    result = calculator.calculate({"pm2_5": 60, "pm10": 20})
    assert result.aqi == 100
    assert result.category == "Satisfactory"
    assert result.prominent_pollutant == "pm2_5"


def test_missing_readings_are_ignored():
    result = calculator.calculate({"pm2_5": None, "pm10": 20, "o3": None})
    assert result.aqi == 20
    assert result.prominent_pollutant == "pm10"


def test_all_missing_returns_none():
    assert calculator.calculate({"pm2_5": None, "pm10": None}) is None


def test_severe_reading_is_capped_at_500():
    result = calculator.calculate({"pm2_5": 300})
    assert result.aqi == 500
    assert result.category == "Severe"