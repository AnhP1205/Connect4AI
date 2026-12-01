"""Tests for the Connect Four board. Run from the project root with:  python -m pytest"""

import pytest

from connect4.board import Board, other


def board_from(moves):
    """Make a board by playing a list of columns in order (player 1 moves first)."""
    b = Board()
    for c in moves:
        b.play(c)
    return b


# ---------- setup, play, undo ----------

def test_other():
    assert other(1) == 2
    assert other(2) == 1


def test_new_board_is_empty():
    b = Board()
    assert b.heights == [0, 0, 0, 0, 0, 0, 0]
    assert b.current == 1
    assert b.legal_moves() == [0, 1, 2, 3, 4, 5, 6]


def test_play_stacks_discs():
    b = board_from([3, 3])
    assert b.grid[0][3] == 1      # player 1's disc on the bottom
    assert b.grid[1][3] == 2      # player 2's disc on top of it
    assert b.heights[3] == 2
    assert b.moves == [3, 3]
    assert b.current == 1         # back to player 1


def test_undo():
    b = board_from([3, 3])
    b.undo()
    assert b.grid[1][3] == 0      # top disc removed
    assert b.grid[0][3] == 1      # bottom disc still there
    assert b.heights[3] == 1
    assert b.current == 2         # player 2's turn again


def test_full_column_not_legal():
    b = board_from([0] * 6)
    assert 0 not in b.legal_moves()


def test_full_column_raises():
    b = board_from([0] * 6)
    with pytest.raises(ValueError):
        b.play(0)


def test_out_of_range_raises():
    with pytest.raises(ValueError):
        Board().play(7)


# ---------- win detection ----------

def test_horizontal_win():
    b = board_from([0, 0, 1, 1, 2, 2, 3])       # X on columns 0-3, bottom row
    assert b.winner() == 1


def test_vertical_win():
    b = board_from([0, 1, 0, 1, 0, 1, 0])       # X stacks 4 in column 0
    assert b.winner() == 1


def test_diagonal_up_win():
    b = board_from([0, 1, 1, 2, 2, 3, 2, 3, 3, 6, 3])   # X: (0,0) (1,1) (2,2) (3,3)
    assert b.winner() == 1


def test_diagonal_down_win():
    b = board_from([3, 2, 2, 1, 0, 1, 1, 0, 0, 6, 0])   # X: (0,3) (1,2) (2,1) (3,0)
    assert b.winner() == 1


def test_player_two_can_win():
    b = board_from([0, 1, 0, 1, 0, 1, 6, 1])    # O stacks 4 in column 1
    assert b.winner() == 2


def test_no_winner_yet():
    b = board_from([0, 1, 2, 4])
    assert b.winner() is None


def test_three_in_a_row_is_not_a_win():
    b = board_from([0, 0, 1, 1, 2])
    assert b.winner() is None


def test_draw():
    # A full board with no four in a row: fill columns in pairs, shifting the pattern
    order = [0, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0,
             2, 3, 2, 3, 2, 3, 3, 2, 3, 2, 3, 2,
             4, 5, 4, 5, 4, 5, 5, 4, 5, 4, 5, 4,
             6, 6, 6, 6, 6, 6]
    b = Board()
    for c in order:
        b.play(c)
        assert b.winner() in (None, 0), f"unexpected win after {b.moves}"
    assert b.is_full()
    assert b.winner() == 0
