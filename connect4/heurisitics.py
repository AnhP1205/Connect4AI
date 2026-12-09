from .board import ROWS, COLS, EMPTY, other

# Every possible group of 4 cells in a line (horizontal, vertical, both diagonals).
WINDOWS = []
for r in range(ROWS):
    for c in range(COLS):
        for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
            end_r, end_c = r + 3 * dr, c + 3 * dc
            if 0 <= end_r < ROWS and 0 <= end_c < COLS:
                WINDOWS.append([(r + i * dr, c + i * dc) for i in range(4)])

THREE_SCORE = 5      # 3 discs + 1 empty cell, no opponent disc: one move from winning
TWO_SCORE = 2        # 2 discs + 2 empty cells, no opponent disc
CENTER_SCORE = 3     # per disc in the center column
CENTER_COL = COLS // 2


def no_heuristic(board, player):
    """H1: every unfinished position scores 0 (search only sees wins and losses)."""
    return 0


