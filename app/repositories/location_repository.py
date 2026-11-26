from app.extensions import db
from app.models import Location


def get_or_create_location(name, country, latitude, longitude):
    """Return the stored location for these coordinates, creating it if needed."""
    location = Location.query.filter_by(latitude=latitude, longitude=longitude).first()
    if location is None:
        location = Location(name=name, country=country, latitude=latitude, longitude=longitude)
        db.session.add(location)
        # Flush gives the new location an id before the readings are linked to it.
        db.session.flush()
    return location
