from game import SnakeGame
from qlearning import Actions, QLearningAgent


def get_valid_actions(game):
    opposite = {
        Actions.UP: Actions.DOWN,
        Actions.DOWN: Actions.UP,
        Actions.LEFT: Actions.RIGHT,
        Actions.RIGHT: Actions.LEFT,
    }

    return [
        action
        for action in (
            Actions.UP,
            Actions.DOWN,
            Actions.LEFT,
            Actions.RIGHT,
        )
        if action != opposite[game.direction]
    ]


def train(
    snake_game: SnakeGame,
    agent: QLearningAgent,
    episodes: int = 100_000,
):
    total_reward = 0
    total_food = 0
    max_steps = 500

    for episode in range(episodes):
        snake_game.reset()
        state = snake_game.get_state()
        done = False

        episode_reward = 0
        episode_food = 0
        steps = 0

        while not done and steps < max_steps:
            valid_actions = get_valid_actions(snake_game)
            action = agent.choose_action(state, valid_actions)

            next_state, reward, done = snake_game.step(action)

            # Detecta comida
            if reward == 1000:
                episode_food += 1

            agent.learn(state, action, reward, next_state, done)

            state = next_state
            episode_reward += reward
            steps += 1

        total_reward += episode_reward
        total_food += episode_food

        agent.epsilon_decay()

        if (episode + 1) % 1000 == 0:
            average_reward = total_reward / 1000

            print(
                f"Episode: {episode + 1}/{episodes} | "
                f"Avg Reward: {average_reward:.2f} | "
                f"Foods: {total_food} | "
                f"Epsilon: {agent.epsilon:.3f}"
            )

            total_reward = 0
            total_food = 0