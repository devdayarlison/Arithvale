
import os
import pygame
import random

from entities.rock import Rock


class UndergroundEnemy:

    def __init__(self, positions):

        self.positions = positions

        # Dimensões da hitbox e posição do solo
        self.rect = pygame.Rect(0, 0, 80, 84)
        self.ground_y = 660

        # Controle de estados
        self.hidden = True
        self.direction = 1

        self.state_elapsed = 0
        self.hidden_duration = 3500
        self.emerge_duration = 1800

        self.rocks = []

        # Controle do evento de arremesso
        self.throw_event_sent = False

        # Carregamento das animações
        self.animations = {}
        self.flipped_animations = {}

        self.sprite_scale = 1.8

        self.load_animations()

        # Estado inicial da animação
        self.current_animation = "emerge"
        self.animation_frame = 0

        # Duração das animações em milissegundos
        self.animation_durations = {
            "emerge": 400,
            "idle": 400,
            "throw": 600,
            "hide": 400
        }

        self.choose_position()

        # Controle do tempo ativo
        self.last_update_time = pygame.time.get_ticks()

    @property
    def is_vulnerable(self):

        # Permite colisões somente quando está totalmente exposto
        return (
            not self.hidden
            and self.current_animation in ("idle", "throw")
        )

    def load_animations(self):

        project_folder = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        enemy_folder = os.path.join(
            project_folder,
            "assets",
            "enemies",
            "underground"
        )

        animation_names = [
            "emerge",
            "idle",
            "throw",
            "hide"
        ]

        for animation_name in animation_names:

            animation_folder = os.path.join(
                enemy_folder,
                animation_name
            )

            if not os.path.isdir(animation_folder):

                raise FileNotFoundError(
                    f"Animation folder not found: "
                    f"{animation_folder}"
                )

            files = sorted(
                filename
                for filename in os.listdir(animation_folder)
                if filename.lower().endswith(".png")
            )

            if not files:

                raise FileNotFoundError(
                    f"No sprites found in: "
                    f"{animation_folder}"
                )

            self.animations[animation_name] = []

            for filename in files:

                image_path = os.path.join(
                    animation_folder,
                    filename
                )

                image = pygame.image.load(
                    image_path
                ).convert_alpha()

                new_width = max(
                    1,
                    round(
                        image.get_width() * self.sprite_scale
                    )
                )

                new_height = max(
                    1,
                    round(
                        image.get_height() * self.sprite_scale
                    )
                )

                scaled_image = pygame.transform.scale(
                    image,
                    (new_width, new_height)
                )

                self.animations[animation_name].append(
                    scaled_image
                )

            # Cria as versões voltadas para a esquerda
            self.flipped_animations[animation_name] = [
                pygame.transform.flip(frame, True, False)
                for frame in self.animations[animation_name]
            ]

    def choose_position(self):

        self.position = random.choice(self.positions)

        self.rect.centerx = self.position
        self.rect.bottom = self.ground_y

    def sync_timer(self):

        # Impede o avanço do temporizador durante as batalhas
        self.last_update_time = pygame.time.get_ticks()

    def throw_rock(self, player):

        # Define a origem do projétil
        rock_x = (
            self.rect.centerx + 35 * self.direction
        )

        rock_y = self.rect.top + 25

        self.rocks.append(
            Rock(
                rock_x,
                rock_y,
                player.rect.centerx,
                player.rect.centery
            )
        )

    def update_animation(self, player):

        elapsed = self.state_elapsed

        # Determina a animação conforme o tempo de exposição
        if elapsed < 400:

            animation_name = "emerge"
            animation_elapsed = elapsed

        elif elapsed < 800:

            animation_name = "idle"
            animation_elapsed = elapsed - 400

        elif elapsed < 1400:

            animation_name = "throw"
            animation_elapsed = elapsed - 800

        else:

            animation_name = "hide"
            animation_elapsed = elapsed - 1400

        self.current_animation = animation_name

        frames = self.animations[animation_name]

        duration = self.animation_durations[
            animation_name
        ]

        # Calcula o quadro atual
        self.animation_frame = min(
            int(
                animation_elapsed * len(frames) / duration
            ),
            len(frames) - 1
        )

        # Mantém o Titã voltado para o jogador antes do ataque
        if not self.throw_event_sent:

            if player.rect.centerx >= self.rect.centerx:
                self.direction = 1
            else:
                self.direction = -1

        # Lança a pedra ao alcançar o quinto quadro de Throw
        if elapsed >= 1200 and not self.throw_event_sent:

            self.throw_rock(player)
            self.throw_event_sent = True

    def update(self, player):

        current_time = pygame.time.get_ticks()

        # Calcula somente o tempo ativo entre atualizações
        delta_time = current_time - self.last_update_time
        self.last_update_time = current_time

        self.state_elapsed += delta_time

        if self.hidden:

            if self.state_elapsed >= self.hidden_duration:

                self.choose_position()

                self.hidden = False
                self.state_elapsed = 0

                self.current_animation = "emerge"
                self.animation_frame = 0

                self.throw_event_sent = False

                self.update_animation(player)

        else:

            if self.state_elapsed >= self.emerge_duration:

                self.hidden = True
                self.state_elapsed = 0

            else:

                self.update_animation(player)

        # Atualiza as pedras existentes
        for rock in self.rocks[:]:

            rock.update()

            if (
                rock.rect.right < 0
                or rock.rect.left > 2560
                or rock.rect.bottom < 0
                or rock.rect.top > 720
            ):

                self.rocks.remove(rock)

    def draw(self, screen, camera_offset):

        if not self.hidden:

            # Seleciona a direção da animação
            if self.direction == 1:

                frames = self.animations[
                    self.current_animation
                ]

            else:

                frames = self.flipped_animations[
                    self.current_animation
                ]

            image = frames[self.animation_frame]

            screen_rect = self.rect.move(
                -camera_offset,
                0
            )

            # Compensa a margem transparente do sprite
            image_rect = image.get_rect(
                midbottom=(
                    screen_rect.centerx,
                    screen_rect.bottom + 3
                )
            )

            screen.blit(image, image_rect)

        # Renderiza as pedras independentemente do Titã
        for rock in self.rocks:

            rock.draw(screen, camera_offset)
