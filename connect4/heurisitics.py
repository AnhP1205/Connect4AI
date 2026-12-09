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
TWO_SCORE = 2        # 2 discs + 2 empty cells, no opponegit add tests/test_heuristics.pynt disc
CENTER_SCORE = 3     # per disc in the center column
CENTER_COL = COLS // 2


def no_heuristic(board, player):
    """H1: every unfinished position scores 0 (search only sees wins and losses)."""
    return 0

def h2(board, player):
    """H2: open 3s and 2s plus a center-column bonus, mine minus the opponent's."""
    opp = other(player)
    grid = board.grid
    score = 0
    for window in WINDOWS:
        mine = theirs = 0
        for r, c in window:
            cell = grid[r][c]
            if cell == player:
                mine += 1
            elif cell == opp:
                theirs += 1
        if theirs == 0:                 # only I can still use this window
            if mine == 3:
                score += THREE_SCORE
            elif mine == 2:
                score += TWO_SCORE
        elif mine == 0:                 # only the opponent can still use it
            if theirs == 3:
                score -= THREE_SCORE
            elif theirs == 2:
                score -= TWO_SCORE
    for r in range(ROWS):               # center column bonus
        if grid[r][CENTER_COL] == player:
            score += CENTER_SCORE
        elif grid[r][CENTER_COL] == opp:
            score -= CENTER_SCORE
    return score