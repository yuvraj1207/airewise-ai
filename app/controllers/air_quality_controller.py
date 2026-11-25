from flask import Blueprint, render_template, request

from app.services.air_quality_service import get_dashboard
from app.services.chart_service import build_history_chart
from app.services.geocoding_service import GeocodingError, find_city
from app.services.open_meteo_service import OpenMeteoError

# A Blueprint groups related routes together. This one holds the dashboard page.
air_quality_bp = Blueprint("air_quality", __name__)


def _parse_coordinate(text, low, high, label):
    """Turn user text into a number inside [low, high]. Raise ValueError with a clear message if not."""
    try:
        value = float(text)
    except ValueError:
        raise ValueError(f"{label} must be a number.")
    if not low <= value <= high:
        raise ValueError(f"{label} must be between {low} and {high}.")
    return value


@air_quality_bp.route("/air-quality")
def dashboard():
    # Read the form values. Missing fields become empty strings.
    form = {
        "city": request.args.get("city", "").strip(),
        "lat": request.args.get("lat", "").strip(),
        "lon": request.args.get("lon", "").strip(),
    }

    # First visit: nothing has been searched yet, so show the empty form.
    if not any(form.values()):
        return render_template("air_quality.html", dashboard=None, place=None, error=None, form=form)

    try:
        if form["city"]:
            # A city name wins if the user typed both a city and coordinates.
            match = find_city(form["city"])
            latitude, longitude = match.latitude, match.longitude
            place = f"{match.name}, {match.country}" if match.country else match.name
        else:
            latitude = _parse_coordinate(form["lat"], -90, 90, "Latitude")
            longitude = _parse_coordinate(form["lon"], -180, 180, "Longitude")
            place = f"{latitude:.2f}, {longitude:.2f}"

        data = get_dashboard(latitude, longitude)
    except (ValueError, GeocodingError, OpenMeteoError) as error:
        # Show the message to the user. Never show a stack trace.
        return render_template("air_quality.html", dashboard=None, place=None, error=str(error), form=form)

    return render_template(
        "air_quality.html",
        dashboard=data,
        place=place,
        error=None,
        form=form,
        chart=build_history_chart(data.history),
    )