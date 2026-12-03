
from pathlib import Path

import pygame


class Cutscene:

    def __init__(self, width, height):

        self.width = width
        self.height = height

        self.assets_path = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "cutscene"
        )

        self.scenes = []
        self.image_cache = {}

        self.current_scene = 0
        self.scene_started_at = 0

        self.active = False
        self.finished = False

        # Duração das transições em milissegundos
        self.fade_duration = 600

        self.fade_surface = pygame.Surface(
            (self.width, self.height)
        )

        self.fade_surface.fill((0, 0, 0))

        self.font = pygame.font.Font(None, 24)

    def load_image(self, path):

        # Evita carregar e redimensionar a mesma imagem
        # repetidamente.
        if path not in self.image_cache:

            if not path.is_file():
                raise FileNotFoundError(
                    f"Imagem da cutscene não encontrada: {path}"
                )

            image = pygame.image.load(str(path)).convert()

            image = pygame.transform.scale(
                image,
                (self.width, self.height)
            )

            self.image_cache[path] = image

        return self.image_cache[path]

    def start(self, character):

        if character not in ("aren", "liora"):
            raise ValueError(
                f"Personagem inválido: {character}"
            )

        character_path = self.assets_path / character
        shared_path = self.assets_path / "shared"

        # Cada cena possui uma imagem e sua duração.
        scene_definitions = [
            (character_path / "01.png", 5000),
            (character_path / "02.png", 5000),
            (character_path / "03.png", 5000),
            (character_path / "04.png", 5000),
            (shared_path / "phrase.png", 8000),
            (shared_path / "welcome.png", 5000),
            (shared_path / "title.png", 5000),
        ]

        self.scenes = [
            {
                "image": self.load_image(path),
                "duration": duration
            }
            for path, duration in scene_definitions
        ]

        self.current_scene = 0
        self.active = True
        self.finished = False

        self.scene_started_at = pygame.time.get_ticks()

    def update(self):

        if not self.active:
            return

        current_time = pygame.time.get_ticks()

        elapsed = current_time - self.scene_started_at

        while elapsed >= self.scenes[
            self.current_scene
        ]["duration"]:

            duration = self.scenes[
                self.current_scene
            ]["duration"]

            self.scene_started_at += duration
            self.current_scene += 1

            if self.current_scene >= len(self.scenes):

                self.current_scene = len(self.scenes) - 1

                self.finish()
                return

            elapsed = current_time - self.scene_started_at

    def draw(self, screen):

        if not self.scenes:
            return

        scene = self.scenes[self.current_scene]

        screen.blit(scene["image"], (0, 0))

        # Mantém a imagem final visível após o encerramento.
        if not self.active:
            return

        elapsed = (
            pygame.time.get_ticks()
            - self.scene_started_at
        )

        remaining = scene["duration"] - elapsed

        fade_alpha = 0

        # Fade de entrada.
        if elapsed < self.fade_duration:

            fade_alpha = int(
                255 * (
                    1 - elapsed / self.fade_duration
                )
            )

        # Fade de saída, exceto na última imagem.
        # O título deve permanecer visível para o menu.
        elif (
            remaining < self.fade_duration
            and self.current_scene < len(self.scenes) - 1
        ):

            fade_alpha = int(
                255 * (
                    1 - remaining / self.fade_duration
                )
            )

        fade_alpha = max(0, min(255, fade_alpha))

        if fade_alpha > 0:

            self.fade_surface.set_alpha(fade_alpha)

            screen.blit(self.fade_surface, (0, 0))

        # Instrução para pular a abertura.
        skip_text = self.font.render(
            "ESC - Pular abertura",
            True,
            (230, 225, 245)
        )

        skip_rect = skip_text.get_rect(
            bottomright=(
                self.width - 25,
                self.height - 20
            )
        )

        screen.blit(skip_text, skip_rect)

    def handle_event(self, event):

        if not self.active:
            return

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                self.finish()

    def finish(self):

        self.active = False
        self.finished = True

        if self.scenes:
            self.current_scene = len(self.scenes) - 1

    def is_finished(self):

        return self.finished

    def get_title_image(self):

        title_path = (
            self.assets_path
            / "shared"
            / "title.png"
        )

        return self.load_image(title_path)
