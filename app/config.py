import os

from dotenv import load_dotenv

# Read variables from the local .env file (if it exists).
# The .env file is never committed to Git.
load_dotenv()


class Config:
    """Settings for the app. Values come from environment variables or the .env file."""

    # MySQL connection string, e.g. mysql+pymysql://user:password@localhost:3306/airwise_db
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Google Gemini API key (used from feature 4 onward)
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    # Open-Meteo endpoints (free, no key needed)
    OPEN_METEO_AIR_QUALITY_URL = os.getenv(
        "OPEN_METEO_AIR_QUALITY_URL",
        "https://air-quality-api.open-meteo.com/v1/air-quality",
    )
    OPEN_METEO_WEATHER_URL = os.getenv(
        "OPEN_METEO_WEATHER_URL",
        "https://api.open-meteo.com/v1/forecast",
    )
    # Turns a city name into coordinates (free, no key needed)
    OPEN_METEO_GEOCODING_URL = os.getenv(
        "OPEN_METEO_GEOCODING_URL",
        "https://geocoding-api.open-meteo.com/v1/search",
    )