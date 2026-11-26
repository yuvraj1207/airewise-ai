from app.services.gemini_service import ask_gemini
from app.services.recommendation_service import describe_profile


def _format_best_hour(dashboard):
    """Return the cleanest upcoming hour as text, or None if there is no forecast."""
    if not dashboard.best_hours:
        return None
    hour = dashboard.best_hours[0]
    return f"{hour.observed_at.strftime('%a %d %b, %H:%M')} (AQI {hour.aqi})"


def build_indoor_prompt(dashboard, place, profile=None):
    """Build the prompt for indoor air tips, grounded in the current outdoor data and profile."""
    best = _format_best_hour(dashboard) or "not available"
    profile_line = f"Person's profile: {describe_profile(profile)}.\n" if profile else ""
    return (
        "You are a friendly indoor air-quality assistant. Give affordable, practical tips "
        "for keeping indoor air healthy.\n\n"
        f"Location: {place}\n"
        f"Current outdoor AQI: {dashboard.aqi} ({dashboard.category}). "
        f"Main pollutant: {dashboard.prominent_pollutant}.\n"
        f"Cleanest upcoming outdoor hour, good for ventilation: {best}\n"
        f"{profile_line}\n"
        "Give 4 short bullet points covering when to open windows, ventilation timing, "
        "cooking fumes, and low-cost options such as plants or filters. "
        "Keep the answer under 120 words, in plain language."
    )


def get_indoor_tips(dashboard, place, profile=None):
    """Return Gemini's indoor air tips for this location."""
    return ask_gemini(build_indoor_prompt(dashboard, place, profile=profile))


# Standard tips used when Gemini is unavailable. These don't depend on the AI.
STANDARD_INDOOR_TIPS = [
    "Keep windows closed when outdoor air is poor, and open them when it's cleaner.",
    "Run the kitchen exhaust fan while cooking, or open a window.",
    "Avoid smoking, incense and candles indoors, as they add fine particles.",
    "Vacuum with a HEPA filter if you have one, and clean air filters regularly.",
]


def standard_indoor_tips(dashboard):
    """Return fallback tips. The cleanest upcoming hour is added first when it is known."""
    tips = list(STANDARD_INDOOR_TIPS)
    best = _format_best_hour(dashboard)
    if best:
        tips.insert(0, f"Plan to air out your home around {best}, when outdoor air is cleanest.")
    return tips
