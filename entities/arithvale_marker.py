
import pygame

from pathlib import Path


class ArithvaleMarker:

    def __init__(self, x, y, stage_number):

        # Área original de interação.
        self.rect = pygame.Rect(x, y, 54, 90)

        self.stage_number = stage_number

        self.colors = {
            1: (70, 220, 130),
            2: (240, 190, 70),
            3: (170, 100, 255)
        }

        self.color = self.colors.get(
            stage_number,
            (170, 100, 255)
        )

        self.font = pygame.font.Font(None, 28)

        # Configurações visuais.
        self.visual_height = 150
        self.visual_offset_y = 0

        # Caminho das imagens.
        self.assets_path = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "marker"
        )

        # Carrega os dois estados do Marco.
        self.inactive_image = self.load_image(
            "inactive.png"
        )

        self.active_image = self.load_image(
            "active.png"
        )

        # Prepara os sprites com dimensões consistentes.
        self.prepare_images()

    # ==================================================
    # CARREGAMENTO DAS IMAGENS
    # ==================================================

    def load_image(self, filename):

        path = self.assets_path / filename

        if not path.is_file():

            print(
                f"[ARITHVALE] Asset não encontrado: {path}"
            )

            return None

        image = pygame.image.load(
            str(path)
        ).convert_alpha()

        # Remove margens transparentes.
        bounds = image.get_bounding_rect(
            min_alpha=40
        )

        if bounds.width > 0 and bounds.height > 0:

            image = image.subsurface(
                bounds
            ).copy()

        return image

    # ==================================================
    # REDIMENSIONAMENTO
    # ==================================================

    def prepare_images(self):

        reference_image = self.inactive_image

        if reference_image is None:

            reference_image = self.active_image

        if reference_image is None:

            return

        scale = (
            self.visual_height
            / reference_image.get_height()
        )

        visual_width = max(
            1,
            round(
                reference_image.get_width() * scale
            )
        )

        target_size = (
            visual_width,
            self.visual_height
        )

        if self.inactive_image is not None:

            self.inactive_image = pygame.transform.scale(
                self.inactive_image,
                target_size
            )

        if self.active_image is not None:

            self.active_image = pygame.transform.scale(
                self.active_image,
                target_size
            )

    # ==================================================
    # ÁREA DE INTERAÇÃO
    # ==================================================

    def is_player_near(self, player):

        interaction_area = self.rect.inflate(
            110,
            70
        )

        return interaction_area.colliderect(
            player.rect
        )

    # ==================================================
    # DESENHO DO MARCO
    # ==================================================

    def draw(self, screen, camera_offset, player):

        screen_rect = self.rect.move(
            -camera_offset,
            0
        )

        player_near = self.is_player_near(
            player
        )

        # Alterna entre os estados do Marco.
        if player_near:

            image = self.active_image

            if image is None:

                image = self.inactive_image

        else:

            image = self.inactive_image

            if image is None:

                image = self.active_image

        if image is not None:

            # Alinha a base do Marco ao chão.
            image_rect = image.get_rect(
                midbottom=(
                    screen_rect.centerx,
                    screen_rect.bottom
                    - self.visual_offset_y
                )
            )

            screen.blit(
                image,
                image_rect
            )

            marker_top = image_rect.top

        else:

            # Visual de reserva caso faltem imagens.
            pygame.draw.rect(
                screen,
                self.color,
                screen_rect,
                border_radius=8
            )

            pygame.draw.circle(
                screen,
                (255, 255, 255),
                screen_rect.center,
                12
            )

            marker_top = screen_rect.top

        # ==============================================
        # PROMPT DE INTERAÇÃO
        # ==============================================

        if player_near:

            prompt = self.font.render(
                "[E] Despertar o Marco",
                True,
                (255, 235, 210)
            )

            prompt_rect = prompt.get_rect(
                center=(
                    screen_rect.centerx,
                    marker_top - 25
                )
            )

            # Impede que a mensagem saia da tela.
            prompt_rect.clamp_ip(
                screen.get_rect().inflate(-24, -24)
            )

            background = prompt_rect.inflate(
                20,
                12
            )

            pygame.draw.rect(
                screen,
                (28, 16, 55),
                background,
                border_radius=8
            )

            pygame.draw.rect(
                screen,
                (220, 170, 255),
                background,
                width=2,
                border_radius=8
            )

            screen.blit(
                prompt,
                prompt_rect
            )
