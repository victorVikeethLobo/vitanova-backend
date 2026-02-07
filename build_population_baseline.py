import pandas as pd
import json
import glob
import numpy as np

BASE_PATH = "dataset"

def stats(values, default_mean, default_std):
    if len(values) == 0:
        return default_mean, default_std
    return float(np.mean(values)), float(np.std(values))

# -----------------------
# SMS → Typing Behaviour
# -----------------------
sms_files = glob.glob(f"{BASE_PATH}/sms/*.csv")
sms_counts = []

for file in sms_files:
    df = pd.read_csv(file)
    sms_counts.append(len(df))

typing_mean, typing_std = stats(sms_counts, 200, 30)

# -----------------------
# TEMP placeholders (we will replace next)
# -----------------------
screen_mean, screen_std = 280, 60
steps_mean, steps_std = 6000, 1500
sleep_mean, sleep_std = 7.0, 1.2

baseline = {
    "typing_speed": {
        "mean": typing_mean,
        "std": typing_std
    },
    "screen_time": {
        "mean": screen_mean,
        "std": screen_std
    },
    "steps": {
        "mean": steps_mean,
        "std": steps_std
    },
    "sleep_hours": {
        "mean": sleep_mean,
        "std": sleep_std
    }
}

with open("population_baseline.json", "w") as f:
    json.dump(baseline, f, indent=4)

print("Population baseline generated:")
print(json.dumps(baseline, indent=2))
