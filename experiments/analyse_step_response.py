
import csv
import statistics
from pathlib import Path

import matplotlib.pyplot as plt

from src.filters import MovingAverage, EMA, KalmanFilter


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "head_pose_step_test_01.csv"
RESULTS_DIR = ROOT / "results" / "filter_comparison"

with DATA_FILE.open("r", newline="") as file:
    rows = list(csv.DictReader(file))

times = [float(row["time_s"]) for row in rows]
raw = [float(row["roll_deg"]) for row in rows]

# Time intervals selected from the recorded movement.
BASELINE = (1.0, 4.0)
LEFT_HOLD = (7.5, 8.5)
RIGHT_HOLD = (14.0, 15.5)

TRANSITIONS = {
    "Left": (4.5, 8.5, LEFT_HOLD),
    "Right": (12.0, 15.5, RIGHT_HOLD)
}


def values_in_window(signal, window):
    return [
        value for t, value in zip(times, signal)
        if window[0] <= t <= window[1]
    ]


def median_in_window(signal, window):
    return statistics.median(values_in_window(signal, window))


# Estimate measurement variance from the initial neutral period.
measurement_variance = statistics.variance(
    values_in_window(raw, BASELINE)
)

intervals = [
    times[i] - times[i - 1]
    for i in range(1, len(times))
    if times[i] > times[i - 1]
]
average_dt = statistics.median(intervals)

ma = MovingAverage(window_size=5)
ema = EMA(alpha=0.3)
kalman = KalmanFilter(
    process_variance=250.0,
    measurement_variance=measurement_variance
)

signals = {
    "Raw": raw,
    "MA": [],
    "EMA": [],
    "Kalman": []
}

for i, value in enumerate(raw):
    signals["MA"].append(ma.update(value))
    signals["EMA"].append(ema.update(value))

    dt = average_dt if i == 0 else times[i] - times[i - 1]

    if dt > 0:
        signals["Kalman"].append(kalman.update(value, dt))
    else:
        signals["Kalman"].append(signals["Kalman"][-1])


def crossing_time(signal, start, end, threshold, direction):
    """Find a threshold crossing sustained for three samples."""
    for i in range(len(times) - 2):
        if not start <= times[i] <= end:
            continue

        samples = signal[i:i + 3]

        if direction == "increasing":
            crossed = all(value >= threshold for value in samples)
        else:
            crossed = all(value <= threshold for value in samples)

        if crossed:
            return times[i]

    return None


print("\n10–90% rise time (seconds)")
print(f"{'Filter':<12}{'Left':>12}{'Right':>12}")

for name, signal in signals.items():
    results = []

    baseline = median_in_window(signal, BASELINE)

    for direction, (start, end, hold) in TRANSITIONS.items():
        target = median_in_window(signal, hold)

        threshold_10 = baseline + 0.1 * (target - baseline)
        threshold_90 = baseline + 0.9 * (target - baseline)

        crossing_direction = (
            "decreasing" if target < baseline else "increasing"
        )

        t10 = crossing_time(
            signal, start, end, threshold_10, crossing_direction
        )
        t90 = crossing_time(
            signal, start, end, threshold_90, crossing_direction
        )

        if t10 is None or t90 is None:
            results.append(None)
        else:
            results.append(t90 - t10)

    formatted = [
        f"{value:.3f}" if value is not None else "Not reached"
        for value in results
    ]

    print(f"{name:<12}{formatted[0]:>12}{formatted[1]:>12}")


# Plot the recorded roll signal and its filtered versions.
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

fig, ax = plt.subplots(figsize=(13, 6))

for name, signal in signals.items():
    ax.plot(times, signal, label=name, linewidth=1.5)

ax.axvspan(*LEFT_HOLD, alpha=0.12, label="Left hold")
ax.axvspan(*RIGHT_HOLD, alpha=0.12, label="Right hold")

ax.set_title("AdaptDrive - Roll Filter Response")
ax.set_xlabel("Time (seconds)")
ax.set_ylabel("Roll (degrees)")
ax.grid(True)
ax.legend()
fig.tight_layout()

output = RESULTS_DIR / "step_response.png"
fig.savefig(output, dpi=200)
plt.close(fig)

print(f"\nGraph saved to: {output}")
