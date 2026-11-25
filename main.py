
import pygame
import sys

# Inicialização do Pygame
pygame.init()

# Configurações da janela
WIDTH = 1280
HEIGHT = 720
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Arithvale - Aventura Além dos Números")

# Controle de FPS
clock = pygame.time.Clock()

# Loop principal
running = True

while running:

    # Controle de eventos
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Cor de fundo provisória
    screen.fill((25, 25, 35))

    # Atualização da tela
    pygame.display.flip()

    # Controle da taxa de atualização
    clock.tick(FPS)

# Encerramento
pygame.quit()
sys.exit()
