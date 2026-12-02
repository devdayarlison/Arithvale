
import os
import pygame


class Enemy:

    def __init__(self, x, y, left_limit, right_limit):

        self.rect = pygame.Rect(x, y, 42, 40)

        # Limites da patrulha
        self.left_limit = left_limit
        self.right_limit = right_limit

        # Velocidade e direção
        self.speed = 2
        self.direction = 1

        # Carregamento das animações
        self.animations = {}
        self.flipped_animations = {}

        self.load_animations()

        # Estado da animação
        self.current_animation = "walk"
        self.animation_frame = 0
        self.animation_timer = pygame.time.get_ticks()

        # Duração de cada quadro em milissegundos
        self.animation_speeds = {
            "walk": 150
        }

    def load_animations(self):

        project_folder = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        enemy_folder = os.path.join(
            project_folder,
            "assets",
            "enemies",
            "ground"
        )

        animation_names = ["walk"]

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

            frames = []

            # Carrega os quadros da animação.
            for filename in files:

                image_path = os.path.join(
                    animation_folder,
                    filename
                )

                image = pygame.image.load(
                    image_path
                ).convert_alpha()

                frames.append(image)

            # Utiliza uma escala uniforme entre os quadros.
            reference_height = frames[0].get_height()

            # Mantém o tamanho visual adequado à hitbox.
            sprite_scale = 0.85

            self.animations[animation_name] = []

            for image in frames:

                new_width = max(
                    1,
                    round(image.get_width() * sprite_scale)
                )

                new_height = max(
                    1,
                    round(image.get_height() * sprite_scale)
                )

                scaled_image = pygame.transform.scale(
                    image,
                    (new_width, new_height)
                )

                self.animations[animation_name].append(
                    scaled_image
                )

            # Cria as versões voltadas para a esquerda.
            self.flipped_animations[animation_name] = [
                pygame.transform.flip(frame, True, False)
                for frame in self.animations[animation_name]
            ]

    def update_animation(self):

        now = pygame.time.get_ticks()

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

            frames = self.animations[
                self.current_animation
            ]

            self.animation_frame = (
                self.animation_frame + elapsed_frames
            ) % len(frames)

    def update(self):

        # Movimenta o inimigo.
        self.rect.x += self.speed * self.direction

        # Verifica se chegou ao limite direito.
        if self.rect.right >= self.right_limit:

            self.rect.right = self.right_limit
            self.direction = -1

        # Verifica se chegou ao limite esquerdo.
        elif self.rect.left <= self.left_limit:

            self.rect.left = self.left_limit
            self.direction = 1

        # Atualiza a animação.
        self.update_animation()

    def draw(self, screen, camera_offset):

        # Escolhe os quadros conforme a direção.
        if self.direction == 1:

            frames = self.animations[
                self.current_animation
            ]

        else:

            frames = self.flipped_animations[
                self.current_animation
            ]

        image = frames[self.animation_frame]

        # Converte a posição do mundo para a tela.
        screen_rect = self.rect.move(
            -camera_offset,
            0
        )

        # Mantém o sprite alinhado pela base da hitbox.
        image_rect = image.get_rect(
            midbottom=(
                screen_rect.centerx,
                screen_rect.bottom
            )
        )

        screen.blit(image, image_rect)
