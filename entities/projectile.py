
import pygame

from settings import WORLD_WIDTH


class Projectile:

    def __init__(self, x, y, direction):

        self.rect = pygame.Rect(x, y, 18, 8)

        self.speed = 10
        self.direction = direction

        self.color = (255, 180, 40)

    def update(self):

        self.rect.x += self.speed * self.direction

    def draw(self, screen, camera_offset):

        screen_rect = self.rect.move(-camera_offset, 0)

        pygame.draw.rect(
            screen,
            self.color,
            screen_rect,
            border_radius=4
        )

    def is_outside_world(self):

        return (
            self.rect.right < 0
            or self.rect.left > WORLD_WIDTH
        )
