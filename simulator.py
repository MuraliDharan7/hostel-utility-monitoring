import pandas as pd

# Load dataset once
data = pd.read_csv("data/usage_data.csv")
current_index = 0

def stream_data():
    global current_index

    if current_index >= len(data):
        current_index = 0  # loop data for continuous simulation

    row = data.iloc[current_index]
    current_index += 1

    return {
        "time": row["timestamp"],
        "water": float(row["water"]),
        "power": float(row["power"])
    }
