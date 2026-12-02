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


    def _winning_move(self, board, player):
        """Return a column where `player` would win immediately, or None."""
        saved = board.current
        board.current = player               # pretend it's `player`'s turn
        try:
            for col in board.legal_moves():
                board.play(col)              # try the move
                won = board.last_move_wins()
                board.undo()                 # take it back
                if won:
                    return col
            return None
        finally:
            board.current = saved            # always restore whose turn it really is

    def choose(self, board):
        me = board.current
        opponent = 3 - me                    # 1 -> 2, 2 -> 1
        col = self._winning_move(board, me)
        if col is not None:
            return col                       # 1. win if I can
        col = self._winning_move(board, opponent)
        if col is not None:
            return col                       # 2. block the opponent's win
        return self.rng.choice(board.legal_moves())   # 3. otherwise random


WIN_SCORE = 1_000_000


def no_heuristic(board, player):
    """H1 for now: every unfinished position scores 0."""
    return 0

class MinimaxAgent:
    """Depth-limited minimax search."""

    def __init__(self, depth=4, evaluate=no_heuristic, seed=None):
        self.depth = depth                # how many moves ahead to look
        self.evaluate = evaluate          # scores positions at the depth limit
        self.rng = random.Random(seed)    # breaks ties between equally good moves
        self.name = f"minimax-d{depth}"
        self.nodes = 0                    # positions looked at (for experiments)