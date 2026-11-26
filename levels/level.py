
import pygame

from settings import (
    WORLD_WIDTH,
    PLATFORM_COLOR
)

from entities.coin import Coin
from entities.enemy import Enemy
from entities.flying_enemy import FlyingEnemy
from entities.underground_enemy import UndergroundEnemy
from entities.ammo_pickup import AmmoPickup
from entities.shield_pickup import ShieldPickup
from entities.arithvale_marker import ArithvaleMarker


class Level:

    def __init__(self, stage_number=1):

        self.stage_number = stage_number

        # Plataformas
        self.platforms = [
            pygame.Rect(0, 660, WORLD_WIDTH, 60),
            pygame.Rect(280, 550, 220, 20),
            pygame.Rect(600, 450, 220, 20),
            pygame.Rect(930, 550, 220, 20),
            pygame.Rect(1350, 520, 220, 20),
            pygame.Rect(1650, 420, 220, 20),
            pygame.Rect(1950, 520, 220, 20),
            pygame.Rect(2250, 450, 220, 20),
        ]

        # Moedas
        self.coins = [
            Coin(150, 620),
            Coin(330, 510),
            Coin(410, 510),
            Coin(650, 410),
            Coin(730, 410),
            Coin(1000, 510),
            Coin(1080, 510),
            Coin(1400, 480),
            Coin(1480, 480),
            Coin(1700, 380),
            Coin(1780, 380),
            Coin(2000, 480),
            Coin(2080, 480),
            Coin(2300, 410),
            Coin(2380, 410),
        ]

        # Inimigos terrestres
        self.enemies = [
            Enemy(
                x=500,
                y=620,
                left_limit=400,
                right_limit=750
            )
        ]

        # Inimigos voadores
        self.flying_enemies = [
            FlyingEnemy(
                x=1200,
                y=300,
                left_limit=1000,
                right_limit=1500
            )
        ]

        # Inimigos subterrâneos
        self.underground_enemies = [
            UndergroundEnemy(
                positions=[
                    800,
                    1150,
                    1450,
                    1750,
                    2050,
                    2350
                ]
            )
        ]

        # Munição
        self.ammo_pickups = [
            AmmoPickup(180, 620),
            AmmoPickup(850, 620),
            AmmoPickup(1250, 620),
            AmmoPickup(1600, 620),
            AmmoPickup(2100, 620),
        ]

        # Escudos
        self.shield_pickups = [
            ShieldPickup(1050, 620),
            ShieldPickup(1900, 480),
        ]

        # Marco de conclusão da fase
        self.marker = ArithvaleMarker(
            x=WORLD_WIDTH - 120,
            y=570,
            stage_number=self.stage_number
        )

    def update(self, player):

        for enemy in self.enemies:
            enemy.update()

        for enemy in self.flying_enemies:
            enemy.update()

        for enemy in self.underground_enemies:
            enemy.update(player)

    def can_activate_marker(self, player):

        return self.marker.is_player_near(player)

    def draw(self, screen, camera_offset, player):

        # Plataformas
        for platform in self.platforms:

            screen_rect = platform.move(-camera_offset, 0)

            pygame.draw.rect(
                screen,
                PLATFORM_COLOR,
                screen_rect
            )

        # Moedas
        for coin in self.coins:
            coin.draw(screen, camera_offset)

        # Munição
        for pickup in self.ammo_pickups:
            pickup.draw(screen, camera_offset)

        # Escudos
        for pickup in self.shield_pickups:
            pickup.draw(screen, camera_offset)

        # Inimigos terrestres
        for enemy in self.enemies:
            enemy.draw(screen, camera_offset)

        # Inimigos voadores
        for enemy in self.flying_enemies:
            enemy.draw(screen, camera_offset)

        # Inimigos subterrâneos
        for enemy in self.underground_enemies:
            enemy.draw(screen, camera_offset)

        # Marco de Arithvale
        self.marker.draw(
            screen,
            camera_offset,
            player
        )
