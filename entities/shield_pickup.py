
import pygame


class ShieldPickup:

    def __init__(self, x, y):

        self.rect = pygame.Rect(x, y, 30, 30)

        self.color = (50, 150, 255)
        self.border_color = (220, 240, 255)

    def draw(self, screen, camera_offset):

        screen_rect = self.rect.move(-camera_offset, 0)

        # Corpo do escudo
        points = [
            (screen_rect.centerx, screen_rect.top),
            (screen_rect.right, screen_rect.top + 7),
            (screen_rect.right - 3, screen_rect.bottom - 9),
            (screen_rect.centerx, screen_rect.bottom),
            (screen_rect.left + 3, screen_rect.bottom - 9),
            (screen_rect.left, screen_rect.top + 7)
        ]

        pygame.draw.polygon(
            screen,
            self.color,
            points
        )

        # Contorno
        pygame.draw.polygon(
            screen,
            self.border_color,
            points,
            width=2
        )
