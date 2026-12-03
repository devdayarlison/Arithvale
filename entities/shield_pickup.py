
from entities.animated_pickup import AnimatedPickup


class ShieldPickup(AnimatedPickup):

    def __init__(self, x, y):

        # Configura as dimensões e a animação do escudo
        super().__init__(
            x=x,
            y=y,
            width=30,
            height=30,
            item_type="shield",
            sprite_size=34,
            frame_duration=150
        )
