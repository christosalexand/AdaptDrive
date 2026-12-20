import math


class Vehicle:
    def __init__(self, track_width=0.15):
        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0
        self.track_width = track_width

    def update(self, left_speed, right_speed, dt):
        velocity = (left_speed + right_speed) / 2
        angular_velocity = (
            left_speed - right_speed
        ) / self.track_width

        if abs(angular_velocity) < 1e-6:
            self.x += velocity * math.sin(self.heading) * dt
            self.y -= velocity * math.cos(self.heading) * dt
        else:
            new_heading = self.heading + angular_velocity * dt

            self.x += (
                velocity / angular_velocity
            ) * (
                math.cos(self.heading) - math.cos(new_heading)
            )

            self.y += (
                velocity / angular_velocity
            ) * (
                math.sin(self.heading) - math.sin(new_heading)
            )

            self.heading = new_heading
