from game import SnakeGame
from qlearning import QLearningAgent
from training import train

if __name__ == '__main__':
   game = SnakeGame()
   agent = QLearningAgent()

   train(game, agent)

   game.run(agent)
