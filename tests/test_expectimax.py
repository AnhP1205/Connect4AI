"""Tests for ExpectimaxAgent. Run from the project root with:  python -m pytest"""

from connect4.board import Board
from connect4.agents import ExpectimaxAgent, RandomAgent
from connect4.game import play_game
from connect4.heuristics import h2


def test_name_includes_depth_and_heuristic():
    assert ExpectimaxAgent(depth=3, label="h2").name == "expectimax-d3-h2"


def test_takes_immediate_win():
    b = Board()
    for col in (0, 6, 1, 6, 2, 5):      # player 1 has 0,1,2 on the bottom row
        b.play(col)
    assert b.current == 1
    assert ExpectimaxAgent(depth=2, seed=0).choose(b) == 3


def test_chooses_legal_move():
    b = Board()
    assert ExpectimaxAgent(depth=2, evaluate=h2, seed=0).choose(b) in b.legal_moves()


def test_counts_nodes():
    agent = ExpectimaxAgent(depth=2, seed=0)
    agent.choose(Board())
    assert agent.nodes > 7


def test_beats_random_most_of_the_time():
    wins = 0
    for g in range(10):
        agent = ExpectimaxAgent(depth=3, evaluate=h2, seed=g)
        if g % 2 == 0:
            wins += play_game(agent, RandomAgent(seed=g)) == 1
        else:
            wins += play_game(RandomAgent(seed=g), agent) == 2
    assert wins >= 8
