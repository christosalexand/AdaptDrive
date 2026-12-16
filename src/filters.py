from collections import deque
from math import isfinite


class MovingAverage:
    def __init__(self, window_size=5):
        if not isinstance(window_size, int) or window_size < 1:
            raise ValueError("Window size must be a positive integer")

        self.values = deque(maxlen=window_size)

    def update(self, value):
        value = float(value)

        if not isfinite(value):
            raise ValueError("Measurement must be finite")

        self.values.append(value)

        return sum(self.values) / len(self.values)


class EMA:
    def __init__(self, alpha=0.3):
        if not isfinite(alpha) or not 0 < alpha <= 1:
            raise ValueError("Alpha must be between 0 and 1")

        self.alpha = alpha
        self.value = None

    def update(self, value):
        value = float(value)

        if not isfinite(value):
            raise ValueError("Measurement must be finite")

        if self.value is None:
            self.value = value
        else:
            self.value = (
                self.alpha * value
                + (1 - self.alpha) * self.value
            )

        return self.value

    def reset(self):
        self.value = None



class KalmanFilter:
    def __init__(
        self,
        process_variance=25.0,
        measurement_variance=0.0624
    ):
        if process_variance <= 0 or measurement_variance <= 0:
            raise ValueError("Variances must be positive")

        self.q = process_variance
        self.r = measurement_variance
        self.state = None
        self.covariance = None

    def update(self, value, dt):
        value = float(value)
        dt = float(dt)

        if not isfinite(value) or not isfinite(dt) or dt <= 0:
            raise ValueError("Value must be finite and dt must be positive")

        if self.state is None:
            self.state = [value, 0.0]
            self.covariance = [
                [self.r, 0.0],
                [0.0, 100.0]
            ]
            return value

        position, velocity = self.state
        p = self.covariance

        # Predict position and velocity.
        predicted_position = position + dt * velocity
        predicted_velocity = velocity

        # Predict uncertainty.
        p00 = p[0][0] + dt * (p[0][1] + p[1][0]) + dt**2 * p[1][1]
        p01 = p[0][1] + dt * p[1][1]
        p10 = p[1][0] + dt * p[1][1]
        p11 = p[1][1]

        # Process noise: assume random acceleration.
        p00 += self.q * dt**4 / 4
        p01 += self.q * dt**3 / 2
        p10 += self.q * dt**3 / 2
        p11 += self.q * dt**2

        # Correct prediction using the new measurement.
        innovation = value - predicted_position
        innovation_variance = p00 + self.r

        k0 = p00 / innovation_variance
        k1 = p10 / innovation_variance

        self.state = [
            predicted_position + k0 * innovation,
            predicted_velocity + k1 * innovation
        ]

        self.covariance = [
            [(1 - k0) * p00, (1 - k0) * p01],
            [p10 - k1 * p00, p11 - k1 * p01]
        ]

        return self.state[0]
