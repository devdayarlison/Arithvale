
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
from systems.math_battle import MathBattle


def reset_game():
    """Recria os elementos principais do jogo."""

    new_level = Level()
    new_player = Player(100, 600)
    new_stats = PlayerStats()

    return new_level, new_player, new_stats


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
math_battle = MathBattle()

# Criação do jogador
player = Player(100, 600)

# Controle de colisão
collision_detected = False

# Loop principal
running = True

while running:

    jump_pressed = False

    # Controle de eventos
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Eventos da batalha matemática
        if math_battle.active:
            math_battle.handle_event(
                event,
                stats,
                level
            )

        # Eventos normais do jogo
        elif event.type == pygame.KEYDOWN:

            if event.key in (
                pygame.K_SPACE,
                pygame.K_w,
                pygame.K_UP
            ):
                jump_pressed = True

    # Verifica se o jogador perdeu todas as vidas
    if stats.is_dead():

        level, player, stats = reset_game()

        camera = Camera()
        math_battle = MathBattle()

        collision_detected = False

    # Captura as teclas pressionadas
    keys = pygame.key.get_pressed()

    # Atualiza o jogo somente quando não existe batalha
    if not math_battle.active:

        # Atualização do jogador
        player.update(
            keys,
            jump_pressed,
            level.platforms
        )

        # Atualização dos inimigos
        level.update()

        # Verifica colisões com moedas
        for coin in level.coins[:]:

            if player.rect.colliderect(coin.rect):
                stats.collect_coin()
                level.coins.remove(coin)

        # Verifica colisões com inimigos
        player_touching_enemy = False

        for enemy in level.enemies:

            if player.rect.colliderect(enemy.rect):

                player_touching_enemy = True

                # Inicia a batalha somente uma vez
                if not collision_detected:

                    math_battle.start(enemy)

                break

        collision_detected = player_touching_enemy

    # Atualização da câmera
    camera.update(player)

    # Desenho do cenário
    screen.fill(BACKGROUND_COLOR)

    level.draw(screen, camera.offset)

    # Desenho do jogador
    player.draw(screen, camera.offset)

    # Desenho da interface
    hud.draw(screen, stats)

    # Desenho da batalha por cima do jogo
    math_battle.draw(screen, stats)

    # Atualização da tela
    pygame.display.flip()

    # Controle de FPS
    clock.tick(FPS)


# Encerramento
pygame.quit()
sys.exit()
