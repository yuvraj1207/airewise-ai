from flask import Blueprint, render_template, request

from app.repositories.history_repository import get_city_daily_aqi_history, list_saved_cities

history_bp = Blueprint("history", __name__)


@history_bp.route("/history")
def city_history():
    """Show 7-day daily average AQI trends for a saved city."""
    city = request.args.get("city", "").strip()
    saved_cities = list_saved_cities()

    location = None
    daily_history = []
    if city:
        location, daily_history = get_city_daily_aqi_history(city, days=7)

    chart_data = {
        "labels": [row["date"] for row in daily_history],
        "aqi": [row["aqi"] for row in daily_history],
    }

    return render_template(
        "history.html",
        city=city,
        location=location,
        daily_history=daily_history,
        chart_data=chart_data,
        saved_cities=saved_cities,
    )
