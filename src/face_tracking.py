
import cv2
import mediapipe as mp
import time
import numpy as np

from src.camera import open_camera
from src.head_pose import estimate_head_pose
from src.calibration import SAMPLE_COUNT, calculate_neutral_pose


def main():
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

    try:
        with FaceLandmarker.create_from_options(options) as landmarker:
            while True:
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

                if (
                    result.face_landmarks
                    and result.facial_transformation_matrixes
                ):
                    matrix = result.facial_transformation_matrixes[0]

                    if matrix.shape == (4, 4) and np.all(np.isfinite(matrix)):
                        yaw, pitch, roll = estimate_head_pose(matrix)

                        if neutral_pose is None:
                            calibration_samples.append(
                                (yaw, pitch, roll)
                            )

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

                            print(
                                f"Yaw: {relative_yaw:6.2f} | "
                                f"Pitch: {relative_pitch:6.2f} | "
                                f"Roll: {relative_roll:6.2f}",
                                end="\r"
                            )

                    elif neutral_pose is None:
                        calibration_samples.clear()

                else:
                    if neutral_pose is None:
                        calibration_samples.clear()

                    print(
                        "TRACKING LOST - STOP",
                        end="\r"
                    )

                height, width, _ = frame.shape

                for face in result.face_landmarks:
                    for landmark in face:
                        x = int(landmark.x * width)
                        y = int(landmark.y * height)

                        cv2.circle(frame, (x, y), 1, (0, 255, 0), -1)

                preview = cv2.flip(frame, 1)
                cv2.imshow("AdaptDrive - Face Tracking", preview)

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
