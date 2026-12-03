
# Arithvale — Aventura Além dos Números

> Agora, aquilo de que tanto tentava fugir se tornou sua única chance de escapar.

## Sobre o projeto

Arithvale é um jogo educativo de plataforma 2D desenvolvido em Python, utilizando a biblioteca Pygame, como projeto acadêmico da disciplina de Sistemas Operacionais do curso de Ciência da Computação.

O jogo combina exploração, desafios matemáticos, combate e elementos de fantasia, proporcionando uma experiência que integra entretenimento e aprendizagem.

Além das mecânicas tradicionais de um jogo de plataforma, o projeto aplica conceitos de concorrência, threads, semáforos, sincronização e comunicação entre threads.

## História

Um estudante com dificuldades em matemática prefere dedicar seu tempo aos jogos em vez dos estudos.

Após ter seu celular confiscado, acaba acessando misteriosamente um jogo que o transporta para Arithvale, um universo fantástico governado por símbolos e expressões matemáticas.

Para retornar ao seu mundo, deverá atravessar três fragmentos, enfrentar criaturas e superar desafios matemáticos.

Aquilo de que tanto tentava fugir agora representa sua única chance de escapar.

## Personagens

O jogador pode escolher entre dois protagonistas:

- **Aren**
- **Liora**

Ambos possuem animações próprias de movimento, repouso, salto e disparo, além de uma introdução narrativa personalizada.

## Os três fragmentos de Arithvale

| Fragmento | Região |
|---|---|
| I | Bosque dos Símbolos |
| II | Cavernas das Incógnitas |
| III | Santuário do Infinito |

Cada região possui ambientação visual própria, plataformas, inimigos, itens coletáveis e um Marco responsável pela progressão da jornada.

## Funcionalidades

- Movimentação lateral e saltos.
- Sistema de gravidade e colisões.
- Câmera com acompanhamento do jogador.
- Seleção de personagens.
- Cutscene introdutória.
- Animações em pixel art.
- Três fases com ambientações distintas.
- Transições entre fases.
- Sistema de energia.
- Coleta de fragmentos.
- Sistema de munição e projéteis.
- Barreira arcana temporária.
- Inimigos terrestres, voadores e subterrâneos.
- Geração concorrente de novos inimigos.
- Batalhas matemáticas.
- Interface de jogo personalizada.
- Telas de vitória e derrota.
- Suporte ao modo de tela cheia.

## Mecânicas do jogo

### Energia

O jogador inicia a jornada com 10 unidades de energia.

A energia pode ser perdida ao sofrer danos ou responder incorretamente aos desafios matemáticos.

Pode ser recuperada ao derrotar criaturas por meio de respostas corretas ou coletar 10 fragmentos, respeitando o limite máximo.

### Fragmentos

Os fragmentos são itens coletáveis distribuídos pelas fases.

A cada 10 fragmentos coletados, o jogador pode recuperar uma unidade de energia.

### Disparos

O jogador pode utilizar projéteis para eliminar inimigos.

Cada disparo consome uma unidade de munição.

As recargas concedem três unidades, respeitando o limite de 15.

### Barreira arcana

A barreira arcana concede proteção temporária durante 10 segundos contra determinados danos e contatos com inimigos.

Erros matemáticos não são bloqueados pela barreira.

### Batalhas matemáticas

Ao entrar em contato com uma criatura elegível, o jogador é submetido a um desafio matemático.

As expressões são geradas aleatoriamente, utilizando:

- Adição.
- Subtração.
- Multiplicação.

Uma resposta correta elimina a criatura e pode recuperar uma unidade de energia.

Uma resposta incorreta retira uma unidade de energia e gera um novo desafio.

### Marcos de Arithvale

Os Marcos representam os pontos de progressão entre os fragmentos.

Ao alcançar um Marco e pressionar a tecla E, o jogador avança para a próxima região.

A ativação do terceiro Marco conclui a jornada.

## Controles

| Tecla | Ação |
|---|---|
| A / Seta esquerda | Mover para a esquerda |
| D / Seta direita | Mover para a direita |
| Espaço / W / Seta para cima | Saltar |
| F | Disparar |
| E | Ativar o Marco |
| ENTER | Confirmar resposta matemática |
| BACKSPACE | Apagar dígito |
| ESC | Retornar em telas compatíveis ou pular a cutscene |
| F11 | Alternar modo de tela cheia |

## Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python | Linguagem de programação |
| Pygame | Desenvolvimento do jogo |
| threading | Gerenciamento de threads e sincronização |
| queue | Comunicação segura entre threads |
| random | Geração de desafios e posições de inimigos |
| Git | Controle de versão |
| GitHub | Hospedagem e colaboração |

## Aplicação dos conceitos de Sistemas Operacionais

A concorrência é implementada no sistema de geração de inimigos, por meio da classe `ConcurrencyManager`, localizada em:

`systems/concurrency_manager.py`

### Threads

O projeto utiliza uma thread principal e três threads auxiliares de trabalho:

- EnemyWorker-1
- EnemyWorker-2
- EnemyWorker-3

A thread principal é responsável pelo processamento de eventos, atualização do estado do jogo, movimentação, colisões e renderização.

As threads auxiliares processam solicitações de geração de inimigos e retornam suas posições.

Os workers não modificam diretamente os objetos do Pygame.

### Semáforos

O controle de concorrência é realizado por um semáforo contador, inicializado com duas permissões:

```python
self.semaphore = threading.Semaphore(2)
```

Embora existam três workers, o semáforo permite que, no máximo, dois permaneçam simultaneamente na região protegida.

O acesso é realizado por meio de um gerenciador de contexto:

```python
with self.semaphore:
    # Processamento da solicitação
```

A aquisição e a liberação das permissões são realizadas automaticamente.

### Modelo produtor-consumidor

A comunicação entre as threads utiliza duas filas:

```python
self.tasks = queue.Queue()
self.results = queue.Queue()
```

A fila de tarefas recebe solicitações da thread principal.

Os workers consomem essas solicitações, selecionam posições de surgimento e enviam os resultados para a segunda fila.

A thread principal consulta os resultados e instancia os inimigos correspondentes.

### Arquitetura de concorrência

```mermaid
flowchart TD
    A[Thread principal] --> B[Fila de tarefas]

    B --> C[Worker 1]
    B --> D[Worker 2]
    B --> E[Worker 3]

    C --> F[Semáforo: 2 permissões]
    D --> F
    E --> F

    F --> G[Seleção da posição do inimigo]
    G --> H[Fila de resultados]
    H --> A
```

### Sincronização e comunicação

Os workers utilizam `Queue.get()` para aguardar tarefas de maneira bloqueante, evitando verificações contínuas e desnecessárias.

A thread principal utiliza `Queue.get_nowait()` para consultar resultados sem bloquear o loop do jogo.

As filas fornecem mecanismos internos de sincronização para a comunicação entre threads.

### Encerramento das threads

O encerramento é realizado utilizando `threading.Event()`, sinais de parada enviados pela fila e o método `join()`.

```python
self.stop_event.set()

for _ in self.workers:
    self.tasks.put(None)

for worker in self.workers:
    worker.join()
```

Esse procedimento permite que a thread principal aguarde a finalização dos workers antes do encerramento do programa.

### Objetivo acadêmico da concorrência

A arquitetura foi desenvolvida para demonstrar a aplicação prática dos seguintes conceitos:

- Concorrência.
- Criação e gerenciamento de threads.
- Semáforos contadores.
- Sincronização.
- Modelo produtor-consumidor.
- Comunicação entre threads.
- Espera bloqueante.
- Encerramento coordenado.

O objetivo principal é demonstrar esses conceitos em um ambiente interativo, e não comprovar ganhos de desempenho ou paralelismo computacional.

## Estrutura principal do projeto

```text
Arithvale/
├── assets/
├── entities/
├── levels/
│   └── level.py
├── systems/
│   ├── camera.py
│   ├── concurrency_manager.py
│   ├── cutscene.py
│   ├── hud.py
│   ├── interface.py
│   ├── math_battle.py
│   ├── player_stats.py
│   └── stage_transition.py
├── main.py
├── settings.py
├── .gitignore
└── README.md
```

## Instalação e execução

### 1. Clonar o repositório

```bash
git clone https://github.com/devdayarlison/Arithvale.git
cd Arithvale
```

### 2. Criar um ambiente virtual

```bash
python -m venv .venv
```

### 3. Ativar o ambiente virtual

No Windows, utilizando Git Bash:

```bash
source .venv/Scripts/activate
```

No Windows, utilizando PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

No Linux:

```bash
source .venv/bin/activate
```

### 4. Instalar o Pygame

```bash
python -m pip install pygame==2.6.1
```

### 5. Executar o jogo

```bash
python main.py
```

## Contexto acadêmico

- **Curso:** Ciência da Computação
- **Disciplina:** Sistemas Operacionais
- **Instituição:** Universidade Católica de Brasília (UCB)
- **Ano:** 2026

## Desenvolvedores

- Dayarlison
- George

---

**Arithvale — Aventura Além dos Números**

Os antigos símbolos aguardam um novo explorador.
