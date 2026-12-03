
import pygame


class HUD:

    def __init__(self):

        # ==================================================
        # CONFIGURAÇÕES VISUAIS
        # ==================================================

        self.x = 20
        self.y = 20

        self.width = 340
        self.height = 145

        self.colors = {
            "panel": (24, 17, 43, 225),
            "gold": (201, 165, 100),
            "gold_light": (255, 220, 150),
            "purple": (95, 65, 140),
            "text": (240, 225, 250),
            "energy": (205, 65, 105),
            "energy_light": (255, 145, 170),
            "energy_empty": (55, 38, 70),
            "coin": (255, 210, 80),
            "ammo": (165, 155, 255),
            "shield": (115, 145, 245)
        }

        # Fontes
        self.label_font = pygame.font.Font(None, 22)
        self.value_font = pygame.font.Font(None, 27)
        self.symbol_font = pygame.font.Font(None, 30)

        self.label_font.set_bold(True)
        self.value_font.set_bold(True)

        # Painéis preparados apenas uma vez.
        self.main_panel = self.create_panel(
            self.width,
            self.height
        )

        self.shield_panel = self.create_panel(
            self.width,
            58,
            shield=True
        )

        # Ícones preparados apenas uma vez.
        self.energy_icon = self.create_energy_icon()
        self.coin_icon = self.create_coin_icon()
        self.ammo_icon = self.create_ammo_icon()
        self.shield_icon = self.create_shield_icon()

    # ======================================================
    # MOLDURA ARCANA
    # ======================================================

    def create_panel(self, width, height, shield=False):

        panel = pygame.Surface(
            (width, height),
            pygame.SRCALPHA
        )

        border_color = (
            self.colors["shield"]
            if shield
            else self.colors["gold"]
        )

        points = [
            (10, 1),
            (width - 11, 1),
            (width - 2, 10),
            (width - 2, height - 11),
            (width - 11, height - 2),
            (10, height - 2),
            (1, height - 11),
            (1, 10)
        ]

        pygame.draw.polygon(
            panel,
            self.colors["panel"],
            points
        )

        pygame.draw.polygon(
            panel,
            border_color,
            points,
            width=2
        )

        pygame.draw.rect(
            panel,
            self.colors["purple"],
            pygame.Rect(
                6,
                6,
                width - 12,
                height - 12
            ),
            width=1,
            border_radius=4
        )

        # Ornamentos nos quatro cantos.
        corners = [
            (12, 12),
            (width - 13, 12),
            (12, height - 13),
            (width - 13, height - 13)
        ]

        for cx, cy in corners:

            pygame.draw.polygon(
                panel,
                border_color,
                [
                    (cx, cy - 4),
                    (cx + 4, cy),
                    (cx, cy + 4),
                    (cx - 4, cy)
                ]
            )

        return panel

    # ======================================================
    # ÍCONE DE ENERGIA
    # ======================================================

    def create_energy_icon(self):

        icon = pygame.Surface(
            (38, 38),
            pygame.SRCALPHA
        )

        points = [
            (2, 10),
            (9, 3),
            (15, 3),
            (19, 8),
            (23, 3),
            (29, 3),
            (36, 10),
            (36, 19),
            (19, 35),
            (2, 19)
        ]

        pygame.draw.polygon(
            icon,
            (190, 45, 90),
            points
        )

        pygame.draw.polygon(
            icon,
            (255, 150, 175),
            points,
            width=2
        )

        pygame.draw.line(
            icon,
            (255, 210, 220),
            (7, 11),
            (12, 6),
            3
        )

        return icon

    # ======================================================
    # ÍCONE DOS FRAGMENTOS
    # ======================================================

    def create_coin_icon(self):

        icon = pygame.Surface(
            (36, 36),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            icon,
            (140, 90, 25),
            (18, 18),
            16
        )

        pygame.draw.circle(
            icon,
            (230, 175, 45),
            (18, 18),
            13
        )

        pygame.draw.circle(
            icon,
            (255, 225, 125),
            (18, 18),
            16,
            width=2
        )

        pygame.draw.circle(
            icon,
            (255, 210, 90),
            (18, 18),
            11,
            width=1
        )

        symbol = self.symbol_font.render(
            "Σ",
            True,
            (110, 65, 15)
        )

        icon.blit(
            symbol,
            symbol.get_rect(
                center=(18, 18)
            )
        )

        return icon

    # ======================================================
    # ÍCONE DA MUNIÇÃO
    # ======================================================

    def create_ammo_icon(self):

        icon = pygame.Surface(
            (30, 38),
            pygame.SRCALPHA
        )

        points = [
            (15, 1),
            (27, 11),
            (27, 27),
            (15, 37),
            (3, 27),
            (3, 11)
        ]

        pygame.draw.polygon(
            icon,
            (80, 65, 160),
            points
        )

        pygame.draw.polygon(
            icon,
            (190, 180, 255),
            points,
            width=2
        )

        pygame.draw.polygon(
            icon,
            (155, 140, 245),
            [
                (15, 5),
                (21, 13),
                (21, 25),
                (15, 32),
                (9, 25),
                (9, 13)
            ]
        )

        pygame.draw.line(
            icon,
            (230, 220, 255),
            (15, 7),
            (15, 28),
            2
        )

        return icon

    # ======================================================
    # ÍCONE DA BARREIRA ARCANA
    # ======================================================

    def create_shield_icon(self):

        icon = pygame.Surface(
            (38, 38),
            pygame.SRCALPHA
        )

        points = [
            (19, 2),
            (35, 9),
            (35, 23),
            (19, 36),
            (3, 23),
            (3, 9)
        ]

        pygame.draw.polygon(
            icon,
            (65, 85, 180),
            points
        )

        pygame.draw.polygon(
            icon,
            (175, 200, 255),
            points,
            width=2
        )

        pygame.draw.polygon(
            icon,
            (125, 145, 240),
            [
                (19, 8),
                (28, 12),
                (28, 21),
                (19, 29),
                (10, 21),
                (10, 12)
            ]
        )

        pygame.draw.line(
            icon,
            (220, 230, 255),
            (19, 11),
            (19, 25),
            2
        )

        return icon

    # ======================================================
    # DESENHO DE TEXTO
    # ======================================================

    def draw_text(
        self,
        screen,
        text,
        font,
        color,
        x,
        y,
        right_align=False
    ):

        rendered = font.render(
            str(text),
            True,
            color
        )

        if right_align:

            rect = rendered.get_rect(
                topright=(x, y)
            )

        else:

            rect = rendered.get_rect(
                topleft=(x, y)
            )

        screen.blit(
            rendered,
            rect
        )

    # ======================================================
    # BARRA DE ENERGIA
    # ======================================================

    def draw_energy(self, screen, stats):

        x = self.x
        y = self.y

        screen.blit(
            self.energy_icon,
            (x + 18, y + 22)
        )

        self.draw_text(
            screen,
            "ENERGIA",
            self.label_font,
            self.colors["gold_light"],
            x + 65,
            y + 18
        )

        self.draw_text(
            screen,
            f"{stats.lives}/{stats.max_lives}",
            self.value_font,
            self.colors["text"],
            x + self.width - 18,
            y + 15,
            right_align=True
        )

        max_lives = max(
            1,
            stats.max_lives
        )

        lives = max(
            0,
            min(stats.lives, max_lives)
        )

        bar_x = x + 65
        bar_y = y + 42

        bar_width = self.width - 83
        bar_height = 16

        gap = 3

        segment_width = (
            bar_width - gap * (max_lives - 1)
        ) / max_lives

        for index in range(max_lives):

            segment_x = round(
                bar_x
                + index * (segment_width + gap)
            )

            segment_rect = pygame.Rect(
                segment_x,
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
                segment_rect,
                border_radius=2
            )

            pygame.draw.rect(
                screen,
                border_color,
                segment_rect,
                width=1,
                border_radius=2
            )

            if active:

                pygame.draw.line(
                    screen,
                    self.colors["energy_light"],
                    (
                        segment_rect.left + 2,
                        segment_rect.top + 2
                    ),
                    (
                        segment_rect.right - 3,
                        segment_rect.top + 2
                    )
                )

    # ======================================================
    # CONTADOR DE FRAGMENTOS
    # ======================================================

    def draw_coins(self, screen, stats):

        x = self.x
        y = self.y

        screen.blit(
            self.coin_icon,
            (x + 18, y + 90)
        )

        self.draw_text(
            screen,
            "FRAGMENTOS",
            self.label_font,
            self.colors["gold_light"],
            x + 62,
            y + 88
        )

        self.draw_text(
            screen,
            f"{stats.coins}/{stats.coins_to_life}",
            self.value_font,
            self.colors["coin"],
            x + 62,
            y + 111
        )

    # ======================================================
    # CONTADOR DE DISPAROS
    # ======================================================

    def draw_ammo(self, screen, stats):

        x = self.x
        y = self.y

        screen.blit(
            self.ammo_icon,
            (x + 185, y + 88)
        )

        self.draw_text(
            screen,
            "DISPAROS",
            self.label_font,
            self.colors["gold_light"],
            x + 222,
            y + 88
        )

        self.draw_text(
            screen,
            f"{stats.ammo}/{stats.max_ammo}",
            self.value_font,
            self.colors["ammo"],
            x + 222,
            y + 111
        )

    # ======================================================
    # BARREIRA ARCANA
    # ======================================================

    def draw_shield(self, screen, stats):

        if not stats.has_shield():
            return

        remaining_ms = max(
            0,
            stats.shield_end_time
            - pygame.time.get_ticks()
        )

        if remaining_ms <= 0:
            return

        remaining_seconds = (
            remaining_ms + 999
        ) // 1000

        progress = max(
            0,
            min(
                1,
                remaining_ms
                / max(1, stats.shield_duration)
            )
        )

        x = self.x
        y = self.y + self.height + 8

        screen.blit(
            self.shield_panel,
            (x, y)
        )

        screen.blit(
            self.shield_icon,
            (x + 17, y + 10)
        )

        self.draw_text(
            screen,
            "BARREIRA ARCANA",
            self.label_font,
            (210, 220, 255),
            x + 65,
            y + 10
        )

        self.draw_text(
            screen,
            f"{remaining_seconds}s",
            self.value_font,
            (210, 220, 255),
            x + self.width - 18,
            y + 7,
            right_align=True
        )

        bar_rect = pygame.Rect(
            x + 65,
            y + 34,
            self.width - 83,
            11
        )

        pygame.draw.rect(
            screen,
            (45, 35, 75),
            bar_rect,
            border_radius=3
        )

        fill_width = round(
            bar_rect.width * progress
        )

        if fill_width > 0:

            fill_rect = pygame.Rect(
                bar_rect.x,
                bar_rect.y,
                fill_width,
                bar_rect.height
            )

            pygame.draw.rect(
                screen,
                self.colors["shield"],
                fill_rect,
                border_radius=3
            )

        pygame.draw.rect(
            screen,
            (160, 170, 245),
            bar_rect,
            width=1,
            border_radius=3
        )

    # ======================================================
    # DESENHO COMPLETO DO HUD
    # ======================================================

    def draw(self, screen, stats):

        # Painel principal.
        screen.blit(
            self.main_panel,
            (self.x, self.y)
        )

        # Divisória decorativa.
        pygame.draw.line(
            screen,
            self.colors["purple"],
            (
                self.x + 18,
                self.y + 74
            ),
            (
                self.x + self.width - 18,
                self.y + 74
            )
        )

        # Indicadores.
        self.draw_energy(
            screen,
            stats
        )

        self.draw_coins(
            screen,
            stats
        )

        self.draw_ammo(
            screen,
            stats
        )

        self.draw_shield(
            screen,
            stats
        )
