"""Tests for the players. Run from the project root with:  python -m pytest"""

from connect4.board import Board
from connect4.agents import RandomAgent, GreedyAgent, MinimaxAgent
from connect4.game import play_game


def board_from(moves):
    b = Board()
    for c in moves:
        b.play(c)
    return b


# X has 0,1,2 on the bottom row and threatens column 3
X_THREATENS = [0, 6, 1, 6, 2]            # O to move: must block at 3
X_CAN_WIN = [0, 6, 1, 6, 2, 5]           # X to move: wins at 3


def test_random_picks_legal_move():
    b = board_from([0] * 6)              # column 0 is full
    agent = RandomAgent(seed=0)
    for _ in range(50):
        assert agent.choose(b) in b.legal_moves()


def test_greedy_wins():
    assert GreedyAgent(seed=0).choose(board_from(X_CAN_WIN)) == 3


def test_greedy_blocks():
    assert GreedyAgent(seed=0).choose(board_from(X_THREATENS)) == 3


def test_minimax_wins():
    assert MinimaxAgent(depth=2, seed=0).choose(board_from(X_CAN_WIN)) == 3


def test_minimax_blocks():
    assert MinimaxAgent(depth=2, seed=0).choose(board_from(X_THREATENS)) == 3


def test_search_leaves_board_unchanged():
    b = board_from([3, 2, 3])
    before = [row[:] for row in b.grid]
    MinimaxAgent(depth=4).choose(b)
    assert b.grid == before
    assert b.moves == [3, 2, 3]
    assert b.current == 2


def test_minimax_counts_nodes():
    agent = MinimaxAgent(depth=2)
    agent.choose(Board())
    assert agent.nodes == 7 + 7 * 7     # depth 2 from an empty board: 7 replies to each of 7 moves


def test_play_game_returns_result():
    assert play_game(RandomAgent(seed=1), RandomAgent(seed=2)) in (0, 1, 2)


def test_minimax_beats_random():
    wins = sum(play_game(MinimaxAgent(depth=3, seed=g), RandomAgent(seed=g)) == 1 for g in range(10))
    assert wins >= 9


# ---------- alpha-beta ----------

def _random_positions(n, seed=151):
    """Mid-game positions from random openings (games that already ended are skipped)."""
    import random
    rng = random.Random(seed)
    positions = []
    while len(positions) < n:
        b = Board()
        for _ in range(rng.randint(4, 12)):
            b.play(rng.choice(b.legal_moves()))
            if b.winner() is not None:
                break
        if b.winner() is None:
            positions.append(b)
    return positions


def _true_score(board, col, depth):
    """Exact minimax score of playing `col`, found with plain minimax."""
    m = MinimaxAgent(depth=depth, alphabeta=False)
    m.me = board.current
    board.play(col)
    score = m._minimax(board, depth - 1, False)
    board.undo()
    return score


def test_alphabeta_same_score_as_minimax():
    for b in _random_positions(20):
        mm = MinimaxAgent(depth=4, alphabeta=False, seed=0)
        ab = MinimaxAgent(depth=4, alphabeta=True, seed=0)
        mm.choose(b)
        ab.choose(b)
        assert ab.last_score == mm.last_score


def test_alphabeta_picks_an_optimal_move():
    for i, b in enumerate(_random_positions(20)):
        best = MinimaxAgent(depth=4, alphabeta=False, seed=0)
        best.choose(b)
        col = MinimaxAgent(depth=4, alphabeta=True, seed=i).choose(b)
        assert _true_score(b, col, 4) == best.last_score


def test_alphabeta_expands_fewer_nodes():
    mm = MinimaxAgent(depth=4, alphabeta=False, seed=0)
    ab = MinimaxAgent(depth=4, alphabeta=True, seed=0)
    b = board_from([3, 3, 2, 4])
    mm.choose(b)
    ab.choose(b)
    assert ab.nodes < mm.nodes
