
import pygame

from settings import (
    WIDTH,
    HEIGHT,
    PLATFORM_COLOR
)


class Level:
    def __init__(self):

        # Lista de plataformas
        self.platforms = [

            # Chão
            pygame.Rect(0, 660, WIDTH, 60),

            # Plataformas suspensas
            pygame.Rect(280, 550, 220, 20),

            pygame.Rect(600, 450, 220, 20),

            pygame.Rect(930, 550, 220, 20),
        ]

    def draw(self, screen):

        for platform in self.platforms:
            pygame.draw.rect(
                screen,
                PLATFORM_COLOR,
                platform
            )
