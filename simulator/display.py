import math
import pygame
import threading

from simulator.vehicle import Vehicle
from src.face_tracking import main as run_face_tracking
from src.esp32 import run_esp32


WIDTH = 1100
HEIGHT = 720
SCALE = 100

BACKGROUND = (15, 20, 30)
GRID = (29, 38, 51)
PANEL = (23, 31, 44)
WHITE = (230, 237, 245)
MUTED = (130, 146, 165)
BLUE = (55, 155, 235)
GREEN = (65, 205, 145)
DARK = (8, 12, 19)


def draw_grid(screen):
    for x in range(0, 850, 40):
        pygame.draw.line(screen, GRID, (x, 65), (x, HEIGHT))

    for y in range(65, HEIGHT, 40):
        pygame.draw.line(screen, GRID, (0, y), (850, y))


def draw_robot(screen, x, y, heading):
    robot = pygame.Surface((110, 150), pygame.SRCALPHA)

    pygame.draw.rect(robot, (55, 75, 100), (0, 0, 110, 150), border_radius=18)
    pygame.draw.rect(robot, BLUE, (10, 10, 90, 130), 2, border_radius=14)

    # Two driven wheels
    pygame.draw.rect(robot, DARK, (0, 40, 15, 65), border_radius=5)
    pygame.draw.rect(robot, DARK, (95, 40, 15, 65), border_radius=5)

    # Front caster and direction indicator
    pygame.draw.circle(robot, (175, 190, 205), (55, 12), 8)
    pygame.draw.polygon(robot, GREEN, [(55, 40), (46, 58), (64, 58)])

    rotated = pygame.transform.rotate(robot, -math.degrees(heading))
    rect = rotated.get_rect(center=(int(x), int(y)))
    screen.blit(rotated, rect)


def draw_panel(screen, font, small_font, values):
    pygame.draw.rect(screen, PANEL, (850, 65, 250, 655))
    screen.blit(font.render("TELEMETRY", True, WHITE), (875, 95))

    y = 155

    for label, value in values:
        screen.blit(small_font.render(label, True, MUTED), (875, y))

        colour = GREEN if label == "STATUS" and value == "ACTIVE" else WHITE
        screen.blit(font.render(value, True, colour), (875, y + 23))

        y += 82


def main():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("AdaptDrive | Vehicle Simulator")

    clock = pygame.time.Clock()
    title_font = pygame.font.SysFont("consolas", 25, bold=True)
    font = pygame.font.SysFont("consolas", 19, bold=True)
    small_font = pygame.font.SysFont("consolas", 13)

    vehicle = Vehicle()
    running = True

    shared_state = {
        "steering": 0.0,
        "speed": 0.0,
        "status": "STOP",
        "running": True
    }

    tracking_thread = threading.Thread(
        target=run_face_tracking,
        args=(shared_state,),
        daemon=True
    )

    tracking_thread.start()

    esp32_thread = threading.Thread(
        target=run_esp32,
        args=(shared_state,),
        daemon=True
    )

    esp32_thread.start()



    while running and tracking_thread.is_alive():
        dt = min(clock.tick(60) / 1000, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        steering = shared_state["steering"]
        speed = shared_state["speed"]
        status = shared_state["status"]


        # Convert normalised commands into wheel velocities.
        base_speed = speed * 1.0

        turn_speed = base_speed * steering * 0.25

        left_speed = base_speed + turn_speed
        right_speed = base_speed - turn_speed

        vehicle.update(left_speed, right_speed, dt)

        screen.fill(BACKGROUND)
        draw_grid(screen)

        screen.blit(title_font.render("ADAPTDRIVE", True, WHITE), (30, 20))
        screen.blit(
            small_font.render("2WD VEHICLE SIMULATION", True, MUTED),
            (265, 30)
        )

        screen_x = 425 + vehicle.x * SCALE
        screen_y = 370 + vehicle.y * SCALE

        draw_robot(screen, screen_x, screen_y, vehicle.heading)

        values = [
            ("STATUS", status),
            ("STEERING", f"{steering:.2f}"),
            ("SPEED", f"{speed:.2f}"),
            ("LEFT WHEEL", f"{left_speed:.2f} m/s"),
            ("RIGHT WHEEL", f"{right_speed:.2f} m/s"),
            ("HEADING", f"{math.degrees(vehicle.heading):.1f} deg"),
        ]

        draw_panel(screen, font, small_font, values)

        pygame.display.flip()

    shared_state["running"] = False

    tracking_thread.join(timeout=2)
    esp32_thread.join(timeout=2)

    pygame.quit()


if __name__ == "__main__":
    main()
