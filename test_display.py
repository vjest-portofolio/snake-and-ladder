import pygame

pygame.init()

screen = pygame.display.set_mode((700, 700))
pygame.display.set_caption("Display Test")

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((255, 255, 255))

    pygame.draw.circle(
        screen,
        (255, 0, 0),
        (350, 350),
        50
    )

    pygame.display.flip()

pygame.quit()