# AdaptDrive

**An open-source, low-cost head-controlled assistive driving research prototype.**

AdaptDrive explores how webcam-based head-pose tracking can provide an alternative control interface for people who have difficulty using conventional hand controls.

## How it works

A standard webcam captures the user's face. MediaPipe Face Landmarker estimates facial transformation data, which is converted into yaw, pitch and roll angles.

The software then:

1. Calibrates a neutral head position using 30 valid measurements.
2. Calculates head movement relative to that neutral position.
3. Applies an Exponential Moving Average filter to smooth the measurements.
4. Maps head movements to proportional steering and speed commands.
5. Monitors tracking validity and enters a software STOP state when tracking is lost.
6. Sends the control commands to a differential-drive vehicle simulator.

The simulator models a two-wheel differential-drive robot, using the individual wheel velocities to calculate its movement and turning trajectory.

## Current development status

**Implemented and tested in software**
- Webcam-based face tracking.
- Head-pose estimation using facial transformation matrices.
- Neutral-pose calibration.
- Relative yaw, pitch and roll calculation.
- EMA filtering.
- Signal-processing experiments, including filter comparisons and synthetic tremor tests.
- Proportional head-controlled steering and speed.
- Rate-limited control commands.
- Software STOP state on tracking loss.
- Two-wheel differential-drive vehicle simulation.
- Differential-drive arc integration.
- Webcam-to-simulator integration.
- Recorded testing datasets and simulation demonstrations.

**Planned**
- Python-to-ESP32 communication.
- Physical low-speed robot prototype.
- Motor-controller integration and hardware safety testing.

## Project structure

- `src/` — Main computer-vision, calibration, head-pose, filtering and control code.
- `experiments/` — Signal-processing experiments and analysis scripts.
- `data/` — Model asset and recorded datasets.
- `results/` — Experimental graphs.
- `firmware/` — Microcontroller firmware.
- `simulator/` — Differential-drive vehicle simulation.
- `docs/` — Design decisions and project documentation.
- `media/` — Testing and prototype evidence.

## Running the software

Python 3.10 is used for development.

Create and activate a virtual environment, install the dependencies from `requirements.txt`, and run the webcam-based tracking system:

```bash
python -m src.face_tracking
```

To launch the integrated head-controlled vehicle simulator:

```bash
python -m simulator.display
```

The webcam and the MediaPipe Face Landmarker model must be available.

## Limitations

The current prototype has been tested with webcam-based head tracking and a simulated differential-drive vehicle. Synthetic tremor experiments are simulations, not clinical evaluations.

Physical motor control has not yet been integrated or validated. The software STOP state is not a substitute for an independent physical emergency-stop mechanism.

AdaptDrive is a research prototype, not a road vehicle, wheelchair controller or certified medical device.

See `docs/design_decisions.md` for the engineering choices and experimental reasoning.