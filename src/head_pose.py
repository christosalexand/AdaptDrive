
import math
import numpy as np


def estimate_head_pose(matrix):
    rotation = matrix[:3, :3]

    # Remove the uniform scale from the rotation matrix.
    scale = np.linalg.norm(rotation) / math.sqrt(3)
    rotation = rotation / scale

    # Extract Euler angles using the Z-Y-X convention.
    yaw = math.asin(
        max(-1.0, min(1.0, -rotation[2, 0]))
    )

    pitch = math.atan2(
        rotation[2, 1],
        rotation[2, 2]
    )

    roll = math.atan2(
        rotation[1, 0],
        rotation[0, 0]
    )

    return (
        math.degrees(yaw),
        math.degrees(pitch),
        math.degrees(roll)
    )
