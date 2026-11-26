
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

    def take_damage(self, amount=1):

        self.lives -= amount

        if self.lives < 0:
            self.lives = 0

    def is_dead(self):

        return self.lives <= 0
