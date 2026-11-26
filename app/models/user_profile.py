from datetime import datetime

from app.extensions import db


class UserProfile(db.Model):
    """A named profile, so actions and charts belong to one person."""

    __tablename__ = "user_profile"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True, index=True)
    display_name = db.Column(db.String(60), nullable=False)
    has_asthma = db.Column(db.Boolean, nullable=False, default=False)
    has_children = db.Column(db.Boolean, nullable=False, default=False)
    cycles_to_work = db.Column(db.Boolean, nullable=False, default=False)
    exercises_outdoors = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)