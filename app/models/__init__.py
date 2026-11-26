# Importing the models here registers their tables with SQLAlchemy.
from app.models.air_quality_reading import AirQualityReading
from app.models.location import Location
from app.models.sustainable_action import SustainableAction
from app.models.user import User
from app.models.user_profile import UserProfile

__all__ = ["AirQualityReading", "Location", "SustainableAction", "User", "UserProfile"]