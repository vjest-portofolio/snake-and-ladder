
import pygame
import settings
import board
import player
import random

pygame.init()

screen = pygame.display.set_mode(
    (settings.WIDTH, settings.HEIGHT)
)

pygame.display.set_caption(settings.GAME_TITLE)
clock = pygame.time.Clock()

# Pengaturan tombol dadu
button_rect = pygame.Rect(250, 620, 200, 60)
button_color = (70, 130, 220)
button_font = pygame.font.SysFont(None, 32)

# Membuat pemain
player1 = player.Player("Player 1", (255, 60, 60))
player2 = player.Player("Player 2", (60, 120, 255))

player1.offset = (-10, 0)
player2.offset = (10, 0)

# Sistem giliran
players = [player1, player2]
current_turn = 0

dice_result = 0
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if button_rect.collidepoint(event.pos):
                    dice_result = random.randint(1, 6)

                    current_player = players[current_turn]
                    current_player.move(dice_result)

                    print("--------------------")
                    print(current_player.name, "mendapat dadu:", dice_result)
                    print("Posisi sekarang:", current_player.position)

                    current_turn = (current_turn + 1) % 2

    screen.fill(settings.BACKGROUND)

    board.draw_board(screen)

    player1.draw(screen)
    player2.draw(screen)

    # Menggambar tombol dadu
    pygame.draw.rect(
        screen,
        button_color,
        button_rect,
        border_radius=12
    )

    button_text = button_font.render(
        "ROLL DICE",
        True,
        (255, 255, 255)
    )

    text_rect = button_text.get_rect(
        center=button_rect.center
    )

    screen.blit(button_text, text_rect)

    pygame.display.flip()
    clock.tick(settings.FPS)

pygame.quit()
