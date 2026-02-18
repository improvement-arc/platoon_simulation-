import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 800, 500
CAR_WIDTH, CAR_HEIGHT = 50, 30
NUM_LANES = 3
CARS_PER_PLATOON = 5
LANE_SPACING = 80
SAFE_DISTANCE = 80
MIN_SPEED, MAX_SPEED = 1, 2
LANES = [HEIGHT // 2 - LANE_SPACING, HEIGHT // 2, HEIGHT // 2 + LANE_SPACING]

# Colors
WHITE = (255, 255, 255)
GRAY = (169, 169, 169)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
BLACK = (0, 0, 0)

# Setup screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Multi-Platoon Detection Simulation")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 20)


class Car:
    def __init__(self, x, y, lane):
        self.x = x
        self.y = y
        self.lane = lane
        self.speed = random.uniform(MIN_SPEED, MAX_SPEED)
        self.target_speed = self.speed
        self.color = BLUE
        self.lane_changing = False
        self.new_lane = None
        self.lane_change_progress = 0
        self.rect = pygame.Rect(x, y, CAR_WIDTH, CAR_HEIGHT)

    def update_rect(self):
        self.rect.update(self.x, self.y, CAR_WIDTH, CAR_HEIGHT)

    def update(self, index, platoon, all_cars):
        # Update speed based on front car
        if index > 0:
            front_car = platoon[index - 1]
            gap = front_car.x - self.x - CAR_WIDTH  # Consider car length
            if gap > SAFE_DISTANCE * 1.5:
                self.target_speed = min(self.target_speed + 0.05, MAX_SPEED)
                self.color = RED
            elif gap < SAFE_DISTANCE:
                self.target_speed = max(self.target_speed - 0.1, MIN_SPEED)
                self.color = ORANGE
            else:
                self.target_speed = front_car.speed
                self.color = GREEN
        else:
            self.target_speed = min(self.target_speed + 0.02, MAX_SPEED)

        # Smooth speed adjustment
        self.speed += (self.target_speed - self.speed) * 0.1
        self.x += self.speed

        # Handle lane changing
        if self.lane_changing:
            self.smooth_lane_change()

        # Wrap around screen
        if self.x > WIDTH:
            self.x = -CAR_WIDTH
            # Ensure no overlap when wrapping
            for car in all_cars:
                if car != self and car.lane == self.lane and car.x < 0:
                    self.x = car.x - CAR_WIDTH - 5

        self.update_rect()

    def can_change_lane(self, direction, all_cars):
        current_index = LANES.index(self.lane)
        target_index = current_index - 1 if direction == "left" else current_index + 1

        if not 0 <= target_index < len(LANES):
            return False

        target_lane = LANES[target_index]

        # Check for cars in target lane
        for car in all_cars:
            if car.lane == target_lane and abs(car.x - self.x) < SAFE_DISTANCE * 1.5:
                return False

        return True

    def change_lane(self, direction, all_cars):
        if not self.lane_changing and self.can_change_lane(direction, all_cars):
            current_index = LANES.index(self.lane)
            target_index = current_index - 1 if direction == "left" else current_index + 1
            self.new_lane = LANES[target_index]
            self.lane_changing = True
            self.lane_change_progress = 0
            self.color = YELLOW
            return True
        return False

    def smooth_lane_change(self):
        if self.lane_change_progress < 1:
            self.y += (self.new_lane - self.lane) * 0.1
            self.lane_change_progress += 0.1
            self.update_rect()
        else:
            self.y = self.new_lane
            self.lane = self.new_lane
            self.lane_changing = False
            self.update_rect()

    def draw(self):
        pygame.draw.rect(screen, self.color, self.rect)
        speed_text = font.render(f"{self.speed:.1f}", True, BLACK)
        screen.blit(speed_text, (self.x + 15, self.y + 5))


def create_platoons():
    platoons = []
    for lane in LANES:
        platoon = []
        for i in range(CARS_PER_PLATOON):
            # Space cars initially with safe distance
            x = -CAR_WIDTH - i * (SAFE_DISTANCE + CAR_WIDTH)
            car = Car(x, lane, lane)
            platoon.append(car)
        platoons.append(platoon)
    return platoons


def draw_road():
    screen.fill(WHITE)
    # Draw road
    pygame.draw.rect(screen, GRAY, (0, HEIGHT // 2 - LANE_SPACING - 20, WIDTH, LANE_SPACING * 2 + 40))
    # Draw lane markers
    for i in range(0, WIDTH, 40):
        pygame.draw.rect(screen, WHITE, (i, HEIGHT // 2 - LANE_SPACING, 20, 5))
        pygame.draw.rect(screen, WHITE, (i, HEIGHT // 2, 20, 5))
        pygame.draw.rect(screen, WHITE, (i, HEIGHT // 2 + LANE_SPACING, 20, 5))


def main():
    platoons = create_platoons()
    selected_car = None
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                for platoon in platoons:
                    for car in platoon:
                        if car.rect.collidepoint(mx, my):
                            selected_car = car
                            break
            elif event.type == pygame.KEYDOWN and selected_car:
                if event.key == pygame.K_LEFT:
                    selected_car.change_lane("left", [car for platoon in platoons for car in platoon])
                elif event.key == pygame.K_RIGHT:
                    selected_car.change_lane("right", [car for platoon in platoons for car in platoon])

        # Update all cars
        all_cars = [car for platoon in platoons for car in platoon]
        for platoon in platoons:
            for i, car in enumerate(platoon):
                car.update(i, platoon, all_cars)

        # Draw everything
        draw_road()
        for platoon in platoons:
            for car in platoon:
                car.draw()

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()