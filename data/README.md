# Data and Model Assets

## Face Landmarker model

`face_landmarker.task` is an externally provided MediaPipe model asset used by the Face Landmarker task.

It is a third-party dependency and was not developed as part of AdaptDrive.

## Recorded datasets

### `head_pose_pilot_01.csv`

Initial webcam head-pose dataset containing stationary and movement measurements. Used for preliminary filter comparisons.

### `head_pose_step_test_01.csv`

A separate recording containing stationary measurements and deliberate left/right head-roll movements. Used for filter comparison and step-response analysis.

Both datasets contain time, recording phase and relative yaw, pitch and roll measurements in degrees.

The recordings are experimental data collected during development. They are not clinical datasets.
