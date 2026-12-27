import pygame
import settings
import board
import player
import random
import math


# ==========================================
# FUNGSI GAMBAR DADU - ASET V6 DIPERTAHANKAN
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

    shadow_rect = dice_rect.move(3, 4)
    pygame.draw.rect(screen, (190, 190, 200), shadow_rect, border_radius=14)
    pygame.draw.rect(screen, dice_color, dice_rect, border_radius=14)
    pygame.draw.rect(screen, (35, 45, 65), dice_rect, width=2, border_radius=14)

    offset = size // 4
    positions = {
        1: [(0, 0)],
        2: [(-1, -1), (1, 1)],
        3: [(-1, -1), (0, 0), (1, 1)],
        4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
        5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)],
        6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]
    }

    for px, py in positions.get(value, []):
        dot_x = center_x + px * offset
        dot_y = center_y + py * offset
        pygame.draw.circle(screen, dot_color, (dot_x, dot_y), size // 13)


def draw_panel(screen, current_player, turn_label, button_rect,
               button_label, button_color, dice_result, message,
               message_visible, rolling, moving, special_moving):
    panel_x = settings.PANEL_X
    panel_rect = pygame.Rect(panel_x, 25, settings.PANEL_WIDTH, 710)

    pygame.draw.rect(screen, (232, 238, 250), panel_rect, border_radius=24)
    pygame.draw.rect(screen, (190, 203, 225), panel_rect, width=2, border_radius=24)

    title_font = pygame.font.SysFont("Arial", 27, bold=True)
    info_font = pygame.font.SysFont("Arial", 21, bold=True)
    small_font = pygame.font.SysFont("Arial", 17, bold=True)
    button_font = pygame.font.SysFont("Arial", 22, bold=True)
    message_font = pygame.font.SysFont("Arial", 17, bold=True)

    title = title_font.render("GAME CONTROL", True, (35, 50, 85))
    screen.blit(title, title.get_rect(center=(panel_rect.centerx, 70)))

    pygame.draw.line(screen, (195, 205, 225),
                     (panel_x + 22, 100), (panel_x + settings.PANEL_WIDTH - 22, 100), 2)

    # Kartu giliran
    turn_card = pygame.Rect(panel_x + 18, 125, settings.PANEL_WIDTH - 36, 100)
    pygame.draw.rect(screen, (255, 255, 255), turn_card, border_radius=16)
    pygame.draw.rect(screen, (210, 218, 235), turn_card, width=2, border_radius=16)

    label = small_font.render("GILIRAN SEKARANG", True, (105, 115, 140))
    screen.blit(label, label.get_rect(center=(turn_card.centerx, 150)))

    turn_text = info_font.render(turn_label, True, (30, 50, 100))
    if turn_text.get_width() > turn_card.width - 14:
        turn_text = pygame.transform.smoothscale(
            turn_text, (turn_card.width - 14, turn_text.get_height())
        )
    screen.blit(turn_text, turn_text.get_rect(center=(turn_card.centerx, 190)))

    # Kartu dadu
    dice_card = pygame.Rect(panel_x + 18, 245, settings.PANEL_WIDTH - 36, 145)
    pygame.draw.rect(screen, (255, 255, 255), dice_card, border_radius=16)
    pygame.draw.rect(screen, (210, 218, 235), dice_card, width=2, border_radius=16)

    dice_label = small_font.render("HASIL DADU", True, (105, 115, 140))
    screen.blit(dice_label, dice_label.get_rect(center=(dice_card.centerx, 270)))
    draw_dice(screen, dice_result, dice_card.centerx, 330, 65)

    # Tombol tetap menggunakan bentuk dan warna dasar V6.
    pygame.draw.rect(screen, button_color, button_rect, border_radius=12)
    button_text = button_font.render(button_label, True, (255, 255, 255))
    screen.blit(button_text, button_text.get_rect(center=button_rect.center))

    # Keterangan status
    status_card = pygame.Rect(panel_x + 18, 495, settings.PANEL_WIDTH - 36, 105)
    pygame.draw.rect(screen, (255, 255, 255), status_card, border_radius=16)
    pygame.draw.rect(screen, (210, 218, 235), status_card, width=2, border_radius=16)

    status_title = small_font.render("STATUS PERMAINAN", True, (105, 115, 140))
    screen.blit(status_title, status_title.get_rect(center=(status_card.centerx, 520)))

    if message_visible:
        status_value = message
    elif rolling:
        status_value = "Sedang mengocok dadu..."
    elif moving:
        status_value = "Sedang bergerak..."
    elif special_moving:
        status_value = "Perpindahan spesial..."
    else:
        status_value = "Siap bermain!"

    status_text = message_font.render(status_value, True, (180, 65, 65) if message_visible else (45, 75, 125))
    if status_text.get_width() > status_card.width - 16:
        status_text = pygame.transform.smoothscale(
            status_text, (status_card.width - 16, status_text.get_height())
        )
    screen.blit(status_text, status_text.get_rect(center=(status_card.centerx, 560)))

    hint = small_font.render("Klik tombol untuk melempar", True, (100, 110, 135))
    screen.blit(hint, hint.get_rect(center=(panel_rect.centerx, 665)))


def draw_victory_overlay(screen, winner_name, current_time):
    # Lapisan redup di atas permainan.
    overlay = pygame.Surface((settings.WIDTH, settings.HEIGHT), pygame.SRCALPHA)
    overlay.fill((12, 20, 45, 155))
    screen.blit(overlay, (0, 0))

    center = (settings.WIDTH // 2, settings.HEIGHT // 2)
    pulse = (math.sin(current_time / 420) + 1) / 2
    rotation = current_time / 850

    # Cahaya radial yang berputar perlahan.
    glow = pygame.Surface((settings.WIDTH, settings.HEIGHT), pygame.SRCALPHA)
    radius = int(145 + pulse * 18)

    for i in range(16):
        angle = rotation + (math.pi * 2 * i / 16)
        inner = 70
        outer = radius if i % 2 == 0 else radius - 30
        start = (int(center[0] + math.cos(angle) * inner),
                 int(center[1] + math.sin(angle) * inner))
        end = (int(center[0] + math.cos(angle) * outer),
               int(center[1] + math.sin(angle) * outer))
        pygame.draw.line(glow, (255, 210, 75, 85), start, end, 5)

    pygame.draw.circle(glow, (255, 205, 65, 35 + int(pulse * 35)), center, radius)
    screen.blit(glow, (0, 0))

    # Panel kemenangan
    card = pygame.Rect(250, 260, 520, 240)
    pygame.draw.rect(screen, (255, 250, 225), card, border_radius=28)
    pygame.draw.rect(screen, (255, 205, 65), card, width=5, border_radius=28)

    title_font = pygame.font.SysFont("Arial", 64, bold=True)
    winner_font = pygame.font.SysFont("Arial", 30, bold=True)
    sub_font = pygame.font.SysFont("Arial", 18, bold=True)

    # Kedip lembut dengan perubahan kecerahan, bukan blink mendadak.
    brightness = 0.78 + pulse * 0.22
    title_color = (255, int(175 + 55 * brightness), int(35 + 35 * brightness))
    title = title_font.render("YOU WIN!", True, title_color)
    screen.blit(title, title.get_rect(center=(card.centerx, 340)))

    winner = winner_font.render(winner_name, True, (45, 55, 85))
    screen.blit(winner, winner.get_rect(center=(card.centerx, 405)))

    subtitle = sub_font.render("SELAMAT! KAMU MENANG!", True, (120, 105, 70))
    screen.blit(subtitle, subtitle.get_rect(center=(card.centerx, 455)))


# ==========================================
# INISIALISASI GAME
# ==========================================

pygame.init()
screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT))
pygame.display.set_caption(settings.GAME_TITLE)
clock = pygame.time.Clock()

button_font = pygame.font.SysFont("Arial", 22, bold=True)

# Tombol dipindah ke panel samping.
button_rect = pygame.Rect(settings.PANEL_X + 27, 410, settings.PANEL_WIDTH - 54, 58)

# PEMAIN
player1 = player.Player("Player 1", (255, 60, 60))
player2 = player.Player("Player 2", (60, 120, 255))
player1.offset = (-10, 0)
player2.offset = (10, 0)
players = [player1, player2]
current_turn = 0

# ANIMASI DADU
rolling = False
dice_result = 1
target_result = 1
animation_start = 0
animation_duration = 1200
last_change = 0
change_interval = 80

# ANIMASI BIDAK
moving = False
move_start_time = 0
move_duration = 400
move_start_position = 1
move_total_steps = 0

# ULAR DAN TANGGA
special_moving = False
special_start_time = 0
special_duration = 900
special_start_position = 1
special_target_position = 1
special_type = None

# PESAN
message = ""
message_until = 0

# GAME
game_over = False
winner_name = ""
running = True


# ==========================================
# GAME LOOP
# ==========================================

while running:
    current_time = pygame.time.get_ticks()

    # INPUT
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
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

    # ANIMASI DADU
    if rolling:
        if current_time - last_change >= change_interval:
            dice_result = random.randint(1, 6)
            last_change = current_time

        if current_time - animation_start >= animation_duration:
            rolling = False
            dice_result = target_result
            current_player = players[current_turn]
            move_start_position = current_player.position
            move_total_steps = min(dice_result, 100 - move_start_position)

            print("--------------------")
            print(current_player.name, "mendapat dadu:", dice_result)

            if move_total_steps > 0:
                moving = True
                move_start_time = current_time
            else:
                message = "Sudah di kotak 100!"
                message_until = current_time + 1500
                current_turn = (current_turn + 1) % 2

    # ANIMASI GERAK BIDAK
    if moving:
        elapsed = current_time - move_start_time
        total_duration = move_total_steps * move_duration

        if elapsed >= total_duration:
            current_player = players[current_turn]
            current_player.position = move_start_position + move_total_steps
            moving = False

            print("Posisi sekarang:", current_player.position)

            destination, kind = board.get_special_destination(current_player.position)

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
                    winner_name = current_player.name
                    message = current_player.name + " MENANG!"
                    print(message)
                else:
                    current_turn = (current_turn + 1) % 2

    # ANIMASI ULAR DAN TANGGA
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
                winner_name = current_player.name
                message = current_player.name + " MENANG!"
            else:
                current_turn = (current_turn + 1) % 2

    # GAMBAR PAPAN DAN BIDAK
    screen.fill(settings.BACKGROUND)
    board.draw_board(screen)

    if moving:
        active_player = players[current_turn]
        other_player = players[(current_turn + 1) % 2]
        other_player.draw(screen)

        elapsed = current_time - move_start_time
        completed_steps = int(elapsed // move_duration)
        progress = (elapsed % move_duration) / move_duration

        current_position = min(
            move_start_position + completed_steps,
            move_start_position + move_total_steps
        )
        next_position = min(current_position + 1, 100)

        start_x, start_y = active_player.get_center(current_position)
        end_x, end_y = active_player.get_center(next_position)

        smooth_progress = (1 - math.cos(progress * math.pi)) / 2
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

        start_x, start_y = active_player.get_center(special_start_position)
        end_x, end_y = active_player.get_center(special_target_position)

        smooth_progress = (1 - math.cos(progress * math.pi)) / 2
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

    # LABEL GILIRAN DAN STATUS (DIPINDAH KE PANEL SAMPING)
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

    button_label = "ROLL DICE"
    button_color = (50, 110, 220)

    if rolling:
        button_label = "ROLLING..."
        button_color = (100, 120, 150)
    elif moving or special_moving:
        button_label = "MOVING..."
        button_color = (100, 120, 150)
    elif game_over:
        button_label = "FINISHED"
        button_color = (100, 120, 150)

    draw_panel(
        screen,
        current_player,
        turn_label,
        button_rect,
        button_label,
        button_color,
        dice_result,
        message,
        current_time < message_until,
        rolling,
        moving,
        special_moving
    )

    # LAYAR KEMENANGAN
    if game_over:
        draw_victory_overlay(screen, winner_name, current_time)

    pygame.display.flip()
    clock.tick(settings.FPS)


pygame.quit()
