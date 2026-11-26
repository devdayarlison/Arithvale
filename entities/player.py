
import pygame

from settings import (
    PLAYER_WIDTH,
    PLAYER_HEIGHT,
    PLAYER_SPEED,
    GRAVITY,
    JUMP_FORCE,
    MAX_FALL_SPEED,
    WORLD_WIDTH
)


class Player:

    def __init__(self, x, y, character="aren"):

        self.rect = pygame.Rect(
            x,
            y,
            PLAYER_WIDTH,
            PLAYER_HEIGHT
        )

        self.character = character.lower()

        if self.character not in ("aren", "liora"):
            self.character = "aren"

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

        center_x = screen_rect.centerx
        top = screen_rect.top
        bottom = screen_rect.bottom

        width = screen_rect.width
        height = screen_rect.height

        # Proporções do desenho
        head_radius = max(5, min(9, width // 4))

        head_center = (
            center_x,
            top + head_radius + 3
        )

        # Aparência de Aren
        if self.character == "aren":

            hair_color = (30, 35, 75)
            skin_color = (235, 190, 155)
            shirt_color = (65, 105, 190)
            detail_color = (145, 125, 225)
            pants_color = (45, 45, 85)
            shoe_color = (30, 25, 45)

        # Aparência de Liora
        else:

            hair_color = (75, 35, 105)
            skin_color = (245, 195, 170)
            shirt_color = (190, 85, 165)
            detail_color = (225, 155, 220)
            pants_color = (85, 45, 115)
            shoe_color = (40, 25, 65)

        # Cabelo e cabeça
        pygame.draw.circle(
            screen,
            hair_color,
            head_center,
            head_radius + 2
        )

        pygame.draw.circle(
            screen,
            skin_color,
            head_center,
            head_radius
        )

        # Cabelo de Aren
        if self.character == "aren":

            pygame.draw.polygon(
                screen,
                hair_color,
                [
                    (center_x - head_radius - 2, head_center[1]),
                    (center_x - head_radius, top),
                    (center_x - 2, top - 2),
                    (center_x + head_radius + 2, top + 3),
                    (center_x + head_radius, head_center[1] - 2)
                ]
            )

        # Cabelo de Liora
        else:

            pygame.draw.ellipse(
                screen,
                hair_color,
                (
                    center_x - head_radius - 4,
                    top,
                    head_radius * 2 + 8,
                    head_radius * 2 + 7
                )
            )

            pygame.draw.circle(
                screen,
                skin_color,
                head_center,
                head_radius
            )

            pygame.draw.rect(
                screen,
                hair_color,
                (
                    center_x - head_radius - 3,
                    head_center[1],
                    5,
                    head_radius + 8
                )
            )

            pygame.draw.rect(
                screen,
                hair_color,
                (
                    center_x + head_radius - 2,
                    head_center[1],
                    5,
                    head_radius + 8
                )
            )

        # Tronco
        torso_width = max(12, int(width * 0.58))
        torso_height = max(12, int(height * 0.30))

        torso_top = head_center[1] + head_radius + 2

        torso = pygame.Rect(
            center_x - torso_width // 2,
            torso_top,
            torso_width,
            torso_height
        )

        pygame.draw.rect(
            screen,
            shirt_color,
            torso,
            border_radius=4
        )

        # Detalhe da roupa
        pygame.draw.line(
            screen,
            detail_color,
            (center_x, torso.top + 3),
            (center_x, torso.bottom - 3),
            2
        )

        # Braços
        shoulder_y = torso.top + 4
        arm_length = max(7, width // 4)

        pygame.draw.line(
            screen,
            skin_color,
            (torso.left, shoulder_y),
            (torso.left - arm_length, shoulder_y + 8),
            4
        )

        pygame.draw.line(
            screen,
            skin_color,
            (torso.right, shoulder_y),
            (torso.right + arm_length, shoulder_y + 8),
            4
        )

        # Pernas
        leg_top = torso.bottom

        pygame.draw.line(
            screen,
            pants_color,
            (center_x - 4, leg_top),
            (center_x - 5, bottom - 5),
            5
        )

        pygame.draw.line(
            screen,
            pants_color,
            (center_x + 4, leg_top),
            (center_x + 5, bottom - 5),
            5
        )

        # Calçados
        pygame.draw.line(
            screen,
            shoe_color,
            (center_x - 5, bottom - 5),
            (center_x - 1, bottom - 3),
            4
        )

        pygame.draw.line(
            screen,
            shoe_color,
            (center_x + 5, bottom - 5),
            (center_x + 9, bottom - 3),
            4
        )
