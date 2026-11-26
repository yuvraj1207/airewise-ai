from flask import Blueprint, current_app, render_template, request, session
from sqlalchemy.exc import SQLAlchemyError

from app.dto.user_profile_dto import UserProfileDto
from app.repositories.user_repository import get_user_by_id
import app.services.air_quality_service as air_quality_service
import app.services.assistant_service as assistant_service
from app.services.gemini_service import GeminiError
from app.services.open_meteo_service import OpenMeteoError
from app.services.rate_limit_service import rate_limiter

# A Blueprint groups related routes together. This one holds the chat route.
assistant_bp = Blueprint("assistant", __name__)


def _rate_limit_active():
    """Apply rate limiting in production, or in tests when explicitly enabled."""
    return (not current_app.config.get("TESTING")) or bool(
        current_app.config.get("RATE_LIMIT_ENABLED")
    )


@assistant_bp.route("/assistant", methods=["POST"])
def ask():
    question = request.form.get("question", "")
    place = request.form.get("place", "").strip() or "your location"
    lat = request.form.get("lat", "").strip()
    lon = request.form.get("lon", "").strip()

    if _rate_limit_active():
        client_ip = request.remote_addr or "unknown"
        limit = current_app.config.get("RATE_LIMIT_ASSISTANT_PER_MIN", 10)
        if not rate_limiter.is_allowed(f"assistant:{client_ip}", max_requests=limit, window_seconds=60):
            return (
                render_template(
                    "assistant.html",
                    question=question,
                    place=place,
                    lat=lat,
                    lon=lon,
                    answer=None,
                    error="You're sending too many requests — please wait a moment.",
                ),
                429,
            )

    # The chat needs a location from the dashboard. Check it before doing any work.
    try:
        latitude = float(lat)
        longitude = float(lon)
    except ValueError:
        return render_template(
            "assistant.html",
            question=question, place=place, lat=lat, lon=lon,
            answer=None, error="The location is missing. Search for a place first.",
        )

    profile = None
    user_id = session.get("user_id")
    if user_id:
        try:
            user = get_user_by_id(user_id)
            if user:
                profile = UserProfileDto.from_user(user)
        except SQLAlchemyError:
            pass

    try:
        dashboard_data = air_quality_service.get_dashboard(latitude, longitude)
        answer = assistant_service.answer_question(dashboard_data, place, question, profile=profile)
    except (ValueError, OpenMeteoError, GeminiError) as error:
        # Show the message to the user. Never show a stack trace.
        return render_template(
            "assistant.html",
            question=question, place=place, lat=lat, lon=lon,
            answer=None, error=str(error),
        )

    return render_template(
        "assistant.html",
        question=question, place=place, lat=lat, lon=lon,
        answer=answer, error=None,
    )
