
import pygame

from settings import (
    WORLD_WIDTH,
    PLATFORM_COLOR
)


class Level:
    def __init__(self):

        # Plataformas do cenário
        self.platforms = [

            # Chão principal
            pygame.Rect(0, 660, WORLD_WIDTH, 60),

            # Primeira região
            pygame.Rect(280, 550, 220, 20),
            pygame.Rect(600, 450, 220, 20),
            pygame.Rect(930, 550, 220, 20),

            # Segunda região
            pygame.Rect(1350, 520, 220, 20),
            pygame.Rect(1650, 420, 220, 20),
            pygame.Rect(1950, 520, 220, 20),

            # Terceira região
            pygame.Rect(2250, 450, 220, 20),
        ]

    def draw(self, screen, camera_offset):

        for platform in self.platforms:

            # Aplica o deslocamento da câmera
            screen_rect = platform.move(-camera_offset, 0)

            pygame.draw.rect(
                screen,
                PLATFORM_COLOR,
                screen_rect
            )
