from app.models import AirQualityReading, Location


def test_location_table_name():
    assert Location.__tablename__ == "location"


def test_location_coordinates_are_unique():
    constraint_names = {c.name for c in Location.__table__.constraints}
    assert "uq_location_coordinates" in constraint_names


def test_one_reading_per_location_per_hour():
    constraint_names = {c.name for c in AirQualityReading.__table__.constraints}
    assert "uq_reading_location_hour" in constraint_names