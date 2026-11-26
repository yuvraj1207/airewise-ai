from dataclasses import dataclass
from typing import Optional


@dataclass
class UserProfileDto:
    """The health and lifestyle details that shape the AI recommendations."""

    display_name: str
    has_asthma: bool = False
    has_children: bool = False
    cycles_to_work: bool = False
    exercises_outdoors: bool = False
    age_group: str = ""
    is_smoker: bool = False
    has_copd: bool = False
    has_heart_condition: bool = False
    has_diabetes: bool = False
    is_pregnant: bool = False
    occupation_outdoor: bool = False
    commute_duration_mins: Optional[int] = None
    home_city: str = ""
    health_notes: str = ""

    @classmethod
    def from_user(cls, user):
        """Build a UserProfileDto from a User ORM instance."""
        return cls(
            display_name="",
            has_asthma=bool(user.has_asthma),
            has_children=bool(user.has_children),
            cycles_to_work=bool(user.cycles_to_work),
            exercises_outdoors=bool(user.exercises_outdoors),
            age_group=user.age_group or "",
            is_smoker=bool(user.is_smoker),
            has_copd=bool(user.has_copd),
            has_heart_condition=bool(user.has_heart_condition),
            has_diabetes=bool(user.has_diabetes),
            is_pregnant=bool(user.is_pregnant),
            occupation_outdoor=bool(user.occupation_outdoor),
            commute_duration_mins=user.commute_duration_mins,
            home_city=user.home_city or "",
            health_notes=user.health_notes or "",
        )
