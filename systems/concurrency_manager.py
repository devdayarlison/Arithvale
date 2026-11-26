
import threading
import queue
import random


class ConcurrencyManager:

    def __init__(self):

        # Fila de tarefas solicitadas pela thread principal
        self.tasks = queue.Queue()

        # Fila de resultados produzidos pelas threads
        self.results = queue.Queue()

        # Semáforo: permite no máximo 2 processamentos simultâneos
        self.semaphore = threading.Semaphore(2)

        # Sinaliza o encerramento das threads
        self.stop_event = threading.Event()

        # Posições possíveis para novos inimigos
        self.spawn_positions = [
            850,
            1100,
            1300,
            1550,
            1850,
            2150,
            2400
        ]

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

            # Aguarda uma tarefa
            task = self.tasks.get()

            # None sinaliza encerramento
            if task is None:
                self.tasks.task_done()
                break

            try:

                # Controla o acesso simultâneo ao processamento
                with self.semaphore:

                    if not self.stop_event.is_set():

                        # Processamento em segundo plano
                        spawn_x = random.choice(
                            self.spawn_positions
                        )

                        result = {
                            "type": "spawn_enemy",
                            "x": spawn_x
                        }

                        # Envia o resultado para a thread principal
                        self.results.put(result)

            finally:

                self.tasks.task_done()

    def request_enemy_spawn(self):

        if not self.stop_event.is_set():

            self.tasks.put("spawn_enemy")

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

        # Solicita o encerramento
        self.stop_event.set()

        # Envia um sinal de parada para cada worker
        for _ in self.workers:
            self.tasks.put(None)

        # Aguarda todas as threads terminarem
        for worker in self.workers:
            worker.join()
