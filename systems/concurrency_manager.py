
import threading
import queue
import random


class ConcurrencyManager:

    def __init__(self):

        # Fila de tarefas solicitadas pela thread principal
        self.tasks = queue.Queue()

        # Fila de resultados produzidos pelas threads
        self.results = queue.Queue()

        # Permite no máximo 2 processamentos simultâneos
        self.semaphore = threading.Semaphore(2)

        # Controla o encerramento das threads
        self.stop_event = threading.Event()

        # Posições possíveis para cada tipo de inimigo
        self.spawn_positions = {
            "terrestrial": [
                850, 1100, 1300, 1550, 1850, 2150, 2400
            ],
            "flying": [
                900, 1250, 1600, 1950, 2250
            ],
            "underground": [
                800, 1150, 1450, 1750, 2050, 2350
            ]
        }

        # Cria três threads de trabalho
        self.workers = []

        for i in range(3):

            worker = threading.Thread(
                target=self.worker,
                name=f"EnemyWorker-{i + 1}",
                daemon=True
            )

            self.workers.append(worker)
            worker.start()

    def worker(self):

        while True:

            task = self.tasks.get()

            if task is None:
                self.tasks.task_done()
                break

            try:

                with self.semaphore:

                    if not self.stop_event.is_set():

                        enemy_type = task

                        positions = self.spawn_positions[enemy_type]

                        spawn_x = random.choice(positions)

                        result = {
                            "type": "spawn_enemy",
                            "enemy_type": enemy_type,
                            "x": spawn_x
                        }

                        # Entrega o resultado à thread principal
                        self.results.put(result)

            finally:

                self.tasks.task_done()

    def request_enemy_spawn(self, enemy_type):

        if (
            not self.stop_event.is_set()
            and enemy_type in self.spawn_positions
        ):

            self.tasks.put(enemy_type)

    def get_results(self):

        received_results = []

        while True:

            try:

                result = self.results.get_nowait()
                received_results.append(result)

            except queue.Empty:

                break

        return received_results

    def shutdown(self):

        self.stop_event.set()

        # Envia um sinal de parada para cada worker
        for _ in self.workers:
            self.tasks.put(None)

        # Aguarda todas as threads terminarem
        for worker in self.workers:
            worker.join()
