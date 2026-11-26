from app.services.gemini_service import ask_gemini
from app.services.recommendation_service import describe_profile

# Long questions are cut short, which keeps prompts small and cheap.
MAX_QUESTION_LENGTH = 300


def validate_question(question):
    """Return the cleaned question, or raise ValueError with a message the user can read."""
    text = (question or "").strip()
    if not text:
        raise ValueError("Please type a question.")
    if len(text) > MAX_QUESTION_LENGTH:
        raise ValueError(f"Please keep questions under {MAX_QUESTION_LENGTH} characters.")
    return text


def _format_hour(hour):
    """Turn a ForecastHour into readable text."""
    return f"{hour.observed_at.strftime('%a %d %b, %H:%M')} (AQI {hour.aqi})"


def build_assistant_prompt(dashboard, place, question, profile=None):
    """Build the prompt that gives Gemini the current data, profile, and the user's question."""
    best = _format_hour(dashboard.best_hours[0]) if dashboard.best_hours else "not available"
    worst = _format_hour(dashboard.worst_hours[0]) if dashboard.worst_hours else "not available"
    profile_line = f"Person's profile: {describe_profile(profile)}.\n" if profile else ""
    return (
        "You are AirWise, a friendly assistant that answers questions about air quality. "
        "Use only the data below. If the answer is not in the data, say you don't know. "
        "Keep the answer under 120 words, in plain language. Do not give medical treatment.\n\n"
        f"Location: {place}\n"
        f"Current AQI: {dashboard.aqi} ({dashboard.category}). "
        f"Main pollutant: {dashboard.prominent_pollutant}.\n"
        f"Cleanest upcoming hour: {best}\n"
        f"Most polluted upcoming hour: {worst}\n"
        f"{profile_line}\n"
        f"Question: {question}"
    )


def answer_question(dashboard, place, question, profile=None):
    """Return Gemini's answer to a question about this location's current air quality."""
    text = validate_question(question)
    return ask_gemini(build_assistant_prompt(dashboard, place, text, profile=profile))
