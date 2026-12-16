# Experiments

This directory contains experiments used to evaluate signal filtering for AdaptDrive's head-pose measurements.

## Filter comparison

`compare_filters.py`

Compares Moving Average, Exponential Moving Average and Kalman filtering using recorded head-pose data. It evaluates stationary measurement variability and plots the filtered signals.

## Step-response analysis

`analyse_step_response.py`

Compares the response of the filters during intentional head movement. It estimates the time taken for the filtered roll signal to move between 10% and 90% of its measured change.

These values describe the recorded signal's rise time, not total system or motor-control latency.

## Synthetic tremor suppression

`test_tremor.py`

Applies simulated sinusoidal oscillations at 2, 4, 6, 8, 10 and 12 Hz to the same baseline and compares the standard-deviation reduction achieved by each filter.

This is a mathematical simulation, not clinical tremor data.

## Reproducing the experiments

Run the scripts from the repository root using the project's Python environment:

```bash
python -m experiments.compare_filters
python -m experiments.analyse_step_response
python -m experiments.test_tremor
```

The scripts use datasets in `data/` and save graphs in `results/filter_comparison/`.
