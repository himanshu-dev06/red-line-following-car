# Car Simulation

import pygame
import math
import sys

# Basic Setup
WIDTH, HEIGHT = 1280, 720
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
RED = (230, 30, 30)
GREEN = (0, 200, 0)
BLUE = (30, 100, 230)
GRAY = (120, 120, 120)

# Display window
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Red line following car")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 18)


# Build the red line track
def build_track():
    track_surface = pygame.Surface((WIDTH, HEIGHT))
    track_surface.fill(WHITE)

    points = []
    num_points = 200
    for i in range(num_points + 1):
        t = i / num_points
        angle = t * 2 * math.pi

        # Red line track shape
        radius_x = 320 + 80 * math.sin(3 * angle)
        radius_y = 220 + 60 * math.cos(2 * angle)
        x = WIDTH // 2 + radius_x * math.cos(angle)
        y = HEIGHT // 2 + radius_y * math.sin(angle)
        points.append((x, y))

    # True = close the loop so the car has a continuous track to follow
    pygame.draw.lines(track_surface, RED, True, points, 8)
    return track_surface, points


track_surface, track_points = build_track()


# Car class
class Car:
    def __init__(self, x, y, angle=0):
        self.start_pos = (x, y)
        self.start_angle = angle
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = 2.5
        self.turn_speed = 3.0
        self.width = 35
        self.height = 20
        self.sensor_len = 40
        self.sensor_spread = 35
        self.last_turn = 0

        # How the car moves when W/S is held (separate from steering below)
        self.move_dir = 0  # -1 = reverse, 0 = stopped, 1 = forward

    def reset(self):
        self.x, self.y = self.start_pos
        self.angle = self.start_angle
        self.last_turn = 0
        self.move_dir = 0

    def get_sensor_points(self):
        """Return left, center, right sensor positions in front of the car."""
        sensors = {}
        for name, offset in (("left", -self.sensor_spread),
                              ("center", 0),
                              ("right", self.sensor_spread)):
            rad = math.radians(self.angle + offset)
            sx = self.x + self.sensor_len * math.cos(rad)
            sy = self.y + self.sensor_len * math.sin(rad)
            sensors[name] = (sx, sy)
        return sensors

    def is_red(self, pos):
        x, y = int(pos[0]), int(pos[1])
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            color = track_surface.get_at((x, y))[:3]
            return color[0] > 180 and color[1] < 100 and color[2] < 100
        return False

    def update(self, keys):
        # W = move forward, S = move backward, neither = stay put.
        # Steering below is still fully automatic based on the sensors.
        if keys[pygame.K_w]:
            self.move_dir = 1
        elif keys[pygame.K_s]:
            self.move_dir = -1
        else:
            self.move_dir = 0

        sensors = self.get_sensor_points()
        left_on = self.is_red(sensors["left"])
        center_on = self.is_red(sensors["center"])
        right_on = self.is_red(sensors["right"])

        if left_on and not right_on:
            self.angle -= self.turn_speed
            self.last_turn = -1
        elif right_on and not left_on:
            self.angle += self.turn_speed
            self.last_turn = 1
        elif center_on and not left_on and not right_on:
            pass
        elif not left_on and not center_on and not right_on:
            self.angle += self.turn_speed * self.last_turn

        if self.move_dir != 0:
            rad = math.radians(self.angle)
            self.x += self.move_dir * self.speed * math.cos(rad)
            self.y += self.move_dir * self.speed * math.sin(rad)

        return sensors, left_on, center_on, right_on

    def draw(self, surface):
        car_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.rect(car_surface, BLUE, (0, 0, self.width, self.height), border_radius=4)
        pygame.draw.rect(car_surface, BLACK, (0, 0, self.width, self.height), 2, border_radius=4)
        pygame.draw.circle(car_surface, (255, 220, 0), (self.width - 4, self.height // 2), 3)

        rotated = pygame.transform.rotate(car_surface, -self.angle)
        rect = rotated.get_rect(center=(self.x, self.y))
        surface.blit(rotated, rect)


# Place the car on the starting point of the track, facing along it
start_x, start_y = track_points[0]
next_x, next_y = track_points[3]
start_angle = math.degrees(math.atan2(next_y - start_y, next_x - start_x))
car = Car(start_x, start_y, start_angle)


def main():
    show_sensors = True
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    car.reset()
                elif event.key == pygame.K_TAB:
                    show_sensors = not show_sensors

        keys = pygame.key.get_pressed()
        sensors, left_on, center_on, right_on = car.update(keys)

        screen.blit(track_surface, (0, 0))
        car.draw(screen)

        if show_sensors:
            for name, pos in sensors.items():
                on = {"left": left_on, "center": center_on, "right": right_on}[name]
                color = GREEN if on else GRAY
                pygame.draw.circle(screen, color, (int(pos[0]), int(pos[1])), 5)

        info_lines = [
            "W = forward   S = backward   R = reset   TAB = toggle sensors   ESC = quit",
            f"Left: {'RED' if left_on else '-'}   Center: {'RED' if center_on else '-'}   Right: {'RED' if right_on else '-'}",
        ]
        for i, line in enumerate(info_lines):
            text = font.render(line, True, BLACK)
            screen.blit(text, (10, 10 + i * 22))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()