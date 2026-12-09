import random

from connect4.board import Board
from connect4.heuristics import h2, no_heuristic


def test_h1_always_zero():
    assert no_heuristic(Board(), 1) == 0


def test_h2_empty_board_is_zero():
    assert h2(Board(), 1) == 0
    assert h2(Board(), 2) == 0


def test_h2_center_disc_is_good_for_owner():
    b = Board()
    b.play(3)                            # player 1 takes the center
    assert h2(b, 1) > 0
    assert h2(b, 2) < 0


def test_h2_is_symmetric():
    rng = random.Random(0)
    for _ in range(30):
        b = Board()
        for _ in range(rng.randint(4, 14)):
            b.play(rng.choice(b.legal_moves()))
            if b.winner() is not None:
                break
        assert h2(b, 1) == -h2(b, 2)


def test_h2_open_three_beats_open_two():
    two = Board()
    two.grid[0][0] = two.grid[0][1] = 1
    three = Board()
    three.grid[0][0] = three.grid[0][1] = three.grid[0][2] = 1
    assert h2(three, 1) > h2(two, 1)


def test_h2_blocked_window_not_counted():
    b = Board()
    b.grid[0][0] = b.grid[0][1] = b.grid[0][2] = 1
    b.grid[0][3] = 2                     # O blocks the right end
    open_ = Board()
    open_.grid[0][0] = open_.grid[0][1] = open_.grid[0][2] = 1
    assert h2(b, 1) < h2(open_, 1)
