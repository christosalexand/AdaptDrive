import csv
import statistics
from pathlib import Path

import matplotlib.pyplot as plt

from src.filters import MovingAverage, EMA, KalmanFilter


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "head_pose_step_test_01.csv"
RESULTS_DIR = ROOT / "results" / "filter_comparison"

AXES = ["yaw_deg", "pitch_deg", "roll_deg"]


def load_data():
    with DATA_FILE.open("r", newline="") as file:
        return list(csv.DictReader(file))


def main():
    rows = load_data()

    times = [float(row["time_s"]) for row in rows]
    phases = [row["phase"] for row in rows]

    signals = {
        axis: [float(row[axis]) for row in rows]
        for axis in AXES
    }

    stationary_indices = [
        i for i, phase in enumerate(phases)
        if phase == "stationary"
    ]

    intervals = [
        times[i] - times[i - 1]
        for i in range(1, len(times))
        if times[i] > times[i - 1]
    ]

    average_dt = statistics.median(intervals)

    filtered = {}

    for axis, values in signals.items():
        moving_average = MovingAverage(window_size=5)
        ema = EMA(alpha=0.3)

        # Estimate measurement variance from the stationary section.
        stationary_values = [
            values[i] for i in stationary_indices
        ]
        measurement_variance = statistics.variance(stationary_values)

        kalman = KalmanFilter(
            process_variance=250.0,
            measurement_variance=measurement_variance
        )

        ma_values = []
        ema_values = []
        kalman_values = []

        for i, value in enumerate(values):
            ma_values.append(moving_average.update(value))
            ema_values.append(ema.update(value))

            dt = average_dt if i == 0 else times[i] - times[i - 1]

            # Duplicate timestamps: keep the previous Kalman estimate.
            if dt <= 0:
                kalman_values.append(kalman_values[-1])
            else:
                kalman_values.append(kalman.update(value, dt))

        filtered[axis] = {
            "MA": ma_values,
            "EMA": ema_values,
            "Kalman": kalman_values
        }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    fig, plots = plt.subplots(3, 1, figsize=(13, 10), sharex=True)

    for plot, axis in zip(plots, AXES):
        plot.plot(times, signals[axis], label="Raw", alpha=0.4)
        plot.plot(times, filtered[axis]["MA"], label="Moving Average")
        plot.plot(times, filtered[axis]["EMA"], label="EMA")
        plot.plot(times, filtered[axis]["Kalman"], label="Kalman")

        plot.set_ylabel(axis)
        plot.grid(True)
        plot.legend()

    plots[-1].set_xlabel("Time (seconds)")
    fig.suptitle("AdaptDrive - Step Test Filter Comparison")
    fig.tight_layout()

    output_file = RESULTS_DIR / "step_test_filter_comparison.png"
    fig.savefig(output_file, dpi=200)
    plt.close(fig)

    print("\nStationary standard deviation (degrees)")
    print(f"{'Axis':<12}{'Raw':>10}{'MA':>10}{'EMA':>10}{'Kalman':>10}")

    for axis in AXES:
        raw = [signals[axis][i] for i in stationary_indices]

        ma = [filtered[axis]["MA"][i] for i in stationary_indices]
        ema = [filtered[axis]["EMA"][i] for i in stationary_indices]
        kalman = [filtered[axis]["Kalman"][i] for i in stationary_indices]

        print(
            f"{axis:<12}"
            f"{statistics.stdev(raw):>10.4f}"
            f"{statistics.stdev(ma):>10.4f}"
            f"{statistics.stdev(ema):>10.4f}"
            f"{statistics.stdev(kalman):>10.4f}"
        )

    print(f"\nGraph saved to: {output_file}")


if __name__ == "__main__":
    main()
