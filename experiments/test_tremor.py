
import csv
import math
import statistics
from pathlib import Path

import matplotlib.pyplot as plt

from src.filters import MovingAverage, EMA, KalmanFilter

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "head_pose_step_test_01.csv"
RESULTS_DIR = ROOT / "results" / "filter_comparison"

FREQUENCIES = [2, 4, 6, 8, 10, 12]
AMPLITUDE = 1.0
WARMUP_SECONDS = 2.0

with DATA_FILE.open("r", newline="") as file:
    rows = list(csv.DictReader(file))

# Estimate the neutral baseline and measurement variance.
stationary = [
    float(row["roll_deg"])
    for row in rows
    if row["phase"] == "stationary"
]

baseline = statistics.mean(stationary)
measurement_variance = statistics.variance(stationary)

# Remove duplicate timestamps so every filter receives the same samples.
times = []
for row in rows:
    t = float(row["time_s"])
    if not times or t > times[-1]:
        times.append(t)

dt_values = [
    times[i] - times[i - 1]
    for i in range(1, len(times))
]
average_dt = statistics.median(dt_values)

print(f"Sampling rate: {1 / average_dt:.1f} Hz")
print(f"Testing frequencies: {FREQUENCIES} Hz")

attenuation = {
    "MA": [],
    "EMA": [],
    "Kalman": []
}

six_hz_signals = {}

for frequency in FREQUENCIES:
    raw = [
        baseline + AMPLITUDE * math.sin(2 * math.pi * frequency * t)
        for t in times
    ]

    ma = MovingAverage(window_size=5)
    ema = EMA(alpha=0.3)
    kalman = KalmanFilter(
        process_variance=250.0,
        measurement_variance=measurement_variance
    )

    outputs = {"MA": [], "EMA": [], "Kalman": []}

    for i, value in enumerate(raw):
        outputs["MA"].append(ma.update(value))
        outputs["EMA"].append(ema.update(value))

        interval = average_dt if i == 0 else times[i] - times[i - 1]
        outputs["Kalman"].append(kalman.update(value, interval))

    # Ignore the first two seconds while filters settle.
    valid = [
        i for i, t in enumerate(times)
        if t >= times[0] + WARMUP_SECONDS
    ]

    raw_sd = statistics.pstdev([raw[i] for i in valid])

    for name, signal in outputs.items():
        output_sd = statistics.pstdev([signal[i] for i in valid])
        reduction = 100 * (1 - output_sd / raw_sd)
        attenuation[name].append(reduction)

    if frequency == 6:
        six_hz_signals = {
            "Raw": raw,
            **outputs
        }

# Print the numerical results.
print("\nTremor attenuation (% reduction in standard deviation)")
print(f"{'Frequency':<12}{'MA':>10}{'EMA':>10}{'Kalman':>10}")

for i, frequency in enumerate(FREQUENCIES):
    print(
        f"{frequency:<12}"
        f"{attenuation['MA'][i]:>9.1f}%"
        f"{attenuation['EMA'][i]:>9.1f}%"
        f"{attenuation['Kalman'][i]:>9.1f}%"
    )

# Create one figure with frequency response and a 6 Hz waveform.
fig, axes = plt.subplots(2, 1, figsize=(11, 9))

for name, values in attenuation.items():
    axes[0].plot(
        FREQUENCIES, values,
        marker="o", label=name
    )

axes[0].set_title("AdaptDrive - Tremor Suppression Across Frequencies")
axes[0].set_xlabel("Input frequency (Hz)")
axes[0].set_ylabel("Standard deviation reduction (%)")
axes[0].set_xticks(FREQUENCIES)
axes[0].grid(True)
axes[0].legend()

# Show the first three seconds of the 6 Hz test.
plot_indices = [
    i for i, t in enumerate(times)
    if times[0] + WARMUP_SECONDS <= t <= times[0] + WARMUP_SECONDS + 3
]

for name, signal in six_hz_signals.items():
    axes[1].plot(
        [times[i] - times[0] - WARMUP_SECONDS for i in plot_indices],
        [signal[i] for i in plot_indices],
        label=name
    )

axes[1].set_title("Filter Outputs for a 6 Hz Input")
axes[1].set_xlabel("Time after warm-up (seconds)")
axes[1].set_ylabel("Head roll (degrees)")
axes[1].grid(True)
axes[1].legend()

fig.tight_layout()

RESULTS_DIR.mkdir(parents=True, exist_ok=True)
output_path = RESULTS_DIR / "tremor_suppression.png"
fig.savefig(output_path, dpi=200)
plt.close(fig)

print(f"\nGraph saved to: {output_path}")
print("\nSynthetic simulation only; not clinical tremor data.")
