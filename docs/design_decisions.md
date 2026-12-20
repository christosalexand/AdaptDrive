# AdaptDrive — Design Decisions

## 1. Head-pose estimation

AdaptDrive uses MediaPipe Face Landmarker to estimate head orientation from a standard webcam. Its facial transformation matrix is converted into yaw, pitch and roll angles.

At startup, 30 valid frames establish the neutral pose. All subsequent measurements are relative to this baseline:

\[
\theta_{\text{relative}}=\theta_{\text{measured}}-\theta_{\text{neutral}}
\]

## 2. Signal filtering

Yaw, pitch and roll are filtered independently to reduce measurement noise and involuntary fluctuations.

Three filters were evaluated:

- **Moving Average (MA):** 5-sample window; effective around 6 Hz but inconsistent across frequencies.
- **Exponential Moving Average (EMA):** \(\alpha=0.3\); lowest stationary standard deviation and consistent frequency response.
- **Kalman Filter:** Two-state position–velocity model; added complexity without sufficient improvement.

EMA was selected for the live pipeline:

\[
y_t=\alpha x_t+(1-\alpha)y_{t-1}
\]

Here, \(x_t\) is the new measurement and \(y_t\) is the filtered output.

## 3. Tracking-loss behaviour

When face tracking is lost, the system enters `STOP`, resets its filters and sets steering and speed commands to zero.

*This is currently a software stop. Physical motor braking has not been implemented or tested.*

## 4. Experimental limitations

- Filter tests used recorded head-pose measurements and synthetic sine waves, not clinical tremor data.
- Testing involved limited recording sessions and does not establish clinical effectiveness.
- Further evaluation across users, environments and control tasks is required.

## 5. Experimental results

Stationary standard deviation (degrees):

| Axis | Raw | MA | EMA | Kalman |
|---|---:|---:|---:|---:|
| Yaw | 0.4341 | 0.4212 | 0.4025 | 0.4869 |
| Pitch | 0.4587 | 0.4305 | 0.4047 | 0.5087 |
| Roll | 0.2498 | 0.2338 | 0.2265 | 0.2526 |

Synthetic frequency-sweep attenuation (%):

| Frequency | MA | EMA | Kalman |
|---:|---:|---:|---:|
| 2 Hz | 17.3 | 35.1 | 13.8 |
| 4 Hz | 56.9 | 59.2 | 55.1 |
| 6 Hz | 82.9 | 68.8 | 67.1 |
| 8 Hz | 71.5 | 71.9 | 69.7 |
| 10 Hz | 70.1 | 70.7 | 67.6 |
| 12 Hz | 75.8 | 73.5 | 69.6 |

EMA achieved the lowest stationary variation across all three axes and the most consistent overall frequency response. It was selected for its performance and simplicity.

## 6. Control system

Head movements are converted into normalised steering and speed commands ranging from \(-1\) to \(+1\).

- **Steering:** Roll; negative = left, positive = right.
- **Speed:** Pitch; looking down = reverse, looking up = forward.
- **Deadzone:** \(3^\circ\) around neutral to prevent small movements from triggering commands.
- **Maximum angle:** \(20^\circ\), beyond which the command is saturated.
- **Proportional mapping:** Converts head angles into command magnitudes.
- **Rate limiting:** Restricts how quickly commands change, producing smoother transitions.
- **Tracking loss:** Immediately resets both software commands to zero, bypassing rate limiting.

These are initial control parameters and may be adjusted following further testing.

## 7. Differential-drive vehicle simulation

The simulator models a two-wheel differential-drive robot.

The average of the left and right wheel velocities determines
linear velocity, while their difference determines angular velocity.

The vehicle follows the resulting circular trajectory using
exact differential-drive arc integration.

Turning is proportional to both steering input and driving speed.
This prevents the robot from unnecessarily rotating in place
during normal forward or reverse movement.

The simulator receives steering, speed and tracking status from
the existing webcam-based control pipeline.