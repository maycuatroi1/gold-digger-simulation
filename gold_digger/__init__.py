from .game import Game
from .renderer import Renderer


def main():
    game = Game()
    renderer = Renderer(game)
    renderer.run()
