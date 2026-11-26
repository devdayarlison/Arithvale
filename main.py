
import pygame
import sys

from settings import (
    WIDTH,
    HEIGHT,
    FPS,
    BACKGROUND_COLOR
)

from entities.player import Player
from entities.enemy import Enemy
from entities.flying_enemy import FlyingEnemy
from entities.underground_enemy import UndergroundEnemy
from entities.projectile import Projectile

from levels.level import Level

from systems.camera import Camera
from systems.player_stats import PlayerStats
from systems.hud import HUD
from systems.math_battle import MathBattle
from systems.concurrency_manager import ConcurrencyManager


def reset_game():

    new_level = Level()
    new_player = Player(100, 600)
    new_stats = PlayerStats()

    return new_level, new_player, new_stats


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


# Sistema de concorrência
concurrency = ConcurrencyManager()

# Quantidade de solicitações pendentes por tipo
pending_enemy_spawns = {
    "terrestrial": 0,
    "flying": 0,
    "underground": 0
}

last_spawn_request = pygame.time.get_ticks()
spawn_interval = 10000

# Limite máximo de inimigos por categoria
enemy_limits = {
    "terrestrial": 3,
    "flying": 2,
    "underground": 1
}

# Ordem de solicitação dos tipos de inimigos
enemy_types = [
    "terrestrial",
    "flying",
    "underground"
]

spawn_type_index = 0


# Jogador
player = Player(100, 600)


# Projéteis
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

        pending_enemy_spawns = {
            "terrestrial": 0,
            "flying": 0,
            "underground": 0
        }

    # Recebe resultados das threads
    for result in concurrency.get_results():

        enemy_type = result["enemy_type"]

        pending_enemy_spawns[enemy_type] = max(
            0,
            pending_enemy_spawns[enemy_type] - 1
        )

        spawn_x = result["x"]

        # Evita criar inimigos muito próximos do jogador
        if abs(spawn_x - player.rect.x) <= 250:
            continue

        if enemy_type == "terrestrial":

            new_enemy = Enemy(
                x=spawn_x,
                y=620,
                left_limit=spawn_x - 80,
                right_limit=spawn_x + 100
            )

            level.enemies.append(new_enemy)

        elif enemy_type == "flying":

            new_enemy = FlyingEnemy(
                x=spawn_x,
                y=300,
                left_limit=spawn_x - 120,
                right_limit=spawn_x + 120
            )

            level.flying_enemies.append(new_enemy)

        elif enemy_type == "underground":

            new_enemy = UndergroundEnemy(
                positions=[spawn_x]
            )

            level.underground_enemies.append(new_enemy)

        print(
            f"[MAIN] Novo inimigo {enemy_type} criado em x={spawn_x}"
        )

    # Solicita novos inimigos periodicamente
    current_time = pygame.time.get_ticks()

    if current_time - last_spawn_request >= spawn_interval:

        # Verifica quais categorias ainda podem receber inimigos
        available_types = []

        for enemy_type in enemy_types:

            if enemy_type == "terrestrial":
                current_count = len(level.enemies)

            elif enemy_type == "flying":
                current_count = len(level.flying_enemies)

            else:
                current_count = len(level.underground_enemies)

            total_count = (
                current_count
                + pending_enemy_spawns[enemy_type]
            )

            if total_count < enemy_limits[enemy_type]:
                available_types.append(enemy_type)

        # Escolhe uma categoria disponível
        if available_types:

            for _ in range(len(enemy_types)):

                selected_type = enemy_types[
                    spawn_type_index % len(enemy_types)
                ]

                spawn_type_index += 1

                if selected_type in available_types:

                    concurrency.request_enemy_spawn(
                        selected_type
                    )

                    pending_enemy_spawns[selected_type] += 1

                    print(
                        f"[MAIN] Solicitando inimigo: {selected_type}"
                    )

                    break

        last_spawn_request = current_time

    keys = pygame.key.get_pressed()

    # Atualização fora da batalha
    if not math_battle.active:

        player.update(
            keys,
            jump_pressed,
            level.platforms
        )

        level.update(player)

        # Coleta de moedas
        for coin in level.coins[:]:

            if player.rect.colliderect(coin.rect):

                stats.collect_coin()
                level.coins.remove(coin)

        # Coleta de munição
        for pickup in level.ammo_pickups[:]:

            if player.rect.colliderect(pickup.rect):

                if stats.collect_ammo():
                    level.ammo_pickups.remove(pickup)

        # Coleta de escudos
        for pickup in level.shield_pickups[:]:

            if player.rect.colliderect(pickup.rect):

                stats.activate_shield()
                level.shield_pickups.remove(pickup)

                print(
                    "[MAIN] Escudo ativado por 10 segundos!"
                )

        # Atualização dos projéteis
        for projectile in projectiles[:]:

            projectile.update()

            if projectile.is_outside_world():

                projectiles.remove(projectile)
                continue

            hit_enemy = False

            # Inimigos terrestres
            for enemy in level.enemies[:]:

                if projectile.rect.colliderect(enemy.rect):

                    level.enemies.remove(enemy)
                    projectiles.remove(projectile)
                    hit_enemy = True
                    break

            # Inimigos voadores
            if not hit_enemy:

                for enemy in level.flying_enemies[:]:

                    if projectile.rect.colliderect(enemy.rect):

                        level.flying_enemies.remove(enemy)
                        projectiles.remove(projectile)
                        hit_enemy = True
                        break

            # Inimigos subterrâneos
            if not hit_enemy:

                for enemy in level.underground_enemies[:]:

                    if (
                        not enemy.hidden
                        and projectile.rect.colliderect(enemy.rect)
                    ):

                        level.underground_enemies.remove(enemy)
                        projectiles.remove(projectile)
                        hit_enemy = True
                        break

        # Colisão das pedras com o jogador
        for underground_enemy in level.underground_enemies:

            for rock in underground_enemy.rocks[:]:

                if player.rect.colliderect(rock.rect):

                    stats.take_damage()
                    underground_enemy.rocks.remove(rock)

                    print(
                        "[MAIN] O jogador foi atingido por uma pedra!"
                    )

        # Colisão com inimigos
        player_touching_enemy = False

        # O escudo impede batalhas por contato
        if not stats.has_shield():

            all_enemies = (
                level.enemies + level.flying_enemies
            )

            # Apenas inimigos subterrâneos visíveis
            for enemy in level.underground_enemies:

                if not enemy.hidden:
                    all_enemies.append(enemy)

            for enemy in all_enemies:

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

    for projectile in projectiles:
        projectile.draw(screen, camera.offset)

    player.draw(screen, camera.offset)

    hud.draw(screen, stats)

    math_battle.draw(screen, stats)

    pygame.display.flip()

    clock.tick(FPS)


# Encerramento das threads
concurrency.shutdown()

pygame.quit()
sys.exit()
