import pandas as pd
import glob
import numpy as np

APP_FILES = glob.glob("dataset/app_usage/running_app_*.csv")
MAX_GAP_SECONDS = 300  # 5 minutes idle cap

daily_screen_times = []

for file in APP_FILES:
    df = pd.read_csv(file)

    if "timestamp" not in df.columns:
        continue

    df = df.sort_values("timestamp")

    # timestamps are in MILLISECONDS
    df["datetime"] = pd.to_datetime(df["timestamp"], unit="ms")
    df["date"] = df["datetime"].dt.date

    # convert ms → seconds before diff
    timestamps_sec = df["timestamp"] / 1000.0

    deltas = timestamps_sec.diff().shift(-1)
    deltas = deltas[(deltas > 0) & (deltas <= MAX_GAP_SECONDS)]

    df = df.iloc[:len(deltas)]
    df["delta"] = deltas.values

    total_seconds = df["delta"].sum()
    active_days = df["date"].nunique()

    if active_days > 0 and total_seconds > 0:
        daily_minutes = (total_seconds / 60) / active_days
        daily_screen_times.append(daily_minutes)

print("Users processed:", len(daily_screen_times))
print("Mean daily screen time (minutes):", round(np.mean(daily_screen_times), 2))
print("Std dev daily screen time:", round(np.std(daily_screen_times), 2))
