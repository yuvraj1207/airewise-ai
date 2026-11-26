from collections import defaultdict
from datetime import datetime, timedelta

from sqlalchemy import func

from app.models import AirQualityReading, Location


def list_saved_cities():
    """Return all distinct saved city names ordered alphabetically."""
    rows = Location.query.with_entities(Location.name).distinct().order_by(Location.name.asc()).all()
    return [row[0] for row in rows]


def get_city_daily_aqi_history(city_name, days=7):
    """Return (location, daily_rows) for the last `days` days of saved AQI snapshots.

    Each item in daily_rows is {"date": "25 Nov", "aqi": 120, "readings": 24}.
    """
    clean_name = (city_name or "").strip()
    if not clean_name:
        return None, []

    location = (
        Location.query.filter(func.lower(Location.name) == clean_name.lower())
        .order_by(Location.id.asc())
        .first()
    )
    if location is None:
        return None, []

    cutoff = datetime.now() - timedelta(days=days)
    readings = (
        AirQualityReading.query.filter(
            AirQualityReading.location_id == location.id,
            AirQualityReading.indian_aqi.isnot(None),
            AirQualityReading.observed_at >= cutoff,
        )
        .order_by(AirQualityReading.observed_at.asc())
        .all()
    )

    by_day = defaultdict(list)
    for reading in readings:
        by_day[reading.observed_at.date()].append(reading.indian_aqi)

    daily_rows = []
    for day in sorted(by_day.keys()):
        values = by_day[day]
        daily_rows.append(
            {
                "date": day.strftime("%d %b"),
                "aqi": round(sum(values) / len(values)),
                "readings": len(values),
            }
        )
    return location, daily_rows
