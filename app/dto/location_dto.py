from dataclasses import dataclass


@dataclass
class LocationMatch:
    """A place found by city-name search."""

    name: str
    country: str
    latitude: float
    longitude: float