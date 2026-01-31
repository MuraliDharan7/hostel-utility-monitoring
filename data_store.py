"""
Treatment and corrective actions for detected anomalies
"""

def get_treatment(alert_type):
    treatments = {
        "Water Leak": (
            "• Inspect pipelines and overhead tanks\n"
            "• Check for continuously running taps or flush tanks\n"
            "• Shut off unused water valves\n"
            "• Assign maintenance staff for leak isolation\n"
            "• Monitor next 30 minutes for recovery"
        ),

        "High Water Usage": (
            "• Monitor hostel bathrooms and washing areas\n"
            "• Reduce unnecessary water flow\n"
            "• Schedule laundry during off-peak hours\n"
            "• Display water conservation alerts to residents"
        ),

        "Power Spike": (
            "• Identify high-power appliances (heaters, irons)\n"
            "• Temporarily shut down non-essential loads\n"
            "• Balance load across phases\n"
            "• Monitor transformer load and voltage stability"
        ),

        "Power Overload": (
            "• Immediate reduction of electrical load\n"
            "• Disable non-critical power circuits\n"
            "• Inspect wiring and distribution boards\n"
            "• Alert hostel administration"
        ),

        "General Anomaly": (
            "• Monitor system closely\n"
            "• Validate sensor data\n"
            "• Escalate to administrator if persists"
        )
    }

    return treatments.get(alert_type, treatments["General Anomaly"])
