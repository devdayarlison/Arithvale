
import pygame

from pathlib import Path

from settings import (
    WIDTH,
    HEIGHT,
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

        # ==================================================
        # CONFIGURAÇÕES VISUAIS
        # ==================================================

        self.assets_path = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "stages"
        )

        self.parallax_factor = 0.35

        self.background_image = None
        self.ground_texture = None
        self.platform_texture = None

        self.platform_cache = {}

        # Ajustes exclusivamente visuais.
        # Valores positivos deslocam a imagem para cima.
        self.ground_visual_offsets = {
            1: 23,
            2: 10,
            3: 8
        }

        self.platform_visual_offsets = {
            1: 12,
            2: 4,
            3: 6
        }

        self.load_stage_assets()

        self.build_stage()

    # ======================================================
    # CARREGAMENTO DAS IMAGENS
    # ======================================================

    def load_image(self, filename, transparent=False):

        path = self.assets_path / filename

        if not path.is_file():

            print(
                f"[ARITHVALE] Asset não encontrado: {path}"
            )

            return None

        image = pygame.image.load(str(path))

        if transparent:

            image = image.convert_alpha()

            bounds = image.get_bounding_rect(
                min_alpha=100
            )

            if bounds.width > 0 and bounds.height > 0:

                image = image.subsurface(
                    bounds
                ).copy()

        else:

            image = image.convert()

        return image

    # ======================================================
    # REDIMENSIONAMENTO DO CENÁRIO
    # ======================================================

    def prepare_background(self, image):

        maximum_camera_offset = max(
            0,
            WORLD_WIDTH - WIDTH
        )

        target_width = WIDTH + int(
            maximum_camera_offset
            * self.parallax_factor
        )

        target_height = HEIGHT

        original_width = image.get_width()
        original_height = image.get_height()

        # Preserva a proporção original da imagem.
        scale = max(
            target_width / original_width,
            target_height / original_height
        )

        scaled_width = round(
            original_width * scale
        )

        scaled_height = round(
            original_height * scale
        )

        scaled_image = pygame.transform.scale(
            image,
            (scaled_width, scaled_height)
        )

        # Recorte central do cenário.
        crop_x = (
            scaled_width - target_width
        ) // 2

        crop_y = (
            scaled_height - target_height
        ) // 2

        crop_rect = pygame.Rect(
            crop_x,
            crop_y,
            target_width,
            target_height
        )

        return scaled_image.subsurface(
            crop_rect
        ).copy()

    def load_stage_assets(self):

        # Cenário de fundo
        self.background_image = self.load_image(
            f"background_stage_{self.stage_number}.png"
        )

        if self.background_image is not None:

            self.background_image = (
                self.prepare_background(
                    self.background_image
                )
            )

        # Chão
        self.ground_texture = self.load_image(
            f"ground_stage_{self.stage_number}.png",
            transparent=True
        )

        if self.ground_texture is not None:

            ground_offset = self.ground_visual_offsets.get(
                self.stage_number,
                0
            )

            self.ground_texture = pygame.transform.scale(
                self.ground_texture,
                (
                    256,
                    60 + ground_offset
                )
            )

        # Plataformas suspensas
        self.platform_texture = self.load_image(
            f"platform_stage_{self.stage_number}.png",
            transparent=True
        )

    # ======================================================
    # CONSTRUÇÃO DO MAPA
    # ======================================================

    def build_stage(self):

        if self.stage_number == 1:

            self.build_stage_one()

        elif self.stage_number == 2:

            self.build_stage_two()

        else:

            self.build_stage_three()

        # Marco de conclusão
        self.marker = ArithvaleMarker(
            x=WORLD_WIDTH - 120,
            y=570,
            stage_number=self.stage_number
        )

        # Prepara as imagens antes do gameplay.
        for platform in self.platforms:

            if platform.height < 40:

                self.get_platform_image(
                    platform.width
                )

    # ======================================================
    # FASE 1 — BOSQUE DOS SÍMBOLOS
    # ======================================================

    def build_stage_one(self):

        self.platforms = [
            pygame.Rect(0, 660, WORLD_WIDTH, 60),
            pygame.Rect(280, 550, 220, 20),
            pygame.Rect(600, 450, 220, 20),
            pygame.Rect(930, 550, 220, 20),
            pygame.Rect(1350, 520, 220, 20),
            pygame.Rect(1650, 420, 220, 20),
            pygame.Rect(1950, 520, 220, 20),
            pygame.Rect(2250, 450, 220, 20)
        ]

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
            Coin(2380, 410)
        ]

        self.enemies = [
            Enemy(
                x=500,
                y=620,
                left_limit=400,
                right_limit=750
            )
        ]

        self.flying_enemies = [
            FlyingEnemy(
                x=1200,
                y=300,
                left_limit=1000,
                right_limit=1500
            )
        ]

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

        self.ammo_pickups = [
            AmmoPickup(180, 620),
            AmmoPickup(850, 620),
            AmmoPickup(1250, 620),
            AmmoPickup(1600, 620),
            AmmoPickup(2100, 620)
        ]

        self.shield_pickups = [
            ShieldPickup(1050, 620),
            ShieldPickup(2000, 480)
        ]

    # ======================================================
    # FASE 2 — CAVERNAS DAS INCÓGNITAS
    # ======================================================

    def build_stage_two(self):

        self.platforms = [
            pygame.Rect(0, 660, WORLD_WIDTH, 60),
            pygame.Rect(220, 560, 180, 20),
            pygame.Rect(500, 490, 200, 20),
            pygame.Rect(800, 420, 180, 20),
            pygame.Rect(1050, 520, 220, 20),
            pygame.Rect(1350, 450, 210, 20),
            pygame.Rect(1630, 370, 180, 20),
            pygame.Rect(1910, 470, 220, 20),
            pygame.Rect(2210, 390, 210, 20)
        ]

        self.coins = [
            Coin(110, 620),
            Coin(260, 520),
            Coin(340, 520),
            Coin(550, 450),
            Coin(640, 450),
            Coin(840, 380),
            Coin(920, 380),
            Coin(1100, 480),
            Coin(1190, 480),
            Coin(1400, 410),
            Coin(1480, 410),
            Coin(1680, 330),
            Coin(1760, 330),
            Coin(1960, 430),
            Coin(2050, 430),
            Coin(2260, 350),
            Coin(2340, 350)
        ]

        self.enemies = [
            Enemy(
                x=420,
                y=620,
                left_limit=300,
                right_limit=620
            ),
            Enemy(
                x=1500,
                y=620,
                left_limit=1320,
                right_limit=1740
            )
        ]

        self.flying_enemies = [
            FlyingEnemy(
                x=980,
                y=290,
                left_limit=820,
                right_limit=1180
            )
        ]

        self.underground_enemies = [
            UndergroundEnemy(
                positions=[
                    700,
                    1050,
                    1340,
                    1640,
                    1940,
                    2240
                ]
            )
        ]

        self.ammo_pickups = [
            AmmoPickup(160, 620),
            AmmoPickup(760, 620),
            AmmoPickup(1280, 620),
            AmmoPickup(1850, 620),
            AmmoPickup(2160, 620)
        ]

        self.shield_pickups = [
            ShieldPickup(920, 620),
            ShieldPickup(2020, 430)
        ]

    # ======================================================
    # FASE 3 — SANTUÁRIO DO INFINITO
    # ======================================================

    def build_stage_three(self):

        self.platforms = [
            pygame.Rect(0, 660, WORLD_WIDTH, 60),
            pygame.Rect(180, 560, 170, 20),
            pygame.Rect(420, 500, 160, 20),
            pygame.Rect(650, 430, 170, 20),
            pygame.Rect(900, 360, 170, 20),
            pygame.Rect(1180, 500, 180, 20),
            pygame.Rect(1450, 430, 180, 20),
            pygame.Rect(1720, 350, 170, 20),
            pygame.Rect(1980, 460, 190, 20),
            pygame.Rect(2250, 380, 190, 20)
        ]

        self.coins = [
            Coin(90, 620),
            Coin(210, 520),
            Coin(280, 520),
            Coin(450, 460),
            Coin(520, 460),
            Coin(690, 390),
            Coin(760, 390),
            Coin(940, 320),
            Coin(1010, 320),
            Coin(1220, 460),
            Coin(1290, 460),
            Coin(1490, 390),
            Coin(1570, 390),
            Coin(1760, 310),
            Coin(1830, 310),
            Coin(2020, 420),
            Coin(2100, 420),
            Coin(2290, 340),
            Coin(2370, 340)
        ]

        self.enemies = [
            Enemy(
                x=360,
                y=620,
                left_limit=200,
                right_limit=520
            ),
            Enemy(
                x=1360,
                y=620,
                left_limit=1180,
                right_limit=1560
            )
        ]

        self.flying_enemies = [
            FlyingEnemy(
                x=1080,
                y=250,
                left_limit=900,
                right_limit=1260
            ),
            FlyingEnemy(
                x=2100,
                y=260,
                left_limit=1940,
                right_limit=2280
            )
        ]

        self.underground_enemies = [
            UndergroundEnemy(
                positions=[
                    600,
                    860,
                    1160,
                    1430,
                    1700,
                    1970,
                    2240
                ]
            )
        ]

        self.ammo_pickups = [
            AmmoPickup(140, 620),
            AmmoPickup(600, 620),
            AmmoPickup(1100, 620),
            AmmoPickup(1680, 620),
            AmmoPickup(2180, 620)
        ]

        self.shield_pickups = [
            ShieldPickup(980, 620),
            ShieldPickup(1870, 620)
        ]

    # ======================================================
    # ATUALIZAÇÃO DOS INIMIGOS
    # ======================================================

    def update(self, player):

        for enemy in self.enemies:

            enemy.update()

        for enemy in self.flying_enemies:

            enemy.update()

        for enemy in self.underground_enemies:

            enemy.update(player)

    # ======================================================
    # MARCO DE ARITHVALE
    # ======================================================

    def can_activate_marker(self, player):

        return self.marker.is_player_near(player)

    # ======================================================
    # CENÁRIO COM PARALLAX
    # ======================================================

    def draw_background(self, screen, camera_offset):

        if self.background_image is None:

            screen.fill((25, 20, 45))

            return

        background_offset = int(
            camera_offset * self.parallax_factor
        )

        maximum_offset = max(
            0,
            self.background_image.get_width() - WIDTH
        )

        background_offset = max(
            0,
            min(background_offset, maximum_offset)
        )

        screen.blit(
            self.background_image,
            (-background_offset, 0)
        )

    # ======================================================
    # RENDERIZAÇÃO DO CHÃO
    # ======================================================

    def draw_ground(self, screen, rect):

        if self.ground_texture is None:

            pygame.draw.rect(
                screen,
                PLATFORM_COLOR,
                rect
            )

            return

        texture_width = self.ground_texture.get_width()
        texture_height = self.ground_texture.get_height()

        # Corrige a superfície visual do chão.
        visual_offset = self.ground_visual_offsets.get(
            self.stage_number,
            0
        )

        visual_y = rect.top - visual_offset

        # Base de segurança abaixo da textura.
        pygame.draw.rect(
            screen,
            (35, 22, 65),
            rect
        )

        # Repete os segmentos ao longo do mundo.
        for x in range(
            rect.left,
            rect.right,
            texture_width
        ):

            if x + texture_width <= 0:
                continue

            if x >= WIDTH:
                break

            remaining_width = min(
                texture_width,
                rect.right - x
            )

            source_rect = pygame.Rect(
                0,
                0,
                remaining_width,
                texture_height
            )

            screen.blit(
                self.ground_texture,
                (x, visual_y),
                source_rect
            )

    # ======================================================
    # PREPARAÇÃO DAS PLATAFORMAS
    # ======================================================

    def get_platform_image(self, width):

        if self.platform_texture is None:

            return None

        if width not in self.platform_cache:

            original_width = (
                self.platform_texture.get_width()
            )

            original_height = (
                self.platform_texture.get_height()
            )

            scale = width / original_width

            visual_height = max(
                20,
                round(original_height * scale)
            )

            self.platform_cache[width] = (
                pygame.transform.scale(
                    self.platform_texture,
                    (width, visual_height)
                )
            )

        return self.platform_cache[width]

    # ======================================================
    # RENDERIZAÇÃO DAS PLATAFORMAS
    # ======================================================

    def draw_platform(self, screen, rect):

        image = self.get_platform_image(
            rect.width
        )

        if image is None:

            pygame.draw.rect(
                screen,
                PLATFORM_COLOR,
                rect
            )

            return

        visual_offset = self.platform_visual_offsets.get(
            self.stage_number,
            0
        )

        visual_y = rect.top - visual_offset

        # O deslocamento é apenas visual.
        # A colisão permanece na posição original.
        screen.blit(
            image,
            (rect.left, visual_y)
        )

    # ======================================================
    # DESENHO COMPLETO DA FASE
    # ======================================================

    def draw(self, screen, camera_offset, player):

        # Cenário
        self.draw_background(
            screen,
            camera_offset
        )

        # Chão e plataformas
        for platform in self.platforms:

            screen_rect = platform.move(
                -camera_offset,
                0
            )

            if (
                screen_rect.right <= 0
                or screen_rect.left >= WIDTH
            ):

                continue

            if platform.height >= 40:

                self.draw_ground(
                    screen,
                    screen_rect
                )

            else:

                self.draw_platform(
                    screen,
                    screen_rect
                )

        # Moedas
        for coin in self.coins:

            coin.draw(
                screen,
                camera_offset
            )

        # Munição
        for pickup in self.ammo_pickups:

            pickup.draw(
                screen,
                camera_offset
            )

        # Escudos
        for pickup in self.shield_pickups:

            pickup.draw(
                screen,
                camera_offset
            )

        # Inimigos terrestres
        for enemy in self.enemies:

            enemy.draw(
                screen,
                camera_offset
            )

        # Inimigos voadores
        for enemy in self.flying_enemies:

            enemy.draw(
                screen,
                camera_offset
            )

        # Inimigos subterrâneos
        for enemy in self.underground_enemies:

            enemy.draw(
                screen,
                camera_offset
            )

        # Marco de Arithvale
        self.marker.draw(
            screen,
            camera_offset,
            player
        )
