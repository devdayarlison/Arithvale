
import pygame
import math


class FlyingEnemy:

    def __init__(self, x, y, left_limit, right_limit):

        self.rect = pygame.Rect(x, y, 48, 32)

        # Limites do movimento horizontal
        self.left_limit = left_limit
        self.right_limit = right_limit

        # O inimigo começa voando para a esquerda
        self.speed = 3
        self.direction = -1

        # Movimento vertical
        self.base_y = y
        self.float_angle = 0
        self.float_speed = 0.08
        self.float_amplitude = 25

        # Aparência
        self.color = (160, 80, 220)
        self.wing_color = (210, 160, 255)

    def update(self):

        # Movimento horizontal
        self.rect.x += self.speed * self.direction

        # Inverte a direção ao atingir os limites
        if self.rect.left <= self.left_limit:
            self.rect.left = self.left_limit
            self.direction = 1

        elif self.rect.right >= self.right_limit:
            self.rect.right = self.right_limit
            self.direction = -1

        # Movimento vertical oscilatório
        self.float_angle += self.float_speed

        vertical_offset = math.sin(
            self.float_angle
        ) * self.float_amplitude

        self.rect.y = self.base_y + int(vertical_offset)

    def draw(self, screen, camera_offset):

        screen_rect = self.rect.move(-camera_offset, 0)

        # Asas
        pygame.draw.ellipse(
            screen,
            self.wing_color,
            (
                screen_rect.left - 8,
                screen_rect.top + 5,
                20,
                18
            )
        )

        pygame.draw.ellipse(
            screen,
            self.wing_color,
            (
                screen_rect.right - 12,
                screen_rect.top + 5,
                20,
                18
            )
        )

        # Corpo
        pygame.draw.ellipse(
            screen,
            self.color,
            screen_rect
        )

        # Olhos
        pygame.draw.circle(
            screen,
            (255, 255, 255),
            (screen_rect.centerx + 9, screen_rect.centery - 5),
            4
        )

        pygame.draw.circle(
            screen,
            (20, 20, 20),
            (screen_rect.centerx + 10, screen_rect.centery - 5),
            2
        )
