from dataclasses import dataclass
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