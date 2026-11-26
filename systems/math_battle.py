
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

        self.generate_question()

    def generate_question(self):

        # Gera uma pergunta diferente da anterior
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

        # Digitação da resposta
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

                # Recupera uma vida, respeitando o limite
                if stats.lives < stats.max_lives:
                    stats.lives += 1

                # Remove o inimigo derrotado
                if self.enemy in level.enemies:
                    level.enemies.remove(self.enemy)

                self.feedback = "Resposta correta! Inimigo derrotado!"
                self.feedback_color = (80, 230, 120)

                self.active = False
                self.enemy = None

            else:

                # Resposta incorreta: perde uma vida
                stats.take_damage()

                self.feedback = "Resposta incorreta! Voce perdeu 1 vida."
                self.feedback_color = (255, 90, 90)

                self.feedback_until = pygame.time.get_ticks() + 1000

                # Gera outra pergunta
                self.generate_question()

        elif event.unicode.isdigit():

            # Limita o tamanho da resposta
            if len(self.answer_text) < 5:
                self.answer_text += event.unicode

    def draw(self, screen, stats):

        if not self.active:
            return

        width, height = screen.get_size()

        # Fundo escuro transparente
        overlay = pygame.Surface((width, height))
        overlay.set_alpha(190)
        overlay.fill((0, 0, 0))

        screen.blit(overlay, (0, 0))

        # Painel da batalha
        panel = pygame.Rect(
            width // 2 - 300,
            height // 2 - 190,
            600,
            380
        )

        pygame.draw.rect(
            screen,
            (35, 35, 55),
            panel,
            border_radius=18
        )

        pygame.draw.rect(
            screen,
            (120, 120, 160),
            panel,
            width=3,
            border_radius=18
        )

        # Título
        title = self.title_font.render(
            "BATALHA MATEMATICA",
            True,
            (255, 220, 80)
        )

        screen.blit(
            title,
            title.get_rect(
                center=(width // 2, height // 2 - 140)
            )
        )

        # Pergunta
        question = self.question_font.render(
            self.question + " = ?",
            True,
            (255, 255, 255)
        )

        screen.blit(
            question,
            question.get_rect(
                center=(width // 2, height // 2 - 55)
            )
        )

        # Campo de resposta
        answer_box = pygame.Rect(
            width // 2 - 110,
            height // 2,
            220,
            55
        )

        pygame.draw.rect(
            screen,
            (245, 245, 245),
            answer_box,
            border_radius=8
        )

        answer = self.input_font.render(
            self.answer_text,
            True,
            (20, 20, 20)
        )

        screen.blit(
            answer,
            answer.get_rect(center=answer_box.center)
        )

        # Instruções
        instruction = self.info_font.render(
            "Digite sua resposta e pressione ENTER",
            True,
            (210, 210, 210)
        )

        screen.blit(
            instruction,
            instruction.get_rect(
                center=(width // 2, height // 2 + 90)
            )
        )

        # Vidas
        lives = self.info_font.render(
            f"VIDAS: {stats.lives}/{stats.max_lives}",
            True,
            (255, 255, 255)
        )

        screen.blit(
            lives,
            lives.get_rect(
                center=(width // 2, height // 2 + 135)
            )
        )

        # Feedback da resposta incorreta
        if pygame.time.get_ticks() < self.feedback_until:

            feedback = self.info_font.render(
                self.feedback,
                True,
                self.feedback_color
            )

            screen.blit(
                feedback,
                feedback.get_rect(
                    center=(width // 2, height // 2 + 170)
                )
            )
