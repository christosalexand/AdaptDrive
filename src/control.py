def map_angle(angle, deadzone=3.0, max_angle=20.0):
    if max_angle <= deadzone:
        raise ValueError("Maximum angle must exceed deadzone")

    if abs(angle) <= deadzone:
        return 0.0

    magnitude = (abs(angle) - deadzone) / (max_angle - deadzone)

    magnitude = min(magnitude, 1.0)

    return magnitude if angle > 0 else -magnitude


def map_speed(pitch, deadzone=3.0, max_angle=20.0):
    return -map_angle(pitch, deadzone, max_angle)


def limit_rate(target, current, max_rate, dt):
    if max_rate <= 0 or dt < 0:
        raise ValueError("Rate must be positive and time cannot be negative")

    if dt == 0:
        return current

    max_change = max_rate * dt
    difference = target - current

    difference = max(-max_change, min(difference, max_change))

    return current + difference


STEERING_RATE = 2.0
SPEED_RATE = 2.0


def update_control(roll, pitch, current_steering, current_speed, dt,
                   tracking_valid=True):

    # If tracking is lost, the car should stop
    if not tracking_valid:
        return 0.0, 0.0

    target_steering = map_angle(roll)
    target_speed = map_speed(pitch)

    steering = limit_rate(
        target_steering, current_steering, STEERING_RATE, dt
    )

    speed = limit_rate(
        target_speed, current_speed, SPEED_RATE, dt
    )

    return steering, speed
