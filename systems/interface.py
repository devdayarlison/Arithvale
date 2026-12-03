
from pathlib import Path

import pygame


class Interface:

    def __init__(self, width, height):

        self.width = width
        self.height = height

        self.assets_path = (
            Path(__file__).resolve().parent.parent
            / "assets"
        )

        self.images = {}

        self.button_font = pygame.font.Font(None, 32)
        self.title_font = pygame.font.Font(None, 65)
        self.info_font = pygame.font.Font(None, 30)
        self.small_font = pygame.font.Font(None, 24)

        # Imagens das interfaces
        self.character_selection = self.load_image(
            "screens/character_selection.png"
        )

        self.victory_image = self.load_image(
            "screens/victory.png"
        )

        self.defeat_image = self.load_image(
            "screens/defeat.png"
        )

        self.title_image = self.load_image(
            "cutscene/shared/title.png"
        )

        # Áreas interativas da seleção de personagem.
        # Coordenadas baseadas na imagem de 1648 x 928.
        self.aren_card = self.scaled_rect(
            439, 251, 357, 436
        )

        self.liora_card = self.scaled_rect(
            852, 251, 357, 436
        )

        self.confirm_character_button = self.scaled_rect(
            394, 732, 421, 67
        )

        self.back_character_button = self.scaled_rect(
            857, 732, 388, 67
        )

        # Botões do menu principal.
        # Posicionados abaixo do título.
        self.start_button = self.scaled_rect(
            614, 615, 420, 65
        )

        self.controls_button = self.scaled_rect(
            614, 695, 420, 65
        )

        self.quit_button = self.scaled_rect(
            614, 775, 420, 65
        )

        # Retorno da tela de comandos
        self.back_button = self.scaled_rect(
            624, 780, 400, 70
        )

    def scaled_rect(self, x, y, width, height):

        scale_x = self.width / 1648
        scale_y = self.height / 928

        return pygame.Rect(
            round(x * scale_x),
            round(y * scale_y),
            round(width * scale_x),
            round(height * scale_y)
        )

    def load_image(self, relative_path):

        if relative_path not in self.images:

            path = self.assets_path / relative_path

            if not path.is_file():

                raise FileNotFoundError(
                    f"Imagem não encontrada: {path}"
                )

            image = pygame.image.load(
                str(path)
            ).convert()

            image = pygame.transform.scale(
                image,
                (self.width, self.height)
            )

            self.images[relative_path] = image

        return self.images[relative_path]

    def draw_centered_text(
        self, screen, text, font, color, y
    ):

        rendered = font.render(
            text,
            True,
            color
        )

        screen.blit(
            rendered,
            rendered.get_rect(
                center=(self.width // 2, y)
            )
        )

    def draw_glow(self, screen, rect, color):

        padding = 18

        glow_surface = pygame.Surface(
            (
                rect.width + padding * 2,
                rect.height + padding * 2
            ),
            pygame.SRCALPHA
        )

        local_rect = pygame.Rect(
            padding,
            padding,
            rect.width,
            rect.height
        )

        for expansion, alpha in [
            (24, 12),
            (18, 22),
            (12, 40),
            (6, 90),
            (0, 240)
        ]:

            pygame.draw.rect(
                glow_surface,
                (*color, alpha),
                local_rect.inflate(
                    expansion,
                    expansion
                ),
                width=3,
                border_radius=10
            )

        screen.blit(
            glow_surface,
            (
                rect.x - padding,
                rect.y - padding
            )
        )

    def draw_hover(self, screen, rect):

        hover_surface = pygame.Surface(
            rect.size,
            pygame.SRCALPHA
        )

        hover_surface.fill(
            (215, 160, 255, 28)
        )

        screen.blit(
            hover_surface,
            rect.topleft
        )

        self.draw_glow(
            screen,
            rect,
            (225, 180, 255)
        )

    def draw_button(
        self, screen, text, rect, mouse_position
    ):

        hovered = rect.collidepoint(
            mouse_position
        )

        background_color = (
            (70, 29, 125)
            if hovered
            else (28, 16, 65)
        )

        border_color = (
            (255, 225, 150)
            if hovered
            else (195, 147, 85)
        )

        if hovered:

            self.draw_glow(
                screen,
                rect,
                (210, 100, 255)
            )

        pygame.draw.rect(
            screen,
            background_color,
            rect,
            border_radius=8
        )

        pygame.draw.rect(
            screen,
            border_color,
            rect,
            width=2,
            border_radius=8
        )

        inner_rect = rect.inflate(-8, -8)

        pygame.draw.rect(
            screen,
            (145, 75, 210),
            inner_rect,
            width=1,
            border_radius=5
        )

        rendered_text = self.button_font.render(
            text,
            True,
            (255, 240, 220)
        )

        screen.blit(
            rendered_text,
            rendered_text.get_rect(
                center=rect.center
            )
        )

    def draw_character_selection(
        self,
        screen,
        selected_character,
        mouse_position,
        can_return=False
    ):

        screen.blit(
            self.character_selection,
            (0, 0)
        )

        # Destaque dinâmico do personagem escolhido
        if selected_character == "aren":

            self.draw_glow(
                screen,
                self.aren_card,
                (55, 205, 255)
            )

        elif selected_character == "liora":

            self.draw_glow(
                screen,
                self.liora_card,
                (255, 80, 220)
            )

        # Efeito de aproximação do mouse
        for character, rect in [
            ("aren", self.aren_card),
            ("liora", self.liora_card)
        ]:

            if (
                character != selected_character
                and rect.collidepoint(mouse_position)
            ):

                self.draw_hover(
                    screen,
                    rect
                )

        # Botão de confirmação
        if selected_character is not None:

            if self.confirm_character_button.collidepoint(
                mouse_position
            ):

                self.draw_hover(
                    screen,
                    self.confirm_character_button
                )

        else:

            self.draw_disabled(
                screen,
                self.confirm_character_button
            )

        # Retornar ao menu fica desabilitado
        # antes da primeira cutscene.
        if can_return:

            if self.back_character_button.collidepoint(
                mouse_position
            ):

                self.draw_hover(
                    screen,
                    self.back_character_button
                )

        else:

            self.draw_disabled(
                screen,
                self.back_character_button
            )

    def draw_disabled(self, screen, rect):

        overlay = pygame.Surface(
            rect.size,
            pygame.SRCALPHA
        )

        overlay.fill(
            (0, 0, 0, 120)
        )

        screen.blit(
            overlay,
            rect.topleft
        )

    def draw_menu(self, screen, mouse_position):

        screen.blit(
            self.title_image,
            (0, 0)
        )

        self.draw_button(
            screen,
            "Iniciar jornada",
            self.start_button,
            mouse_position
        )

        self.draw_button(
            screen,
            "Conhecer os comandos",
            self.controls_button,
            mouse_position
        )

        self.draw_button(
            screen,
            "Deixar Arithvale",
            self.quit_button,
            mouse_position
        )

    def draw_controls(self, screen, mouse_position):

        screen.blit(
            self.title_image,
            (0, 0)
        )

        overlay = pygame.Surface(
            (self.width, self.height),
            pygame.SRCALPHA
        )

        overlay.fill(
            (10, 5, 30, 220)
        )

        screen.blit(overlay, (0, 0))

        self.draw_centered_text(
            screen,
            "GUIA DO EXPLORADOR",
            self.title_font,
            (255, 220, 150),
            80
        )

        self.draw_centered_text(
            screen,
            "Os símbolos de Arithvale respondem aos seus comandos.",
            self.info_font,
            (215, 195, 245),
            145
        )

        controls = [
            ("A / Seta esquerda", "Caminhar para a esquerda"),
            ("D / Seta direita", "Caminhar para a direita"),
            ("ESPAÇO / W / Seta cima", "Saltar"),
            ("F", "Disparar um projétil"),
            ("E", "Despertar um Marco de Arithvale"),
            ("ENTER", "Confirmar resposta matemática"),
            ("BACKSPACE", "Apagar número digitado"),
            ("F11", "Alternar tela cheia e janela"),
            ("ESC", "Retornar ao menu")
        ]

        start_y = 215

        for index, (key, description) in enumerate(
            controls
        ):

            y = start_y + index * 40

            key_text = self.info_font.render(
                key,
                True,
                (255, 220, 130)
            )

            description_text = self.info_font.render(
                description,
                True,
                (235, 225, 250)
            )

            screen.blit(
                key_text,
                (self.width // 2 - 380, y)
            )

            screen.blit(
                description_text,
                (self.width // 2 - 35, y)
            )

        self.draw_button(
            screen,
            "Retornar ao menu",
            self.back_button,
            mouse_position
        )

    def draw_victory(self, screen):

        screen.blit(
            self.victory_image,
            (0, 0)
        )

    def draw_defeat(self, screen):

        screen.blit(
            self.defeat_image,
            (0, 0)
        )
