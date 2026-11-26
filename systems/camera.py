
from settings import WIDTH, WORLD_WIDTH


class Camera:
    def __init__(self):
        self.offset = 0

    def update(self, player):

        # Mantém o jogador próximo ao centro da tela
        self.offset = player.rect.centerx - WIDTH // 2

        # Impede a câmera de ultrapassar o início do mundo
        if self.offset < 0:
            self.offset = 0

        # Impede a câmera de ultrapassar o final do mundo
        max_offset = WORLD_WIDTH - WIDTH

        if self.offset > max_offset:
            self.offset = max_offset
