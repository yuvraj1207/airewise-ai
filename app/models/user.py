from datetime import datetime

from app.extensions import db


class User(db.Model):
    """Registered user account for login, signup, and personalized health defaults."""

    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)

    # Lifestyle & basic health flags
    has_asthma = db.Column(db.Boolean, nullable=False, default=False)
    has_children = db.Column(db.Boolean, nullable=False, default=False)
    cycles_to_work = db.Column(db.Boolean, nullable=False, default=False)
    exercises_outdoors = db.Column(db.Boolean, nullable=False, default=False)

    # Expanded health & personalisation profile
    age_group = db.Column(db.String(20), nullable=False, default="")
    is_smoker = db.Column(db.Boolean, nullable=False, default=False)
    has_copd = db.Column(db.Boolean, nullable=False, default=False)
    has_heart_condition = db.Column(db.Boolean, nullable=False, default=False)
    has_diabetes = db.Column(db.Boolean, nullable=False, default=False)
    is_pregnant = db.Column(db.Boolean, nullable=False, default=False)
    occupation_outdoor = db.Column(db.Boolean, nullable=False, default=False)
    commute_duration_mins = db.Column(db.Integer, nullable=True)
    home_city = db.Column(db.String(100), nullable=False, default="")
    home_lat = db.Column(db.Float, nullable=True)
    home_lon = db.Column(db.Float, nullable=True)
    health_notes = db.Column(db.Text, nullable=False, default="")

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
