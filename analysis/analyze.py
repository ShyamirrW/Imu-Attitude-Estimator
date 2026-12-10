import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# 1. Stationary Drift Analysis (70s)
df = pd.read_csv("still.csv")
t = df["ms"].to_numpy() / 1000.0

print("=== STILL TEST (70s) ===")
for name in ["gyroPitch", "gyroRoll", "filtPitch", "filtRoll"]:
    slope = np.polyfit(t, df[name], 1)[0] * 60.0
    print(f"{name}: drift {slope:+.2f} deg/min, std {df[name].std():.2f} deg")

plt.figure(figsize=(10, 5))
plt.plot(t, df["accPitch"], alpha=0.4, label="Accelerometer only (noisy)")
plt.plot(t, df["gyroPitch"], label="Gyroscope only (drifts)")
plt.plot(t, df["filtPitch"], linewidth=2, label="Complementary filter")
plt.xlabel("Time (s)")
plt.ylabel("Pitch Angle (deg)")
plt.title("Stationary IMU Drift Comparison (50 Hz)")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig("pitch_still.png", dpi=200)
print("Saved plot: pitch_still.png\n")

# 2. Pitch Angle Accuracy Analysis (0°–45°)
da = pd.read_csv("angles.csv")
ta = da["ms"].to_numpy() / 1000.0

holds = [(5, 15, 0), (20, 30, 15), (35, 45, 30), (50, 60, 45)]
raw_errs = []
zero_offset = da[(ta >= 5) & (ta <= 15)]["filtPitch"].mean()
cal_errs = []

print("=== PITCH ANGLE ACCURACY TEST ===")
for a, b, ref in holds:
    seg = da[(ta >= a) & (ta <= b)]
    measured = seg["filtPitch"].mean()
    raw_err = measured - ref
    cal_err = (measured - zero_offset) - ref
    raw_errs.append(raw_err)
    cal_errs.append(cal_err)
    print(f"Target {ref:2d} deg: raw {measured:5.2f} deg (err {raw_err:+.2f}), zero-offset err {cal_err:+.2f} deg")

print(f"\nRaw RMS Error: {np.sqrt(np.mean(np.square(raw_errs))):.2f} deg")
print(f"Zero-Referenced RMS Error: {np.sqrt(np.mean(np.square(cal_errs))):.2f} deg")
