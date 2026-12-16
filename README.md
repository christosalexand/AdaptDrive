# AdaptDrive

**An open-source, low-cost head-controlled assistive driving research prototype.**

AdaptDrive explores how webcam-based head-pose tracking can provide an alternative control interface for people who have difficulty using conventional hand controls.

## How it works

A standard webcam captures the user's face. MediaPipe Face Landmarker estimates facial transformation data, which is converted into yaw, pitch and roll angles.

The software then:

1. Calibrates a neutral head position using 30 valid measurements.
2. Calculates head movement relative to that neutral position.
3. Applies an Exponential Moving Average filter to smooth the measurements.
4. Monitors tracking validity and enters a software STOP state when tracking is lost.

The current software prototype demonstrates camera capture, head-pose estimation, calibration, filtering and tracking-loss handling.

## Current development status

**Implemented and tested in software**
- Webcam-based face tracking.
- Head-pose estimation using facial transformation matrices.
- Neutral-pose calibration.
- Relative yaw, pitch and roll calculation.
- EMA filtering.
- Software STOP state on tracking loss.
- Recorded datasets and filter comparison experiments.

**Planned**
- Mapping head movement to steering and speed commands.
- Physical low-speed robot prototype.
- Motor-controller integration and hardware safety testing.

AdaptDrive is a research prototype, not a road vehicle, wheelchair controller or certified medical device.

## Project structure

- `src/` — Main computer-vision, calibration, head-pose, filtering and control code.
- `experiments/` — Signal-processing experiments and analysis scripts.
- `data/` — Model asset and recorded datasets.
- `results/` — Experimental graphs.
- `firmware/` — Planned microcontroller firmware.
- `simulator/` — Vehicle simulation code.
- `docs/` — Design decisions and project documentation.
- `media/` — Testing and prototype evidence.

## Running the software

Python 3.10 is used for development.

Create and activate a virtual environment, install the dependencies from `requirements.txt`, and run:

```bash
python -m src.face_tracking
```

The webcam and the MediaPipe Face Landmarker model must be available.

## Limitations

The current prototype has been tested with webcam-based head tracking and recorded measurements. Synthetic tremor experiments are simulations, not clinical evaluations. Physical motor control has not yet been integrated or validated.

See `docs/design_decisions.md` for the engineering choices and experimental reasoning.
