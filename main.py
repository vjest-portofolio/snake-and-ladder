import pygame
import settings
import board
import player
import random
import math



# ==========================================
# SISTEM AUDIO V8 - PROCEDURAL ARCADE SFX
# ==========================================

import math
import random
import struct

AUDIO_VOLUME = 0.28
AUDIO_AVAILABLE = True

# Preferensi kenyamanan pemain (Patch 0.9.2): mute musik latar & mute sfx terpisah.
music_muted = False
sfx_muted = False


def make_tone(notes, volume=AUDIO_VOLUME, waveform="square"):
    """Membuat efek suara original tanpa file audio eksternal."""
    sample_rate = 22050
    samples = bytearray()

    for frequency, duration, note_volume in notes:
        count = int(sample_rate * duration)
        for i in range(count):
            t = i / sample_rate
            envelope = min(1.0, i / max(1, int(sample_rate * 0.008)))
            envelope *= min(1.0, (count - i) / max(1, int(sample_rate * 0.025)))

            if waveform == "noise":
                wave_value = random.uniform(-1.0, 1.0)
            elif waveform == "sine":
                wave_value = math.sin(2 * math.pi * frequency * t)
            else:
                wave_value = 1.0 if math.sin(2 * math.pi * frequency * t) >= 0 else -1.0

            value = int(32767 * volume * note_volume * envelope * wave_value)
            samples.extend(struct.pack("<h", max(-32767, min(32767, value))))

    return pygame.mixer.Sound(buffer=bytes(samples))


def initialize_audio():
    global AUDIO_AVAILABLE
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
        pygame.mixer.set_num_channels(16)
        # Channel 0 dipakai roll_channel, channel 1 dipakai musik latar (BGM).
        # Keduanya direservasi supaya play_sfx() tidak pernah menimpanya.
        pygame.mixer.set_reserved(2)
        return True
    except pygame.error as error:
        print("Audio tidak tersedia:", error)
        AUDIO_AVAILABLE = False
        return False


def play_sfx(sound):
    if AUDIO_AVAILABLE and sound is not None and not sfx_muted:
        sound.play()


def stop_all_sfx():
    """Menghentikan seluruh efek suara (roll loop & sfx lain) TANPA mematikan musik latar."""
    if not AUDIO_AVAILABLE:
        return
    try:
        if roll_channel is not None:
            roll_channel.stop()
        for i in range(2, pygame.mixer.get_num_channels()):
            pygame.mixer.Channel(i).stop()
    except pygame.error:
        pass


def play_bgm(key):
    """Memutar musik latar sesuai layar aktif (lobby/game) secara looping, tanpa restart berulang."""
    global current_bgm
    if not AUDIO_AVAILABLE or music_channel is None:
        return
    if current_bgm == key:
        return
    track = MUSIC.get(key)
    if track is None:
        return
    music_channel.play(track, loops=-1)
    # Terapkan ulang status mute saat ini, supaya berpindah layar (lobby/game)
    # tidak diam-diam menyalakan kembali musik yang sudah dimatikan pemain.
    music_channel.set_volume(0.0 if music_muted else 1.0)
    current_bgm = key


def toggle_music_mute():
    """Nyala/mati-kan musik latar. Posisi loop TIDAK direset, jadi saat
    dinyalakan lagi, musik lanjut dari posisi yang sama (tidak restart)."""
    global music_muted
    music_muted = not music_muted
    if AUDIO_AVAILABLE and music_channel is not None:
        music_channel.set_volume(0.0 if music_muted else 1.0)


def toggle_sfx_mute():
    """Nyala/mati-kan seluruh efek suara. Saat dimatikan, sfx yang sedang
    berbunyi (misal roll dadu) langsung dihentikan."""
    global sfx_muted
    sfx_muted = not sfx_muted
    if sfx_muted:
        stop_all_sfx()


def build_audio_assets():
    """Seluruh suara V8 dibuat secara sintetis dan original."""
    if not AUDIO_AVAILABLE:
        return {}

    return {
        "ui_click": make_tone([(920, 0.045, 0.55)], waveform="sine"),
        "roll_loop": make_tone([
            (180, 0.055, 0.20), (260, 0.055, 0.28),
            (210, 0.055, 0.22), (320, 0.055, 0.25)
        ], volume=0.20, waveform="noise"),
        "dice_tick": make_tone([(1250, 0.025, 0.35)], volume=0.22, waveform="sine"),
        "dice_stop": make_tone([
            (660, 0.07, 0.55), (990, 0.10, 0.45)
        ], waveform="sine"),
        "step": make_tone([(170, 0.035, 0.25)], volume=0.16, waveform="sine"),
        "ladder": make_tone([
            (440, 0.10, 0.35), (587, 0.10, 0.38),
            (740, 0.12, 0.42), (988, 0.18, 0.48)
        ], waveform="sine"),
        "snake": make_tone([
            (720, 0.09, 0.35), (520, 0.10, 0.38),
            (350, 0.13, 0.42), (220, 0.18, 0.48)
        ], waveform="sine"),
        "victory": make_tone([
            (523, 0.12, 0.42), (659, 0.12, 0.45),
            (784, 0.12, 0.48), (1047, 0.28, 0.52),
            (784, 0.12, 0.38), (1047, 0.32, 0.52)
        ], volume=0.30, waveform="sine"),
    }


# ==========================================
# MUSIK LATAR (BGM) - LOOP PROCEDURAL BERTEMA ARCADE
# ==========================================

def build_music_assets():
    """Membangun musik latar loop secara sintetis (konsisten dengan SFX V8/V9),
    jadi tidak perlu file audio eksternal. Volume sengaja dibuat lebih pelan
    daripada SFX supaya tidak mengganggu efek suara utama."""
    if not AUDIO_AVAILABLE:
        return {}

    # Melodi tenang & hangat untuk Main Lobby (gelombang sine, lembut).
    lobby_notes = [
        (523, 0.40, 0.42), (587, 0.40, 0.40), (659, 0.40, 0.42), (784, 0.50, 0.46),
        (659, 0.40, 0.40), (587, 0.40, 0.38), (523, 0.60, 0.42), (1, 0.35, 0.0),
        (440, 0.40, 0.36), (523, 0.40, 0.38), (587, 0.55, 0.40), (523, 0.65, 0.38),
        (1, 0.40, 0.0),
    ]

    # Melodi lebih riang/berenergi untuk sesi permainan (gelombang square, gaya chiptune).
    game_notes = [
        (392, 0.20, 0.38), (523, 0.20, 0.40), (587, 0.20, 0.38), (659, 0.20, 0.42),
        (587, 0.20, 0.38), (523, 0.20, 0.40), (440, 0.30, 0.38), (1, 0.15, 0.0),
        (392, 0.20, 0.36), (440, 0.20, 0.38), (523, 0.20, 0.40), (659, 0.30, 0.44),
        (523, 0.20, 0.38), (440, 0.20, 0.36), (392, 0.35, 0.34), (1, 0.20, 0.0),
    ]

    return {
        "lobby": make_tone(lobby_notes, volume=0.18, waveform="sine"),
        "game": make_tone(game_notes, volume=0.12, waveform="square"),
    }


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




# ==========================================
# UI V9 - LOBBY, BUTTONS, TRANSITIONS
# ==========================================

def draw_interactive_button(screen, rect, label, color, mouse_pos,
                            anim_until=0, current_time=0, font_size=22):
    """Tombol dengan hover glow, shadow, dan efek tekan singkat."""
    hovered = rect.collidepoint(mouse_pos)
    animating = current_time < anim_until
    press_offset = 3 if animating else 0

    shadow = rect.move(0, 5)
    pygame.draw.rect(screen, (35, 45, 70), shadow, border_radius=14)

    if hovered:
        glow = pygame.Surface((rect.width + 18, rect.height + 18), pygame.SRCALPHA)
        pygame.draw.rect(
            glow, (*color, 65),
            pygame.Rect(9, 9, rect.width, rect.height),
            border_radius=18
        )
        screen.blit(glow, (rect.x - 9, rect.y - 9))

    face = rect.move(0, press_offset)
    face_color = tuple(min(255, int(c * (1.12 if hovered else 1.0))) for c in color)
    pygame.draw.rect(screen, face_color, face, border_radius=14)
    pygame.draw.rect(screen, (255, 255, 255), face, width=2, border_radius=14)

    font = pygame.font.SysFont("Arial", font_size, bold=True)
    text = font.render(label, True, (255, 255, 255))
    screen.blit(text, text.get_rect(center=face.center))


def draw_menu_icon(screen, rect, mouse_pos, current_time, anim_until):
    """Ikon 'kembali ke Main Lobby' di pojok kanan atas, aktif selama sesi permainan.
    Gaya visual (lingkaran putih + stroke) sengaja disamakan dengan ikon shutdown
    di lobby, tapi bentuk ikonnya (pintu + panah keluar) dibedakan supaya fungsinya
    jelas berbeda: ini TIDAK menutup aplikasi, hanya kembali ke menu utama."""
    hovered = rect.collidepoint(mouse_pos)
    pressed = current_time < anim_until
    icon_color = (235, 80, 85) if hovered else (90, 105, 130)
    cx, cy = rect.centerx, rect.centery + (1 if pressed else 0)
    icon_radius = min(rect.width, rect.height) // 2
    outer_radius = icon_radius - 1 if pressed else icon_radius

    pygame.draw.circle(screen, (255, 255, 255), (cx, cy), outer_radius)
    pygame.draw.circle(screen, icon_color, (cx, cy), outer_radius, 3)

    # Bingkai pintu kecil di sisi kanan ikon.
    pygame.draw.rect(screen, icon_color, (cx + 2, cy - 7, 5, 14), 2, border_radius=1)
    # Panah mengarah keluar (ke kiri) menandakan kembali ke lobby.
    pygame.draw.line(screen, icon_color, (cx + 1, cy), (cx - 8, cy), 3)
    pygame.draw.line(screen, icon_color, (cx - 8, cy), (cx - 2, cy - 5), 3)
    pygame.draw.line(screen, icon_color, (cx - 8, cy), (cx - 2, cy + 5), 3)


def draw_sound_toggle_icon(screen, rect, mouse_pos, current_time, anim_until,
                           icon_kind, muted):
    """Tombol toggle suara (musik atau sfx). Gaya dasar (lingkaran putih + stroke,
    hover glow merah, efek tekan turun 1px) disamakan dengan draw_menu_icon supaya
    seluruh ikon di pojok kanan terlihat satu keluarga visual. Saat `muted` True,
    ditambahkan garis silang di atas ikon sebagai indikator mute universal."""
    hovered = rect.collidepoint(mouse_pos)
    pressed = current_time < anim_until
    icon_color = (235, 80, 85) if hovered else (90, 105, 130)
    cx, cy = rect.centerx, rect.centery + (1 if pressed else 0)
    icon_radius = min(rect.width, rect.height) // 2
    outer_radius = icon_radius - 1 if pressed else icon_radius

    pygame.draw.circle(screen, (255, 255, 255), (cx, cy), outer_radius)
    pygame.draw.circle(screen, icon_color, (cx, cy), outer_radius, 3)

    if icon_kind == "music":
        # Ikon not musik ganda (melambangkan backsound).
        pygame.draw.circle(screen, icon_color, (cx - 5, cy + 5), 3)
        pygame.draw.circle(screen, icon_color, (cx + 3, cy + 3), 3)
        pygame.draw.line(screen, icon_color, (cx - 2, cy + 5), (cx - 2, cy - 7), 2)
        pygame.draw.line(screen, icon_color, (cx + 6, cy + 3), (cx + 6, cy - 9), 2)
        pygame.draw.line(screen, icon_color, (cx - 2, cy - 7), (cx + 6, cy - 9), 2)
    else:
        # Ikon speaker (melambangkan efek suara/sfx).
        speaker_poly = [
            (cx - 8, cy - 3), (cx - 3, cy - 3), (cx + 2, cy - 7),
            (cx + 2, cy + 7), (cx - 3, cy + 3), (cx - 8, cy + 3),
        ]
        pygame.draw.polygon(screen, icon_color, speaker_poly)
        pygame.draw.arc(screen, icon_color, (cx + 1, cy - 6, 10, 12), -0.7, 0.7, 2)
        pygame.draw.arc(screen, icon_color, (cx + 1, cy - 9, 15, 18), -0.6, 0.6, 2)

    if muted:
        mute_color = (220, 60, 65)
        half = outer_radius - 3
        pygame.draw.line(screen, mute_color, (cx - half, cy - half),
                         (cx + half, cy + half), 3)


def draw_lobby(screen, mouse_pos, current_time, play_anim_until, shutdown_anim_until,
               music_mute_anim_until=0, sfx_mute_anim_until=0):
    screen.fill((238, 244, 255))

    # Latar dekoratif
    pygame.draw.circle(screen, (225, 234, 252), (120, 130), 95)
    pygame.draw.circle(screen, (229, 240, 255), (900, 620), 145)
    pygame.draw.circle(screen, (246, 231, 190), (850, 150), 55)

    # Judul utama
    title_font = pygame.font.SysFont("Arial", 58, bold=True)
    subtitle_font = pygame.font.SysFont("Arial", 21, bold=True)
    title = title_font.render("SNAKE & LADDER", True, (35, 50, 85))
    screen.blit(title, title.get_rect(center=(settings.WIDTH // 2, 145)))
    subtitle = subtitle_font.render("THE ARCADE BOARD GAME", True, (95, 115, 155))
    screen.blit(subtitle, subtitle.get_rect(center=(settings.WIDTH // 2, 195)))

    # Ilustrasi papan mini di tengah
    board_rect = pygame.Rect(330, 255, 360, 270)
    pygame.draw.rect(screen, (255, 255, 255), board_rect, border_radius=22)
    pygame.draw.rect(screen, (190, 205, 230), board_rect, width=3, border_radius=22)

    colors = [(255, 120, 120), (90, 205, 190), (255, 220, 105),
              (105, 165, 245), (180, 140, 245), (255, 160, 195)]
    cell_w, cell_h = 31, 29
    for row in range(7):
        for col in range(10):
            x = board_rect.x + 22 + col * 31
            y = board_rect.y + 22 + row * 29
            color = colors[(row + col) % len(colors)]
            pygame.draw.rect(screen, color, (x, y, cell_w - 2, cell_h - 2), border_radius=4)

    # Tangga mini
    pygame.draw.line(screen, (120, 75, 35), (395, 450), (475, 330), 9)
    pygame.draw.line(screen, (225, 165, 90), (395, 450), (475, 330), 5)
    pygame.draw.line(screen, (120, 75, 35), (420, 465), (500, 345), 9)
    pygame.draw.line(screen, (225, 165, 90), (420, 465), (500, 345), 5)
    for i in range(1, 6):
        x = 395 + i * 13
        y = 450 - i * 20
        pygame.draw.line(screen, (120, 75, 35), (x, y), (x + 25, y + 15), 5)
        pygame.draw.line(screen, (235, 185, 115), (x, y), (x + 25, y + 15), 3)

    # Ular dekoratif melengkung
    snake_points = []
    for i in range(31):
        t = i / 30
        snake_points.append((int(555 + t * 75), int(330 + t * 125 + math.sin(t * math.pi * 3) * 24)))
    pygame.draw.lines(screen, (30, 120, 75), False, snake_points, 18)
    pygame.draw.lines(screen, (85, 205, 115), False, snake_points, 12)
    hx, hy = snake_points[0]
    pygame.draw.circle(screen, (35, 125, 75), (hx, hy), 15)
    pygame.draw.circle(screen, (255, 255, 255), (hx - 4, hy - 3), 4)
    pygame.draw.circle(screen, (255, 255, 255), (hx + 4, hy - 3), 4)
    pygame.draw.circle(screen, (25, 35, 45), (hx - 4, hy - 3), 2)
    pygame.draw.circle(screen, (25, 35, 45), (hx + 4, hy - 3), 2)

    # Dadu dekoratif di sisi ilustrasi
    dice_x, dice_y = 725, 390
    pygame.draw.rect(screen, (180, 190, 210), (dice_x - 31, dice_y - 27, 68, 68), border_radius=13)
    pygame.draw.rect(screen, (255, 255, 255), (dice_x - 35, dice_y - 32, 68, 68), border_radius=13)
    pygame.draw.rect(screen, (35, 50, 85), (dice_x - 35, dice_y - 32, 68, 68), 2, border_radius=13)
    for dx, dy in [(-15, -12), (15, -12), (0, 0), (-15, 12), (15, 12)]:
        pygame.draw.circle(screen, (35, 50, 85), (dice_x + dx, dice_y + dy), 5)

    # Bidak mini
    pygame.draw.circle(screen, (255, 75, 75), (300, 470), 17)
    pygame.draw.circle(screen, (35, 50, 85), (300, 470), 17, 2)
    pygame.draw.circle(screen, (70, 135, 255), (720, 495), 17)
    pygame.draw.circle(screen, (35, 50, 85), (720, 495), 17, 2)

    # Tombol play
    play_rect = pygame.Rect(365, 585, 290, 68)
    draw_interactive_button(
        screen, play_rect, "PLAY GAME", (45, 125, 225),
        mouse_pos, play_anim_until, current_time, 27
    )

    # Dua ikon mute (musik & sfx) berjajar di sebelah kiri ikon shutdown.
    sfx_mute_rect = pygame.Rect(settings.WIDTH - 72 - 10 - 46, 24, 46, 46)
    music_mute_rect = pygame.Rect(sfx_mute_rect.x - 10 - 46, 24, 46, 46)
    draw_sound_toggle_icon(screen, music_mute_rect, mouse_pos, current_time,
                           music_mute_anim_until, "music", music_muted)
    draw_sound_toggle_icon(screen, sfx_mute_rect, mouse_pos, current_time,
                           sfx_mute_anim_until, "sfx", sfx_muted)

    # Shutdown icon di pojok kanan atas
    shutdown_rect = pygame.Rect(settings.WIDTH - 72, 24, 46, 46)
    hovered = shutdown_rect.collidepoint(mouse_pos)
    pressed = current_time < shutdown_anim_until
    icon_color = (235, 80, 85) if hovered else (90, 105, 130)
    icon_center = (shutdown_rect.centerx, shutdown_rect.centery + (2 if pressed else 0))
    icon_radius = 22 if pressed else 24
    pygame.draw.circle(screen, (255, 255, 255), icon_center, icon_radius)
    pygame.draw.circle(screen, icon_color, icon_center, icon_radius, 3)
    pygame.draw.arc(screen, icon_color,
                    (icon_center[0] - 11, icon_center[1] - 12, 22, 24),
                    math.radians(45), math.radians(315), 4)
    pygame.draw.line(screen, icon_color,
                     (icon_center[0], icon_center[1] - 16),
                     (icon_center[0], icon_center[1]), 4)

    return play_rect, shutdown_rect


def draw_victory_overlay(screen, winner_name, current_time, mouse_pos,
                         replay_anim_until, lobby_anim_until):
    overlay = pygame.Surface((settings.WIDTH, settings.HEIGHT), pygame.SRCALPHA)
    overlay.fill((12, 20, 45, 165))
    screen.blit(overlay, (0, 0))

    center = (settings.WIDTH // 2, settings.HEIGHT // 2)
    pulse = (math.sin(current_time / 420) + 1) / 2
    rotation = current_time / 850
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

    card = pygame.Rect(250, 205, 520, 350)
    pygame.draw.rect(screen, (255, 250, 225), card, border_radius=28)
    pygame.draw.rect(screen, (255, 205, 65), card, width=5, border_radius=28)

    title_font = pygame.font.SysFont("Arial", 64, bold=True)
    winner_font = pygame.font.SysFont("Arial", 30, bold=True)
    sub_font = pygame.font.SysFont("Arial", 18, bold=True)

    brightness = 0.78 + pulse * 0.22
    title_color = (255, int(175 + 55 * brightness), int(35 + 35 * brightness))
    title = title_font.render("YOU WIN!", True, title_color)
    screen.blit(title, title.get_rect(center=(card.centerx, 280)))

    winner = winner_font.render(winner_name, True, (45, 55, 85))
    screen.blit(winner, winner.get_rect(center=(card.centerx, 345)))

    subtitle = sub_font.render("SELAMAT! KAMU MENANG!", True, (120, 105, 70))
    screen.blit(subtitle, subtitle.get_rect(center=(card.centerx, 390)))

    replay_rect = pygame.Rect(300, 450, 190, 62)
    lobby_rect = pygame.Rect(530, 450, 190, 62)
    draw_interactive_button(screen, replay_rect, "REPLAY", (45, 175, 95),
                            mouse_pos, replay_anim_until, current_time, 22)
    draw_interactive_button(screen, lobby_rect, "QUIT GAME", (220, 70, 75),
                            mouse_pos, lobby_anim_until, current_time, 20)
    return replay_rect, lobby_rect


def reset_game():
    """Mengembalikan seluruh state permainan ke kondisi awal V8."""
    global current_turn, rolling, dice_result, target_result
    global animation_start, last_change, last_tick_sound
    global moving, move_start_time, move_start_position, move_total_steps
    global last_footstep_step, special_moving, special_start_time
    global special_start_position, special_target_position, special_type
    global message, message_until, game_over, winner_name

    # Hentikan sfx (roll loop, dsb.) tapi biarkan musik latar (BGM) tetap mengalir.
    stop_all_sfx()

    player1.position = 1
    player2.position = 1
    current_turn = 0

    rolling = False
    dice_result = 1
    target_result = 1
    animation_start = 0
    last_change = 0
    last_tick_sound = 0

    moving = False
    move_start_time = 0
    move_start_position = 1
    move_total_steps = 0
    last_footstep_step = 0

    special_moving = False
    special_start_time = 0
    special_start_position = 1
    special_target_position = 1
    special_type = None

    message = ""
    message_until = 0
    game_over = False
    winner_name = ""


def begin_transition(target, current_time):
    global transitioning, transition_target, transition_start
    if transitioning:
        return
    transitioning = True
    transition_target = target
    transition_start = current_time




# ==========================================
# INISIALISASI GAME V9
# ==========================================

pygame.init()
initialize_audio()
SOUNDS = build_audio_assets()
MUSIC = build_music_assets()
roll_channel = pygame.mixer.Channel(0) if AUDIO_AVAILABLE else None
music_channel = pygame.mixer.Channel(1) if AUDIO_AVAILABLE else None
current_bgm = None

screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT))
pygame.display.set_caption("Snake and Ladder V9 - Main Lobby")
clock = pygame.time.Clock()

button_font = pygame.font.SysFont("Arial", 22, bold=True)
button_rect = pygame.Rect(settings.PANEL_X + 27, 410, settings.PANEL_WIDTH - 54, 58)

player1 = player.Player("Player 1", (255, 60, 60))
player2 = player.Player("Player 2", (60, 120, 255))
player1.offset = (-10, 0)
player2.offset = (10, 0)
players = [player1, player2]
current_turn = 0

rolling = False
dice_result = 1
target_result = 1
animation_start = 0
animation_duration = 1200
last_change = 0
change_interval = 80
last_tick_sound = 0

moving = False
move_start_time = 0
move_duration = 400
move_start_position = 1
move_total_steps = 0
last_footstep_step = 0

special_moving = False
special_start_time = 0
special_duration = 900
special_start_position = 1
special_target_position = 1
special_type = None

message = ""
message_until = 0

game_over = False
winner_name = ""
running = True

# State navigasi dan animasi UI
screen_mode = "lobby"
transitioning = False
transition_target = "game"
transition_start = 0
transition_duration = 420
play_anim_until = 0
shutdown_anim_until = 0
replay_anim_until = 0
lobby_anim_until = 0
roll_anim_until = 0
game_quit_anim_until = 0
music_mute_anim_until = 0
sfx_mute_anim_until = 0

# Mulai musik latar sesuai layar awal (Main Lobby).
play_bgm("lobby")

while running:
    current_time = pygame.time.get_ticks()
    mouse_pos = pygame.mouse.get_pos()

    # Tentukan area tombol untuk input.
    lobby_play_rect = pygame.Rect(365, 585, 290, 68)
    lobby_shutdown_rect = pygame.Rect(settings.WIDTH - 72, 24, 46, 46)
    replay_rect = pygame.Rect(300, 450, 190, 62)
    victory_lobby_rect = pygame.Rect(530, 450, 190, 62)
    # Ikon kembali ke Main Lobby, pojok kanan atas, aktif selama layar permainan.
    # Posisi & jarak dari tepi disamakan dengan ikon shutdown di lobby (WIDTH - 72)
    # agar konsisten secara visual, dan tingginya diukur supaya tidak menabrak
    # judul "GAME CONTROL" di panel (judul berada di y 56-84).
    game_quit_rect = pygame.Rect(settings.WIDTH - 72, 26, 34, 28)

    # Dua tombol mute (Patch 0.9.2), berjajar ke kiri dari ikon shutdown/quit,
    # tersedia baik di lobby maupun di layar permainan (status global, nyambung
    # di kedua layar).
    lobby_sfx_mute_rect = pygame.Rect(lobby_shutdown_rect.x - 10 - 46, 24, 46, 46)
    lobby_music_mute_rect = pygame.Rect(lobby_sfx_mute_rect.x - 10 - 46, 24, 46, 46)
    game_sfx_mute_rect = pygame.Rect(game_quit_rect.x - 10 - 32, 26, 32, 28)
    game_music_mute_rect = pygame.Rect(game_sfx_mute_rect.x - 10 - 32, 26, 32, 28)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if screen_mode == "lobby" and not transitioning:
                if lobby_play_rect.collidepoint(event.pos):
                    play_anim_until = current_time + 150
                    play_sfx(SOUNDS.get("ui_click"))
                    reset_game()
                    begin_transition("game", current_time)
                elif lobby_shutdown_rect.collidepoint(event.pos):
                    shutdown_anim_until = current_time + 150
                    play_sfx(SOUNDS.get("ui_click"))
                    running = False
                elif lobby_music_mute_rect.collidepoint(event.pos):
                    music_mute_anim_until = current_time + 150
                    toggle_music_mute()
                    play_sfx(SOUNDS.get("ui_click"))
                elif lobby_sfx_mute_rect.collidepoint(event.pos):
                    sfx_mute_anim_until = current_time + 150
                    toggle_sfx_mute()
                    play_sfx(SOUNDS.get("ui_click"))

            elif (screen_mode == "game" and not transitioning
                  and game_music_mute_rect.collidepoint(event.pos)):
                music_mute_anim_until = current_time + 150
                toggle_music_mute()
                play_sfx(SOUNDS.get("ui_click"))

            elif (screen_mode == "game" and not transitioning
                  and game_sfx_mute_rect.collidepoint(event.pos)):
                sfx_mute_anim_until = current_time + 150
                toggle_sfx_mute()
                play_sfx(SOUNDS.get("ui_click"))

            elif (screen_mode == "game" and not transitioning
                  and game_quit_rect.collidepoint(event.pos)):
                # Bisa diklik kapan saja selama sesi permainan (sedang main ataupun
                # sudah menang), untuk kembali ke Main Lobby tanpa menutup aplikasi.
                game_quit_anim_until = current_time + 150
                play_sfx(SOUNDS.get("ui_click"))
                begin_transition("lobby", current_time)

            elif screen_mode == "game" and game_over and not transitioning:
                if replay_rect.collidepoint(event.pos):
                    replay_anim_until = current_time + 150
                    play_sfx(SOUNDS.get("ui_click"))
                    reset_game()
                    begin_transition("game", current_time)
                elif victory_lobby_rect.collidepoint(event.pos):
                    lobby_anim_until = current_time + 150
                    play_sfx(SOUNDS.get("ui_click"))
                    begin_transition("lobby", current_time)

            elif (screen_mode == "game" and not game_over and not transitioning
                  and button_rect.collidepoint(event.pos)
                  and not rolling and not moving and not special_moving):
                roll_anim_until = current_time + 150
                play_sfx(SOUNDS.get("ui_click"))
                rolling = True
                animation_start = current_time
                last_change = current_time
                last_tick_sound = current_time
                target_result = random.randint(1, 6)
                if AUDIO_AVAILABLE and roll_channel is not None and not sfx_muted:
                    roll_channel.play(SOUNDS["roll_loop"], loops=-1)

    # Perbarui transisi dan tukar layar di titik tengah fade.
    if transitioning:
        transition_elapsed = current_time - transition_start
        if transition_elapsed >= transition_duration // 2 and screen_mode != transition_target:
            screen_mode = transition_target
            if screen_mode == "lobby":
                # Hentikan sisa sfx permainan (dadu/langkah), lalu ganti BGM ke tema lobby.
                stop_all_sfx()
                play_bgm("lobby")
            elif screen_mode == "game":
                play_bgm("game")
        if transition_elapsed >= transition_duration:
            transitioning = False

    # Jalankan mekanik game hanya ketika layar permainan aktif.
    if screen_mode == "game" and not game_over and not transitioning:
        if rolling:
            if current_time - last_change >= change_interval:
                dice_result = random.randint(1, 6)
                last_change = current_time

            if current_time - last_tick_sound >= 160:
                play_sfx(SOUNDS.get("dice_tick"))
                last_tick_sound = current_time

            if current_time - animation_start >= animation_duration:
                rolling = False
                if AUDIO_AVAILABLE and roll_channel is not None:
                    roll_channel.stop()
                play_sfx(SOUNDS.get("dice_stop"))
                dice_result = target_result
                current_player = players[current_turn]
                move_start_position = current_player.position
                move_total_steps = min(dice_result, 100 - move_start_position)

                if move_total_steps > 0:
                    moving = True
                    move_start_time = current_time
                    last_footstep_step = 0
                else:
                    message = "Sudah di kotak 100!"
                    message_until = current_time + 1500
                    current_turn = (current_turn + 1) % 2

        if moving:
            elapsed = current_time - move_start_time
            completed_for_sound = min(int(elapsed // move_duration), move_total_steps)
            if completed_for_sound > last_footstep_step:
                play_sfx(SOUNDS.get("step"))
                last_footstep_step = completed_for_sound
            total_duration = move_total_steps * move_duration

            if elapsed >= total_duration:
                current_player = players[current_turn]
                current_player.position = move_start_position + move_total_steps
                moving = False
                destination, kind = board.get_special_destination(current_player.position)

                if kind is not None:
                    special_start_position = current_player.position
                    special_target_position = destination
                    special_type = kind
                    special_moving = True
                    special_start_time = current_time
                    if kind == "ladder":
                        message = "Naik tangga!"
                        play_sfx(SOUNDS.get("ladder"))
                    else:
                        message = "Aduh, terkena ular!"
                        play_sfx(SOUNDS.get("snake"))
                    message_until = current_time + 1800
                elif current_player.position == 100:
                    game_over = True
                    winner_name = current_player.name
                    message = current_player.name + " MENANG!"
                    play_sfx(SOUNDS.get("victory"))
                else:
                    current_turn = (current_turn + 1) % 2

        if special_moving:
            elapsed = current_time - special_start_time
            progress = min(elapsed / special_duration, 1)
            current_player = players[current_turn]
            if progress >= 1:
                current_player.position = special_target_position
                special_moving = False
                if special_target_position == 100:
                    game_over = True
                    winner_name = current_player.name
                    message = current_player.name + " MENANG!"
                    play_sfx(SOUNDS.get("victory"))
                else:
                    current_turn = (current_turn + 1) % 2

    # Render layar aktif.
    if screen_mode == "lobby":
        draw_lobby(screen, mouse_pos, current_time, play_anim_until, shutdown_anim_until,
                  music_mute_anim_until, sfx_mute_anim_until)
    else:
        screen.fill(settings.BACKGROUND)
        board.draw_board(screen)

        if moving:
            active_player = players[current_turn]
            other_player = players[(current_turn + 1) % 2]
            other_player.draw(screen)
            elapsed = current_time - move_start_time
            completed_steps = int(elapsed // move_duration)
            progress = (elapsed % move_duration) / move_duration
            current_position = min(move_start_position + completed_steps,
                                   move_start_position + move_total_steps)
            next_position = min(current_position + 1, 100)
            start_x, start_y = active_player.get_center(current_position)
            end_x, end_y = active_player.get_center(next_position)
            smooth_progress = (1 - math.cos(progress * math.pi)) / 2
            x = start_x + (end_x - start_x) * smooth_progress
            y = start_y + (end_y - start_y) * smooth_progress
            y -= math.sin(progress * math.pi) * 25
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
            button_label, button_color = "ROLLING...", (100, 120, 150)
        elif moving or special_moving:
            button_label, button_color = "MOVING...", (100, 120, 150)
        elif game_over:
            button_label, button_color = "FINISHED", (100, 120, 150)

        draw_panel(screen, current_player, turn_label, button_rect,
                   button_label, button_color, dice_result, message,
                   current_time < message_until, rolling, moving, special_moving)

        # Dua tombol mute (Patch 0.9.2), di sebelah kiri ikon kembali ke lobby.
        draw_sound_toggle_icon(screen, game_music_mute_rect, mouse_pos, current_time,
                               music_mute_anim_until, "music", music_muted)
        draw_sound_toggle_icon(screen, game_sfx_mute_rect, mouse_pos, current_time,
                               sfx_mute_anim_until, "sfx", sfx_muted)

        # Ikon kembali ke Main Lobby, pojok kanan atas (fitur baru V9 patch 0.9 lanjutan).
        draw_menu_icon(screen, game_quit_rect, mouse_pos, current_time, game_quit_anim_until)

        # Efek hover/press pada tombol roll dengan tampilan konsisten.
        if not game_over:
            draw_interactive_button(screen, button_rect, button_label,
                                    button_color, mouse_pos,
                                    roll_anim_until, current_time, 20)

        if game_over:
            draw_victory_overlay(screen, winner_name, current_time, mouse_pos,
                                 replay_anim_until, lobby_anim_until)

    # Fade transisi masuk/keluar layar.
    if transitioning:
        elapsed = current_time - transition_start
        progress = min(elapsed / transition_duration, 1)
        alpha = int(185 * math.sin(progress * math.pi))
        fade = pygame.Surface((settings.WIDTH, settings.HEIGHT), pygame.SRCALPHA)
        fade.fill((15, 23, 42, alpha))
        screen.blit(fade, (0, 0))

    pygame.display.flip()
    clock.tick(settings.FPS)

pygame.quit()
