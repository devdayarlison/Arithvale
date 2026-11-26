
import pygame


class HUD:
    def __init__(self):
        self.font = pygame.font.Font(None, 36)

    def draw(self, screen, stats):

        # Texto das vidas
        lives_text = self.font.render(
            f"VIDAS: {stats.lives}/{stats.max_lives}",
            True,
            (255, 255, 255)
        )

        # Texto das moedas
        coins_text = self.font.render(
            f"MOEDAS: {stats.coins}/{stats.coins_to_life}",
            True,
            (255, 220, 70)
        )

        # Desenha as informações na tela
        screen.blit(lives_text, (25, 20))
        screen.blit(coins_text, (25, 60))
