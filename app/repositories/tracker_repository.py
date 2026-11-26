from app.extensions import db
from app.models import SustainableAction, UserProfile


def add_profile(profile):
    """Stage a new profile. The service commits it."""
    db.session.add(profile)
    # flush gives the profile an id straight away.
    db.session.flush()
    return profile


def get_profile(profile_id):
    """Return the profile with this id, or None."""
    return db.session.get(UserProfile, profile_id)


def list_profiles_for_user(user_id):
    """Return all profiles belonging to a user, newest first."""
    return (
        UserProfile.query.filter_by(user_id=user_id)
        .order_by(UserProfile.created_at.desc())
        .all()
    )


def add_action(action):
    """Stage a new action. The service commits it."""
    db.session.add(action)
    return action


def list_actions(profile_id):
    """Return all actions for a profile, oldest first."""
    return (
        SustainableAction.query.filter_by(user_profile_id=profile_id)
        .order_by(SustainableAction.performed_on)
        .all()
    )