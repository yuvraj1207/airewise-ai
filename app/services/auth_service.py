from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.models import User, UserProfile
from app.repositories.tracker_repository import add_profile
from app.repositories.user_repository import add_user, get_user_by_email, get_user_by_id
from app.services.geocoding_service import GeocodingError, find_city

MAX_NAME_LENGTH = 60
MAX_EMAIL_LENGTH = 120
MIN_PASSWORD_LENGTH = 6
VALID_AGE_GROUPS = {"", "child", "teen", "adult", "senior"}
MAX_COMMUTE_MINS = 600


def _normalize_email(email):
    """Trim whitespace and lowercase an email address."""
    return (email or "").strip().lower()


def register_user(
    name,
    email,
    password,
    confirm_password=None,
    has_asthma=False,
    has_children=False,
    cycles_to_work=False,
    exercises_outdoors=False,
):
    """Create a new user account and an initial tracker profile, then commit."""
    clean_name = (name or "").strip()
    if not clean_name:
        raise ValueError("Please enter your name.")
    if len(clean_name) > MAX_NAME_LENGTH:
        raise ValueError(f"Please keep your name under {MAX_NAME_LENGTH} characters.")

    clean_email = _normalize_email(email)
    if not clean_email or "@" not in clean_email or "." not in clean_email.split("@")[-1]:
        raise ValueError("Please enter a valid email address.")
    if len(clean_email) > MAX_EMAIL_LENGTH:
        raise ValueError(f"Please keep your email under {MAX_EMAIL_LENGTH} characters.")

    if not password or len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")
    if confirm_password is not None and password != confirm_password:
        raise ValueError("Passwords do not match.")

    if get_user_by_email(clean_email) is not None:
        raise ValueError("An account with this email already exists.")

    user = add_user(
        User(
            name=clean_name,
            email=clean_email,
            password_hash=generate_password_hash(password),
            has_asthma=has_asthma,
            has_children=has_children,
            cycles_to_work=cycles_to_work,
            exercises_outdoors=exercises_outdoors,
        )
    )
    add_profile(
        UserProfile(
            user_id=user.id,
            display_name=clean_name,
            has_asthma=has_asthma,
            has_children=has_children,
            cycles_to_work=cycles_to_work,
            exercises_outdoors=exercises_outdoors,
        )
    )
    db.session.commit()
    return user


def authenticate_user(email, password):
    """Verify email and password, returning the User or raising ValueError."""
    clean_email = _normalize_email(email)
    if not clean_email or not password:
        raise ValueError("Please enter both email and password.")

    user = get_user_by_email(clean_email)
    if user is None or not check_password_hash(user.password_hash, password):
        raise ValueError("Invalid email or password.")
    return user


def update_user_health_profile(user_id, form_data):
    """Update a user's health and lifestyle profile fields and commit."""
    user = get_user_by_id(user_id)
    if user is None:
        raise ValueError("User account not found.")

    age_group = (form_data.get("age_group") or "").strip().lower()
    if age_group not in VALID_AGE_GROUPS:
        raise ValueError("Please choose a valid age group.")

    commute_raw = (form_data.get("commute_duration_mins") or "").strip()
    commute_mins = None
    if commute_raw:
        try:
            commute_mins = int(commute_raw)
        except ValueError as error:
            raise ValueError("Daily commute duration must be a whole number of minutes.") from error
        if commute_mins < 0 or commute_mins > MAX_COMMUTE_MINS:
            raise ValueError(f"Daily commute duration must be between 0 and {MAX_COMMUTE_MINS} minutes.")

    home_city = (form_data.get("home_city") or "").strip()[:100]
    home_lat = user.home_lat
    home_lon = user.home_lon
    if home_city and home_city.lower() != (user.home_city or "").lower():
        try:
            match = find_city(home_city)
            home_city = match.name
            home_lat = match.latitude
            home_lon = match.longitude
        except GeocodingError:
            home_lat = None
            home_lon = None
    elif not home_city:
        home_lat = None
        home_lon = None

    user.age_group = age_group
    user.commute_duration_mins = commute_mins
    user.home_city = home_city
    user.home_lat = home_lat
    user.home_lon = home_lon

    user.has_asthma = bool(form_data.get("has_asthma"))
    user.has_copd = bool(form_data.get("has_copd"))
    user.has_heart_condition = bool(form_data.get("has_heart_condition"))
    user.has_diabetes = bool(form_data.get("has_diabetes"))
    user.is_pregnant = bool(form_data.get("is_pregnant"))
    user.is_smoker = bool(form_data.get("is_smoker"))
    user.has_children = bool(form_data.get("has_children"))
    user.cycles_to_work = bool(form_data.get("cycles_to_work"))
    user.exercises_outdoors = bool(form_data.get("exercises_outdoors"))
    user.occupation_outdoor = bool(form_data.get("occupation_outdoor"))
    user.health_notes = (form_data.get("health_notes") or "").strip()[:1000]

    db.session.commit()
    return user
