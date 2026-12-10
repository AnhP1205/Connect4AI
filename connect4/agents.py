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

# Center-first column order: 3, 2, 4, 1, 5, 0, 6
CENTER_ORDER = [3, 2, 4, 1, 5, 0, 6]


def no_heuristic(board, player):
    """H1 for now: every unfinished position scores 0."""
    return 0

class MinimaxAgent:
    """Depth-limited minimax search."""

    def __init__(self, depth=4, evaluate=no_heuristic, alphabeta=False, ordering=False, seed=None, label="h1"):
        self.depth = depth
        self.evaluate = evaluate
        self.alphabeta = alphabeta        # True = prune with alpha-beta
        self.ordering = ordering          # True = try center columns first
        self.rng = random.Random(seed)
        algo = "ab" if alphabeta else "minimax"
        order = "+ord" if ordering else ""
        self.name = f"{algo}{order}-d{depth}-{label}"
        self.nodes = 0

    def _moves(self, board):
        """Legal moves, center-first if ordering is on."""
        moves = board.legal_moves()
        if self.ordering:
            return [c for c in CENTER_ORDER if c in moves]
        return moves


    def _minimax(self, board, depth, maximizing, alpha=-float("inf"), beta=float("inf")):
        """Score of this position for self.me, looking `depth` moves ahead."""
        self.nodes += 1
        result = board.winner()
        if result == self.me:
            return WIN_SCORE + depth
        if result is not None and result != 0:
            return -(WIN_SCORE + depth)
        if result == 0:
            return 0
        if depth == 0:
            return self.evaluate(board, self.me)

        if maximizing:
            best = -float("inf")
            for col in self._moves(board):
                board.play(col)
                best = max(best, self._minimax(board, depth - 1, False, alpha, beta))
                board.undo()
                if self.alphabeta:
                    alpha = max(alpha, best)      # I'm guaranteed at least this
                    if alpha >= beta:
                        break                     # opponent will never let me get here
        else:
            best = float("inf")
            for col in self._moves(board):
                board.play(col)
                best = min(best, self._minimax(board, depth - 1, True, alpha, beta))
                board.undo()
                if self.alphabeta:
                    beta = min(beta, best)        # opponent can hold me to at most this
                    if alpha >= beta:
                        break                     # I'd never choose this branch
        return best

    
    def choose(self, board):
        self.me = board.current
        self.nodes = 0
        best_score = -float("inf")
        best_moves = []
        alpha = -float("inf")
        for col in self._moves(board):
            board.play(col)
            score = self._minimax(board, self.depth - 1, False, alpha - 1, float("inf"))   # alpha - 1: ties get an exact score
            board.undo()
            if score > best_score:
                best_score, best_moves = score, [col]
            elif score == best_score:
                best_moves.append(col)
            if self.alphabeta:
                alpha = max(alpha, best_score)
        self.last_score = best_score          # saved so tests can compare the two versions
        return self.rng.choice(best_moves)

class ExpectimaxAgent:

    def __init__(self, depth=4, evaluate=no_heuristic, ordering=False, seed=None, label="h1"):
        self.depth = depth
        self.evaluate = evaluate
        self.ordering = ordering
        self.rng = random.Random(seed)
        order = "+ord" if ordering else ""
        self.name = f"expectimax{order}-d{depth}-{label}"
        self.nodes = 0

    def _moves(self, board):
        moves = board.legal_moves()
        if self.ordering:
            return [c for c in CENTER_ORDER if c in moves]
        return moves

    def _expectimax(self, board, depth, my_turn):
        """Expected score of this position for self.me, looking `depth` moves ahead."""
        self.nodes += 1
        result = board.winner()
        if result == self.me:
            return WIN_SCORE + depth
        if result is not None and result != 0:
            return -(WIN_SCORE + depth)
        if result == 0:
            return 0
        if depth == 0:
            return self.evaluate(board, self.me)

        values = []
        for col in self._moves(board):
            board.play(col)
            values.append(self._expectimax(board, depth - 1, not my_turn))
            board.undo()
        if my_turn:
            return max(values)                    # I pick my best move
        return sum(values) / len(values)          # opponent moves at random: average

    def choose(self, board):
        self.me = board.current
        self.nodes = 0
        best_score = -float("inf")
        best_moves = []
        for col in self._moves(board):
            board.play(col)
            score = self._expectimax(board, self.depth - 1, False)
            board.undo()
            if score > best_score:
                best_score, best_moves = score, [col]
            elif score == best_score:
                best_moves.append(col)
        self.last_score = best_score
        return self.rng.choice(best_moves)
