import random
from typing import List


class Actions:
    UP = 0
    DOWN = 1
    LEFT = 2
    RIGHT = 3


class QLearningAgent:

    def __init__(self):
        self.qtable = {}

        self.alpha = 0.1
        self.gamma = 0.8

        self.epsilon = 1.0
        self.epsilon_min = 0.05
        self.epsilon_decay_rate = 0.99995

        self.possibilities = {
            0: Actions.UP,
            1: Actions.DOWN,
            2: Actions.LEFT,
            3: Actions.RIGHT
        }

    def choose_action(self, state: List, valid_actions=None):

        if valid_actions is None:
            valid_actions = list(self.possibilities.values())

        # Exploração
        if random.random() < self.epsilon:
            return random.choice(valid_actions)

        # Exploração da melhor ação
        qvalues = self._get_qvalues(state)

        valid_indexes = [
            action
            for action in valid_actions
        ]

        max_value = max(qvalues[action] for action in valid_indexes)

        best_actions = [
            action
            for action in valid_indexes
            if qvalues[action] == max_value
        ]

        return random.choice(best_actions)

    def epsilon_decay(self):
        self.epsilon = max(
            self.epsilon_min,
            self.epsilon * self.epsilon_decay_rate
        )

    def learn(self, state, action, reward, next_state, done):

        qvalues = self._get_qvalues(state)

        current_qvalue = qvalues[action]

        if done:

            target = reward

        else:

            next_qvalues = self._get_qvalues(next_state)

            target = reward + self.gamma * max(next_qvalues)

        qvalues[action] += self.alpha * (
            target - current_qvalue
        )

    def _get_qvalues(self, state):

        return self.qtable.setdefault(
            state,
            [0.0, 0.0, 0.0, 0.0]
        )