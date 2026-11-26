
import pygame


class HUD:

    def __init__(self):

        self.font = pygame.font.Font(None, 36)

    def draw(self, screen, stats):

        # Vidas
        lives_text = self.font.render(
            f"VIDAS: {stats.lives}/{stats.max_lives}",
            True,
            (255, 255, 255)
        )

        # Moedas
        coins_text = self.font.render(
            f"MOEDAS: {stats.coins}/{stats.coins_to_life}",
            True,
            (255, 220, 70)
        )

        # Munição
        ammo_text = self.font.render(
            f"MUNICAO: {stats.ammo}/{stats.max_ammo}",
            True,
            (70, 220, 230)
        )

        screen.blit(lives_text, (25, 20))
        screen.blit(coins_text, (25, 60))
        screen.blit(ammo_text, (25, 100))

        # Estado do escudo
        if stats.has_shield():

            remaining = stats.shield_time_remaining()

            shield_text = self.font.render(
                f"ESCUDO: {remaining}s",
                True,
                (80, 180, 255)
            )

            screen.blit(shield_text, (25, 140))
