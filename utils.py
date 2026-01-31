"""
Utility functions for Hostel Utility Consumption Analytics
"""

# Thresholds (can be tuned later)
WATER_WARNING = 250
WATER_CRITICAL = 300

POWER_WARNING = 7
POWER_CRITICAL = 8


def classify_water_usage(water):
    if water >= WATER_CRITICAL:
        return "CRITICAL"
    elif water >= WATER_WARNING:
        return "WARNING"
    return "NORMAL"


def classify_power_usage(power):
    if power >= POWER_CRITICAL:
        return "CRITICAL"
    elif power >= POWER_WARNING:
        return "WARNING"
    return "NORMAL"


def overall_system_status(water, power):
    if classify_water_usage(water) == "CRITICAL" or classify_power_usage(power) == "CRITICAL":
        return "CRITICAL"
    if classify_water_usage(water) == "WARNING" or classify_power_usage(power) == "WARNING":
        return "WARNING"
    return "NORMAL"


def efficiency_category(score):
    if score >= 85:
        return "Excellent"
    elif score >= 65:
        return "Moderate"
    return "Poor"
