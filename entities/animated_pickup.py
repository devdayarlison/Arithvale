
import os
import pygame


class AnimatedPickup:

    # Compartilha os sprites entre itens do mesmo tipo
    animation_cache = {}

    def __init__(
        self,
        x,
        y,
        width,
        height,
        item_type,
        sprite_size,
        frame_duration
    ):

        self.rect = pygame.Rect(x, y, width, height)

        self.item_type = item_type
        self.sprite_size = sprite_size
        self.frame_duration = frame_duration

        self.animation_frame = 0
        self.animation_timer = pygame.time.get_ticks()

        self.load_animations()

    def load_animations(self):

        cache_key = (
            self.item_type,
            self.sprite_size
        )

        # Reutiliza os sprites já carregados
        if cache_key in AnimatedPickup.animation_cache:

            self.frames = AnimatedPickup.animation_cache[
                cache_key
            ]

            return

        project_folder = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        animation_folder = os.path.join(
            project_folder,
            "assets",
            "items",
            self.item_type,
            "idle"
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

        raw_frames = []

        # Carrega os quadros da animação
        for filename in files:

            image_path = os.path.join(
                animation_folder,
                filename
            )

            image = pygame.image.load(
                image_path
            ).convert_alpha()

            raw_frames.append(image)

        # Calcula a escala considerando a área visível
        reference_size = max(
            max(
                frame.get_bounding_rect().width,
                frame.get_bounding_rect().height
            )
            for frame in raw_frames
        )

        sprite_scale = self.sprite_size / reference_size

        self.frames = []

        # Redimensiona os quadros com escala uniforme
        for image in raw_frames:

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

            self.frames.append(scaled_image)

        # Armazena os sprites para reutilização
        AnimatedPickup.animation_cache[
            cache_key
        ] = self.frames

    def update_animation(self):

        now = pygame.time.get_ticks()

        elapsed = now - self.animation_timer

        if elapsed >= self.frame_duration:

            elapsed_frames = (
                elapsed // self.frame_duration
            )

            self.animation_timer += (
                elapsed_frames * self.frame_duration
            )

            self.animation_frame = (
                self.animation_frame + elapsed_frames
            ) % len(self.frames)

    def draw(self, screen, camera_offset):

        # Atualiza o quadro da animação
        self.update_animation()

        image = self.frames[self.animation_frame]

        # Converte a posição do mundo para a tela
        screen_rect = self.rect.move(
            -camera_offset,
            0
        )

        # Centraliza o sprite na hitbox
        image_rect = image.get_rect(
            center=screen_rect.center
        )

        screen.blit(image, image_rect)
