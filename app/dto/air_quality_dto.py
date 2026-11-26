from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class HourlyAirQuality:
    """Pollutant concentrations for one hour at one location.

    Values are None when the API did not return them.
    """

    observed_at: datetime
    pm2_5: float | None
    pm10: float | None
    no2: float | None
    o3: float | None
    so2: float | None
    co: float | None


@dataclass
class ForecastHour:
    """The forecast AQI for one future hour."""

    observed_at: datetime
    aqi: int
    category: str


@dataclass
class AirQualityDashboard:
    """Everything the dashboard page needs for one location."""

    latitude: float
    longitude: float
    observed_at: datetime
    latest: HourlyAirQuality
    aqi: int
    category: str
    prominent_pollutant: str
    history: list[HourlyAirQuality]
    forecast: list[ForecastHour] = field(default_factory=list)
    best_hours: list[ForecastHour] = field(default_factory=list)
    worst_hours: list[ForecastHour] = field(default_factory=list)
    # The AQI for each hour in history, in the same order. None if it couldn't be worked out.
    history_aqi: list[int | None] = field(default_factory=list)