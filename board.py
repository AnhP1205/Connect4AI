"""Connect Four game engine. Row 0 is the bottom row."""

ROWS = 6
COLS = 7
EMPTY = 0
P1 = 1
P2 = 2

def other(player):
    """Return the opponent of player (1 -> 2, 2 -> 1)."""
    if player == P1:
        return P2
    else:
        return P1