def detect_anomaly(water, power):
    alerts = []

    if water > 300:
        alerts.append({
            "type": "Water Leak",
            "severity": "High",
            "message": "Abnormally high water usage detected"
        })

    if power > 10:
        alerts.append({
            "type": "Power Spike",
            "severity": "High",
            "message": "Unusual power consumption detected"
        })

    return alerts
