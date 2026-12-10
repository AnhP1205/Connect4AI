import random

from connect4.board import Board
from connect4.heuristics import CENTER_SCORE, h2
from depth_check import h2_with_center


def test_center_weight_3_is_plain_h2():
    rng = random.Random(1)
    f = h2_with_center(CENTER_SCORE)
    for _ in range(20):
        b = Board()
        for _ in range(rng.randint(2, 12)):
            b.play(rng.choice(b.legal_moves()))
            if b.winner() is not None:
                break
        assert f(b, 1) == h2(b, 1)
        assert f(b, 2) == h2(b, 2)


def test_center_weight_0_ignores_center_column():
    b = Board()
    b.play(3)                              # only a center disc on the board
    assert h2_with_center(0)(b, 1) == h2(b, 1) - CENTER_SCORE
