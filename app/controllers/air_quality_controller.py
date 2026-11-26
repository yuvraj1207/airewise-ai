from flask import Blueprint, current_app, render_template, request, session
from sqlalchemy.exc import SQLAlchemyError

from app.dto.user_profile_dto import UserProfileDto
from app.repositories.user_repository import get_user_by_id
from app.services import snapshot_service
from app.services.air_quality_service import get_dashboard
from app.services.chart_service import build_forecast_chart, build_history_chart
from app.services.commute_service import plan_commute
from app.services.gemini_service import GeminiError
from app.services.geocoding_service import GeocodingError, find_city
from app.services.indoor_tips_service import get_indoor_tips, standard_indoor_tips
from app.services.open_meteo_service import OpenMeteoError
from app.services.rate_limit_service import rate_limiter
from app.services.recommendation_service import get_daily_recommendations
from app.services.severity_service import (
    CATEGORY_LIST,
    describe_category,
    pollutant_label,
)

# A Blueprint groups related routes together. This one holds the dashboard page.
air_quality_bp = Blueprint("air_quality", __name__)


def _is_checked(name):
    """Return True if a profile checkbox was ticked."""
    return request.args.get(name) == "on"


def _rate_limit_active():
    """Apply rate limiting in production, or in tests when explicitly enabled."""
    return (not current_app.config.get("TESTING")) or bool(
        current_app.config.get("RATE_LIMIT_ENABLED")
    )


def _load_logged_in_user():
    """Return the logged-in User ORM object, or None."""
    user_id = session.get("user_id")
    if not user_id:
        return None
    try:
        return get_user_by_id(user_id)
    except SQLAlchemyError:
        return None


@air_quality_bp.route("/air-quality")
def dashboard():
    # Read the form values. Missing fields become empty strings or False.
    form = {
        "city": request.args.get("city", "").strip(),
        "asthma": _is_checked("asthma"),
        "children": _is_checked("children"),
        "cycles": _is_checked("cycles"),
        "outdoor": _is_checked("outdoor"),
    }

    user = _load_logged_in_user()

    # First visit: no city typed yet, so show the empty form (pre-filling lifestyle if logged in).
    if not form["city"]:
        if user and not request.args:
            form["asthma"] = user.has_asthma
            form["children"] = user.has_children
            form["cycles"] = user.cycles_to_work
            form["outdoor"] = user.exercises_outdoors
            if user.home_city:
                form["city"] = user.home_city
        error_msg = "Please enter a city name." if request.args else None
        return render_template("air_quality.html", dashboard=None, place=None, error=error_msg, form=form)

    if _rate_limit_active():
        client_ip = request.remote_addr or "unknown"
        limit = current_app.config.get("RATE_LIMIT_DASHBOARD_PER_MIN", 20)
        if not rate_limiter.is_allowed(f"dashboard:{client_ip}", max_requests=limit, window_seconds=60):
            return (
                render_template(
                    "air_quality.html",
                    dashboard=None,
                    place=None,
                    error="You're sending too many requests — please wait a moment.",
                    form=form,
                ),
                429,
            )

    try:
        match = find_city(form["city"])
        latitude, longitude = match.latitude, match.longitude
        place = f"{match.name}, {match.country}" if match.country else match.name
        location_name, country = match.name, match.country
        data = get_dashboard(latitude, longitude)
    except (ValueError, GeocodingError, OpenMeteoError) as error:
        # Show the message to the user. Never show a stack trace.
        return render_template("air_quality.html", dashboard=None, place=None, error=str(error), form=form)

    # Save the 24-hour snapshot. If the database is unavailable, the page still works.
    try:
        snapshot_service.save_dashboard_snapshot(location_name, country, data)
    except SQLAlchemyError:
        current_app.logger.exception("Could not save the air-quality snapshot.")

    # Build rich profile from logged-in user (if any), with form checkboxes applied.
    if user:
        profile = UserProfileDto.from_user(user)
        profile.has_asthma = form["asthma"]
        profile.has_children = form["children"]
        profile.cycles_to_work = form["cycles"]
        profile.exercises_outdoors = form["outdoor"]
    else:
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
        indoor_tips = get_indoor_tips(data, place, profile=profile)
    except GeminiError:
        pass

    return render_template(
        "air_quality.html",
        dashboard=data,
        place=place,
        location_name=location_name,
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
        commute=plan_commute(data.forecast, has_asthma=form["asthma"]),
    )
