"""Players (agents) that choose a column to play."""

import random


class RandomAgent:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)   # own random generator, so results can be repeated
        self.name = "random"

    def choose(self, board):
        return self.rng.choice(board.legal_moves())


class GreedyAgent:
    """Win now if possible, otherwise block the opponent's win, otherwise random."""

    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.name = "greedy"
        