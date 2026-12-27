
import pygame
import settings
import board
import player
import random
import math


# ==========================================
# FUNGSI GAMBAR DADU
# ==========================================

def draw_dice(screen, value, center_x, center_y, size=65):
    dice_color = (255, 255, 255)
    dot_color = (35, 45, 65)

    dice_rect = pygame.Rect(
        center_x - size // 2,
        center_y - size // 2,
        size,
        size
    )

    # Bayangan dadu
    shadow_rect = dice_rect.move(3, 4)

    pygame.draw.rect(
        screen,
        (190, 190, 200),
        shadow_rect,
        border_radius=14
    )

    # Badan dadu
    pygame.draw.rect(
        screen,
        dice_color,
        dice_rect,
        border_radius=14
    )

    # Garis pinggir
    pygame.draw.rect(
        screen,
        (35, 45, 65),
        dice_rect,
        width=2,
        border_radius=14
    )

    # Posisi titik
    offset = size // 4

    positions = {
        1: [(0, 0)],
        2: [(-1, -1), (1, 1)],
        3: [(-1, -1), (0, 0), (1, 1)],
        4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
        5: [(-1, -1), (1, -1), (0, 0),
            (-1, 1), (1, 1)],
        6: [(-1, -1), (1, -1), (-1, 0),
            (1, 0), (-1, 1), (1, 1)]
    }

    # Gambar titik dadu
    for px, py in positions.get(value, []):
        dot_x = center_x + px * offset
        dot_y = center_y + py * offset

        pygame.draw.circle(
            screen,
            dot_color,
            (dot_x, dot_y),
            size // 13
        )


# ==========================================
# INISIALISASI GAME
# ==========================================

pygame.init()

screen = pygame.display.set_mode(
    (settings.WIDTH, settings.HEIGHT)
)

pygame.display.set_caption("Snake and Ladder V6")

clock = pygame.time.Clock()


# ==========================================
# FONT
# ==========================================

button_font = pygame.font.SysFont("Arial", 28, bold=True)
info_font = pygame.font.SysFont("Arial", 24, bold=True)
message_font = pygame.font.SysFont("Arial", 20, bold=True)


# ==========================================
# TOMBOL
# ==========================================

button_rect = pygame.Rect(250, 620, 200, 60)


# ==========================================
# PEMAIN
# ==========================================

player1 = player.Player("Player 1", (255, 60, 60))
player2 = player.Player("Player 2", (60, 120, 255))

player1.offset = (-10, 0)
player2.offset = (10, 0)

players = [player1, player2]

current_turn = 0


# ==========================================
# ANIMASI DADU
# ==========================================

rolling = False

dice_result = 1
target_result = 1

animation_start = 0
animation_duration = 1200

last_change = 0
change_interval = 80


# ==========================================
# ANIMASI BIDAK
# ==========================================

moving = False

move_start_time = 0
move_duration = 400

move_start_position = 1
move_total_steps = 0


# ==========================================
# ULAR DAN TANGGA
# ==========================================

special_moving = False

special_start_time = 0
special_duration = 900

special_start_position = 1
special_target_position = 1

special_type = None


# ==========================================
# PESAN
# ==========================================

message = ""
message_until = 0


# ==========================================
# GAME
# ==========================================

game_over = False
running = True


# ==========================================
# GAME LOOP
# ==========================================

while running:

    current_time = pygame.time.get_ticks()

    # --------------------------------------
    # INPUT
    # --------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                if (
                    button_rect.collidepoint(event.pos)
                    and not rolling
                    and not moving
                    and not special_moving
                    and not game_over
                ):

                    rolling = True

                    animation_start = current_time
                    last_change = current_time

                    target_result = random.randint(1, 6)

    # --------------------------------------
    # ANIMASI DADU
    # --------------------------------------

    if rolling:

        if current_time - last_change >= change_interval:

            dice_result = random.randint(1, 6)

            last_change = current_time

        if current_time - animation_start >= animation_duration:

            rolling = False

            dice_result = target_result

            current_player = players[current_turn]

            move_start_position = current_player.position

            move_total_steps = min(
                dice_result,
                100 - move_start_position
            )

            print("--------------------")
            print(current_player.name, "mendapat dadu:", dice_result)

            if move_total_steps > 0:

                moving = True
                move_start_time = current_time

            else:

                message = "Sudah di kotak 100!"
                message_until = current_time + 1500

                current_turn = (current_turn + 1) % 2

    # --------------------------------------
    # ANIMASI GERAK BIDAK
    # --------------------------------------

    if moving:

        elapsed = current_time - move_start_time

        total_duration = move_total_steps * move_duration

        if elapsed >= total_duration:

            current_player = players[current_turn]

            current_player.position = (
                move_start_position + move_total_steps
            )

            moving = False

            print("Posisi sekarang:", current_player.position)

            # CEK ULAR ATAU TANGGA
            destination, kind = board.get_special_destination(
                current_player.position
            )

            if kind is not None:

                special_start_position = current_player.position
                special_target_position = destination
                special_type = kind

                special_moving = True
                special_start_time = current_time

                if kind == "ladder":
                    message = "Naik tangga!"
                else:
                    message = "Aduh, terkena ular!"

                message_until = current_time + 1800

            else:

                if current_player.position == 100:

                    game_over = True

                    message = current_player.name + " MENANG!"

                    print(message)

                else:

                    current_turn = (current_turn + 1) % 2

    # --------------------------------------
    # ANIMASI ULAR DAN TANGGA
    # --------------------------------------

    if special_moving:

        elapsed = current_time - special_start_time

        progress = min(elapsed / special_duration, 1)

        current_player = players[current_turn]

        if progress >= 1:

            current_player.position = special_target_position

            special_moving = False

            print(
                current_player.name,
                "berpindah ke kotak",
                special_target_position
            )

            if special_target_position == 100:

                game_over = True

                message = current_player.name + " MENANG!"

            else:

                current_turn = (current_turn + 1) % 2

    # ======================================
    # GAMBAR LAYAR
    # ======================================

    screen.fill(settings.BACKGROUND)

    board.draw_board(screen)

    # --------------------------------------
    # GAMBAR BIDAK
    # --------------------------------------

    if moving:

        active_player = players[current_turn]

        other_player = players[(current_turn + 1) % 2]

        other_player.draw(screen)

        elapsed = current_time - move_start_time

        completed_steps = int(elapsed // move_duration)

        progress = (
            elapsed % move_duration
        ) / move_duration

        current_position = (
            move_start_position + completed_steps
        )

        next_position = current_position + 1

        start_x, start_y = active_player.get_center(
            current_position
        )

        end_x, end_y = active_player.get_center(
            next_position
        )

        smooth_progress = (
            1 - math.cos(progress * math.pi)
        ) / 2

        x = start_x + (end_x - start_x) * smooth_progress

        y = start_y + (end_y - start_y) * smooth_progress

        jump = math.sin(progress * math.pi) * 25

        y -= jump

        active_player.draw_at(screen, x, y)

    elif special_moving:

        active_player = players[current_turn]

        other_player = players[(current_turn + 1) % 2]

        other_player.draw(screen)

        elapsed = current_time - special_start_time

        progress = min(elapsed / special_duration, 1)

        start_x, start_y = active_player.get_center(
            special_start_position
        )

        end_x, end_y = active_player.get_center(
            special_target_position
        )

        # Gerakan melengkung
        smooth_progress = (
            1 - math.cos(progress * math.pi)
        ) / 2

        x = start_x + (end_x - start_x) * smooth_progress

        y = start_y + (end_y - start_y) * smooth_progress

        if special_type == "ladder":

            y -= math.sin(progress * math.pi) * 35

        else:

            x += math.sin(progress * math.pi) * 25

        active_player.draw_at(screen, x, y)

    else:

        player1.draw(screen)

        player2.draw(screen)

    # --------------------------------------
    # INFORMASI GILIRAN
    # --------------------------------------

    current_player = players[current_turn]

    if game_over:

        turn_label = "GAME OVER!"

    elif rolling:

        turn_label = current_player.name + " mengocok dadu"

    elif moving:

        turn_label = current_player.name + " bergerak"

    elif special_moving:

        turn_label = current_player.name + " terkena " + special_type

    else:

        turn_label = "Giliran: " + current_player.name

    turn_text = info_font.render(
        turn_label,
        True,
        (30, 50, 100)
    )

    screen.blit(
        turn_text,
        turn_text.get_rect(center=(350, 540))
    )

    # --------------------------------------
    # TAMPILAN DADU V6
    # --------------------------------------

    draw_dice(
        screen,
        dice_result,
        350,
        585,
        65
    )

    # --------------------------------------
    # TOMBOL
    # --------------------------------------

    if rolling:

        button_label = "ROLLING..."

        button_color = (100, 120, 150)

    elif moving or special_moving:

        button_label = "MOVING..."

        button_color = (100, 120, 150)

    elif game_over:

        button_label = "FINISHED"

        button_color = (100, 120, 150)

    else:

        button_label = "ROLL DICE"

        button_color = (50, 110, 220)

    pygame.draw.rect(
        screen,
        button_color,
        button_rect,
        border_radius=12
    )

    button_text = button_font.render(
        button_label,
        True,
        (255, 255, 255)
    )

    screen.blit(
        button_text,
        button_text.get_rect(center=button_rect.center)
    )

    # --------------------------------------
    # PESAN ULAR DAN TANGGA
    # --------------------------------------

    if current_time < message_until:

        message_text = message_font.render(
            message,
            True,
            (180, 50, 50)
        )

        screen.blit(
            message_text,
            message_text.get_rect(center=(350, 510))
        )

    # --------------------------------------
    # UPDATE LAYAR
    # --------------------------------------

    pygame.display.flip()

    clock.tick(settings.FPS)


# ==========================================
# KELUAR GAME
# ==========================================

pygame.quit()
