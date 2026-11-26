
import pygame
import math


class Rock:

    def __init__(self, x, y, target_x, target_y):

        self.rect = pygame.Rect(x, y, 18, 18)

        # Calcula a direção do projétil
        dx = target_x - x
        dy = target_y - y

        distance = math.hypot(dx, dy)

        if distance == 0:
            distance = 1

        self.speed_x = (dx / distance) * 5
        self.speed_y = (dy / distance) * 5

        self.color = (130, 130, 130)

    def update(self):

        self.rect.x += int(self.speed_x)
        self.rect.y += int(self.speed_y)

    def draw(self, screen, camera_offset):

        screen_rect = self.rect.move(-camera_offset, 0)

        pygame.draw.circle(
            screen,
            self.color,
            screen_rect.center,
            9
        )
