
import pygame
import sys

from settings import (
    WIDTH,
    HEIGHT,
    FPS,
    BACKGROUND_COLOR
)

from entities.player import Player
from levels.level import Level


# Inicialização do Pygame
pygame.init()

# Configuração da janela
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(
    "Arithvale - Aventura Além dos Números"
)

clock = pygame.time.Clock()

# Criação do cenário
level = Level()

# Criação do jogador
player = Player(100, 600)

# Loop principal
running = True

while running:

    # Controle de eventos
    jump_pressed = False

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Detecta o comando de pulo
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                jump_pressed = True

    # Captura das teclas pressionadas
    keys = pygame.key.get_pressed()

    # Atualização do jogador
    player.update(
        keys,
        jump_pressed,
        level.platforms
    )

    # Desenha o cenário
    screen.fill(BACKGROUND_COLOR)
    level.draw(screen)

    # Desenha o jogador
    player.draw(screen)

    # Atualiza a tela
    pygame.display.flip()

    # Controle de FPS
    clock.tick(FPS)


# Encerramento
pygame.quit()
sys.exit()
