def get_treatment(alert_type):
    if alert_type == "Water Leak":
        return "Inspect pipelines, check taps, and shut off unused valves."

    if alert_type == "Power Spike":
        return "Check high-power appliances and reduce non-essential usage."

    return "No action required."
