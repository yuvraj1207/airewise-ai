from app.services.gemini_service import ask_gemini


def _describe_profile(profile):
    """Turn the profile flags into short phrases. The name is left out on purpose."""
    factors = []
    if profile.has_asthma:
        factors.append("has asthma")
    if profile.has_children:
        factors.append("has children at home")
    if profile.cycles_to_work:
        factors.append("cycles to work")
    if profile.exercises_outdoors:
        factors.append("exercises outdoors")
    if not factors:
        return "no asthma, children at home, cycling or outdoor exercise reported"
    return "; ".join(factors)


def _format_hours(hours):
    """Turn a list of ForecastHour objects into readable text."""
    if not hours:
        return "none"
    return "; ".join(
        f"{hour.observed_at.strftime('%a %d %b %H:%M')} (AQI {hour.aqi})" for hour in hours
    )


def build_prompt(dashboard, profile, place):
    """Build the text prompt that is sent to Gemini."""
    return (
        "You are a friendly urban air-quality assistant. Write a short daily plan for one person.\n\n"
        f"Location: {place}\n"
        f"Current AQI: {dashboard.aqi} ({dashboard.category}). "
        f"Main pollutant: {dashboard.prominent_pollutant}.\n"
        f"Cleanest upcoming hours: {_format_hours(dashboard.best_hours)}\n"
        f"Most polluted upcoming hours: {_format_hours(dashboard.worst_hours)}\n"
        f"Person's profile: {_describe_profile(profile)}.\n\n"
        "Give 3 to 4 practical recommendations for today, as short bullet points. "
        "Use plain language and keep the whole answer under 120 words. "
        "Do not diagnose or give medical treatment. If the profile includes asthma, "
        "suggest they follow their usual doctor's plan."
    )


def get_daily_recommendations(dashboard, profile, place):
    """Return Gemini's daily recommendations for this person and location."""
    prompt = build_prompt(dashboard, profile, place)
    return ask_gemini(prompt)