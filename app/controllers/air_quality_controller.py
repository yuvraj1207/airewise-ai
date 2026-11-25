from flask import Blueprint, render_template, request

from app.dto.user_profile_dto import UserProfileDto
from app.services.air_quality_service import get_dashboard
from app.services.chart_service import build_forecast_chart, build_history_chart
from app.services.gemini_service import GeminiError
from app.services.geocoding_service import GeocodingError, find_city
from app.services.indoor_tips_service import get_indoor_tips, standard_indoor_tips
from app.services.open_meteo_service import OpenMeteoError
from app.services.recommendation_service import get_daily_recommendations
from app.services.severity_service import (
    CATEGORY_LIST,
    describe_category,
    pollutant_label,
)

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


def _is_checked(name):
    """Return True if a profile checkbox was ticked."""
    return request.args.get(name) == "on"


@air_quality_bp.route("/air-quality")
def dashboard():
    # Read the form values. Missing fields become empty strings or False.
    form = {
        "city": request.args.get("city", "").strip(),
        "lat": request.args.get("lat", "").strip(),
        "lon": request.args.get("lon", "").strip(),
        "asthma": _is_checked("asthma"),
        "children": _is_checked("children"),
        "cycles": _is_checked("cycles"),
        "outdoor": _is_checked("outdoor"),
    }

    # First visit: no location typed yet, so show the empty form.
    if not (form["city"] or form["lat"] or form["lon"]):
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

    # The personal plan is optional. If Gemini fails, the page still works.
    profile = UserProfileDto(
        display_name="",
        has_asthma=form["asthma"],
        has_children=form["children"],
        cycles_to_work=form["cycles"],
        exercises_outdoors=form["outdoor"],
    )
    recommendations = None
    recommendation_note = None
    try:
        recommendations = get_daily_recommendations(data, profile, place)
    except GeminiError as error:
        # Fallback: the template shows the standard advice for this category instead.
        recommendation_note = str(error)

    # Indoor tips are optional too. The standard tips always appear as a fallback.
    indoor_tips = None
    try:
        indoor_tips = get_indoor_tips(data, place)
    except GeminiError:
        pass

    return render_template(
        "air_quality.html",
        dashboard=data,
        place=place,
        error=None,
        form=form,
        chart=build_history_chart(data.history),
        forecast_chart=build_forecast_chart(data.forecast),
        info=describe_category(data.category),
        pollutant=pollutant_label(data.prominent_pollutant),
        categories=CATEGORY_LIST,
        recommendations=recommendations,
        recommendation_note=recommendation_note,
        indoor_tips=indoor_tips,
        standard_tips=standard_indoor_tips(data),
    )