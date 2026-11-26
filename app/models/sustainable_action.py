from datetime import date

from app.extensions import db


class SustainableAction(db.Model):
    """One green action logged by a profile, such as cycling instead of driving."""

    __tablename__ = "sustainable_action"

    id = db.Column(db.Integer, primary_key=True)
    user_profile_id = db.Column(db.Integer, db.ForeignKey("user_profile.id"), nullable=False)
    action_type = db.Column(db.String(40), nullable=False)
    description = db.Column(db.String(200), nullable=False, default="")
    co2_saved_kg = db.Column(db.Float, nullable=False)
    performed_on = db.Column(db.Date, nullable=False, default=date.today)