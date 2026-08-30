import random
import curses
import time


class Actions:
    UP = 0
    DOWN = 1
    LEFT = 2
    RIGHT = 3


class SnakeGame:
    def __init__(self, height=20, width=40):
        self.screen = None
        self.window = None

        # Definidos aqui para que reset()/step() funcionem
        # mesmo sem passar por run() (curses). Quando run()
        # for chamado, esses valores são substituídos pelo
        # tamanho real do terminal.
        self.height = height
        self.width = width

        self.snake = []
        self.food = None
        self.direction = Actions.RIGHT

        self.reward = 0
        self.done = False

    def get_done(self):
        return self.done

    def reset(self):
        """
        Inicia um novo episódio.
        """

        self.reward = 0
        self.done = False
        self.direction = Actions.RIGHT

        snake_x = self.width // 4
        snake_y = self.height // 2

        self.snake = [
            [snake_y, snake_x],
            [snake_y, snake_x - 1],
            [snake_y, snake_x - 2]
        ]

        self.food = [
            self.height // 2,
            self.width // 2
        ]

        return self.get_state()

    def get_state(self):
        """
        Retorna o estado atual.

        Estado:

        danger_up
        danger_down
        danger_left
        danger_right

        food_up
        food_down
        food_left
        food_right

        direction
        """

        head_y, head_x = self.snake[0]
        food_y, food_x = self.food

        danger_up = self._is_danger(head_y - 1, head_x)
        danger_down = self._is_danger(head_y + 1, head_x)
        danger_left = self._is_danger(head_y, head_x - 1)
        danger_right = self._is_danger(head_y, head_x + 1)

        food_up = int(food_y < head_y)
        food_down = int(food_y > head_y)
        food_left = int(food_x < head_x)
        food_right = int(food_x > head_x)

        return (
            int(danger_up),
            int(danger_down),
            int(danger_left),
            int(danger_right),

            food_up,
            food_down,
            food_left,
            food_right,

            self.direction
        )

    def step(self, action):
        """
        Executa uma ação.

        Retorna:

            next_state
            reward
            done
        """

        if self.done:
            return self.get_state(), 0, True

        self.reward = 0

        old_distance = self._distance_to_food()

        # Atualiza a direção
        self._change_direction(action)

        # Calcula nova posição da cabeça
        head_y, head_x = self.snake[0]

        new_head = [head_y, head_x]

        if self.direction == Actions.UP:
            new_head[0] -= 1

        elif self.direction == Actions.DOWN:
            new_head[0] += 1

        elif self.direction == Actions.LEFT:
            new_head[1] -= 1

        elif self.direction == Actions.RIGHT:
            new_head[1] += 1

        # Adiciona a nova cabeça
        self.snake.insert(0, new_head)

        # Verifica colisão
        if self._collision():
            self.reward = -1000
            self.done = True

            return self.get_state(), self.reward, self.done

        # Verifica se comeu
        if self.snake[0] == self.food:

            self.reward = 1000

            self._create_food()

        else:
            new_distance = self._distance_to_food()

            if new_distance < old_distance:
                self.reward = 1
            elif new_distance > old_distance:
                self.reward = -1
            # Remove a cauda
            self.snake.pop()

        return self.get_state(), self.reward, self.done

    def _change_direction(self, action):
        """
        Atualiza a direção da cobra.

        Evita uma curva de 180 graus.
        """

        opposite = {
            Actions.UP: Actions.DOWN,
            Actions.DOWN: Actions.UP,
            Actions.LEFT: Actions.RIGHT,
            Actions.RIGHT: Actions.LEFT
        }

        if action not in (
            Actions.UP,
            Actions.DOWN,
            Actions.LEFT,
            Actions.RIGHT
        ):
            return

        if action != opposite[self.direction]:
            self.direction = action

    def _collision(self):
        """
        Verifica colisão da cabeça:

        - com as paredes
        - com o próprio corpo
        """

        head_y, head_x = self.snake[0]

        # Parede
        #
        # Área jogável:
        #
        # y = 1 até height - 2
        # x = 1 até width - 2
        #
        # A última linha/coluna ficam fora da área do jogo,
        # evitando problemas com o curses.
        if (
            head_y <= 0
            or head_y >= self.height - 1
            or head_x <= 0
            or head_x >= self.width - 1
        ):
            return True

        # Próprio corpo
        if self.snake[0] in self.snake[1:]:
            return True

        return False

    def _is_danger(self, y, x):
        """
        Verifica se uma posição representa perigo.

        Retorna:
            1 -> perigoso
            0 -> seguro
        """

        # Parede
        if (
            y <= 0
            or y >= self.height - 1
            or x <= 0
            or x >= self.width - 1
        ):
            return 1

        # Corpo
        if [y, x] in self.snake:
            return 1

        return 0

    def _create_food(self):
        """
        Cria comida em uma posição que não esteja ocupada
        pela cobra.
        """

        while True:

            food = [
                random.randint(1, self.height - 2),
                random.randint(1, self.width - 2)
            ]

            if food not in self.snake:
                self.food = food
                return

    def render(self):
        """
        Desenha o estado atual do jogo.

        Essa função é independente da lógica do Q-Learning.
        """

        if self.window is None:
            return

        self.window.clear()

        # Comida
        self.window.addch(
            self.food[0],
            self.food[1],
            curses.ACS_PI
        )

        # Cobra
        for i, (y, x) in enumerate(self.snake):

            if i == 0:
                char = curses.ACS_CKBOARD
            else:
                char = curses.ACS_CKBOARD

            self.window.addch(y, x, char)

        self.window.refresh()

    def run(self, agent):
        """
        Executa o jogo usando o agente.

        Serve para visualizar/testar o agente.
        """

        self.screen = curses.initscr()
        curses.curs_set(0)

        self.height, self.width = self.screen.getmaxyx()

        self.window = curses.newwin(
            self.height,
            self.width,
            0,
            0
        )

        self.reset()

        self.render()

        done = False

        while not done:

            state = self.get_state()

            action = agent.choose_action(state)
            #action = Actions.RIGHT

            next_state, _, done = self.step(action)

            self.render()
            time.sleep(0.1)

            state = next_state

        curses.endwin()

    def _key_to_action(self, key):
        """
        Converte uma tecla do teclado para uma ação.
        """

        if key == curses.KEY_UP:
            return Actions.UP

        if key == curses.KEY_DOWN:
            return Actions.DOWN

        if key == curses.KEY_LEFT:
            return Actions.LEFT

        if key == curses.KEY_RIGHT:
            return Actions.RIGHT

        return self.direction

    def _distance_to_food(self):
        head_y, head_x = self.snake[0]
        food_y, food_x = self.food

        return abs(head_y - food_y) + abs(head_x - food_x)