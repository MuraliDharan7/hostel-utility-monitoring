def detect_anomaly(water, power):
    alerts = []

    if water > 300:
        alerts.append({
            "type": "Water Leak",
            "message": f"Critical water usage detected: {water} L"
        })
    elif water > 250:
        alerts.append({
            "type": "High Water Usage",
            "message": f"Unusual water usage detected: {water} L"
        })

    if power > 8:
        alerts.append({
            "type": "Power Overload",
            "message": f"Critical power spike detected: {power} kWh"
        })
    elif power > 7:
        alerts.append({
            "type": "Power Spike",
            "message": f"Unusual power consumption detected: {power} kWh"
        })

    return alerts
