import os
import sys

# Добавляем корневую папку проекта в пути поиска Python, чтобы он всегда видел src
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.game import Game

if __name__ == "__main__":
    game = Game()
    game.run()
