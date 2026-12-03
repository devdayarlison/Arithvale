
import pygame
import random


class MathBattle:

    def __init__(self):

        # ==================================================
        # ESTADO DA BATALHA
        # ==================================================

        self.active = False
        self.enemy = None

        self.question = ""
        self.correct_answer = 0
        self.answer_text = ""

        self.last_question = None

        self.feedback = ""
        self.feedback_color = (255, 255, 255)
        self.feedback_until = 0

        # Notificação de vitória sobre a criatura.
        self.success_until = 0

        # ==================================================
        # CONFIGURAÇÕES VISUAIS
        # ==================================================

        self.panel_width = 700
        self.panel_height = 480

        self.colors = {
            "background": (25, 17, 45),
            "dark": (15, 10, 30),
            "purple": (100, 65, 155),
            "purple_light": (185, 140, 245),
            "gold": (200, 160, 95),
            "gold_light": (255, 220, 150),
            "text": (240, 225, 255),
            "muted": (185, 170, 210),
            "energy": (205, 65, 105),
            "energy_light": (255, 145, 170),
            "energy_empty": (55, 38, 70),
            "success": (110, 240, 170),
            "error": (255, 105, 125)
        }

        # Fontes
        self.title_font = pygame.font.Font(None, 46)
        self.question_font = pygame.font.Font(None, 82)
        self.input_font = pygame.font.Font(None, 52)
        self.info_font = pygame.font.Font(None, 27)
        self.small_font = pygame.font.Font(None, 23)
        self.symbol_font = pygame.font.Font(None, 45)

        self.title_font.set_bold(True)
        self.question_font.set_bold(True)
        self.input_font.set_bold(True)

        # Moldura criada somente uma vez.
        self.panel_surface = self.create_panel()

        # Cache da camada de escurecimento.
        self.overlay = None

    # ======================================================
    # INICIALIZAÇÃO DA BATALHA
    # ======================================================

    def start(self, enemy):

        self.active = True
        self.enemy = enemy

        self.answer_text = ""

        self.feedback = ""
        self.feedback_until = 0
        self.success_until = 0

        self.generate_question()

    # ======================================================
    # GERAÇÃO DAS EXPRESSÕES MATEMÁTICAS
    # ======================================================

    def generate_question(self):

        while True:

            operation = random.choice(
                ["+", "-", "x"]
            )

            a = random.randint(2, 12)
            b = random.randint(2, 12)

            if operation == "+":

                answer = a + b

            elif operation == "-":

                if a < b:
                    a, b = b, a

                answer = a - b

            else:

                answer = a * b

            question = f"{a} {operation} {b}"

            if question != self.last_question:
                break

        self.question = question
        self.correct_answer = answer

        self.last_question = question

        self.answer_text = ""

    # ======================================================
    # EVENTOS DA BATALHA
    # ======================================================

    def handle_event(self, event, stats, level):

        if not self.active:
            return

        if event.type != pygame.KEYDOWN:
            return

        # Apagar um dígito.
        if event.key == pygame.K_BACKSPACE:

            self.answer_text = self.answer_text[:-1]

        # Confirmar resposta.
        elif event.key in (
            pygame.K_RETURN,
            pygame.K_KP_ENTER
        ):

            if not self.answer_text:
                return

            try:

                player_answer = int(
                    self.answer_text
                )

            except ValueError:

                return

            # ==============================================
            # RESPOSTA CORRETA
            # ==============================================

            if player_answer == self.correct_answer:

                recovered_energy = (
                    stats.lives < stats.max_lives
                )

                if recovered_energy:

                    stats.lives += 1

                # Remove a criatura derrotada.
                if self.enemy in level.enemies:

                    level.enemies.remove(
                        self.enemy
                    )

                elif self.enemy in level.flying_enemies:

                    level.flying_enemies.remove(
                        self.enemy
                    )

                elif self.enemy in level.underground_enemies:

                    level.underground_enemies.remove(
                        self.enemy
                    )

                if recovered_energy:

                    self.feedback = (
                        "Expressão resolvida! +1 de energia."
                    )

                else:

                    self.feedback = (
                        "Expressão resolvida! Criatura derrotada."
                    )

                self.feedback_color = (
                    self.colors["success"]
                )

                self.success_until = (
                    pygame.time.get_ticks() + 1800
                )

                self.feedback_until = 0

                # Retorna imediatamente ao gameplay.
                self.active = False
                self.enemy = None

            # ==============================================
            # RESPOSTA INCORRETA
            # ==============================================

            else:

                # Erros matemáticos ignoram o escudo.
                stats.take_damage(
                    ignore_shield=True
                )

                self.feedback = (
                    "Cálculo instável! -1 de energia."
                )

                self.feedback_color = (
                    self.colors["error"]
                )

                self.feedback_until = (
                    pygame.time.get_ticks() + 1500
                )

                # Outra expressão para a próxima tentativa.
                self.generate_question()

        # Digitação numérica.
        elif event.unicode in "0123456789":

            if (
                event.unicode
                and len(self.answer_text) < 5
            ):

                self.answer_text += event.unicode

    # ======================================================
    # MOLDURA ARCANA
    # ======================================================

    def create_panel(self):

        width = self.panel_width
        height = self.panel_height

        surface = pygame.Surface(
            (width, height),
            pygame.SRCALPHA
        )

        points = [
            (20, 2),
            (width - 21, 2),
            (width - 3, 20),
            (width - 3, height - 21),
            (width - 21, height - 3),
            (20, height - 3),
            (2, height - 21),
            (2, 20)
        ]

        # Fundo principal.
        pygame.draw.polygon(
            surface,
            self.colors["background"],
            points
        )

        # Moldura dourada.
        pygame.draw.polygon(
            surface,
            self.colors["gold"],
            points,
            width=3
        )

        # Moldura interna.
        pygame.draw.rect(
            surface,
            self.colors["purple"],
            pygame.Rect(
                10,
                10,
                width - 20,
                height - 20
            ),
            width=2,
            border_radius=8
        )

        # Ornamentos dos cantos.
        corners = [
            (18, 18),
            (width - 19, 18),
            (18, height - 19),
            (width - 19, height - 19)
        ]

        for cx, cy in corners:

            pygame.draw.polygon(
                surface,
                self.colors["gold_light"],
                [
                    (cx, cy - 6),
                    (cx + 6, cy),
                    (cx, cy + 6),
                    (cx - 6, cy)
                ]
            )

        # Divisórias ornamentais.
        for line_y in (105, 344):

            pygame.draw.line(
                surface,
                self.colors["purple"],
                (28, line_y),
                (width - 28, line_y),
                1
            )

            pygame.draw.polygon(
                surface,
                self.colors["gold"],
                [
                    (width // 2, line_y - 5),
                    (width // 2 + 5, line_y),
                    (width // 2, line_y + 5),
                    (width // 2 - 5, line_y)
                ]
            )

        # Símbolos decorativos.
        left_symbol = self.symbol_font.render(
            "Σ",
            True,
            self.colors["purple_light"]
        )

        right_symbol = self.symbol_font.render(
            "∞",
            True,
            self.colors["purple_light"]
        )

        surface.blit(
            left_symbol,
            left_symbol.get_rect(
                center=(60, 43)
            )
        )

        surface.blit(
            right_symbol,
            right_symbol.get_rect(
                center=(width - 60, 43)
            )
        )

        return surface

    # ======================================================
    # TEXTO CENTRALIZADO
    # ======================================================

    def draw_centered_text(
        self,
        screen,
        text,
        font,
        color,
        x,
        y
    ):

        rendered = font.render(
            str(text),
            True,
            color
        )

        rect = rendered.get_rect(
            center=(x, y)
        )

        screen.blit(rendered, rect)

    # ======================================================
    # ESCURECIMENTO DO CENÁRIO
    # ======================================================

    def draw_overlay(self, screen):

        size = screen.get_size()

        if (
            self.overlay is None
            or self.overlay.get_size() != size
        ):

            self.overlay = pygame.Surface(
                size,
                pygame.SRCALPHA
            )

            self.overlay.fill(
                (8, 5, 23, 185)
            )

        screen.blit(
            self.overlay,
            (0, 0)
        )

    # ======================================================
    # EXPRESSÃO MATEMÁTICA
    # ======================================================

    def draw_question(self, screen, panel):

        question_box = pygame.Rect(
            panel.centerx - 270,
            panel.top + 124,
            540,
            100
        )

        pygame.draw.rect(
            screen,
            self.colors["dark"],
            question_box,
            border_radius=8
        )

        pygame.draw.rect(
            screen,
            self.colors["purple"],
            question_box,
            width=2,
            border_radius=8
        )

        display_question = (
            self.question.replace("x", "×")
            + " = ?"
        )

        self.draw_centered_text(
            screen,
            display_question,
            self.question_font,
            self.colors["text"],
            question_box.centerx,
            question_box.centery
        )

    # ======================================================
    # CAMPO DE RESPOSTA
    # ======================================================

    def draw_answer(self, screen, panel):

        self.draw_centered_text(
            screen,
            "INSIRA O RESULTADO",
            self.small_font,
            self.colors["gold_light"],
            panel.centerx,
            panel.top + 245
        )

        answer_box = pygame.Rect(
            panel.centerx - 135,
            panel.top + 260,
            270,
            65
        )

        pygame.draw.rect(
            screen,
            self.colors["dark"],
            answer_box,
            border_radius=8
        )

        error_active = (
            pygame.time.get_ticks()
            < self.feedback_until
        )

        border_color = (
            self.colors["error"]
            if error_active
            else self.colors["gold"]
        )

        pygame.draw.rect(
            screen,
            border_color,
            answer_box,
            width=2,
            border_radius=8
        )

        # Cursor piscante.
        cursor_visible = (
            pygame.time.get_ticks() // 500
        ) % 2 == 0

        if self.answer_text:

            answer_display = self.answer_text

            if cursor_visible:
                answer_display += "|"

            answer_color = self.colors["text"]

        else:

            answer_display = (
                "|" if cursor_visible else ""
            )

            answer_color = self.colors["purple_light"]

        self.draw_centered_text(
            screen,
            answer_display,
            self.input_font,
            answer_color,
            answer_box.centerx,
            answer_box.centery
        )

    # ======================================================
    # INDICADOR DE ENERGIA
    # ======================================================

    def draw_energy(self, screen, panel, stats):

        max_lives = max(1, stats.max_lives)

        lives = max(
            0,
            min(stats.lives, max_lives)
        )

        bar_width = 300
        bar_height = 15

        bar_x = panel.centerx - bar_width // 2
        bar_y = panel.top + 410

        self.draw_centered_text(
            screen,
            f"ENERGIA: {lives}/{max_lives}",
            self.small_font,
            self.colors["gold_light"],
            panel.centerx,
            panel.top + 394
        )

        gap = 4

        segment_width = (
            bar_width - gap * (max_lives - 1)
        ) / max_lives

        for index in range(max_lives):

            segment = pygame.Rect(
                round(
                    bar_x
                    + index * (segment_width + gap)
                ),
                bar_y,
                max(1, round(segment_width)),
                bar_height
            )

            active = index < lives

            fill_color = (
                self.colors["energy"]
                if active
                else self.colors["energy_empty"]
            )

            border_color = (
                self.colors["energy_light"]
                if active
                else self.colors["purple"]
            )

            pygame.draw.rect(
                screen,
                fill_color,
                segment,
                border_radius=2
            )

            pygame.draw.rect(
                screen,
                border_color,
                segment,
                width=1,
                border_radius=2
            )

    # ======================================================
    # FEEDBACK DE ERRO
    # ======================================================

    def draw_error_feedback(self, screen, panel):

        if (
            pygame.time.get_ticks()
            >= self.feedback_until
        ):

            return

        self.draw_centered_text(
            screen,
            self.feedback,
            self.info_font,
            self.feedback_color,
            panel.centerx,
            panel.bottom - 29
        )

    # ======================================================
    # NOTIFICAÇÃO DE ACERTO
    # ======================================================

    def draw_success_feedback(self, screen):

        if (
            pygame.time.get_ticks()
            >= self.success_until
        ):

            return

        width, height = screen.get_size()

        rendered = self.info_font.render(
            self.feedback,
            True,
            self.colors["success"]
        )

        text_rect = rendered.get_rect(
            center=(
                width // 2,
                70
            )
        )

        notification = text_rect.inflate(
            48,
            30
        )

        pygame.draw.rect(
            screen,
            self.colors["background"],
            notification,
            border_radius=8
        )

        pygame.draw.rect(
            screen,
            self.colors["success"],
            notification,
            width=2,
            border_radius=8
        )

        screen.blit(
            rendered,
            text_rect
        )

    # ======================================================
    # DESENHO COMPLETO DA BATALHA
    # ======================================================

    def draw(self, screen, stats):

        # Fora da batalha, permite exibir a notificação
        # de acerto sem interromper o gameplay.
        if not self.active:

            self.draw_success_feedback(
                screen
            )

            return

        width, height = screen.get_size()

        self.draw_overlay(
            screen
        )

        panel = self.panel_surface.get_rect(
            center=(
                width // 2,
                height // 2
            )
        )

        screen.blit(
            self.panel_surface,
            panel
        )

        # Título.
        self.draw_centered_text(
            screen,
            "CONFRONTO ARCANO",
            self.small_font,
            self.colors["purple_light"],
            panel.centerx,
            panel.top + 24
        )

        self.draw_centered_text(
            screen,
            "DESAFIO DOS SÍMBOLOS",
            self.title_font,
            self.colors["gold_light"],
            panel.centerx,
            panel.top + 54
        )

        # Orientação narrativa.
        self.draw_centered_text(
            screen,
            "Resolva a expressão para romper a energia da criatura.",
            self.info_font,
            self.colors["muted"],
            panel.centerx,
            panel.top + 86
        )

        # Expressão matemática.
        self.draw_question(
            screen,
            panel
        )

        # Campo de resposta.
        self.draw_answer(
            screen,
            panel
        )

        # Comandos.
        self.draw_centered_text(
            screen,
            "ENTER - Confirmar    BACKSPACE - Apagar",
            self.small_font,
            self.colors["muted"],
            panel.centerx,
            panel.top + 365
        )

        # Energia do explorador.
        self.draw_energy(
            screen,
            panel,
            stats
        )

        # Feedback de resposta incorreta.
        self.draw_error_feedback(
            screen,
            panel
        )
