import pygame
import settings
import math

# PALET WARNA VIBRANT
WHITE = (255, 255, 255)
BLACK = (40, 45, 65)
NAVY = (35, 50, 85)

CORAL = (255, 107, 107)
TURQUOISE = (78, 205, 196)
YELLOW = (255, 230, 109)
BLUE = (84, 160, 255)
PURPLE = (170, 120, 255)
PINK = (255, 145, 190)

# WARNA TANGGA
WOOD = (155, 95, 45)
WOOD_LIGHT = (220, 160, 90)
WOOD_DARK = (105, 60, 30)

# WARNA ULAR
SNAKE_GREEN = (70, 190, 100)
SNAKE_DARK = (35, 120, 65)
SNAKE_BELLY = (190, 235, 145)
SNAKE_EYE = WHITE
SNAKE_PUPIL = BLACK
SNAKE_TONGUE = (235, 65, 100)

CELL_SIZE = settings.CELL_SIZE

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

    x = settings.BOARD_X + col * CELL_SIZE + CELL_SIZE // 2
    y = settings.BOARD_Y + (9 - row) * CELL_SIZE + CELL_SIZE // 2

    return x, y


def get_special_destination(position):
    if position in LADDERS:
        return LADDERS[position], "ladder"

    if position in SNAKES:
        return SNAKES[position], "snake"

    return position, None


def draw_ladder(screen, start, end):
    x1, y1 = start
    x2, y2 = end

    dx = x2 - x1
    dy = y2 - y1
    length = math.hypot(dx, dy)

    if length == 0:
        return

    # Pendekkan ujung tangga sedikit agar tidak menutupi angka kotak.
    ux, uy = dx / length, dy / length
    inset = 12
    x1 += ux * inset
    y1 += uy * inset
    x2 -= ux * inset
    y2 -= uy * inset

    dx = x2 - x1
    dy = y2 - y1
    length = math.hypot(dx, dy)
    px = -dy / length
    py = dx / length
    rail_distance = 12

    for side in (-1, 1):
        offset_x = px * rail_distance * side
        offset_y = py * rail_distance * side
        rail_start = (int(x1 + offset_x), int(y1 + offset_y))
        rail_end = (int(x2 + offset_x), int(y2 + offset_y))

        pygame.draw.line(screen, WOOD_DARK, rail_start, rail_end, 10)
        pygame.draw.line(screen, WOOD_LIGHT, rail_start, rail_end, 6)

    rung_count = max(4, int(length / 22))
    for i in range(1, rung_count):
        t = i / rung_count
        center_x = x1 + dx * t
        center_y = y1 + dy * t
        left = (int(center_x - px * rail_distance), int(center_y - py * rail_distance))
        right = (int(center_x + px * rail_distance), int(center_y + py * rail_distance))
        pygame.draw.line(screen, WOOD_DARK, left, right, 7)
        pygame.draw.line(screen, WOOD_LIGHT, left, right, 4)


def draw_snake(screen, start, end):
    x1, y1 = start
    x2, y2 = end

    dx = x2 - x1
    dy = y2 - y1
    length = math.hypot(dx, dy)

    if length == 0:
        return

    ux, uy = dx / length, dy / length
    px, py = -uy, ux

    # Sisakan ruang di kedua ujung agar kepala dan ekor tidak terpotong.
    inset = 13
    sx, sy = x1 + ux * inset, y1 + uy * inset
    ex, ey = x2 - ux * inset, y2 - uy * inset
    sdx, sdy = ex - sx, ey - sy

    points = []
    for i in range(41):
        t = i / 40
        curve = math.sin(t * math.pi * 3) * 7
        x = sx + sdx * t + px * curve
        y = sy + sdy * t + py * curve
        points.append((int(x), int(y)))

    pygame.draw.lines(screen, SNAKE_DARK, False, points, 15)
    pygame.draw.lines(screen, SNAKE_GREEN, False, points, 10)
    pygame.draw.lines(screen, SNAKE_BELLY, False, points, 3)

    head_x, head_y = points[0]
    head_angle_x, head_angle_y = ux, uy

    pygame.draw.circle(screen, SNAKE_DARK, (head_x, head_y), 13)
    pygame.draw.circle(screen, SNAKE_GREEN, (head_x, head_y), 10)

    eye_forward = 3
    eye_side = 4
    eye1 = (int(head_x + head_angle_x * eye_forward + px * eye_side),
            int(head_y + head_angle_y * eye_forward + py * eye_side))
    eye2 = (int(head_x + head_angle_x * eye_forward - px * eye_side),
            int(head_y + head_angle_y * eye_forward - py * eye_side))

    for eye in (eye1, eye2):
        pygame.draw.circle(screen, SNAKE_EYE, eye, 4)
        pygame.draw.circle(screen, SNAKE_PUPIL, eye, 2)

    tongue_start = (int(head_x + ux * 9), int(head_y + uy * 9))
    tongue_end = (int(head_x + ux * 17), int(head_y + uy * 17))
    pygame.draw.line(screen, SNAKE_TONGUE, tongue_start, tongue_end, 3)


def draw_board(screen):
    font = pygame.font.SysFont("Arial", 19, bold=True)

    colors = [CORAL, TURQUOISE, YELLOW, BLUE, PURPLE, PINK]

    for position in range(1, 101):
        x, y = get_cell_center(position)
        rect = pygame.Rect(
            x - CELL_SIZE // 2,
            y - CELL_SIZE // 2,
            CELL_SIZE,
            CELL_SIZE
        )

        if position == 1:
            color = (100, 220, 130)
        elif position == 100:
            color = (255, 200, 60)
        else:
            color = colors[((position - 1) // 10) % len(colors)]

        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, NAVY, rect, 2)

        number = font.render(str(position), True, BLACK)
        screen.blit(number, (rect.x + 5, rect.y + 4))

    # Tangga dan ular digambar di atas kotak, seperti versi sebelumnya.
    for start, end in LADDERS.items():
        draw_ladder(screen, get_cell_center(start), get_cell_center(end))

    for start, end in SNAKES.items():
        draw_snake(screen, get_cell_center(start), get_cell_center(end))
