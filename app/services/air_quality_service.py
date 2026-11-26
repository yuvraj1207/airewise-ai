from datetime import datetime

from app.dto.air_quality_dto import AirQualityDashboard, ForecastHour
from app.services.indian_aqi_calculator import IndianAqiCalculator
from app.services.open_meteo_service import OpenMeteoError, fetch_hourly_air_quality

# CPCB averaging periods: 24 hours for most pollutants, 8 hours for O3 and CO.
AVERAGING_HOURS = {"pm2_5": 24, "pm10": 24, "no2": 24, "so2": 24, "o3": 8, "co": 8}

# How many past hours to return for the chart and to save.
HISTORY_HOURS = 24

# How many hours ahead to forecast, and how many best and worst hours to pick.
FORECAST_HOURS = 72
ACTIVITY_PICKS = 3

calculator = IndianAqiCalculator()


def _current_index(readings, now):
    """Return the index of the latest reading at or before now, or None."""
    current = None
    for index, reading in enumerate(readings):
        if reading.observed_at <= now:
            current = index
    return current


def _average(readings, index, pollutant, hours):
    """Average one pollutant over the `hours` readings ending at index.

    Missing values are skipped. Returns None if no values are available.
    """
    window = readings[max(0, index - hours + 1): index + 1]
    values = [getattr(reading, pollutant) for reading in window]
    values = [value for value in values if value is not None]
    if not values:
        return None
    return sum(values) / len(values)


def calculate_aqi_at(readings, index):
    """Return the AQI for the hour at `index`, using averages that end at that hour.

    Returns an AqiResult, or None if there is not enough data.
    """
    averages = {
        pollutant: _average(readings, index, pollutant, hours)
        for pollutant, hours in AVERAGING_HOURS.items()
    }
    # The calculator expects carbon monoxide in mg/m³, but Open-Meteo returns µg/m³.
    if averages["co"] is not None:
        averages["co"] = averages["co"] / 1000
    return calculator.calculate(averages)


def build_forecast(readings, index, hours=FORECAST_HOURS):
    """Return one ForecastHour for each hour after `index`, up to `hours` hours ahead."""
    forecast = []
    last_index = min(len(readings) - 1, index + hours)
    for future_index in range(index + 1, last_index + 1):
        result = calculate_aqi_at(readings, future_index)
        if result is None:
            continue
        forecast.append(
            ForecastHour(
                observed_at=readings[future_index].observed_at,
                aqi=result.aqi,
                category=result.category,
            )
        )
    return forecast


def plan_activity(forecast):
    """Return (best_hours, worst_hours): the cleanest and most polluted hours in the forecast."""
    if not forecast:
        return [], []
    by_aqi = sorted(forecast, key=lambda hour: hour.aqi)
    best = by_aqi[:ACTIVITY_PICKS]
    worst = list(reversed(by_aqi[-ACTIVITY_PICKS:]))
    return best, worst


def get_dashboard(latitude, longitude, now=None):
    """Build the dashboard data for one location: current AQI, history, and forecast."""
    now = now or datetime.now()
    readings = fetch_hourly_air_quality(latitude, longitude)

    index = _current_index(readings, now)
    if index is None:
        raise OpenMeteoError("No air-quality data is available for this location right now.")

    result = calculate_aqi_at(readings, index)
    if result is None:
        raise OpenMeteoError("Not enough pollutant data to calculate the AQI.")

    forecast = build_forecast(readings, index)
    best, worst = plan_activity(forecast)

    history_start = max(0, index - HISTORY_HOURS + 1)
    history = readings[history_start: index + 1]

    # The AQI for each history hour, so it can be saved alongside the pollutant values.
    history_aqi = []
    for history_index in range(history_start, index + 1):
        hour_result = calculate_aqi_at(readings, history_index)
        history_aqi.append(hour_result.aqi if hour_result else None)

    return AirQualityDashboard(
        latitude=latitude,
        longitude=longitude,
        observed_at=readings[index].observed_at,
        latest=readings[index],
        aqi=result.aqi,
        category=result.category,
        prominent_pollutant=result.prominent_pollutant,
        history=history,
        forecast=forecast,
        best_hours=best,
        worst_hours=worst,
        history_aqi=history_aqi,
    )