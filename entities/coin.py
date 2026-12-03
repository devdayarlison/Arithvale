
from entities.animated_pickup import AnimatedPickup


class Coin(AnimatedPickup):

    def __init__(self, x, y):

        # Configura as dimensões e a animação da moeda
        super().__init__(
            x=x,
            y=y,
            width=24,
            height=24,
            item_type="coin",
            sprite_size=28,
            frame_duration=100
        )
