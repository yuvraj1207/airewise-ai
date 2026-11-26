from datetime import date

from app.extensions import db
from app.models import SustainableAction, UserProfile
from app.repositories.tracker_repository import (
    add_action,
    add_profile,
    get_profile,
    list_actions,
    list_profiles_for_user,
)
from app.services.sustainability_service import co2_saved, describe_action

MAX_NAME_LENGTH = 60
MAX_DESCRIPTION_LENGTH = 200


def create_profile(display_name, has_asthma=False, has_children=False,
                   cycles_to_work=False, exercises_outdoors=False, user_id=None):
    """Create and save a named profile."""
    name = (display_name or "").strip()
    if not name:
        raise ValueError("Please enter a name.")
    if len(name) > MAX_NAME_LENGTH:
        raise ValueError(f"Please keep the name under {MAX_NAME_LENGTH} characters.")

    profile = add_profile(UserProfile(
        user_id=user_id,
        display_name=name,
        has_asthma=has_asthma,
        has_children=has_children,
        cycles_to_work=cycles_to_work,
        exercises_outdoors=exercises_outdoors,
    ))
    db.session.commit()
    return profile


def get_user_profiles(user_id):
    """Return all profiles owned by the given user."""
    if not user_id:
        return []
    return list_profiles_for_user(user_id)


def log_action(profile_id, action_type, distance_text, description="", performed_on=None):
    """Save one action for a profile and return it."""
    # Check the input first, so bad input never reaches the database.
    try:
        distance = float(distance_text)
    except (TypeError, ValueError):
        raise ValueError("Distance must be a number in km.")
    amount = co2_saved(action_type, distance)  # raises ValueError with a clear message

    profile = get_profile(profile_id)
    if profile is None:
        raise ValueError("That profile does not exist.")

    action = add_action(SustainableAction(
        user_profile_id=profile.id,
        action_type=action_type,
        description=(description or "").strip()[:MAX_DESCRIPTION_LENGTH] or describe_action(action_type),
        co2_saved_kg=amount,
        performed_on=performed_on or date.today(),
    ))
    db.session.commit()
    return action


def get_profile_with_actions(profile_id):
    """Return (profile, actions) for the tracker page."""
    profile = get_profile(profile_id)
    if profile is None:
        raise ValueError("That profile does not exist.")
    return profile, list_actions(profile_id)


def total_co2(actions):
    """Return the total kg of CO2 saved across these actions."""
    return round(sum(action.co2_saved_kg for action in actions), 3)


def totals_by_type(actions):
    """Return {readable action name: kg saved} for the summary table."""
    totals = {}
    for action in actions:
        label = describe_action(action.action_type)
        totals[label] = totals.get(label, 0) + action.co2_saved_kg
    return {label: round(value, 3) for label, value in totals.items()}


def daily_chart(actions):
    """Return labels and a running total of CO2 saved, one point per day with actions."""
    per_day = {}
    for action in actions:
        per_day[action.performed_on] = per_day.get(action.performed_on, 0) + action.co2_saved_kg

    labels, totals, running = [], [], 0.0
    for day in sorted(per_day):
        running += per_day[day]
        labels.append(day.strftime("%d %b"))
        totals.append(round(running, 3))
    return {"labels": labels, "totals": totals}