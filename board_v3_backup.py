
import pygame
import settings

# WARNA
WHITE = (255, 255, 255)
LIGHT_BLUE = (220, 235, 255)
DARK_BLUE = (65, 100, 160)
BLACK = (35, 35, 35)
GREEN = (70, 180, 100)
RED = (230, 75, 75)
YELLOW = (255, 210, 80)

CELL_SIZE = settings.WIDTH // 10

# DATA ULAR DAN TANGGA
SNAKES = {
    16: 6,
    48: 30,
    64: 60,
    93: 73
}

LADDERS = {
    3: 22,
    8: 26,
    20: 41,
    36: 55,
    63: 81,
    71: 91
}


def get_cell_center(position):
    row = (position - 1) // 10
    col = (position - 1) % 10

    if row % 2 == 0:
        col = 9 - col

    x = col * CELL_SIZE + CELL_SIZE // 2
    y = (9 - row) * CELL_SIZE + CELL_SIZE // 2

    return x, y


def get_special_destination(position):
    if position in LADDERS:
        return LADDERS[position], "ladder"

    if position in SNAKES:
        return SNAKES[position], "snake"

    return position, None


def draw_board(screen):
    font = pygame.font.SysFont("Arial", 20, bold=True)

    for position in range(1, 101):
        x, y = get_cell_center(position)

        rect = pygame.Rect(
            x - CELL_SIZE // 2,
            y - CELL_SIZE // 2,
            CELL_SIZE,
            CELL_SIZE
        )

        color = (
            LIGHT_BLUE
            if ((position - 1) // 10) % 2 == 0
            else WHITE
        )

        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, DARK_BLUE, rect, 1)

        number = font.render(str(position), True, BLACK)
        screen.blit(number, (rect.x + 5, rect.y + 4))

    # TANGGA
    for start, end in LADDERS.items():
        start_pos = get_cell_center(start)
        end_pos = get_cell_center(end)

        pygame.draw.line(
            screen, GREEN, start_pos, end_pos, 8
        )

        pygame.draw.circle(screen, GREEN, start_pos, 7)
        pygame.draw.circle(screen, GREEN, end_pos, 7)

    # ULAR
    for start, end in SNAKES.items():
        start_pos = get_cell_center(start)
        end_pos = get_cell_center(end)

        pygame.draw.line(
            screen, RED, start_pos, end_pos, 9
        )

        pygame.draw.circle(screen, YELLOW, start_pos, 10)
        pygame.draw.circle(screen, RED, end_pos, 7)
