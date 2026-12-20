# AdaptDrive — Development Progress

## Milestone 1: Webcam capture

**Status:** Completed and tested

- Opened the laptop webcam using OpenCV.
- Captured and displayed live video frames.
- Added a horizontally mirrored preview.
- Verified that the webcam window opens and closes correctly.

## Milestone 2: Face tracking and head-pose estimation

**Status:** Completed and tested

- Integrated MediaPipe Face Landmarker.
- Extracted facial transformation matrices.
- Implemented yaw, pitch and roll estimation.
- Implemented neutral-pose calibration using 30 valid measurements.
- Calculated head movements relative to the calibrated neutral position.
- Added tracking-loss detection.

## Milestone 3: Signal processing

**Status:** Completed and tested

- Recorded head-pose measurements.
- Compared Moving Average, Exponential Moving Average and Kalman filtering.
- Evaluated stationary noise, step response and synthetic tremor attenuation.
- Selected EMA with alpha = 0.3 for the live pipeline.
- Documented experimental results and limitations.

## Milestone 4: Control system

**Status:** Completed and tested

- Implemented proportional head-angle-to-command mapping.
- Mapped head roll to steering and pitch to speed.
- Added a 3-degree deadzone and 20-degree maximum control angle.
- Implemented rate limiting for smoother command transitions.
- Added software STOP behaviour when tracking is lost.
- Tested live webcam-based control.

## Milestone 5: Vehicle simulation

**Status:** Completed and tested; pending Git commit

- Implemented a 2D differential-drive vehicle simulator.
- Designed a visual interface with vehicle telemetry.
- Integrated the existing webcam-based control pipeline.
- Implemented shared control-state communication between tracking and simulation.
- Implemented differential-drive wheel-speed calculations.
- Added exact differential-drive arc integration.
- Implemented speed-dependent proportional steering.
- Recorded a head-controlled simulation demonstration.

## Next milestone: ESP32 communication

**Status:** Planned

- Develop a communication protocol between Python and ESP32.
- Transmit steering and speed commands.
- Validate command handling and tracking-loss behaviour.
- Prepare for physical motor-controller integration.

## Hardware prototype

**Status:** Planned

- Assemble the 2WD robot chassis.
- Integrate the ESP32 and motor driver.
- Implement and test physical motor control.
- Validate hardware safety and stopping behaviour.

## Development environment

- Python: 3.10.11
- OpenCV: 5.1.0
- MediaPipe: 1.3.0
- NumPy: 2.2.6