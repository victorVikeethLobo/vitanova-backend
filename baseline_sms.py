import pandas as pd
import glob
import numpy as np

sms_files = glob.glob("dataset/sms/*.csv")

sms_counts = []

for file in sms_files:
    df = pd.read_csv(file)
    sms_counts.append(len(df))

print("Total users:", len(sms_counts))
print("Mean SMS count:", np.mean(sms_counts))
print("Std SMS count:", np.std(sms_counts))
