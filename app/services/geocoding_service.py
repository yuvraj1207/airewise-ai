import requests

from app.config import Config
from app.dto.location_dto import LocationMatch

# How long to wait for the geocoding service before giving up (seconds).
TIMEOUT_SECONDS = 10


class GeocodingError(Exception):
    """Raised when a city name cannot be turned into coordinates."""


def find_city(name):
    """Return the best match for a city name as a LocationMatch."""
    if not name or not name.strip():
        raise GeocodingError("Please enter a city name.")

    params = {"name": name.strip(), "count": 1, "language": "en", "format": "json"}

    try:
        response = requests.get(
            Config.OPEN_METEO_GEOCODING_URL,
            params=params,
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError) as error:
        # Keep the technical error out of the message the user sees.
        raise GeocodingError(
            "Could not look up that city right now. Please try again."
        ) from error

    # When nothing matches, Open-Meteo leaves out the "results" list entirely.
    results = data.get("results")
    if not results:
        raise GeocodingError(
            f"No city found called '{name.strip()}'. Try a nearby larger city, or enter coordinates."
        )

    first = results[0]
    try:
        return LocationMatch(
            name=first["name"],
            country=first.get("country", ""),
            latitude=first["latitude"],
            longitude=first["longitude"],
        )
    except (KeyError, TypeError) as error:
        raise GeocodingError("The city lookup returned unexpected data.") from error