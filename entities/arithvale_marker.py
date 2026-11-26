
import pygame


class ArithvaleMarker:

    def __init__(self, x, y, stage_number):

        self.rect = pygame.Rect(x, y, 54, 90)
        self.stage_number = stage_number

        self.colors = {
            1: (70, 220, 130),
            2: (240, 190, 70),
            3: (170, 100, 255)
        }

        self.color = self.colors.get(
            stage_number,
            (70, 220, 130)
        )

        self.font = pygame.font.Font(None, 30)
        self.title_font = pygame.font.Font(None, 25)

    def is_player_near(self, player):

        interaction_area = self.rect.inflate(110, 70)

        return interaction_area.colliderect(player.rect)

    def draw(self, screen, camera_offset, player):

        screen_rect = self.rect.move(-camera_offset, 0)

        pygame.draw.rect(
            screen,
            (65, 65, 80),
            (
                screen_rect.x,
                screen_rect.bottom - 12,
                screen_rect.width,
                12
            ),
            border_radius=4
        )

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

        pygame.draw.circle(
            screen,
            self.color,
            screen_rect.center,
            7
        )

        number = self.title_font.render(
            str(self.stage_number),
            True,
            (25, 25, 35)
        )

        number_rect = number.get_rect(
            center=(screen_rect.centerx, screen_rect.top + 17)
        )

        screen.blit(number, number_rect)

        if self.is_player_near(player):

            prompt = self.font.render(
                "[E] Despertar o Marco",
                True,
                (255, 255, 255)
            )

            prompt_rect = prompt.get_rect(
                center=(screen_rect.centerx, screen_rect.top - 25)
            )

            background = prompt_rect.inflate(20, 12)

            pygame.draw.rect(
                screen,
                (25, 25, 35),
                background,
                border_radius=6
            )

            pygame.draw.rect(
                screen,
                self.color,
                background,
                2,
                border_radius=6
            )

            screen.blit(prompt, prompt_rect)
