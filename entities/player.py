
import os
import pygame

from settings import (
    PLAYER_WIDTH,
    PLAYER_HEIGHT,
    PLAYER_SPEED,
    GRAVITY,
    JUMP_FORCE,
    MAX_FALL_SPEED,
    WORLD_WIDTH
)


class Player:

    def __init__(self, x, y, character="aren"):

        self.rect = pygame.Rect(
            x,
            y,
            PLAYER_WIDTH,
            PLAYER_HEIGHT
        )

        self.character = character.lower()

        if self.character not in ("aren", "liora"):
            self.character = "aren"

        self.speed = PLAYER_SPEED
        self.velocity_y = 0
        self.on_ground = False

        # Buffer de pulo
        self.jump_buffer = 0
        self.jump_buffer_duration = 10

        # Direção: 1 = direita, -1 = esquerda
        self.direction = 1

        self.is_moving = False

        # Carregamento das animações
        self.animations = {}
        self.flipped_animations = {}

        self.load_animations()

        # Estado da animação
        self.current_animation = "idle"
        self.animation_frame = 0
        self.animation_timer = pygame.time.get_ticks()

        # Duração de cada quadro em milissegundos
        self.animation_speeds = {
            "idle": 500,
            "walk": 150,
            "jump": 180,
            "shoot": 130
        }

        self.shooting_animation = False

        # Controle do evento de disparo.
        # O índice 3 corresponde ao arquivo 04.png.
        self.shoot_projectile_frame = 3
        self.shoot_projectile_requested = False
        self.shoot_event_sent = False

    def load_animations(self):

        project_folder = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        character_folder = os.path.join(
            project_folder,
            "assets",
            "characters",
            self.character
        )

        animation_names = [
            "idle",
            "walk",
            "jump",
            "shoot"
        ]

        raw_animations = {}

        # Carrega todas as imagens.
        for animation_name in animation_names:

            animation_folder = os.path.join(
                character_folder,
                animation_name
            )

            if not os.path.isdir(animation_folder):
                raise FileNotFoundError(
                    f"Pasta não encontrada: {animation_folder}"
                )

            files = sorted(
                filename
                for filename in os.listdir(animation_folder)
                if filename.lower().endswith(".png")
                and not (
                    animation_name == "shoot"
                    and filename.lower() == "05.png"
                )
            )

            if not files:
                raise FileNotFoundError(
                    f"Nenhum sprite encontrado em: {animation_folder}"
                )

            raw_animations[animation_name] = []

            for filename in files:

                image_path = os.path.join(
                    animation_folder,
                    filename
                )

                image = pygame.image.load(
                    image_path
                ).convert_alpha()

                raw_animations[animation_name].append(image)

        # Usa o primeiro quadro de Idle como referência de escala.
        reference_height = raw_animations["idle"][0].get_height()

        self.sprite_scale = PLAYER_HEIGHT / reference_height

        scaled_animations = {}

        max_width = 0
        max_height = 0

        # Redimensiona todos os quadros com a mesma escala.
        for animation_name, frames in raw_animations.items():

            scaled_animations[animation_name] = []

            for image in frames:

                new_width = max(
                    1,
                    round(image.get_width() * self.sprite_scale)
                )

                new_height = max(
                    1,
                    round(image.get_height() * self.sprite_scale)
                )

                scaled_image = pygame.transform.scale(
                    image,
                    (new_width, new_height)
                )

                scaled_animations[animation_name].append(
                    scaled_image
                )

                max_width = max(
                    max_width,
                    new_width
                )

                max_height = max(
                    max_height,
                    new_height
                )

        # Padroniza o tamanho de todos os quadros.
        # Todos ficam centralizados e alinhados pela base.
        self.animations = {}
        self.flipped_animations = {}

        for animation_name, frames in scaled_animations.items():

            self.animations[animation_name] = []

            for image in frames:

                canvas = pygame.Surface(
                    (max_width, max_height),
                    pygame.SRCALPHA
                )

                image_rect = image.get_rect(
                    midbottom=(
                        max_width // 2,
                        max_height
                    )
                )

                canvas.blit(image, image_rect)

                self.animations[animation_name].append(
                    canvas
                )

            # Versões voltadas para a esquerda.
            self.flipped_animations[animation_name] = [
                pygame.transform.flip(frame, True, False)
                for frame in self.animations[animation_name]
            ]

        self.sprite_height = max_height

    def trigger_shoot_animation(self):

        # Não reinicia uma animação de disparo em andamento.
        if self.shooting_animation:
            return False

        self.shooting_animation = True

        self.current_animation = "shoot"
        self.animation_frame = 0
        self.animation_timer = pygame.time.get_ticks()

        # Reinicia o controle do evento.
        self.shoot_projectile_requested = False
        self.shoot_event_sent = False

        return True

    def consume_shoot_request(self):

        # Entrega a solicitação uma única vez.
        if not self.shoot_projectile_requested:
            return False

        self.shoot_projectile_requested = False
        return True

    def update_animation(self):

        now = pygame.time.get_ticks()

        # Define a prioridade das animações.
        if self.shooting_animation:

            animation_name = "shoot"

        elif not self.on_ground:

            animation_name = "jump"

        elif self.is_moving:

            animation_name = "walk"

        else:

            animation_name = "idle"

        # Reinicia somente quando o estado muda.
        if animation_name != self.current_animation:

            self.current_animation = animation_name
            self.animation_frame = 0
            self.animation_timer = now

        # Idle permanece no primeiro quadro.
        # Isso impede oscilações entre poses enquanto parado.
        if self.current_animation == "idle":

            self.animation_frame = 0
            return

        frame_duration = self.animation_speeds[
            self.current_animation
        ]

        if now - self.animation_timer >= frame_duration:

            elapsed_frames = (
                now - self.animation_timer
            ) // frame_duration

            self.animation_timer += (
                elapsed_frames * frame_duration
            )

            frames = self.animations[self.current_animation]

            if self.current_animation == "shoot":

                previous_frame = self.animation_frame

                next_frame = (
                    previous_frame + elapsed_frames
                )

                # Verifica se a animação alcançou o quadro 04.png.
                # Também funciona se vários quadros forem
                # avançados em uma única atualização.
                reached_shoot_frame = (
                    previous_frame < self.shoot_projectile_frame
                    and next_frame >= self.shoot_projectile_frame
                )

                if (
                    reached_shoot_frame
                    and not self.shoot_event_sent
                ):

                    self.shoot_projectile_requested = True
                    self.shoot_event_sent = True

                if next_frame >= len(frames):

                    self.animation_frame = 0
                    self.shooting_animation = False

                else:

                    self.animation_frame = next_frame

            elif self.current_animation == "jump":

                self.animation_frame = min(
                    self.animation_frame + elapsed_frames,
                    len(frames) - 1
                )

            else:

                self.animation_frame = (
                    self.animation_frame + elapsed_frames
                ) % len(frames)

    def update(self, keys, jump_pressed, platforms):

        # Buffer de pulo.
        if jump_pressed:

            self.jump_buffer = self.jump_buffer_duration

        elif self.jump_buffer > 0:

            self.jump_buffer -= 1

        # Movimento horizontal.
        dx = 0

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= self.speed

        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += self.speed

        # Atualiza a direção.
        if dx > 0:

            self.direction = 1

        elif dx < 0:

            self.direction = -1

        old_x = self.rect.x

        self.rect.x += dx

        # Colisão horizontal.
        for platform in platforms:

            if self.rect.colliderect(platform):

                if dx > 0:
                    self.rect.right = platform.left

                elif dx < 0:
                    self.rect.left = platform.right

        # Limites do mundo.
        if self.rect.left < 0:
            self.rect.left = 0

        if self.rect.right > WORLD_WIDTH:
            self.rect.right = WORLD_WIDTH

        # Verifica o deslocamento horizontal real.
        self.is_moving = self.rect.x != old_x

        # Gravidade.
        self.velocity_y += GRAVITY

        if self.velocity_y > MAX_FALL_SPEED:
            self.velocity_y = MAX_FALL_SPEED

        # Guarda a posição anterior para detectar cruzamentos.
        previous_rect = self.rect.copy()

        # Movimento vertical.
        self.rect.y += int(self.velocity_y)

        self.on_ground = False

        # Colisão vertical corrigida.
        for platform in platforms:

            horizontal_overlap = (
                self.rect.right > platform.left
                and self.rect.left < platform.right
            )

            if not horizontal_overlap:
                continue

            # Queda ou contato com o chão.
            if self.velocity_y >= 0:

                crossed_platform_top = (
                    previous_rect.bottom <= platform.top
                    and self.rect.bottom >= platform.top
                )

                if crossed_platform_top:

                    self.rect.bottom = platform.top
                    self.velocity_y = 0
                    self.on_ground = True

            # Subida e colisão com a parte inferior da plataforma.
            elif self.velocity_y < 0:

                crossed_platform_bottom = (
                    previous_rect.top >= platform.bottom
                    and self.rect.top <= platform.bottom
                )

                if crossed_platform_bottom:

                    self.rect.top = platform.bottom
                    self.velocity_y = 0

        # Executa o pulo.
        if self.jump_buffer > 0 and self.on_ground:

            self.velocity_y = JUMP_FORCE
            self.on_ground = False
            self.jump_buffer = 0

        # Atualiza a animação.
        self.update_animation()

    def draw(self, screen, camera_offset):

        frames = self.animations[self.current_animation]

        frame_index = min(
            self.animation_frame,
            len(frames) - 1
        )

        # Escolhe a direção do personagem.
        if self.direction == 1:

            image = frames[frame_index]

        else:

            image = self.flipped_animations[
                self.current_animation
            ][frame_index]

        # Mantém o sprite alinhado pela base da hitbox.
        screen_rect = self.rect.move(
            -camera_offset,
            0
        )

        image_rect = image.get_rect(
            midbottom=(
                screen_rect.centerx,
                screen_rect.bottom
            )
        )

        screen.blit(image, image_rect)
