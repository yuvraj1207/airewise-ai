from dataclasses import dataclass


@dataclass
class UserProfileDto:
    """The lifestyle details that shape the recommendations."""

    display_name: str
    has_asthma: bool
    has_children: bool
    cycles_to_work: bool
    exercises_outdoors: bool