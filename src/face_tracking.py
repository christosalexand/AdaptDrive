import cv2
import mediapipe as mp
import time
import numpy as np
import csv

from src.camera import open_camera
from src.head_pose import estimate_head_pose
from src.calibration import SAMPLE_COUNT, calculate_neutral_pose
from src.filters import EMA

from src.control import update_control


def main(shared_state=None):
    BaseOptions = mp.tasks.BaseOptions
    FaceLandmarker = mp.tasks.vision.FaceLandmarker
    FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
    RunningMode = mp.tasks.vision.RunningMode

    options = FaceLandmarkerOptions(
        base_options=BaseOptions(
            model_asset_path="data/face_landmarker.task"
        ),
        running_mode=RunningMode.VIDEO,
        num_faces=1,
        output_facial_transformation_matrixes=True
    )

    camera = open_camera()
    last_timestamp = -1

    calibration_samples = []
    neutral_pose = None

    recording_phase = "idle"
    recorded_samples = []
    session_start = None

    filters = {
        "yaw": EMA(alpha=0.3),
        "pitch": EMA(alpha=0.3),
        "roll": EMA(alpha=0.3)
    }

    control_state = "STOP"

    current_steering = 0.0
    current_speed = 0.0
    last_control_time = time.monotonic()

    try:
        with FaceLandmarker.create_from_options(options) as landmarker:
            while shared_state is None or shared_state["running"]:
                success, frame = camera.read()

                if not success:
                    print("Could not read from webcam")
                    break

                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                mp_image = mp.Image(
                    image_format=mp.ImageFormat.SRGB,
                    data=rgb_frame
                )

                timestamp = time.monotonic_ns() // 1_000_000

                if timestamp <= last_timestamp:
                    timestamp = last_timestamp + 1

                last_timestamp = timestamp

                result = landmarker.detect_for_video(
                    mp_image, timestamp
                )

                tracking_valid = False

                if (
                    result.face_landmarks
                    and result.facial_transformation_matrixes
                ):
                    matrix = result.facial_transformation_matrixes[0]

                    if matrix.shape == (4, 4) and np.all(np.isfinite(matrix)):
                        tracking_valid = True
                        yaw, pitch, roll = estimate_head_pose(matrix)

                        if neutral_pose is None:
                            calibration_samples.append((yaw, pitch, roll))

                            if len(calibration_samples) == SAMPLE_COUNT:
                                neutral_pose = calculate_neutral_pose(
                                    calibration_samples
                                )

                                print(
                                    "\nCalibration complete!"
                                    f" Neutral pose: {neutral_pose}"
                                )
                            else:
                                print(
                                    f"Calibrating: "
                                    f"{len(calibration_samples)}/{SAMPLE_COUNT}",
                                    end="\r"
                                )

                        else:
                            relative_yaw = yaw - neutral_pose[0]
                            relative_pitch = pitch - neutral_pose[1]
                            relative_roll = roll - neutral_pose[2]

                            filtered_yaw = filters["yaw"].update(relative_yaw)
                            filtered_pitch = filters["pitch"].update(relative_pitch)
                            filtered_roll = filters["roll"].update(relative_roll)

                            now = time.monotonic()
                            dt = now - last_control_time
                            last_control_time = now

                            current_steering, current_speed = update_control(
                                filtered_roll,
                                filtered_pitch,
                                current_steering,
                                current_speed,
                                dt
)

                            control_state = "ACTIVE"

                            if recording_phase != "idle":
                                recorded_samples.append((
                                    time.monotonic() - session_start,
                                    recording_phase,
                                    relative_yaw,
                                    relative_pitch,
                                    relative_roll
                                ))

                            print(
                                f"Yaw: {filtered_yaw:6.2f} | "
                                f"Pitch: {filtered_pitch:6.2f} | "
                                f"Roll: {filtered_roll:6.2f} | "
                                f"Steering: {current_steering:+.2f} | "
                                f"Speed: {current_speed:+.2f} | "
                                f"State: {control_state}",
                                end="\r"
                            )

                if not tracking_valid:
                    if neutral_pose is None:
                        calibration_samples.clear()

                    for signal_filter in filters.values():
                        signal_filter.reset()

                    control_state = "STOP"
                    current_steering = 0.0
                    current_speed = 0.0
                    last_control_time = time.monotonic()

                    print("TRACKING LOST - STOP", end="\r")

                if shared_state is not None:
                    shared_state["steering"] = -current_steering
                    shared_state["speed"] = current_speed
                    shared_state["status"] = control_state

                height, width, _ = frame.shape

                for face in result.face_landmarks:
                    for landmark in face:
                        x = int(landmark.x * width)
                        y = int(landmark.y * height)

                        cv2.circle(frame, (x, y), 1, (0, 255, 0), -1)

                preview = cv2.flip(frame, 1)

                cv2.putText(
                    preview,
                    f"Steering: {current_steering:+.2f}",
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    preview,
                    f"Speed: {current_speed:+.2f}",
                    (20, 65),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    preview,
                    f"State: {control_state}",
                    (20, 95),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0) if control_state == "ACTIVE" else (0, 0, 255),
                    2
                )

                cv2.imshow("AdaptDrive - Face Tracking", preview)

                key = cv2.waitKey(1) & 0xFF

                if key == ord("1"):
                    if recording_phase == "idle":
                        session_start = time.monotonic()

                    recording_phase = "stationary"
                    print("\nRecording stationary measurements")

                elif key == ord("2"):
                    if recording_phase == "idle":
                        session_start = time.monotonic()

                    recording_phase = "movement"
                    print("\nRecording movement measurements")

                elif key == ord("0"):
                    recording_phase = "idle"
                    print("\nRecording paused")

                elif key == ord("q"):
                    break

    finally:
        camera.release()
        if recorded_samples:
            with open("data/head_pose_step_test_01.csv", "w", newline="") as file: # Change accordignly
                writer = csv.writer(file)

                writer.writerow([
                    "time_s",
                    "phase",
                    "yaw_deg",
                    "pitch_deg",
                    "roll_deg"
                ])

                writer.writerows(recorded_samples)

            print(
                f"Saved {len(recorded_samples)} measurements "
                "to data/head_pose_step_test_01.csv"
            )

        if shared_state is not None:
            shared_state["running"] = False
        
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
