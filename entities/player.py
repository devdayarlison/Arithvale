
import pygame

from settings import (
    PLAYER_WIDTH,
    PLAYER_HEIGHT,
    PLAYER_SPEED,
    GRAVITY,
    JUMP_FORCE,
    MAX_FALL_SPEED,
    WORLD_WIDTH,
    PLAYER_COLOR
)


class Player:

    def __init__(self, x, y):

        self.rect = pygame.Rect(
            x,
            y,
            PLAYER_WIDTH,
            PLAYER_HEIGHT
        )

        self.speed = PLAYER_SPEED
        self.velocity_y = 0

        self.on_ground = False

        # Buffer de pulo
        self.jump_buffer = 0
        self.jump_buffer_duration = 10

        # Direção do personagem
        # 1 = direita
        # -1 = esquerda
        self.direction = 1

    def update(self, keys, jump_pressed, platforms):

        # Registra o comando de pulo
        if jump_pressed:
            self.jump_buffer = self.jump_buffer_duration

        elif self.jump_buffer > 0:
            self.jump_buffer -= 1

        # Movimento horizontal
        dx = 0

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= self.speed

        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += self.speed

        # Atualiza a direção do personagem
        if dx > 0:
            self.direction = 1

        elif dx < 0:
            self.direction = -1

        self.rect.x += dx

        # Colisão horizontal
        for platform in platforms:

            if self.rect.colliderect(platform):

                if dx > 0:
                    self.rect.right = platform.left

                elif dx < 0:
                    self.rect.left = platform.right

        # Limites do mundo
        if self.rect.left < 0:
            self.rect.left = 0

        if self.rect.right > WORLD_WIDTH:
            self.rect.right = WORLD_WIDTH

        # Gravidade
        self.velocity_y += GRAVITY

        if self.velocity_y > MAX_FALL_SPEED:
            self.velocity_y = MAX_FALL_SPEED

        # Movimento vertical
        self.rect.y += int(self.velocity_y)

        self.on_ground = False

        # Colisão vertical
        for platform in platforms:

            if self.rect.colliderect(platform):

                if self.velocity_y > 0:
                    self.rect.bottom = platform.top
                    self.velocity_y = 0
                    self.on_ground = True

                elif self.velocity_y < 0:
                    self.rect.top = platform.bottom
                    self.velocity_y = 0

        # Executa o pulo
        if self.jump_buffer > 0 and self.on_ground:

            self.velocity_y = JUMP_FORCE
            self.on_ground = False
            self.jump_buffer = 0

    def draw(self, screen, camera_offset):

        screen_rect = self.rect.move(-camera_offset, 0)

        pygame.draw.rect(
            screen,
            PLAYER_COLOR,
            screen_rect
        )
