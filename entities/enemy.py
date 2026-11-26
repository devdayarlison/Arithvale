
import pygame


class Enemy:
    def __init__(self, x, y, left_limit, right_limit):

        self.rect = pygame.Rect(x, y, 42, 40)

        # Limites da patrulha
        self.left_limit = left_limit
        self.right_limit = right_limit

        # Velocidade e direção
        self.speed = 2
        self.direction = 1

        # Aparência
        self.color = (220, 65, 65)

    def update(self):

        # Movimenta o inimigo
        self.rect.x += self.speed * self.direction

        # Verifica se chegou ao limite direito
        if self.rect.right >= self.right_limit:
            self.rect.right = self.right_limit
            self.direction = -1

        # Verifica se chegou ao limite esquerdo
        elif self.rect.left <= self.left_limit:
            self.rect.left = self.left_limit
            self.direction = 1

    def draw(self, screen, camera_offset):

        # Converte a posição do mundo para a tela
        screen_rect = self.rect.move(-camera_offset, 0)

        pygame.draw.rect(
            screen,
            self.color,
            screen_rect
        )
