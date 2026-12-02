
import os
import pygame
import math


class Rock:

    # Armazena a imagem compartilhada entre os projéteis
    cached_image = None

    def __init__(self, x, y, target_x, target_y):

        self.rect = pygame.Rect(0, 0, 18, 18)
        self.rect.center = (x, y)

        # Armazena a posição com precisão decimal
        self.position = pygame.Vector2(x, y)

        # Calcula a direção do projétil
        dx = target_x - x
        dy = target_y - y

        distance = math.hypot(dx, dy)

        if distance == 0:
            distance = 1

        self.speed_x = (dx / distance) * 5
        self.speed_y = (dy / distance) * 5

        # Carrega a imagem somente uma vez
        if Rock.cached_image is None:

            project_folder = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )

            image_path = os.path.join(
                project_folder,
                "assets",
                "enemies",
                "underground",
                "rock.png"
            )

            image = pygame.image.load(
                image_path
            ).convert_alpha()

            Rock.cached_image = pygame.transform.scale(
                image,
                (24, 24)
            )

        self.image = Rock.cached_image

    def update(self):

        # Preserva a precisão da movimentação
        self.position.x += self.speed_x
        self.position.y += self.speed_y

        self.rect.center = (
            round(self.position.x),
            round(self.position.y)
        )

    def draw(self, screen, camera_offset):

        # Converte a posição do mundo para a tela
        screen_rect = self.rect.move(
            -camera_offset,
            0
        )

        image_rect = self.image.get_rect(
            center=screen_rect.center
        )

        screen.blit(self.image, image_rect)
