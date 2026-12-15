import numpy as np


SAMPLE_COUNT = 30


def calculate_neutral_pose(samples):
    samples = np.asarray(samples, dtype=float)

    if samples.shape != (SAMPLE_COUNT, 3):
        raise ValueError("Expected 30 measurements of yaw, pitch and roll")

    if not np.all(np.isfinite(samples)):
        raise ValueError("Measurements must contain valid numbers")

    neutral_pose = np.mean(samples, axis=0)

    return tuple(float(value) for value in neutral_pose)
