
import pygame


class Coin:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 24, 24)

        self.color = (255, 210, 50)

    def draw(self, screen, camera_offset):
        # Converte a posição do mundo para a tela
        screen_rect = self.rect.move(-camera_offset, 0)

        # Desenha a moeda como um círculo
        pygame.draw.circle(
            screen,
            self.color,
            screen_rect.center,
            12
        )
