
import pygame
import random


class MathBattle:

    def __init__(self):

        self.active = False
        self.enemy = None

        self.question = ""
        self.correct_answer = 0
        self.answer_text = ""

        self.last_question = None

        self.feedback = ""
        self.feedback_color = (255, 255, 255)
        self.feedback_until = 0

        self.title_font = pygame.font.Font(None, 52)
        self.question_font = pygame.font.Font(None, 64)
        self.input_font = pygame.font.Font(None, 48)
        self.info_font = pygame.font.Font(None, 30)

    def start(self, enemy):

        self.active = True
        self.enemy = enemy

        self.answer_text = ""
        self.feedback = ""
        self.feedback_until = 0

        self.generate_question()

    def generate_question(self):

        while True:

            operation = random.choice(["+", "-", "x"])

            a = random.randint(2, 12)
            b = random.randint(2, 12)

            if operation == "+":

                answer = a + b

            elif operation == "-":

                if a < b:
                    a, b = b, a

                answer = a - b

            else:

                answer = a * b

            question = f"{a} {operation} {b}"

            if question != self.last_question:
                break

        self.question = question
        self.correct_answer = answer

        self.last_question = question
        self.answer_text = ""

    def handle_event(self, event, stats, level):

        if not self.active:
            return

        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_BACKSPACE:

            self.answer_text = self.answer_text[:-1]

        elif event.key == pygame.K_RETURN:

            if self.answer_text == "":
                return

            try:

                player_answer = int(self.answer_text)

            except ValueError:

                return

            if player_answer == self.correct_answer:

                if stats.lives < stats.max_lives:
                    stats.lives += 1

                # Remove o inimigo derrotado
                if self.enemy in level.enemies:

                    level.enemies.remove(self.enemy)

                elif self.enemy in level.flying_enemies:

                    level.flying_enemies.remove(self.enemy)

                elif self.enemy in level.underground_enemies:

                    level.underground_enemies.remove(self.enemy)

                self.feedback = (
                    "Equacao resolvida! A criatura perdeu sua energia."
                )

                self.feedback_color = (100, 240, 160)

                self.active = False
                self.enemy = None

            else:

                # O erro matemático sempre retira uma vida.
                stats.take_damage(ignore_shield=True)

                self.feedback = (
                    "Calculo instavel! Voce perdeu uma vida."
                )

                self.feedback_color = (255, 100, 100)

                self.feedback_until = (
                    pygame.time.get_ticks() + 1200
                )

                # Nova equação para a próxima tentativa
                self.generate_question()

        elif event.unicode.isdigit():

            if len(self.answer_text) < 5:
                self.answer_text += event.unicode

    def draw(self, screen, stats):

        if not self.active:
            return

        width, height = screen.get_size()

        overlay = pygame.Surface((width, height))
        overlay.set_alpha(195)
        overlay.fill((8, 8, 25))

        screen.blit(overlay, (0, 0))

        panel = pygame.Rect(
            width // 2 - 310,
            height // 2 - 200,
            620,
            400
        )

        pygame.draw.rect(
            screen,
            (25, 25, 55),
            panel,
            border_radius=18
        )

        pygame.draw.rect(
            screen,
            (120, 100, 210),
            panel,
            width=3,
            border_radius=18
        )

        title = self.title_font.render(
            "DESAFIO DOS SIMBOLOS",
            True,
            (220, 190, 255)
        )

        screen.blit(
            title,
            title.get_rect(
                center=(width // 2, height // 2 - 150)
            )
        )

        subtitle = self.info_font.render(
            "Resolva a equacao para romper a energia da criatura.",
            True,
            (190, 190, 220)
        )

        screen.blit(
            subtitle,
            subtitle.get_rect(
                center=(width // 2, height // 2 - 105)
            )
        )

        question = self.question_font.render(
            self.question + " = ?",
            True,
            (255, 255, 255)
        )

        screen.blit(
            question,
            question.get_rect(
                center=(width // 2, height // 2 - 40)
            )
        )

        answer_box = pygame.Rect(
            width // 2 - 110,
            height // 2 + 15,
            220,
            55
        )

        pygame.draw.rect(
            screen,
            (240, 240, 250),
            answer_box,
            border_radius=8
        )

        answer = self.input_font.render(
            self.answer_text,
            True,
            (20, 20, 35)
        )

        screen.blit(
            answer,
            answer.get_rect(center=answer_box.center)
        )

        instruction = self.info_font.render(
            "Digite o resultado e pressione ENTER",
            True,
            (205, 205, 225)
        )

        screen.blit(
            instruction,
            instruction.get_rect(
                center=(width // 2, height // 2 + 95)
            )
        )

        lives = self.info_font.render(
            f"ENERGIA: {stats.lives}/{stats.max_lives}",
            True,
            (255, 220, 130)
        )

        screen.blit(
            lives,
            lives.get_rect(
                center=(width // 2, height // 2 + 140)
            )
        )

        if pygame.time.get_ticks() < self.feedback_until:

            feedback = self.info_font.render(
                self.feedback,
                True,
                self.feedback_color
            )

            screen.blit(
                feedback,
                feedback.get_rect(
                    center=(width // 2, height // 2 + 180)
                )
            )
