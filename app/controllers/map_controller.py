from concurrent.futures import ThreadPoolExecutor, as_completed

from flask import Blueprint, jsonify, render_template

from app.config import Config
from app.services.air_quality_service import get_dashboard
from app.services.cache_service import api_cache
from app.services.open_meteo_service import OpenMeteoError

map_bp = Blueprint("map", __name__)

# 25 major Indian cities for the interactive AQI heatmap.
INDIAN_CITIES = [
    ("Delhi", 28.6139, 77.2090),
    ("Mumbai", 19.0760, 72.8777),
    ("Bengaluru", 12.9716, 77.5946),
    ("Kolkata", 22.5726, 88.3639),
    ("Chennai", 13.0827, 80.2707),
    ("Hyderabad", 17.3850, 78.4867),
    ("Pune", 18.5204, 73.8567),
    ("Ahmedabad", 23.0225, 72.5714),
    ("Jaipur", 26.9124, 75.7873),
    ("Lucknow", 26.8467, 80.9462),
    ("Kanpur", 26.4499, 80.3319),
    ("Nagpur", 21.1458, 79.0882),
    ("Indore", 22.7196, 75.8577),
    ("Bhopal", 23.2599, 77.4126),
    ("Patna", 25.5941, 85.1376),
    ("Vadodara", 22.3072, 73.1812),
    ("Surat", 21.1702, 72.8311),
    ("Varanasi", 25.3176, 82.9739),
    ("Agra", 27.1767, 78.0081),
    ("Chandigarh", 30.7333, 76.7794),
    ("Guwahati", 26.1445, 91.7362),
    ("Kochi", 9.9312, 76.2673),
    ("Visakhapatnam", 17.6868, 83.2185),
    ("Bhubaneswar", 20.2961, 85.8245),
    ("Thiruvananthapuram", 8.5241, 76.9366),
]


def _fetch_city_aqi(city_tuple):
    """Fetch current AQI for one city, returning None if Open-Meteo fails."""
    name, lat, lon = city_tuple
    try:
        dashboard = get_dashboard(lat, lon)
    except OpenMeteoError:
        return None
    return {
        "city": name,
        "lat": lat,
        "lon": lon,
        "aqi": dashboard.aqi,
        "category": dashboard.category,
    }


@map_bp.route("/map")
def aqi_map():
    """Render the interactive Indian AQI heatmap page."""
    return render_template("map.html")


@map_bp.route("/api/aqi-map-data")
def aqi_map_data():
    """Return live CPCB AQI readings for 25 major Indian cities as JSON."""
    cached = api_cache.get("aqi_map_data")
    if cached is not None:
        return jsonify(cached)

    results = []
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(_fetch_city_aqi, city) for city in INDIAN_CITIES]
        for future in as_completed(futures):
            item = future.result()
            if item is not None:
                results.append(item)

    results.sort(key=lambda item: item["city"])
    api_cache.set("aqi_map_data", results, Config.MAP_CACHE_TTL_SECONDS)
    return jsonify(results)
