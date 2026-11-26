from dataclasses import dataclass

from app.dto.air_quality_dto import ForecastHour

# Commute windows in 24-hour clock time. The end hour is not included.
WINDOWS = [("Morning", 7, 10), ("Evening", 17, 20)]

# Only look at the next 24 hours of the forecast.
LOOKAHEAD_HOURS = 24


@dataclass
class CommuteAdvice:
    """The best time and travel mode for one commute window."""

    window: str
    best_hour: ForecastHour
    mode: str
    reason: str


def recommend_mode(aqi, has_asthma=False):
    """Return (mode, reason) for a commute at this AQI."""
    if aqi <= 100:
        return "Cycling or walking", "Air quality is satisfactory for outdoor travel."
    if aqi <= 200 and not has_asthma:
        return "Walking or cycling, or a covered bus or metro", "Air is moderate. Choose quieter routes."
    if aqi <= 200:
        return "Covered transport (metro or bus)", "Air is moderate and you have asthma, so limit time outdoors."
    return "Enclosed transport with windows closed", "Air is poor. Avoid cycling and long walks outdoors."


def plan_commute(forecast, has_asthma=False):
    """Pick the cleanest hour in each commute window within the next 24 hours."""
    next_day = forecast[:LOOKAHEAD_HOURS]
    advice = []
    for label, start_hour, end_hour in WINDOWS:
        candidates = [hour for hour in next_day if start_hour <= hour.observed_at.hour < end_hour]
        if not candidates:
            continue
        best = min(candidates, key=lambda hour: hour.aqi)
        mode, reason = recommend_mode(best.aqi, has_asthma)
        advice.append(CommuteAdvice(window=label, best_hour=best, mode=mode, reason=reason))
    return advice