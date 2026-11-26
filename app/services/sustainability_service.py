# CO2 per passenger-km, in kg.
# Indian emission factors based on MoEFCC / IPCC India transport inventory data:
# - Medium petrol car (single occupant): ~0.167 kg CO2/km
# - Indian diesel bus (per passenger-km): ~0.082 kg CO2/km
# - Indian rail / metro (per passenger-km): ~0.028 kg CO2/km
CAR_KG_PER_KM = 0.167
BUS_KG_PER_KM = 0.082
RAIL_KG_PER_KM = 0.028

# Each action type maps to a label and the kg of CO2 saved per km compared with driving.
ACTION_TYPES = {
    "cycled": ("Cycled instead of driving", CAR_KG_PER_KM),
    "walked": ("Walked instead of driving", CAR_KG_PER_KM),
    "bus": ("Took the bus instead of driving", round(CAR_KG_PER_KM - BUS_KG_PER_KM, 4)),
    "rail": ("Took the train or metro instead of driving", round(CAR_KG_PER_KM - RAIL_KG_PER_KM, 4)),
}

# Anything longer than this is probably a typing mistake.
MAX_DISTANCE_KM = 500


def describe_action(action_type):
    """Return the readable label for an action type."""
    if action_type not in ACTION_TYPES:
        raise ValueError("Unknown action type.")
    return ACTION_TYPES[action_type][0]


def co2_saved(action_type, distance_km):
    """Return the kg of CO2 saved by this action, rounded to 3 decimal places."""
    describe_action(action_type)  # raises if the type is unknown
    if distance_km <= 0:
        raise ValueError("Distance must be more than 0 km.")
    if distance_km > MAX_DISTANCE_KM:
        raise ValueError(f"Distance looks too large. Please check it (max {MAX_DISTANCE_KM} km).")
    _, saving_per_km = ACTION_TYPES[action_type]
    return round(distance_km * saving_per_km, 3)
