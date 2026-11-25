import pytest

from app.services.indian_aqi_calculator import CATEGORIES
from app.services.severity_service import CATEGORY_INFO, describe_category, pollutant_label


def test_every_category_has_information():
    for name in CATEGORIES:
        assert name in CATEGORY_INFO


def test_describe_category_returns_the_range():
    assert describe_category("Poor").aqi_range == "201–300"


def test_unknown_category_raises_value_error():
    with pytest.raises(ValueError, match="Unknown AQI category"):
        describe_category("Dangerous")


def test_pollutant_label_is_readable():
    assert "PM2.5" in pollutant_label("pm2_5")