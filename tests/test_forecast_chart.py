from datetime import datetime

from app.dto.air_quality_dto import ForecastHour
from app.services.chart_service import build_forecast_chart


def test_forecast_chart_has_labels_and_values():
    forecast = [
        ForecastHour(datetime(2026, 11, 25, 13, 0), 80, "Satisfactory"),
        ForecastHour(datetime(2026, 11, 25, 14, 0), 120, "Moderate"),
    ]
    chart = build_forecast_chart(forecast)
    assert chart["labels"] == ["25 Nov 13:00", "25 Nov 14:00"]
    assert chart["aqi"] == [80, 120]


def test_empty_forecast_gives_empty_chart():
    assert build_forecast_chart([]) == {"labels": [], "aqi": []}