
class PlayerStats:
    def __init__(self):
        self.max_lives = 10
        self.lives = 10

        self.coins = 0
        self.coins_to_life = 10

    def collect_coin(self):
        self.coins += 1

        # Verifica se o jogador completou 10 moedas
        if self.coins >= self.coins_to_life:

            self.coins = 0

            # Recupera uma vida, respeitando o limite máximo
            if self.lives < self.max_lives:
                self.lives += 1

    def take_damage(self, amount=1):
        self.lives -= amount

        if self.lives < 0:
            self.lives = 0

    def is_dead(self):
        return self.lives <= 0
