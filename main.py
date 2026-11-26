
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


# Reinicia todos os elementos do jogo
def reset_game():

    new_level = Level(1)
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
current_stage = 1

level = Level(current_stage)
camera = Camera()
stats = PlayerStats()
hud = HUD()
math_battle = MathBattle()


# Sistema de concorrência
concurrency = ConcurrencyManager()

pending_enemy_spawns = {
    "terrestrial": 0,
    "flying": 0,
    "underground": 0
}

last_spawn_request = pygame.time.get_ticks()
spawn_interval = 10000

enemy_limits = {
    "terrestrial": 3,
    "flying": 2,
    "underground": 1
}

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


# Estados do jogo:
# playing = jogo em andamento
# death = tela de derrota
# victory = tela de vitória
game_state = "playing"

# Controle da tela de morte
death_start_time = 0
death_duration = 3000


# Fontes
victory_font = pygame.font.Font(None, 90)
death_font = pygame.font.Font(None, 90)
message_font = pygame.font.Font(None, 42)
stage_font = pygame.font.Font(None, 36)


running = True


while running:

    jump_pressed = False

    # Eventos
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False
            continue

        # Na tela de vitória ou derrota, ignora comandos do jogo
        if game_state != "playing":
            continue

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

            # Ativar Marco
            if (
                event.key == pygame.K_e
                and level.can_activate_marker(player)
            ):

                if current_stage < 3:

                    current_stage += 1

                    level = Level(current_stage)

                    player = Player(100, 600)

                    camera = Camera()

                    math_battle = MathBattle()

                    projectiles = []

                    collision_detected = False

                    pending_enemy_spawns = {
                        "terrestrial": 0,
                        "flying": 0,
                        "underground": 0
                    }

                    last_spawn_request = pygame.time.get_ticks()

                    print(
                        f"[MAIN] Avançou para a fase {current_stage}"
                    )

                else:

                    game_state = "victory"

                    print(
                        "[MAIN] Arithvale concluído!"
                    )

    # Verifica se o jogador perdeu todas as vidas
    if game_state == "playing" and stats.is_dead():

        game_state = "death"

        death_start_time = pygame.time.get_ticks()

        print(
            "[MAIN] Todas as vidas foram perdidas."
        )

    # Tela de derrota
    if game_state == "death":

        current_time = pygame.time.get_ticks()

        # Aguarda 3 segundos antes de reiniciar
        if current_time - death_start_time >= death_duration:

            level, player, stats = reset_game()

            current_stage = 1

            camera = Camera()
            math_battle = MathBattle()

            projectiles = []

            collision_detected = False

            pending_enemy_spawns = {
                "terrestrial": 0,
                "flying": 0,
                "underground": 0
            }

            last_spawn_request = pygame.time.get_ticks()

            game_state = "playing"

            print(
                "[MAIN] Reiniciando o jogo desde a fase 1."
            )

        # Desenha a tela de derrota
        screen.fill((35, 15, 20))

        death_text = death_font.render(
            "VOCE MORREU!",
            True,
            (230, 65, 65)
        )

        subtitle = message_font.render(
            "Todas as suas vidas foram perdidas.",
            True,
            (255, 255, 255)
        )

        restart_text = message_font.render(
            "Preparando um novo inicio...",
            True,
            (200, 200, 200)
        )

        death_rect = death_text.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 - 80)
        )

        subtitle_rect = subtitle.get_rect(
            center=(WIDTH // 2, HEIGHT // 2)
        )

        restart_rect = restart_text.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 + 65)
        )

        screen.blit(death_text, death_rect)
        screen.blit(subtitle, subtitle_rect)
        screen.blit(restart_text, restart_rect)

        pygame.display.flip()

        clock.tick(FPS)

        continue

    # Tela de vitória
    if game_state == "victory":

        screen.fill(BACKGROUND_COLOR)

        victory_text = victory_font.render(
            "VITORIA!",
            True,
            (100, 230, 140)
        )

        subtitle = message_font.render(
            "Voce concluiu Arithvale!",
            True,
            (255, 255, 255)
        )

        victory_rect = victory_text.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 - 50)
        )

        subtitle_rect = subtitle.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 + 30)
        )

        screen.blit(victory_text, victory_rect)
        screen.blit(subtitle, subtitle_rect)

        pygame.display.flip()

        clock.tick(FPS)

        continue

    # A partir daqui, o jogo está em andamento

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

        if not stats.has_shield():

            all_enemies = (
                level.enemies + level.flying_enemies
            )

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

    level.draw(
        screen,
        camera.offset,
        player
    )

    for projectile in projectiles:
        projectile.draw(screen, camera.offset)

    player.draw(screen, camera.offset)

    hud.draw(screen, stats)

    math_battle.draw(screen, stats)

    # Identificação da fase
    stage_text = stage_font.render(
        f"FASE {current_stage}/3",
        True,
        (255, 255, 255)
    )

    screen.blit(
        stage_text,
        (WIDTH - 180, 25)
    )

    pygame.display.flip()

    clock.tick(FPS)


# Encerramento das threads
concurrency.shutdown()

pygame.quit()
sys.exit()
