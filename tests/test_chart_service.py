from datetime import datetime

from app.dto.air_quality_dto import HourlyAirQuality
from app.services.chart_service import build_history_chart


def make_hour(hour, pm2_5):
    return HourlyAirQuality(
        observed_at=datetime(2026, 11, 25, hour, 0),
        pm2_5=pm2_5, pm10=20.0, no2=None, o3=None, so2=None, co=None,
    )


def test_labels_are_formatted_times():
    chart = build_history_chart([make_hour(10, 40.0), make_hour(11, 42.0)])
    assert chart["labels"] == ["25 Nov 10:00", "25 Nov 11:00"]


def test_missing_values_stay_none():
    chart = build_history_chart([make_hour(10, 40.0), make_hour(11, None)])
    pm25 = next(dataset for dataset in chart["datasets"] if dataset["label"] == "PM2.5")
    assert pm25["data"] == [40.0, None]


def test_chart_has_three_datasets():
    chart = build_history_chart([make_hour(10, 40.0)])
    assert len(chart["datasets"]) == 3