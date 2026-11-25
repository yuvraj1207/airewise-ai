from dataclasses import dataclass

# The six AQI bands and their AQI ranges, from Good to Severe.
CATEGORIES = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]
AQI_BANDS = [(0, 50), (51, 100), (101, 200), (201, 300), (301, 400), (401, 500)]
MAX_AQI = 500

# Concentration ranges for each band, in the same order as CATEGORIES.
# Units: µg/m³ for every pollutant except CO, which is mg/m³.
# None as the upper limit means "no upper limit" (the Severe band).
BREAKPOINTS = {
    "pm2_5": [(0, 30), (31, 60), (61, 90), (91, 120), (121, 250), (250, None)],
    "pm10": [(0, 50), (51, 100), (101, 250), (251, 350), (351, 430), (430, None)],
    "no2": [(0, 40), (41, 80), (81, 180), (181, 280), (281, 400), (400, None)],
    "so2": [(0, 40), (41, 80), (81, 380), (381, 800), (801, 1600), (1600, None)],
    "o3": [(0, 50), (51, 100), (101, 168), (169, 208), (209, 748), (748, None)],
    "co": [(0.0, 1.0), (1.1, 2.0), (2.1, 10), (10.1, 17), (17.1, 34), (34, None)],
}


@dataclass
class AqiResult:
    """The overall AQI for one set of readings."""

    aqi: int
    category: str
    prominent_pollutant: str


class IndianAqiCalculator:
    """Calculates the Indian AQI (CPCB) from pollutant concentrations.

    This class does no input or output, so tests can run it without the internet.
    """

    def sub_index(self, pollutant, concentration):
        """Return the AQI sub-index for one pollutant, or None if the reading is missing."""
        if concentration is None:
            return None

        bands = BREAKPOINTS[pollutant]

        # Find the band that starts at or below this concentration.
        band_index = 0
        for index, (c_low, _) in enumerate(bands):
            if concentration >= c_low:
                band_index = index

        c_low, c_high = bands[band_index]
        aqi_low, aqi_high = AQI_BANDS[band_index]

        # Severe band: no upper limit, so cap at 500.
        if c_high is None:
            return MAX_AQI

        # Straight-line interpolation inside the band.
        value = (aqi_high - aqi_low) / (c_high - c_low) * (concentration - c_low) + aqi_low
        return min(value, MAX_AQI)

    def category_for(self, aqi):
        """Return the category name (Good, Satisfactory, ...) for an AQI value."""
        for index, (_, aqi_high) in enumerate(AQI_BANDS):
            if aqi <= aqi_high:
                return CATEGORIES[index]
        return CATEGORIES[-1]

    def calculate(self, concentrations):
        """Return the overall AQI for a dict like {"pm2_5": 60.0, "pm10": 20.0, ...}.

        The overall AQI is the highest sub-index. Missing readings (None) are skipped.
        Returns None if no pollutant has a reading.
        """
        sub_indices = {}
        for pollutant, concentration in concentrations.items():
            index_value = self.sub_index(pollutant, concentration)
            if index_value is not None:
                sub_indices[pollutant] = index_value

        if not sub_indices:
            return None

        prominent = max(sub_indices, key=sub_indices.get)
        aqi = round(sub_indices[prominent])
        return AqiResult(
            aqi=aqi,
            category=self.category_for(aqi),
            prominent_pollutant=prominent,
        )