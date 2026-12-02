
import pygame
import sys

from settings import (
    WIDTH,
    HEIGHT,
    FPS,
    BACKGROUND_COLOR,
    PLAYER_WIDTH,
    PLAYER_HEIGHT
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


pygame.init()

# ==================================================
# CONFIGURAÇÃO DA TELA
# ==================================================

fullscreen = True

display = pygame.display.set_mode(
    (0, 0),
    pygame.FULLSCREEN
)

# Superfície lógica: mantém as dimensões originais do jogo.
screen = pygame.Surface((WIDTH, HEIGHT))

pygame.display.set_caption(
    "Arithvale - Aventura Além dos Números"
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

    offset_x = (display_width - rendered_width) // 2
    offset_y = (display_height - rendered_height) // 2

    logical_x = (position[0] - offset_x) / scale
    logical_y = (position[1] - offset_y) / scale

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

    offset_x = (display_width - rendered_width) // 2
    offset_y = (display_height - rendered_height) // 2

    display.fill((0, 0, 0))

    display.blit(
        scaled_screen,
        (offset_x, offset_y)
    )

    pygame.display.flip()


# ==================================================
# FONTES
# ==================================================

title_font = pygame.font.Font(None, 105)
subtitle_font = pygame.font.Font(None, 32)
button_font = pygame.font.Font(None, 42)
info_font = pygame.font.Font(None, 30)
small_font = pygame.font.Font(None, 25)
message_font = pygame.font.Font(None, 42)
stage_font = pygame.font.Font(None, 36)
narrative_font = pygame.font.Font(None, 26)


# ==================================================
# ESTADOS DO JOGO
# ==================================================

game_state = "menu"

current_stage = 1

death_start_time = 0
death_duration = 3000


# Personagem selecionado
selected_character = "aren"


# Sistemas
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

    current_stage = 1

    level = Level(current_stage)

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

    game_state = "playing"

    print(
        f"[ARITHVALE] {selected_character.capitalize()} iniciou uma nova jornada."
    )


def draw_centered_text(text, font, color, y):

    rendered = font.render(
        text,
        True,
        color
    )

    rect = rendered.get_rect(
        center=(WIDTH // 2, y)
    )

    screen.blit(rendered, rect)


def draw_button(text, rect, mouse_position):

    hovered = rect.collidepoint(mouse_position)

    background_color = (
        (95, 75, 155)
        if hovered
        else (48, 42, 85)
    )

    border_color = (
        (220, 190, 255)
        if hovered
        else (120, 105, 180)
    )

    pygame.draw.rect(
        screen,
        background_color,
        rect,
        border_radius=12
    )

    pygame.draw.rect(
        screen,
        border_color,
        rect,
        width=2,
        border_radius=12
    )

    rendered_text = button_font.render(
        text,
        True,
        (255, 255, 255)
    )

    screen.blit(
        rendered_text,
        rendered_text.get_rect(center=rect.center)
    )


def draw_menu_background():

    screen.fill((15, 13, 35))

    # Horizonte mágico
    pygame.draw.rect(
        screen,
        (25, 22, 55),
        (0, 420, WIDTH, 300)
    )

    # Estruturas ao fundo
    for x in range(50, WIDTH, 180):

        pygame.draw.rect(
            screen,
            (35, 31, 72),
            (x, 360, 65, 300)
        )

        pygame.draw.polygon(
            screen,
            (45, 38, 90),
            [
                (x - 15, 360),
                (x + 32, 290),
                (x + 80, 360)
            ]
        )

    # Símbolos luminosos decorativos
    symbols = ["+", "x", "=", "÷"]

    for i, symbol in enumerate(symbols):

        text = subtitle_font.render(
            symbol,
            True,
            (115, 95, 190)
        )

        screen.blit(
            text,
            (130 + i * 290, 170 + (i % 2) * 35)
        )


def draw_character_card(rect, character, selected):

    # Cores de destaque
    if selected:
        border_color = (225, 195, 255)
        background_color = (65, 48, 105)
    else:
        border_color = (95, 85, 135)
        background_color = (35, 30, 65)

    pygame.draw.rect(
        screen,
        background_color,
        rect,
        border_radius=16
    )

    pygame.draw.rect(
        screen,
        border_color,
        rect,
        width=4 if selected else 2,
        border_radius=16
    )

    # Nome e identificação
    if character == "aren":
        name = "AREN"
        description = "Protagonista masculino"
    else:
        name = "LIORA"
        description = "Protagonista feminina"

    name_text = subtitle_font.render(
        name,
        True,
        (235, 220, 255)
    )

    screen.blit(
        name_text,
        name_text.get_rect(
            center=(rect.centerx, rect.top + 42)
        )
    )

    # Desenho do personagem
    preview_player = Player(
        rect.centerx - PLAYER_WIDTH // 2,
        rect.top + 85,
        character
    )

    preview_player.draw(screen, 0)

    description_text = small_font.render(
        description,
        True,
        (190, 180, 220)
    )

    screen.blit(
        description_text,
        description_text.get_rect(
            center=(rect.centerx, rect.bottom - 28)
        )
    )

    # Indicação de seleção
    if selected:

        selected_text = small_font.render(
            "SELECIONADO",
            True,
            (255, 220, 130)
        )

        screen.blit(
            selected_text,
            selected_text.get_rect(
                center=(rect.centerx, rect.bottom + 20)
            )
        )


# ==================================================
# BOTÕES DO MENU PRINCIPAL
# ==================================================

start_button = pygame.Rect(
    WIDTH // 2 - 170,
    390,
    340,
    65
)

controls_button = pygame.Rect(
    WIDTH // 2 - 170,
    475,
    340,
    65
)

quit_button = pygame.Rect(
    WIDTH // 2 - 170,
    560,
    340,
    65
)


# Botões da seleção
aren_card = pygame.Rect(
    WIDTH // 2 - 285,
    245,
    250,
    260
)

liora_card = pygame.Rect(
    WIDTH // 2 + 35,
    245,
    250,
    260
)

confirm_character_button = pygame.Rect(
    WIDTH // 2 - 170,
    555,
    340,
    60
)

back_character_button = pygame.Rect(
    WIDTH // 2 - 150,
    630,
    300,
    55
)


# Botão da tela de comandos
back_button = pygame.Rect(
    WIDTH // 2 - 150,
    590,
    300,
    60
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

    # Eventos
    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False
            continue

        # Alternância entre tela cheia e janela.
        if (
            event.type == pygame.KEYDOWN
            and event.key == pygame.K_F11
        ):

            toggle_fullscreen()
            continue

        # Converte as coordenadas do mouse para a
        # resolução lógica do jogo.
        if event.type == pygame.MOUSEBUTTONDOWN:

            event_mouse_position = get_logical_mouse_position(
                event.pos
            )

        # Menu principal
        if game_state == "menu":

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    if start_button.collidepoint(event_mouse_position):

                        game_state = "character_select"

                    elif controls_button.collidepoint(event_mouse_position):

                        game_state = "controls"

                    elif quit_button.collidepoint(event_mouse_position):

                        running = False

        # Seleção de personagem
        elif game_state == "character_select":

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    if aren_card.collidepoint(event_mouse_position):

                        selected_character = "aren"

                    elif liora_card.collidepoint(event_mouse_position):

                        selected_character = "liora"

                    elif confirm_character_button.collidepoint(event_mouse_position):

                        start_new_game(selected_character)

                    elif back_character_button.collidepoint(event_mouse_position):

                        game_state = "menu"

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:

                    game_state = "menu"

                elif event.key in (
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

                    start_new_game(selected_character)

        # Tela de comandos
        elif game_state == "controls":

            if event.type == pygame.MOUSEBUTTONDOWN:

                if (
                    event.button == 1
                    and back_button.collidepoint(event_mouse_position)
                ):

                    game_state = "menu"

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    game_state = "menu"

        # Durante a partida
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

                    # Só inicia outro disparo quando não existe
                    # uma animação de disparo em andamento.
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

                        level = Level(current_stage)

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

                        print(
                            f"[ARITHVALE] Fragmento {current_stage} revelado."
                        )

                    else:

                        game_state = "victory"

                        print(
                            "[ARITHVALE] A jornada foi concluida."
                        )

        # Tela de vitória
        elif game_state == "victory":

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    game_state = "menu"

                elif event.key == pygame.K_RETURN:
                    start_new_game()

        # Tela de derrota
        elif game_state == "death":

            pass

    # ==================================================
    # MENU PRINCIPAL
    # ==================================================

    if game_state == "menu":

        draw_menu_background()

        draw_centered_text(
            "ARITHVALE",
            title_font,
            (215, 190, 255),
            190
        )

        draw_centered_text(
            "Aventura Além dos Números",
            subtitle_font,
            (190, 180, 225),
            255
        )

        draw_centered_text(
            "Os antigos simbolos aguardam um novo explorador.",
            info_font,
            (170, 165, 205),
            305
        )

        draw_centered_text(
            "Agora, aquilo de que tanto tentava fugir se tornou sua única chance de escapar.",
            narrative_font,
            (220, 210, 240),
            350
        )

        draw_button(
            "Iniciar jornada",
            start_button,
            mouse_position
        )

        draw_button(
            "Conhecer os comandos",
            controls_button,
            mouse_position
        )

        draw_button(
            "Deixar Arithvale",
            quit_button,
            mouse_position
        )

    # ==================================================
    # SELEÇÃO DE PERSONAGEM
    # ==================================================

    elif game_state == "character_select":

        screen.fill((17, 14, 40))

        draw_centered_text(
            "ESCOLHA SEU EXPLORADOR",
            title_font,
            (215, 190, 255),
            105
        )

        draw_centered_text(
            "Duas jornadas. Um mesmo destino.",
            subtitle_font,
            (190, 180, 225),
            165
        )

        # Cartão de Aren
        draw_character_card(
            aren_card,
            "aren",
            selected_character == "aren"
        )

        # Cartão de Liora
        draw_character_card(
            liora_card,
            "liora",
            selected_character == "liora"
        )

        draw_button(
            "Confirmar escolha",
            confirm_character_button,
            mouse_position
        )

        draw_button(
            "Retornar ao menu",
            back_character_button,
            mouse_position
        )

        draw_centered_text(
            "Use as setas para escolher ou clique no personagem.",
            small_font,
            (175, 165, 205),
            HEIGHT - 18
        )

    # ==================================================
    # TELA DE COMANDOS
    # ==================================================

    elif game_state == "controls":

        screen.fill((17, 15, 38))

        draw_centered_text(
            "GUIA DO EXPLORADOR",
            title_font,
            (215, 190, 255),
            105
        )

        draw_centered_text(
            "Os simbolos de Arithvale respondem aos seus comandos.",
            info_font,
            (190, 180, 225),
            170
        )

        controls = [
            ("A / Seta esquerda", "Caminhar para a esquerda"),
            ("D / Seta direita", "Caminhar para a direita"),
            ("ESPACO / W / Seta cima", "Saltar"),
            ("F", "Disparar um projétil"),
            ("E", "Despertar um Marco de Arithvale"),
            ("ENTER", "Confirmar resposta matemática"),
            ("BACKSPACE", "Apagar número digitado")
        ]

        start_y = 250

        for index, (key, description) in enumerate(controls):

            y = start_y + index * 43

            key_text = subtitle_font.render(
                key,
                True,
                (255, 220, 130)
            )

            description_text = info_font.render(
                description,
                True,
                (225, 225, 240)
            )

            screen.blit(
                key_text,
                (WIDTH // 2 - 350, y)
            )

            screen.blit(
                description_text,
                (WIDTH // 2 - 40, y)
            )

        draw_button(
            "Retornar ao menu",
            back_button,
            mouse_position
        )

    # ==================================================
    # DERROTA
    # ==================================================

    elif game_state == "death":

        current_time = pygame.time.get_ticks()

        if current_time - death_start_time >= death_duration:

            start_new_game()

        else:

            screen.fill((22, 12, 38))

            draw_centered_text(
                "A ENERGIA SE DISSIPOU...",
                title_font,
                (210, 100, 160),
                HEIGHT // 2 - 90
            )

            draw_centered_text(
                "Os caminhos de Arithvale aguardam seu retorno.",
                message_font,
                (225, 205, 240),
                HEIGHT // 2
            )

            draw_centered_text(
                "Uma nova jornada esta prestes a comecar.",
                info_font,
                (175, 165, 205),
                HEIGHT // 2 + 65
            )

    # ==================================================
    # VITÓRIA
    # ==================================================

    elif game_state == "victory":

        screen.fill((18, 24, 48))

        draw_centered_text(
            "O CAMINHO FOI REVELADO!",
            title_font,
            (150, 240, 190),
            HEIGHT // 2 - 100
        )

        draw_centered_text(
            "Voce atravessou os tres fragmentos de Arithvale.",
            message_font,
            (230, 225, 245),
            HEIGHT // 2 - 20
        )

        draw_centered_text(
            "Sua jornada agora faz parte das historias deste mundo.",
            info_font,
            (190, 185, 220),
            HEIGHT // 2 + 45
        )

        draw_centered_text(
            "ENTER: Nova jornada     ESC: Menu principal",
            small_font,
            (255, 220, 130),
            HEIGHT // 2 + 125
        )

    # ==================================================
    # PARTIDA
    # ==================================================

    elif game_state == "playing":

        # Verifica derrota
        if stats.is_dead():

            game_state = "death"
            death_start_time = pygame.time.get_ticks()

            print(
                "[ARITHVALE] A energia do explorador se dissipou."
            )

        else:

            # Recebe resultados das threads
            for result in concurrency.get_results():

                enemy_type = result["enemy_type"]

                pending_enemy_spawns[enemy_type] = max(
                    0,
                    pending_enemy_spawns[enemy_type] - 1
                )

                spawn_x = result["x"]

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

            # Solicita novos inimigos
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

                            break

                last_spawn_request = current_time

            keys = pygame.key.get_pressed()

            # Sincroniza os temporizadores durante a batalha
            if math_battle.active:

                for enemy in level.underground_enemies:

                     enemy.sync_timer()

            # Atualização fora da batalha
            if not math_battle.active:         


                player.update(
                    keys,
                    jump_pressed,
                    level.platforms
                )

                # Disparo sincronizado com o quadro 04.png.
                if player.consume_shoot_request():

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

                level.update(player)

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

                # Escudos
                for pickup in level.shield_pickups[:]:

                    if player.rect.colliderect(pickup.rect):

                        stats.activate_shield()
                        level.shield_pickups.remove(pickup)

                # Projéteis
                for projectile in projectiles[:]:

                    projectile.update()

                    if projectile.is_outside_world():

                        projectiles.remove(projectile)
                        continue

                    hit_enemy = False

                    for enemy in level.enemies[:]:

                        if projectile.rect.colliderect(enemy.rect):

                            level.enemies.remove(enemy)
                            projectiles.remove(projectile)
                            hit_enemy = True
                            break

                    if not hit_enemy:

                        for enemy in level.flying_enemies[:]:

                            if projectile.rect.colliderect(enemy.rect):

                                level.flying_enemies.remove(enemy)
                                projectiles.remove(projectile)
                                hit_enemy = True
                                break

                    if not hit_enemy:

                        for enemy in level.underground_enemies[:]:

                            
                            if (
                                enemy.is_vulnerable
                                and projectile.rect.colliderect(enemy.rect)
                            ):

                                level.underground_enemies.remove(enemy)
                                projectiles.remove(projectile)
                                hit_enemy = True
                                break

                # Pedras
                for underground_enemy in level.underground_enemies:

                    for rock in underground_enemy.rocks[:]:

                        if player.rect.colliderect(rock.rect):

                            stats.take_damage()
                            underground_enemy.rocks.remove(rock)

                # Contato com inimigos
                player_touching_enemy = False

                if not stats.has_shield():

                    all_enemies = (
                        level.enemies + level.flying_enemies
                    )

                    for enemy in level.underground_enemies:

                        if enemy.is_vulnerable:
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

            # Desenho da fase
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

    # Apresenta a superfície lógica na tela física.
    present_screen()

    clock.tick(FPS)


# ==================================================
# ENCERRAMENTO
# ==================================================

# Encerra as threads antes de fechar o Pygame.
concurrency.shutdown()

pygame.quit()
sys.exit()
