
import pygame


class HUD:

    def __init__(self):

        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 27)

    def draw(self, screen, stats):

        # Vidas
        lives_text = self.font.render(
            f"ENERGIA: {stats.lives}/{stats.max_lives}",
            True,
            (255, 220, 130)
        )

        # Moedas
        coins_text = self.font.render(
            f"FRAGMENTOS: {stats.coins}/{stats.coins_to_life}",
            True,
            (255, 220, 70)
        )

        # Munição
        ammo_text = self.font.render(
            f"DISPAROS: {stats.ammo}/{stats.max_ammo}",
            True,
            (100, 220, 240)
        )

        screen.blit(lives_text, (25, 20))
        screen.blit(coins_text, (25, 60))
        screen.blit(ammo_text, (25, 100))

        # Escudo
        if stats.has_shield():

            remaining = stats.shield_time_remaining()

            shield_text = self.font.render(
                f"BARREIRA ARCANA: {remaining}s",
                True,
                (100, 180, 255)
            )

            screen.blit(shield_text, (25, 140))
