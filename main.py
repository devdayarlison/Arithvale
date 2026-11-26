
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
from systems.camera import Camera
from systems.player_stats import PlayerStats
from systems.hud import HUD


# Inicialização do Pygame
pygame.init()

# Configuração da janela
screen = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.display.set_caption(
    "Arithvale - Aventura Além dos Números"
)

clock = pygame.time.Clock()

# Criação dos sistemas
level = Level()
camera = Camera()
stats = PlayerStats()
hud = HUD()

# Criação do jogador
player = Player(100, 600)

# Loop principal
running = True

while running:

    jump_pressed = False

    # Controle de eventos
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key in (
                pygame.K_SPACE,
                pygame.K_w,
                pygame.K_UP
            ):
                jump_pressed = True

    # Captura das teclas pressionadas
    keys = pygame.key.get_pressed()

    # Atualização do jogador
    player.update(
        keys,
        jump_pressed,
        level.platforms
    )

    # Verifica colisões com moedas
    for coin in level.coins[:]:

        if player.rect.colliderect(coin.rect):
            stats.collect_coin()
            level.coins.remove(coin)

    # Atualização da câmera
    camera.update(player)

    # Desenho do cenário
    screen.fill(BACKGROUND_COLOR)

    level.draw(screen, camera.offset)

    # Desenho do jogador
    player.draw(screen, camera.offset)

    # Desenho da interface
    hud.draw(screen, stats)

    # Atualização da tela
    pygame.display.flip()

    # Controle de FPS
    clock.tick(FPS)


# Encerramento
pygame.quit()
sys.exit()
