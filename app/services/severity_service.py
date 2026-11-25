from dataclasses import dataclass

from app.services.indian_aqi_calculator import CATEGORIES


@dataclass(frozen=True)
class CategoryInfo:
    """Plain-language information about one AQI category."""

    name: str
    aqi_range: str
    meaning: str
    advice: str


CATEGORY_INFO = {
    "Good": CategoryInfo(
        name="Good",
        aqi_range="0–50",
        meaning="Air quality is satisfactory and poses little or no health risk.",
        advice="A good day for outdoor activity, including exercise and cycling.",
    ),
    "Satisfactory": CategoryInfo(
        name="Satisfactory",
        aqi_range="51–100",
        meaning="A small number of sensitive people may feel minor breathing discomfort.",
        advice="Most people can carry on as normal. Sensitive people should watch for symptoms.",
    ),
    "Moderate": CategoryInfo(
        name="Moderate",
        aqi_range="101–200",
        meaning="People with lung or heart disease, children and older adults may feel breathing discomfort.",
        advice="Sensitive groups should cut back on long or strenuous outdoor activity.",
    ),
    "Poor": CategoryInfo(
        name="Poor",
        aqi_range="201–300",
        meaning="Most people may feel breathing discomfort after prolonged exposure.",
        advice="Limit long outdoor exercise. Sensitive people may want a well-fitted mask outdoors.",
    ),
    "Very Poor": CategoryInfo(
        name="Very Poor",
        aqi_range="301–400",
        meaning="Prolonged exposure can cause respiratory illness in many people.",
        advice="Avoid outdoor exercise. Keep windows closed, and use an air purifier if you have one.",
    ),
    "Severe": CategoryInfo(
        name="Severe",
        aqi_range="401–500",
        meaning="Serious health effects are possible even in healthy people, and people with existing illness are at high risk.",
        advice="Stay indoors where possible. People with asthma or heart conditions should follow their doctor's advice.",
    ),
}

# All six categories in order, from Good to Severe, for the scale table.
CATEGORY_LIST = [CATEGORY_INFO[name] for name in CATEGORIES]

# Short explanations of each pollutant, for the page.
POLLUTANT_LABELS = {
    "pm2_5": "PM2.5 (fine particles from traffic, smoke and dust)",
    "pm10": "PM10 (coarser dust particles)",
    "no2": "NO2 (nitrogen dioxide, mainly from vehicles)",
    "so2": "SO2 (sulphur dioxide, mainly from burning fuel)",
    "o3": "O3 (ozone, formed when sunlight acts on pollution)",
    "co": "CO (carbon monoxide, from incomplete burning)",
}


def describe_category(name):
    """Return the CategoryInfo for an AQI category name."""
    if name not in CATEGORY_INFO:
        raise ValueError(f"Unknown AQI category: {name}")
    return CATEGORY_INFO[name]


def pollutant_label(key):
    """Return a readable name for a pollutant key such as 'pm2_5'."""
    return POLLUTANT_LABELS.get(key, key)