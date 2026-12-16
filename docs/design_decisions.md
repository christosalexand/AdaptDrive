# AdaptDrive — Design Decisions

## 1. Head-pose estimation

AdaptDrive estimates head orientation from a standard webcam using MediaPipe Face Landmarker. The facial transformation matrix is converted into yaw, pitch, and roll angles.

At startup, the system captures 30 valid frames to establish a neutral resting pose. Subsequent angles are measured relative to this baseline so control responds to head movement rather than posture:

$$\theta_{\text{relative}} = \theta_{\text{measured}} - \theta_{\text{neutral}}$$

## 2. Signal filtering

Because raw head-pose tracking fluctuates with small involuntary movements and webcam noise, yaw, pitch, and roll are filtered independently.

I tested three filters in a separate `experiment` script:
* **Moving Average (MA):** 5-sample window. Attenuated well around 6 Hz, but its response varied across other frequencies.
* **Exponential Moving Average (EMA):** $\alpha = 0.3$. Gave the lowest stationary standard deviation on recorded step tests and steady attenuation on simulated tremor frequencies.
* **Kalman filter:** Two-state (position and velocity). Added complexity without a meaningful performance gain over EMA for this setup.

I chose **EMA ($\alpha = 0.3$)** for the live pipeline because it performed slightly better and stays simple to tune:

$$y_t = \alpha x_t + (1 - \alpha)y_{t-1}$$

where $x_t$ is the current measurement and $y_t$ is the filtered output.

## 3. Tracking-loss behaviour

If MediaPipe loses the face transformation matrix, the software switches to a `STOP` state and resets the filters so stale values are never sent as active steering commands.

*Note: `STOP` is currently a software state only; physical motor braking is not yet wired up or tested.*

## 4. Experimental limitations

* Filter benchmarks used recorded head-pose sessions and synthetic sine waves to simulate tremors, not clinical patient data.
* These tests validate basic signal behavior, not clinical effectiveness. More testing is needed across different users, lighting/camera setups, and driving tasks.



## 5. Experimental results supporting the filter choice

In the recorded step-test dataset, stationary standard deviations were:

| Axis | Raw | Moving Average | EMA | Kalman |
|---|---:|---:|---:|---:|
| Yaw | 0.4341° | 0.4212° | 0.4025° | 0.4869° |
| Pitch | 0.4587° | 0.4305° | 0.4047° | 0.5087° |
| Roll | 0.2498° | 0.2338° | 0.2265° | 0.2526° |

In the synthetic frequency sweep, the percentage reduction in standard deviation was:

| Frequency | Moving Average | EMA | Kalman |
|---:|---:|---:|---:|
| 2 Hz | 17.3% | 35.1% | 13.8% |
| 4 Hz | 56.9% | 59.2% | 55.1% |
| 6 Hz | 82.9% | 68.8% | 67.1% |
| 8 Hz | 71.5% | 71.9% | 69.7% |
| 10 Hz | 70.1% | 70.7% | 67.6% |
| 12 Hz | 75.8% | 73.5% | 69.6% |

The Moving Average performed best at 6 Hz, while EMA provided more consistent results across the tested frequencies. EMA also produced the lowest stationary standard deviation across all three recorded axes.

Based on these results and its simpler implementation, EMA with α = 0.3 was selected for the current real-time pipeline.
