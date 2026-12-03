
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
from systems.cutscene import Cutscene
from systems.interface import Interface
from systems.stage_transition import StageTransition


pygame.init()


# ==================================================
# CONFIGURAÇÃO DA TELA
# ==================================================

fullscreen = True

display = pygame.display.set_mode(
    (0, 0),
    pygame.FULLSCREEN
)

screen = pygame.Surface(
    (WIDTH, HEIGHT)
)

# O nome do jogo será revelado após a cutscene.
pygame.display.set_caption(
    "Uma jornada pelos símbolos"
)

clock = pygame.time.Clock()


def toggle_fullscreen():

    global display
    global fullscreen

    fullscreen = not fullscreen

    if fullscreen:

        display = pygame.display.set_mode(
            (0, 0),
            pygame.FULLSCREEN
        )

    else:

        display = pygame.display.set_mode(
            (WIDTH, HEIGHT)
        )


def get_logical_mouse_position(position):

    display_width, display_height = display.get_size()

    scale = min(
        display_width / WIDTH,
        display_height / HEIGHT
    )

    rendered_width = int(WIDTH * scale)
    rendered_height = int(HEIGHT * scale)

    offset_x = (
        display_width - rendered_width
    ) // 2

    offset_y = (
        display_height - rendered_height
    ) // 2

    logical_x = (
        position[0] - offset_x
    ) / scale

    logical_y = (
        position[1] - offset_y
    ) / scale

    return (
        int(logical_x),
        int(logical_y)
    )


def present_screen():

    display_width, display_height = display.get_size()

    scale = min(
        display_width / WIDTH,
        display_height / HEIGHT
    )

    rendered_width = int(WIDTH * scale)
    rendered_height = int(HEIGHT * scale)

    scaled_screen = pygame.transform.scale(
        screen,
        (rendered_width, rendered_height)
    )

    offset_x = (
        display_width - rendered_width
    ) // 2

    offset_y = (
        display_height - rendered_height
    ) // 2

    display.fill((0, 0, 0))

    display.blit(
        scaled_screen,
        (offset_x, offset_y)
    )

    pygame.display.flip()


# ==================================================
# FONTES E INTERFACES
# ==================================================

stage_font = pygame.font.Font(None, 36)

interface = Interface(
    WIDTH,
    HEIGHT
)

cutscene = Cutscene(
    WIDTH,
    HEIGHT
)

stage_transition = StageTransition(WIDTH, HEIGHT)


# ==================================================
# ESTADOS DO JOGO
# ==================================================

# A seleção de personagem é a primeira tela.
game_state = "character_select"

current_stage = 1

death_start_time = 0
death_duration = 10000

# Nenhum personagem começa selecionado.
selected_character = None

opening_completed = False


# ==================================================
# SISTEMAS
# ==================================================

level = None
player = None
stats = None
camera = None
hud = HUD()
math_battle = None


# ==================================================
# CONCORRÊNCIA
# ==================================================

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


# ==================================================
# ELEMENTOS DO JOGADOR
# ==================================================

projectiles = []

collision_detected = False


def reset_spawn_system():

    global pending_enemy_spawns
    global last_spawn_request
    global spawn_type_index

    pending_enemy_spawns = {
        "terrestrial": 0,
        "flying": 0,
        "underground": 0
    }

    last_spawn_request = pygame.time.get_ticks()

    spawn_type_index = 0


# ==================================================
# INICIALIZAÇÃO DA CUTSCENE
# ==================================================

def start_opening():

    global game_state

    if selected_character is None:
        return

    cutscene.start(
        selected_character
    )

    game_state = "cutscene"


def finish_opening():

    global game_state
    global opening_completed

    opening_completed = True

    game_state = "menu"

    pygame.display.set_caption(
        "Arithvale - Aventura Além dos Números"
    )


# ==================================================
# INICIALIZAÇÃO DE UMA PARTIDA
# ==================================================

def start_new_game(character_choice=None):

    global current_stage
    global level
    global player
    global stats
    global camera
    global math_battle
    global projectiles
    global collision_detected
    global game_state
    global selected_character

    if character_choice is not None:

        selected_character = character_choice

    if selected_character is None:
        return

    current_stage = 1

    level = Level(
        current_stage
    )

    player = Player(
        100,
        600,
        selected_character
    )

    stats = PlayerStats()

    camera = Camera()

    math_battle = MathBattle()

    projectiles = []

    collision_detected = False

    reset_spawn_system()

    stage_transition.start(current_stage, level)
    game_state = "stage_transition"

    print(
        f"[ARITHVALE] "
        f"{selected_character.capitalize()} "
        "iniciou uma nova jornada."
    )


# ==================================================
# LOOP PRINCIPAL
# ==================================================

running = True


while running:

    jump_pressed = False

    mouse_position = get_logical_mouse_position(
        pygame.mouse.get_pos()
    )

    # ==============================================
    # EVENTOS
    # ==============================================

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False
            continue

        # Alternância de tela cheia
        if (
            event.type == pygame.KEYDOWN
            and event.key == pygame.K_F11
        ):

            toggle_fullscreen()
            continue

        # Coordenadas lógicas do mouse
        if event.type == pygame.MOUSEBUTTONDOWN:

            event_mouse_position = (
                get_logical_mouse_position(
                    event.pos
                )
            )

        # ==========================================
        # SELEÇÃO DE PERSONAGEM
        # ==========================================

        if game_state == "character_select":

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    if interface.aren_card.collidepoint(
                        event_mouse_position
                    ):

                        selected_character = "aren"

                    elif interface.liora_card.collidepoint(
                        event_mouse_position
                    ):

                        selected_character = "liora"

                    elif (
                        selected_character is not None
                        and interface.confirm_character_button.collidepoint(
                            event_mouse_position
                        )
                    ):

                        start_opening()

                    elif (
                        opening_completed
                        and interface.back_character_button.collidepoint(
                            event_mouse_position
                        )
                    ):

                        game_state = "menu"

            if event.type == pygame.KEYDOWN:

                if event.key in (
                    pygame.K_LEFT,
                    pygame.K_a
                ):

                    selected_character = "aren"

                elif event.key in (
                    pygame.K_RIGHT,
                    pygame.K_d
                ):

                    selected_character = "liora"

                elif event.key == pygame.K_RETURN:

                    if selected_character is not None:

                        start_opening()

                elif event.key == pygame.K_ESCAPE:

                    if opening_completed:

                        game_state = "menu"

        # ==========================================
        # CUTSCENE
        # ==========================================

        elif game_state == "cutscene":

            cutscene.handle_event(event)

        # ==========================================
        # MENU PRINCIPAL
        # ==========================================

        elif game_state == "menu":

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    if interface.start_button.collidepoint(
                        event_mouse_position
                    ):

                        start_new_game(
                            selected_character
                        )

                    elif interface.controls_button.collidepoint(
                        event_mouse_position
                    ):

                        game_state = "controls"

                    elif interface.quit_button.collidepoint(
                        event_mouse_position
                    ):

                        running = False

        # ==========================================
        # TELA DE COMANDOS
        # ==========================================

        elif game_state == "controls":

            if event.type == pygame.MOUSEBUTTONDOWN:

                if (
                    event.button == 1
                    and interface.back_button.collidepoint(
                        event_mouse_position
                    )
                ):

                    game_state = "menu"

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:

                    game_state = "menu"

        # ==========================================
        # DURANTE A PARTIDA
        # ==========================================

        elif game_state == "playing":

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

                    if not player.shooting_animation:

                        if stats.use_ammo():

                            player.trigger_shoot_animation()

                # Ativar Marco
                if (
                    event.key == pygame.K_e
                    and level.can_activate_marker(player)
                ):

                    if current_stage < 3:

                        current_stage += 1

                        level = Level(
                            current_stage
                        )

                        player = Player(
                            100,
                            600,
                            selected_character
                        )

                        camera = Camera()

                        math_battle = MathBattle()

                        projectiles = []

                        collision_detected = False

                        reset_spawn_system()

                        # Verifica a validade do escudo antes da transição.
                        stats.has_shield()
                        stage_transition.start(current_stage, level)
                        game_state = "stage_transition"

                        print(
                            f"[ARITHVALE] "
                            f"Fragmento {current_stage} revelado."
                        )

                    else:

                        game_state = "victory"

                        print(
                            "[ARITHVALE] "
                            "A jornada foi concluída."
                        )

        # ==========================================
        # TELA DE VITÓRIA
        # ==========================================

        elif game_state == "victory":

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:

                    game_state = "menu"

                elif event.key == pygame.K_RETURN:

                    start_new_game()

        # ==========================================
        # TELA DE DERROTA
        # ==========================================

        elif game_state == "death":

            pass

    if not running:
        break

    # ==============================================
    # SELEÇÃO DE PERSONAGEM
    # ==============================================

    if game_state == "character_select":

        interface.draw_character_selection(
            screen,
            selected_character,
            mouse_position,
            opening_completed
        )

    # ==============================================
    # CUTSCENE
    # ==============================================

    elif game_state == "cutscene":

        cutscene.update()

        if cutscene.is_finished():

            finish_opening()

            interface.draw_menu(
                screen,
                mouse_position
            )

        else:

            cutscene.draw(screen)

    # ==============================================
    # MENU PRINCIPAL
    # ==============================================

    elif game_state == "menu":

        interface.draw_menu(
            screen,
            mouse_position
        )

    # ==============================================
    # TELA DE COMANDOS
    # ==============================================

    elif game_state == "controls":

        interface.draw_controls(
            screen,
            mouse_position
        )

    # ==============================================
    # DERROTA
    # ==============================================

    elif game_state == "death":

        current_time = pygame.time.get_ticks()

        if (
            current_time - death_start_time
            >= death_duration
        ):

            start_new_game()
            stage_transition.draw(screen)

        else:

            interface.draw_defeat(
                screen
            )

    # ==============================================
    # VITÓRIA
    # ==============================================

    elif game_state == "victory":

        interface.draw_victory(
            screen
        )

    # ==============================================
    # TRANSIÇÃO ENTRE FRAGMENTOS
    # ==============================================

    elif game_state == "stage_transition":

        stage_transition.draw(screen)

        if stage_transition.is_finished():

            now = pygame.time.get_ticks()

            # Preserva a duração restante da barreira arcana.
            if stats.shield_active:
                stats.shield_end_time += (
                    now - stage_transition.started_at
                )

            for enemy in level.underground_enemies:
                enemy.sync_timer()

            last_spawn_request = now
            game_state = "playing"

    # ==============================================
    # PARTIDA
    # ==============================================

    elif game_state == "playing":

        # Verifica derrota
        if stats.is_dead():

            game_state = "death"

            death_start_time = pygame.time.get_ticks()

            interface.draw_defeat(screen)

            print(
                "[ARITHVALE] "
                "A energia do explorador se dissipou."
            )

        else:

            # ======================================
            # RESULTADOS DAS THREADS
            # ======================================

            for result in concurrency.get_results():

                enemy_type = result["enemy_type"]

                pending_enemy_spawns[enemy_type] = max(
                    0,
                    pending_enemy_spawns[enemy_type] - 1
                )

                spawn_x = result["x"]

                if abs(
                    spawn_x - player.rect.x
                ) <= 250:

                    continue

                if enemy_type == "terrestrial":

                    new_enemy = Enemy(
                        x=spawn_x,
                        y=620,
                        left_limit=spawn_x - 80,
                        right_limit=spawn_x + 100
                    )

                    level.enemies.append(
                        new_enemy
                    )

                elif enemy_type == "flying":

                    new_enemy = FlyingEnemy(
                        x=spawn_x,
                        y=300,
                        left_limit=spawn_x - 120,
                        right_limit=spawn_x + 120
                    )

                    level.flying_enemies.append(
                        new_enemy
                    )

                elif enemy_type == "underground":

                    new_enemy = UndergroundEnemy(
                        positions=[spawn_x]
                    )

                    level.underground_enemies.append(
                        new_enemy
                    )

            # ======================================
            # SOLICITAÇÃO DE NOVOS INIMIGOS
            # ======================================

            current_time = pygame.time.get_ticks()

            if (
                current_time - last_spawn_request
                >= spawn_interval
            ):

                available_types = []

                for enemy_type in enemy_types:

                    if enemy_type == "terrestrial":

                        current_count = len(
                            level.enemies
                        )

                    elif enemy_type == "flying":

                        current_count = len(
                            level.flying_enemies
                        )

                    else:

                        current_count = len(
                            level.underground_enemies
                        )

                    total_count = (
                        current_count
                        + pending_enemy_spawns[enemy_type]
                    )

                    if total_count < enemy_limits[enemy_type]:

                        available_types.append(
                            enemy_type
                        )

                if available_types:

                    for _ in range(
                        len(enemy_types)
                    ):

                        selected_type = enemy_types[
                            spawn_type_index
                            % len(enemy_types)
                        ]

                        spawn_type_index += 1

                        if selected_type in available_types:

                            concurrency.request_enemy_spawn(
                                selected_type
                            )

                            pending_enemy_spawns[
                                selected_type
                            ] += 1

                            break

                last_spawn_request = current_time

            keys = pygame.key.get_pressed()

            # Sincroniza temporizadores durante a batalha
            if math_battle.active:

                for enemy in level.underground_enemies:

                    enemy.sync_timer()

            # ======================================
            # ATUALIZAÇÃO DO GAMEPLAY
            # ======================================

            if not math_battle.active:

                player.update(
                    keys,
                    jump_pressed,
                    level.platforms
                )

                # Disparo sincronizado com a animação
                if player.consume_shoot_request():

                    if player.direction == 1:

                        projectile_x = player.rect.right

                    else:

                        projectile_x = player.rect.left - 18

                    projectile_y = (
                        player.rect.centery - 4
                    )

                    projectiles.append(
                        Projectile(
                            projectile_x,
                            projectile_y,
                            player.direction
                        )
                    )

                level.update(player)

                # ==================================
                # MOEDAS
                # ==================================

                for coin in level.coins[:]:

                    if player.rect.colliderect(
                        coin.rect
                    ):

                        stats.collect_coin()

                        level.coins.remove(
                            coin
                        )

                # ==================================
                # MUNIÇÃO
                # ==================================

                for pickup in level.ammo_pickups[:]:

                    if player.rect.colliderect(
                        pickup.rect
                    ):

                        if stats.collect_ammo():

                            level.ammo_pickups.remove(
                                pickup
                            )

                # ==================================
                # ESCUDOS
                # ==================================

                for pickup in level.shield_pickups[:]:

                    if player.rect.colliderect(
                        pickup.rect
                    ):

                        stats.activate_shield()

                        level.shield_pickups.remove(
                            pickup
                        )

                # ==================================
                # PROJÉTEIS
                # ==================================

                for projectile in projectiles[:]:

                    projectile.update()

                    if projectile.is_outside_world():

                        projectiles.remove(
                            projectile
                        )

                        continue

                    hit_enemy = False

                    # Inimigos terrestres
                    for enemy in level.enemies[:]:

                        if projectile.rect.colliderect(
                            enemy.rect
                        ):

                            level.enemies.remove(
                                enemy
                            )

                            projectiles.remove(
                                projectile
                            )

                            hit_enemy = True

                            break

                    # Inimigos voadores
                    if not hit_enemy:

                        for enemy in level.flying_enemies[:]:

                            if projectile.rect.colliderect(
                                enemy.rect
                            ):

                                level.flying_enemies.remove(
                                    enemy
                                )

                                projectiles.remove(
                                    projectile
                                )

                                hit_enemy = True

                                break

                    # Inimigos subterrâneos
                    if not hit_enemy:

                        for enemy in level.underground_enemies[:]:

                            if (
                                enemy.is_vulnerable
                                and projectile.rect.colliderect(
                                    enemy.rect
                                )
                            ):

                                level.underground_enemies.remove(
                                    enemy
                                )

                                projectiles.remove(
                                    projectile
                                )

                                hit_enemy = True

                                break

                # ==================================
                # PEDRAS
                # ==================================

                for underground_enemy in level.underground_enemies:

                    for rock in underground_enemy.rocks[:]:

                        if player.rect.colliderect(
                            rock.rect
                        ):

                            stats.take_damage()

                            underground_enemy.rocks.remove(
                                rock
                            )

                # ==================================
                # CONTATO COM INIMIGOS
                # ==================================

                player_touching_enemy = False

                if not stats.has_shield():

                    all_enemies = (
                        level.enemies
                        + level.flying_enemies
                    )

                    for enemy in level.underground_enemies:

                        if enemy.is_vulnerable:

                            all_enemies.append(
                                enemy
                            )

                    for enemy in all_enemies:

                        if player.rect.colliderect(
                            enemy.rect
                        ):

                            player_touching_enemy = True

                            if not collision_detected:

                                math_battle.start(
                                    enemy
                                )

                            break

                collision_detected = (
                    player_touching_enemy
                )

            # ======================================
            # CÂMERA
            # ======================================

            camera.update(
                player
            )

            # ======================================
            # DESENHO DA FASE
            # ======================================

            screen.fill(
                BACKGROUND_COLOR
            )

            level.draw(
                screen,
                camera.offset,
                player
            )

            for projectile in projectiles:

                projectile.draw(
                    screen,
                    camera.offset
                )

            player.draw(
                screen,
                camera.offset
            )

            hud.draw(
                screen,
                stats
            )

            math_battle.draw(
                screen,
                stats
            )

            # Identificação do fragmento
            stage_text = stage_font.render(
                f"FRAGMENTO {current_stage}/3",
                True,
                (220, 200, 255)
            )

            screen.blit(
                stage_text,
                (WIDTH - 220, 25)
            )

    # ==============================================
    # APRESENTAÇÃO DA TELA
    # ==============================================

    present_screen()

    clock.tick(FPS)


# ==================================================
# ENCERRAMENTO
# ==================================================

# Encerra as threads antes de fechar o Pygame.
concurrency.shutdown()

pygame.quit()

sys.exit()
