
import pygame
import sys

from settings import (
    WIDTH,
    HEIGHT,
    FPS,
    BACKGROUND_COLOR
)

from entities.player import Player
from entities.projectile import Projectile
from levels.level import Level
from systems.camera import Camera
from systems.player_stats import PlayerStats
from systems.hud import HUD
from systems.math_battle import MathBattle


def reset_game():

    new_level = Level()
    new_player = Player(100, 600)
    new_stats = PlayerStats()

    return new_level, new_player, new_stats


# Inicialização do Pygame
pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.display.set_caption(
    "Arithvale - Aventura Além dos Números"
)

clock = pygame.time.Clock()

# Sistemas
level = Level()
camera = Camera()
stats = PlayerStats()
hud = HUD()
math_battle = MathBattle()

# Jogador
player = Player(100, 600)

# Lista de projéteis
projectiles = []

collision_detected = False

running = True

while running:

    jump_pressed = False

    # Eventos
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if math_battle.active:

            math_battle.handle_event(
                event,
                stats,
                level
            )

        elif event.type == pygame.KEYDOWN:

            # Pulo
            if event.key in (
                pygame.K_SPACE,
                pygame.K_w,
                pygame.K_UP
            ):
                jump_pressed = True

            # Disparo
            if event.key == pygame.K_f:

                if stats.use_ammo():

                    if player.direction == 1:
                        projectile_x = player.rect.right
                    else:
                        projectile_x = player.rect.left - 18

                    projectile_y = player.rect.centery - 4

                    projectiles.append(
                        Projectile(
                            projectile_x,
                            projectile_y,
                            player.direction
                        )
                    )

    # Derrota
    if stats.is_dead():

        level, player, stats = reset_game()

        camera = Camera()
        math_battle = MathBattle()

        projectiles = []
        collision_detected = False

    keys = pygame.key.get_pressed()

    # Atualização fora da batalha
    if not math_battle.active:

        player.update(
            keys,
            jump_pressed,
            level.platforms
        )

        level.update()

        # Moedas
        for coin in level.coins[:]:

            if player.rect.colliderect(coin.rect):

                stats.collect_coin()
                level.coins.remove(coin)

        # Munição
        for pickup in level.ammo_pickups[:]:

            if player.rect.colliderect(pickup.rect):

                if stats.collect_ammo():
                    level.ammo_pickups.remove(pickup)

        # Atualiza projéteis
        for projectile in projectiles[:]:

            projectile.update()

            if projectile.is_outside_world():

                projectiles.remove(projectile)
                continue

            # Colisão do projétil com inimigos
            for enemy in level.enemies[:]:

                if projectile.rect.colliderect(enemy.rect):

                    level.enemies.remove(enemy)
                    projectiles.remove(projectile)
                    break

        # Colisão do jogador com inimigos
        player_touching_enemy = False

        for enemy in level.enemies:

            if player.rect.colliderect(enemy.rect):

                player_touching_enemy = True

                if not collision_detected:

                    math_battle.start(enemy)

                break

        collision_detected = player_touching_enemy

    # Câmera
    camera.update(player)

    # Desenho
    screen.fill(BACKGROUND_COLOR)

    level.draw(screen, camera.offset)

    # Projéteis
    for projectile in projectiles:
        projectile.draw(screen, camera.offset)

    player.draw(screen, camera.offset)

    hud.draw(screen, stats)

    math_battle.draw(screen, stats)

    pygame.display.flip()

    clock.tick(FPS)


pygame.quit()
sys.exit()
