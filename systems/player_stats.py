
import pygame


class PlayerStats:

    def __init__(self):

        self.max_lives = 10
        self.lives = 10

        self.coins = 0
        self.coins_to_life = 10

        # Sistema de munição
        self.max_ammo = 15
        self.ammo = 0
        self.ammo_per_pickup = 3

        # Sistema de escudo
        self.shield_duration = 10000  # 10 segundos em milissegundos
        self.shield_active = False
        self.shield_end_time = 0

    def collect_coin(self):

        self.coins += 1

        if self.coins >= self.coins_to_life:

            self.coins = 0

            if self.lives < self.max_lives:
                self.lives += 1

    def collect_ammo(self):

        if self.ammo >= self.max_ammo:
            return False

        self.ammo = min(
            self.ammo + self.ammo_per_pickup,
            self.max_ammo
        )

        return True

    def use_ammo(self):

        if self.ammo > 0:
            self.ammo -= 1
            return True

        return False

    # Ativa o escudo
    def activate_shield(self):

        self.shield_active = True

        self.shield_end_time = (
            pygame.time.get_ticks() + self.shield_duration
        )

    # Verifica se o escudo ainda está ativo
    def has_shield(self):

        if not self.shield_active:
            return False

        if pygame.time.get_ticks() >= self.shield_end_time:

            self.shield_active = False
            return False

        return True

    # Retorna o tempo restante do escudo em segundos
    def shield_time_remaining(self):

        if not self.has_shield():
            return 0

        remaining = (
            self.shield_end_time - pygame.time.get_ticks()
        )

        return max(0, (remaining + 999) // 1000)

    def take_damage(self, amount=1):

        # O escudo impede danos comuns
        if self.has_shield():
            return

        self.lives -= amount

        if self.lives < 0:
            self.lives = 0

    def is_dead(self):

        return self.lives <= 0
