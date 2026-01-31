import streamlit as st
import pandas as pd
import time
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from sklearn.linear_model import LinearRegression

from simulator import stream_data
from anomaly import detect_anomaly
from treatment import get_treatment

# --------------------------------------------------
# PAGE CONFIG + GLOBAL STYLE
# --------------------------------------------------
st.set_page_config(
    page_title="Hostel Utility Monitoring",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
            .status-normal {
    color: #22c55e;
    font-weight: 700;
}

.status-critical {
    color: #ef4444;
    font-weight: 800;
    animation: blink 1s infinite;
}

@keyframes blink {
    0% { opacity: 1; }
    50% { opacity: 0.4; }
    100% { opacity: 1; }
}

/* ===== GLOBAL BACKGROUND ===== */
.stApp {
    background-color: #0b0f14;
    color: #e5e7eb;
}

/* ===== HEADINGS ===== */
h1, h2, h3, h4 {
    color: #f9fafb;
}

/* ===== METRIC CARDS ===== */
[data-testid="stMetric"] {
    background-color: #111827;
    padding: 18px;
    border-radius: 14px;
    box-shadow: 0px 6px 18px rgba(0,0,0,0.6);
    color: #f9fafb;
    border: 1px solid #1f2937;
}

/* Metric label */
[data-testid="stMetricLabel"] {
    color: #9ca3af;
    font-weight: 600;
}

/* Metric value */
[data-testid="stMetricValue"] {
    color: #f9fafb;
    font-size: 28px;
    font-weight: 700;
}

/* ===== SIDEBAR ===== */
section[data-testid="stSidebar"] {
    background-color: #020617;
    border-right: 1px solid #1f2937;
}

section[data-testid="stSidebar"] * {
    color: #e5e7eb;
}

/* ===== TABS ===== */
button[data-baseweb="tab"] {
    background-color: #020617;
    color: #9ca3af;
    font-weight: 600;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: #f9fafb;
    border-bottom: 3px solid #3b82f6;
}

/* ===== ALERTS ===== */
.stAlert {
    border-radius: 12px;
}

/* ===== PLOTLY FIX ===== */
.js-plotly-plot {
    background-color: transparent !important;
}

/* ===== TABLES ===== */
table {
    background-color: #020617;
    color: #e5e7eb;
}
</style>
""", unsafe_allow_html=True)


st.title("🏠 Hostel Utility Consumption Analytics")
st.caption("Real-Time Monitoring • Anomaly Detection • Predictive Intelligence")

# --------------------------------------------------
# SIDEBAR CONTROLS
# --------------------------------------------------
with st.sidebar:
    st.header("⚙️ System Controls")
    refresh_rate = st.slider("Refresh Rate (seconds)", 1, 10, 3)
    block = st.selectbox("Hostel Block", ["Block A", "Block B", "Block C"])
    st.markdown("---")
    st.write("📌 *Simulated smart-meter data*")

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------
if "data" not in st.session_state:
    st.session_state.data = []

if "events" not in st.session_state:
    st.session_state.events = []

placeholder = st.empty()

# --------------------------------------------------
# CONSTANTS
# --------------------------------------------------
# Expected normal usage (per 5-minute interval)
EXPECTED_WATER = 150       # liters (unchanged, realistic)
EXPECTED_POWER = 5         # kWh (unchanged, realistic)

# Costs (very low for demo)
WATER_COST = 0.005         # ₹ per liter (half a paisa per liter)
POWER_COST = 0.08          # ₹ per kWh (8 paise per kWh)

# Prediction / anomaly window
PRED_WINDOW = 5            # number of intervals to compare

# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------
def log_event(alert, t):
    """Avoid duplicate alert events"""
    if not any(e["time"] == t and e["event"] == alert["type"] for e in st.session_state.events):
        st.session_state.events.append({
            "time": t,
            "event": alert["type"],
            "action": get_treatment(alert["type"])
        })

def efficiency_score(water, power):
    w = min(100, (EXPECTED_WATER / water) * 100)
    p = min(100, (EXPECTED_POWER / power) * 100)
    return round((w + p) / 2, 2)

# --------------------------------------------------
# EXPORT SECTION (STATIC UI)
# --------------------------------------------------
with st.sidebar:
    st.markdown("### ⬇️ Export Data")
    if "data" in st.session_state and st.session_state.data:
        export_df = pd.DataFrame(st.session_state.data)
        st.download_button(
            label="Download Usage Data (CSV)",
            data=export_df.to_csv(index=False).encode(),
            file_name="hostel_utility_data.csv",
            mime="text/csv",
            key="download_sidebar"
        )

# --------------------------------------------------
# MAIN LOOP (REAL-TIME)
# --------------------------------------------------
while True:
    usage = stream_data()
    st.session_state.data.append(usage)
    df = pd.DataFrame(st.session_state.data)

    # ---------------- STATUS ----------------
    status = "NORMAL"
    if usage["water"] > 300 or usage["power"] > 8:
        status = "CRITICAL"

    efficiency = efficiency_score(usage["water"], usage["power"])
    total_cost = df["water"].sum() * WATER_COST + df["power"].sum() * POWER_COST

    # ---------------- ANOMALIES ----------------
    alerts = detect_anomaly(usage["water"], usage["power"])
    for alert in alerts:
        log_event(alert, usage["time"])

    # ---------------- PREDICTION ----------------
    predictions = []
    if len(df) >= PRED_WINDOW:
        if df["water"].tail(PRED_WINDOW).mean() > 280:
            predictions.append("Possible upcoming water leakage detected")
        if df["power"].tail(PRED_WINDOW).mean() > 7.5:
            predictions.append("Possible power overload expected")

    # ---------------- FORECAST ----------------
    forecast_df = None
    if len(df) >= 10:
        x = np.arange(len(df)).reshape(-1, 1)
        fw = LinearRegression().fit(x, df["water"])
        fp = LinearRegression().fit(x, df["power"])

        fx = np.arange(len(df), len(df) + 5).reshape(-1, 1)
        forecast_df = pd.DataFrame({
            "Interval": [f"T+{i+1}" for i in range(5)],
            "Water (L)": fw.predict(fx),
            "Power (kWh)": fp.predict(fx)
        })

    # --------------------------------------------------
    # UI RENDER
    # --------------------------------------------------
    with placeholder.container():

        # ===== METRICS =====
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("💧 Water (L)", usage["water"])
        m2.metric("⚡ Power (kWh)", usage["power"])
        m3.metric("📊 Efficiency (%)", efficiency)
        m4.metric("💰 Total Cost (₹)", round(total_cost, 2))
        m5.metric("🚦 Status", status)
        if status == "CRITICAL":
             m5.markdown("### 🚨 <span class='status-critical'>CRITICAL</span>", unsafe_allow_html=True)
        else:
            m5.markdown("### ✅ <span class='status-normal'>NORMAL</span>", unsafe_allow_html=True)

        st.markdown("---")

        # ===== TABS =====
        tab1, tab2, tab3, tab4 = st.tabs([
            "📈 Live Trends",
            "🚨 Alerts & Treatment",
            "📜 Event Timeline",
            "🔮 Forecast & Insights"
        ])

        # ---------------- TAB 1 ----------------
        with tab1:
            c1, c2 = st.columns(2)
            fig_water = px.line(
    df,
    x="time",
    y="water",
    title="💧 Water Usage Trend",
    template="plotly_dark"
)
            fig_water.add_hline(
    y=300,
    line_dash="dash",
    line_color="red",
    annotation_text="Leak Threshold",
    annotation_position="top left"
)


            fig_water.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )

            fig_power = px.line(
                df,
    x="time",
    y="power",
    title="⚡ Power Usage Trend",
    template="plotly_dark"
            )

            fig_power.add_hline(
                 y=8,
    line_dash="dash",
    line_color="red",
    annotation_text="Overload Threshold",
    annotation_position="top left"
            )

            fig_power.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)"
            )

            c1.plotly_chart(fig_water, use_container_width=True)
            c2.plotly_chart(fig_power, use_container_width=True)

            st.subheader("🔥 Water Usage Heatmap")
            heatmap = go.Figure(go.Heatmap(
                z=df["water"],
                y=df["time"],
                colorscale="Reds"
            ))
            st.plotly_chart(heatmap, use_container_width=True)

        # ---------------- TAB 2 ----------------
        with tab2:
            if alerts:
                for alert in alerts:
                    st.error(alert["message"])
                    st.info(get_treatment(alert["type"]))
            else:
                st.success("No anomalies detected")

            for p in predictions:
                st.warning(p)

        # ---------------- TAB 3 ----------------
        with tab3:
            st.subheader("Last 5 Events")
            if st.session_state.events:
                for e in st.session_state.events[-5:]:
                    st.markdown(f"🔴 {e['time']} – **{e['event']}** → {e['action']}")
            else:
                st.info("No events logged yet")

        # ---------------- TAB 4 ----------------
        with tab4:
            if forecast_df is not None:
                st.table(forecast_df)
            else:
                st.info("Collecting more data for forecasting...")

    time.sleep(refresh_rate)
