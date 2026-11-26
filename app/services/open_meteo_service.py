from datetime import datetime

import requests

from app.config import Config
from app.dto.air_quality_dto import HourlyAirQuality
from app.services.cache_service import api_cache

# How long to wait for Open-Meteo before giving up (seconds).
TIMEOUT_SECONDS = 10


class OpenMeteoError(Exception):
    """Raised when Open-Meteo cannot give usable air-quality data."""


def _value_at(values, index):
    """Return values[index], or None if the list is missing or too short."""
    if values is None or index >= len(values):
        return None
    return values[index]


def fetch_hourly_air_quality(latitude, longitude, past_days=2, forecast_days=3):
    """Fetch hourly pollutant data for one location and return a list of HourlyAirQuality.

    Results are cached in memory by (latitude, longitude, past_days, forecast_days)
    for Config.AQI_CACHE_TTL_SECONDS.
    """
    cache_key = ("open_meteo_aq", round(float(latitude), 4), round(float(longitude), 4), past_days, forecast_days)
    cached = api_cache.get(cache_key)
    if cached is not None:
        return cached

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone",
        "past_days": past_days,
        "forecast_days": forecast_days,
        "timezone": "auto",
    }

    try:
        response = requests.get(
            Config.OPEN_METEO_AIR_QUALITY_URL,
            params=params,
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError) as error:
        # Keep the technical error out of the message the user sees.
        raise OpenMeteoError(
            "Could not get air-quality data right now. Please try again."
        ) from error

    hourly = data.get("hourly")
    if not hourly or "time" not in hourly:
        raise OpenMeteoError("The air-quality service returned no hourly data.")

    # Open-Meteo sends parallel lists: one list of times, and one list per pollutant.
    # We zip them together into one HourlyAirQuality object per hour.
    readings = []
    for index, time_text in enumerate(hourly["time"]):
        readings.append(
            HourlyAirQuality(
                observed_at=datetime.fromisoformat(time_text),
                pm2_5=_value_at(hourly.get("pm2_5"), index),
                pm10=_value_at(hourly.get("pm10"), index),
                no2=_value_at(hourly.get("nitrogen_dioxide"), index),
                o3=_value_at(hourly.get("ozone"), index),
                so2=_value_at(hourly.get("sulphur_dioxide"), index),
                co=_value_at(hourly.get("carbon_monoxide"), index),
            )
        )
    api_cache.set(cache_key, readings, Config.AQI_CACHE_TTL_SECONDS)
    return readings
