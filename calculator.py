from math import ceil
from tariffs import PROTECTED_RATES, UNPROTECTED_RATES, PROTECTED_FIXED, UNPROTECTED_FIXED

# Example average watts and suggested season. Replace with measured values.
APPLIANCES = {
    "Ceiling fan": (75, "Summer"), "Inverter fan": (30, "Summer"),
    "Inverter AC": (1000, "Summer"), "Air cooler": (180, "Summer"),
    "Room heater": (1500, "Winter"), "Electric geyser": (2000, "Winter"),
    "LED bulb": (10, "All"), "TV": (100, "All"), "Laptop": (65, "All"),
    "Refrigerator": (50, "All"), "Iron": (1000, "All"),
    "Water pump": (750, "All"), "Washing machine": (500, "All"),
    "Other": (100, "All")
}


def usage(previous, current, elapsed, remaining, limit):
    if current < previous:
        raise ValueError("Today's reading must be at least the previous reading.")
    if elapsed < 1 or remaining < 0:
        raise ValueError("Choose a past reading and a cycle ending today or later.")
    used = current - previous
    average = used / elapsed
    forecast = used + average * remaining
    allowance = max(0, limit - used) / remaining if remaining else 0
    return used, average, forecast, allowance


def slab(table, units):
    return table[min(key for key in table if key >= units)]


def estimate(forecast, category, load):
    if not 0 < load < 5 or category not in ("Protected", "Unprotected"):
        raise ValueError("Use a standard residential category below 5 kW.")
    units = ceil(forecast)
    if category == "Protected" and units <= 200:
        energy = min(units, 100) * PROTECTED_RATES[100]
        energy += max(0, units - 100) * PROTECTED_RATES[200]
        fixed = slab(PROTECTED_FIXED, units)
    else:
        energy = units * slab(UNPROTECTED_RATES, units)
        fixed = slab(UNPROTECTED_FIXED, units)
    return round(energy, 2), round(load * fixed, 2)


def plan(devices, allowance, reserve):
    requested = sum(kw * hours for kw, hours in devices)
    ratio = min(1, max(0, allowance - reserve) / requested) if requested else 1
    return [int(hours * ratio * 60) for kw, hours in devices]
