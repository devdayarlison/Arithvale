
import pygame


class StageTransition:

    def __init__(self, width, height):

        self.width = width
        self.height = height

        self.duration = 3000
        self.fade_duration = 450

        self.started_at = 0
        self.stage_number = 1

        self.stage_names = {
            1: "BOSQUE DOS SÍMBOLOS",
            2: "CAVERNAS DAS INCÓGNITAS",
            3: "SANTUÁRIO DO INFINITO"
        }

        self.stage_messages = {
            1: "Toda jornada começa com uma incógnita.",
            2: "Nem todas as respostas estão à superfície.",
            3: "Até o infinito começa com um primeiro passo."
        }

        self.roman_numbers = {
            1: "I",
            2: "II",
            3: "III"
        }

        self.title_font = pygame.font.Font(None, 68)
        self.subtitle_font = pygame.font.Font(None, 34)
        self.message_font = pygame.font.Font(None, 30)

        self.title_font.set_bold(True)

        self.background = pygame.Surface(
            (width, height)
        )

        self.overlay = pygame.Surface(
            (width, height),
            pygame.SRCALPHA
        )

        self.overlay.fill((12, 7, 30, 150))

        self.fade_surface = pygame.Surface(
            (width, height)
        )

        self.fade_surface.fill((0, 0, 0))

    def start(self, stage_number, level):

        self.stage_number = stage_number

        self.background.fill((20, 15, 40))

        # Reutiliza o cenário da próxima fase.
        level.draw_background(
            self.background,
            0
        )

        self.background.blit(
            self.overlay,
            (0, 0)
        )

        self.started_at = pygame.time.get_ticks()

    def is_finished(self):

        elapsed = (
            pygame.time.get_ticks()
            - self.started_at
        )

        return elapsed >= self.duration

    def draw_text(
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

    def draw(self, screen):

        screen.blit(
            self.background,
            (0, 0)
        )

        center_x = self.width // 2
        center_y = self.height // 2

        # Moldura decorativa.
        panel = pygame.Rect(
            center_x - 510,
            center_y - 135,
            1020,
            270
        )

        panel_surface = pygame.Surface(
            panel.size,
            pygame.SRCALPHA
        )

        panel_surface.fill((22, 14, 40, 215))

        screen.blit(
            panel_surface,
            panel.topleft
        )

        pygame.draw.rect(
            screen,
            (205, 170, 105),
            panel,
            width=2,
            border_radius=8
        )

        inner_panel = panel.inflate(-12, -12)

        pygame.draw.rect(
            screen,
            (110, 75, 155),
            inner_panel,
            width=1,
            border_radius=6
        )

        # Identificação do fragmento.
        roman = self.roman_numbers[
            self.stage_number
        ]

        self.draw_text(
            screen,
            f"FRAGMENTO {roman} / III",
            self.subtitle_font,
            (225, 190, 125),
            center_y - 85
        )

        # Nome da fase.
        self.draw_text(
            screen,
            self.stage_names[self.stage_number],
            self.title_font,
            (255, 230, 180),
            center_y - 15
        )

        # Divisória dourada.
        pygame.draw.line(
            screen,
            (185, 145, 90),
            (center_x - 300, center_y + 30),
            (center_x + 300, center_y + 30),
            2
        )

        # Mensagem narrativa.
        self.draw_text(
            screen,
            self.stage_messages[self.stage_number],
            self.message_font,
            (215, 195, 240),
            center_y + 70
        )

        # Fade de entrada e saída.
        elapsed = (
            pygame.time.get_ticks()
            - self.started_at
        )

        remaining = self.duration - elapsed

        fade_alpha = 0

        if elapsed < self.fade_duration:

            fade_alpha = int(
                255 * (
                    1 - elapsed / self.fade_duration
                )
            )

        elif remaining < self.fade_duration:

            fade_alpha = int(
                255 * (
                    1 - remaining / self.fade_duration
                )
            )

        fade_alpha = max(
            0,
            min(255, fade_alpha)
        )

        if fade_alpha > 0:

            self.fade_surface.set_alpha(
                fade_alpha
            )

            screen.blit(
                self.fade_surface,
                (0, 0)
            )
