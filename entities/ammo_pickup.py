
import pygame


class AmmoPickup:

    def __init__(self, x, y):

        self.rect = pygame.Rect(x, y, 28, 28)

        self.color = (50, 210, 220)

    def draw(self, screen, camera_offset):

        screen_rect = self.rect.move(-camera_offset, 0)

        pygame.draw.rect(
            screen,
            self.color,
            screen_rect,
            border_radius=5
        )

        pygame.draw.rect(
            screen,
            (255, 255, 255),
            screen_rect,
            width=2,
            border_radius=5
        )
