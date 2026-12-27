
import pygame
import settings

class Player:
    def __init__(self, name, color, position=1):
        self.name = name
        self.color = color
        self.position = position
        self.offset = (0, 0)

    def move(self, steps):
        self.position += steps

        if self.position > 100:
            self.position = 100

    def draw(self, screen):
        cell_size = settings.WIDTH // 10

        row = (self.position - 1) // 10
        col = (self.position - 1) % 10

        if row % 2 == 0:
            col = 9 - col

        x = col * cell_size + cell_size // 2
        y = (9 - row) * cell_size + cell_size // 2

        x += self.offset[0]
        y += self.offset[1]

        pygame.draw.circle(
            screen,
            self.color,
            (x, y),
            15
        )

        pygame.draw.circle(
            screen,
            (30, 30, 30),
            (x, y),
            15,
            2
        )
