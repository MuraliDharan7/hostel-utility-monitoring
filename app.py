import streamlit as st
import pandas as pd
import time
import plotly.express as px
from collections import Counter
from simulator import stream_data
from anomaly import detect_anomaly
from treatment import get_treatment

# -------------------------
# PAGE CONFIG
# -------------------------
st.set_page_config(page_title="Hostel Utility Monitoring", layout="wide")
st.title("🏠 Hostel Utility Consumption Monitoring System")

# -------------------------
# CUSTOM STYLING
# -------------------------
st.markdown("""
    <style>
    .stMetricValue {
        font-size: 28px !important;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# -------------------------
# SESSION STATE
# -------------------------
if "data" not in st.session_state:
    st.session_state.data = []

if "events" not in st.session_state:
    st.session_state.events = []

placeholder = st.empty()

# -------------------------
# HELPER FUNCTIONS
# -------------------------
def classify_issue(water, power):
    if water > 300:
        return "Possible Water Leak"
    if power > 8:
        return "Possible Power Overload"
    return "Normal"

def log_event(alert, usage_time):
    # Prevent duplicate alerts for same type and timestamp
    if not any(e["time"]==usage_time and e["event"]==alert["type"] for e in st.session_state.events):
        st.session_state.events.append({
            "time": usage_time,
            "event": alert["type"],
            "status": "CRITICAL",
            "action": get_treatment(alert["type"])
        })

# -------------------------
# PARAMETERS
# -------------------------
expected_water = 150
expected_power = 5
water_cost_per_liter = 0.05
power_cost_per_kwh = 10
moving_avg_window = 3  # for predictive alerts

# -------------------------
# REAL-TIME LOOP
# -------------------------
while True:
    # 1️⃣ STREAM REAL-TIME DATA
    usage = stream_data()
    st.session_state.data.append(usage)

    df = pd.DataFrame(st.session_state.data)

    # 2️⃣ SYSTEM STATUS
    status = "NORMAL"
    if usage["water"] > 300 or usage["power"] > 8:
        status = "CRITICAL"

    # 3️⃣ EFFICIENCY SCORE
    water_eff = min(100, (expected_water / usage["water"]) * 100)
    power_eff = min(100, (expected_power / usage["power"]) * 100)
    efficiency = round((water_eff + power_eff)/2, 2)

    # 4️⃣ COST CALCULATION
    total_water_cost = sum(d["water"] for d in st.session_state.data) * water_cost_per_liter
    total_power_cost = sum(d["power"] for d in st.session_state.data) * power_cost_per_kwh

    # 5️⃣ PREDICTIVE ALERTS
    predictive_alerts = []
    if len(st.session_state.data) >= moving_avg_window:
        avg_water = sum([d["water"] for d in st.session_state.data[-moving_avg_window:]]) / moving_avg_window
        avg_power = sum([d["power"] for d in st.session_state.data[-moving_avg_window:]]) / moving_avg_window
        if avg_water > 280:
            predictive_alerts.append("Water usage trending high — possible upcoming leak")
        if avg_power > 7.5:
            predictive_alerts.append("Power usage trending high — possible upcoming spike")

    # 6️⃣ ANOMALY DETECTION
    alerts = detect_anomaly(usage["water"], usage["power"])
    for alert in alerts:
        log_event(alert, usage["time"])

    # -------------------------
    # DISPLAY DASHBOARD
    # -------------------------
    with placeholder.container():
        # Top Metrics
        col1, col2, col3, col4, col5 = st.columns([1,1,1,1,1])
        col1.metric("💧 Water Usage (Liters)", usage["water"])
        col2.metric("⚡ Power Usage (kWh)", usage["power"])
        col4.metric("📊 Efficiency Score (%)", efficiency)
        col5.metric("💰 Total Cost (₹)", round(total_water_cost+total_power_cost,2))

        # System Status
        if status == "CRITICAL":
            col3.markdown(f"<h3 style='color:red'>🚦 System Status: {status}</h3>", unsafe_allow_html=True)
        else:
            col3.markdown(f"<h3 style='color:green'>🚦 System Status: {status}</h3>", unsafe_allow_html=True)

        # Charts
        col6, col7 = st.columns(2)
        fig1 = px.line(df, x="time", y="water", title="Water Usage Over Time")
        fig2 = px.line(df, x="time", y="power", title="Power Usage Over Time")
        fig1.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        fig2.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        col6.plotly_chart(fig1, use_container_width=True)
        col7.plotly_chart(fig2, use_container_width=True)

        # Alerts & Treatments
        if alerts:
            st.subheader("🚨 Alerts & Recommended Actions")
            for alert in alerts:
                st.error(alert["message"])
                with st.expander(f"Treatment for {alert['type']}"):
                    st.write(get_treatment(alert["type"]))

        # Issue Classification
        issue = classify_issue(usage["water"], usage["power"])
        st.info(f"🔍 Issue Classification: {issue}")

        # Predictive Alerts
        for pa in predictive_alerts:
            st.warning(f"⚠️ {pa}")

        # Event Timeline (Last 5 Events)
        st.subheader("📜 Real-Time Event Timeline (Last 5 Events)")
        for event in st.session_state.events[-5:]:
            color = "red" if event["status"]=="CRITICAL" else "green"
            st.markdown(f"<p style='color:{color}'>{event['time']} - {event['event']} - {event['action']}</p>", unsafe_allow_html=True)

        # Trend Analysis
        st.subheader("Top 5 Water Usage Readings")
        st.table(df.sort_values(by="water", ascending=False).head(5))
        st.subheader("Top 5 Power Usage Readings")
        st.table(df.sort_values(by="power", ascending=False).head(5))

        # Efficiency Recommendations
        avg_water = df["water"].mean()
        avg_power = df["power"].mean()
        if avg_water > expected_water:
            st.info(f"💡 Avg water usage ({round(avg_water,2)} L) exceeds expected. Consider reducing leaks.")
        if avg_power > expected_power:
            st.info(f"💡 Avg power usage ({round(avg_power,2)} kWh) exceeds expected. Consider turning off unused appliances.")

    # -------------------------
    # WAIT BEFORE NEXT READING
    # -------------------------
    time.sleep(3)
