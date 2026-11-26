
import pygame
import random

from entities.rock import Rock


class UndergroundEnemy:

    def __init__(self, positions):

        self.positions = positions

        self.rect = pygame.Rect(0, 0, 44, 40)

        self.hidden = True
        self.timer = 0

        self.emerge_duration = 1800
        self.hidden_duration = 3500

        self.rocks = []

        self.color = (120, 80, 45)

        self.choose_position()

    def choose_position(self):

        self.position = random.choice(self.positions)

        self.rect.centerx = self.position
        self.rect.y = 620

    def update(self, player):

        current_time = pygame.time.get_ticks()

        if self.hidden:

            if current_time - self.timer >= self.hidden_duration:

                self.hidden = False
                self.timer = current_time

                self.choose_position()

                self.rect.y = 620

                # Lança uma pedra na direção do jogador
                self.rocks.append(
                    Rock(
                        self.rect.centerx,
                        self.rect.top,
                        player.rect.centerx,
                        player.rect.centery
                    )
                )

        else:

            if current_time - self.timer >= self.emerge_duration:

                self.hidden = True
                self.timer = current_time

        # Atualiza as pedras
        for rock in self.rocks[:]:

            rock.update()

            if (
                rock.rect.right < 0
                or rock.rect.left > 2560
                or rock.rect.bottom < 0
                or rock.rect.top > 720
            ):
                self.rocks.remove(rock)

    def draw(self, screen, camera_offset):

        if not self.hidden:

            screen_rect = self.rect.move(-camera_offset, 0)

            pygame.draw.ellipse(
                screen,
                self.color,
                screen_rect
            )

            pygame.draw.circle(
                screen,
                (255, 255, 255),
                (screen_rect.centerx - 8, screen_rect.centery - 5),
                4
            )

            pygame.draw.circle(
                screen,
                (255, 255, 255),
                (screen_rect.centerx + 8, screen_rect.centery - 5),
                4
            )

        for rock in self.rocks:
            rock.draw(screen, camera_offset)
