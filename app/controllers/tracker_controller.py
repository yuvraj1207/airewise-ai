from datetime import date

from flask import Blueprint, redirect, render_template, request, session, url_for

from app.services.sustainability_service import ACTION_TYPES
import app.services.tracker_service as tracker_service
from app.services.tracker_service import (
    daily_chart,
    get_profile_with_actions,
    total_co2,
    totals_by_type,
)

# A Blueprint groups related routes together. This one holds the action tracker pages.
tracker_bp = Blueprint("tracker", __name__)

# (key, label) pairs for the action dropdown.
ACTION_CHOICES = [(key, label) for key, (label, _) in ACTION_TYPES.items()]


@tracker_bp.route("/tracker")
def index():
    """Show the user's saved profiles (if logged in) and the form to create a profile."""
    user_id = session.get("user_id")
    profiles = tracker_service.get_user_profiles(user_id) if user_id else []
    return render_template("tracker.html", profiles=profiles, error=request.args.get("error"))


@tracker_bp.route("/tracker/profiles", methods=["POST"])
def new_profile():
    """Create a profile from the form, then open its tracker page."""
    user_id = session.get("user_id")
    try:
        profile = tracker_service.create_profile(
            request.form.get("display_name", ""),
            has_asthma=request.form.get("asthma") == "on",
            has_children=request.form.get("children") == "on",
            cycles_to_work=request.form.get("cycles") == "on",
            exercises_outdoors=request.form.get("outdoor") == "on",
            user_id=user_id,
        )
    except ValueError as error:
        profiles = tracker_service.get_user_profiles(user_id) if user_id else []
        return render_template("tracker.html", profiles=profiles, error=str(error))
    return redirect(url_for("tracker.profile_page", profile_id=profile.id))


@tracker_bp.route("/tracker/<int:profile_id>")
def profile_page(profile_id):
    """Show one profile's actions, totals and chart."""
    try:
        profile, actions = get_profile_with_actions(profile_id)
    except ValueError as error:
        return render_template("tracker.html", error=str(error))

    return render_template(
        "tracker_profile.html",
        profile=profile,
        actions=actions,
        total=total_co2(actions),
        by_type=totals_by_type(actions),
        chart=daily_chart(actions),
        action_choices=ACTION_CHOICES,
        error=request.args.get("error"),
    )


@tracker_bp.route("/tracker/<int:profile_id>/actions", methods=["POST"])
def add_action(profile_id):
    """Log an action, then return to the profile page."""
    try:
        tracker_service.log_action(
            profile_id,
            request.form.get("action_type", ""),
            request.form.get("distance", ""),
            request.form.get("description", ""),
            performed_on=date.today(),
        )
    except ValueError as error:
        return redirect(url_for("tracker.profile_page", profile_id=profile_id, error=str(error)))
    return redirect(url_for("tracker.profile_page", profile_id=profile_id))