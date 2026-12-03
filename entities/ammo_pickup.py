
from entities.animated_pickup import AnimatedPickup


class AmmoPickup(AnimatedPickup):

    def __init__(self, x, y):

        # Configura as dimensões e a animação da munição
        super().__init__(
            x=x,
            y=y,
            width=28,
            height=28,
            item_type="ammo",
            sprite_size=32,
            frame_duration=200
        )
