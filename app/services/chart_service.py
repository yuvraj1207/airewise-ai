# The pollutants shown on the history chart, with the label used in the legend.
# O3, SO2 and CO are left out so the lines stay on a similar scale.
CHART_POLLUTANTS = [("pm2_5", "PM2.5"), ("pm10", "PM10"), ("no2", "NO2")]


def build_history_chart(history):
    """Turn a list of HourlyAirQuality readings into plain lists that Chart.js can draw."""
    chart = {
        "labels": [reading.observed_at.strftime("%d %b %H:%M") for reading in history],
        "datasets": [],
    }
    for field, label in CHART_POLLUTANTS:
        chart["datasets"].append(
            {
                "label": label,
                # Missing values stay None, which Chart.js shows as a gap.
                "data": [getattr(reading, field) for reading in history],
            }
        )
    return chart


def build_forecast_chart(forecast):
    """Turn a list of ForecastHour objects into labels and AQI values for a line chart."""
    return {
        "labels": [hour.observed_at.strftime("%d %b %H:%M") for hour in forecast],
        "aqi": [hour.aqi for hour in forecast],
    }