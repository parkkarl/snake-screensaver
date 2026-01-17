#!/usr/bin/env python3
"""
Snake screensaver - auto-play or manual with arrow keys
Pure black background for OLED screens
Press ESC to exit
"""

import pygame
import random
import sys

# Settings
CELL_SIZE = 20
GRID_COLOR = (0, 0, 0)  # Pure black
SNAKE_COLOR = (140, 140, 140)  # Gray
FOOD_COLOR = (140, 140, 140)  # Gray
FPS_AUTO = 6  # Slow auto movement
FPS_MANUAL = 10  # Slightly faster when playing
AUTO_TIMEOUT = 10000  # 10 seconds without input -> auto mode

class SnakeGame:
    def __init__(self):
        pygame.init()

        # Fullscreen with black
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        pygame.display.set_caption("Snake")
        pygame.mouse.set_visible(False)

        self.width, self.height = self.screen.get_size()
        self.cols = self.width // CELL_SIZE
        self.rows = self.height // CELL_SIZE

        self.clock = pygame.time.Clock()
        self.reset_game()

    def reset_game(self):
        # Start in center
        start_x = self.cols // 2
        start_y = self.rows // 2
        self.snake = [(start_x - i, start_y) for i in range(4)]
        self.direction = (1, 0)  # Moving right
        self.next_direction = self.direction
        self.food = self.spawn_food()

        self.auto_mode = True
        self.last_input_time = 0
        self.grow = False

    def spawn_food(self):
        while True:
            pos = (random.randint(0, self.cols - 1), random.randint(0, self.rows - 1))
            if pos not in self.snake:
                return pos

    def get_auto_direction(self):
        head = self.snake[0]
        fx, fy = self.food
        hx, hy = head

        dx = fx - hx
        dy = fy - hy

        possible = []
        if dx > 0: possible.append((1, 0))
        elif dx < 0: possible.append((-1, 0))
        if dy > 0: possible.append((0, 1))
        elif dy < 0: possible.append((0, -1))

        if not possible:
            possible = [(1, 0), (-1, 0), (0, 1), (0, -1)]

        # Don't reverse
        reverse = (-self.direction[0], -self.direction[1])
        possible = [d for d in possible if d != reverse]

        # Avoid self-collision
        safe = []
        for d in possible:
            next_pos = (head[0] + d[0], head[1] + d[1])
            if next_pos not in self.snake[:-1]:
                safe.append(d)

        if safe:
            # Small random chance for variety
            if random.random() < 0.1 and len(safe) > 1:
                return random.choice(safe)
            return safe[0]
        elif possible:
            return possible[0]
        return self.direction

    def update(self):
        # Auto mode direction
        if self.auto_mode:
            self.next_direction = self.get_auto_direction()

        self.direction = self.next_direction

        # Move head
        head = self.snake[0]
        new_head = (
            (head[0] + self.direction[0]) % self.cols,
            (head[1] + self.direction[1]) % self.rows
        )

        # Check self collision - reset in auto, game over visual in manual
        if new_head in self.snake:
            if self.auto_mode:
                self.reset_game()
                return
            else:
                # Flash and reset
                self.reset_game()
                return

        self.snake.insert(0, new_head)

        # Check food
        if new_head == self.food:
            self.food = self.spawn_food()
            if not self.auto_mode:
                self.grow = True

        # Remove tail (unless growing)
        if self.grow:
            self.grow = False
        else:
            self.snake.pop()

        # Auto-mode: keep snake at fixed length
        if self.auto_mode and len(self.snake) > 6:
            self.snake.pop()

    def draw(self):
        self.screen.fill(GRID_COLOR)

        # Draw food
        fx, fy = self.food
        pygame.draw.rect(self.screen, FOOD_COLOR,
                        (fx * CELL_SIZE + 2, fy * CELL_SIZE + 2,
                         CELL_SIZE - 4, CELL_SIZE - 4))

        # Draw snake
        for x, y in self.snake:
            pygame.draw.rect(self.screen, SNAKE_COLOR,
                           (x * CELL_SIZE + 1, y * CELL_SIZE + 1,
                            CELL_SIZE - 2, CELL_SIZE - 2))

        pygame.display.flip()

    def handle_input(self):
        current_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

                new_dir = None
                if event.key == pygame.K_UP:
                    new_dir = (0, -1)
                elif event.key == pygame.K_DOWN:
                    new_dir = (0, 1)
                elif event.key == pygame.K_LEFT:
                    new_dir = (-1, 0)
                elif event.key == pygame.K_RIGHT:
                    new_dir = (1, 0)

                if new_dir:
                    # Don't allow reversing
                    if (new_dir[0] != -self.direction[0] or
                        new_dir[1] != -self.direction[1]):
                        self.next_direction = new_dir
                        self.auto_mode = False
                        self.last_input_time = current_time

        # Return to auto mode after timeout
        if not self.auto_mode and current_time - self.last_input_time > AUTO_TIMEOUT:
            self.auto_mode = True
            # Trim snake back to auto length
            while len(self.snake) > 6:
                self.snake.pop()

        return True

    def run(self):
        running = True
        while running:
            running = self.handle_input()
            self.update()
            self.draw()

            fps = FPS_AUTO if self.auto_mode else FPS_MANUAL
            self.clock.tick(fps)

        pygame.quit()


if __name__ == "__main__":
    game = SnakeGame()
    game.run()
