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


class Board:
    def __init__(self):
        self.grid = [[EMPTY] * COLS for _ in range(ROWS)]   # grid[row][col], row 0 = bottom
        self.heights = [0] * COLS                           # discs in each column
        self.moves = []                                     # columns played, for undo
        self.current = P1                                   # player 1 moves first


    def legal_moves(self):
        """Columns that are not full."""
        moves = []
        for c in range(COLS):
            if self.heights[c] < ROWS:
                moves.append(c)
        return moves

    def play(self, col):
        """Drop the current player's disc into col, then switch turns."""
        if col not in self.legal_moves():
            raise ValueError(f"Illegal move: column {col}")
        row = self.heights[col]
        self.grid[row][col] = self.current
        self.heights[col] += 1
        self.moves.append(col)
        self.current = other(self.current)

    def undo(self):
        """Take back the last move."""
        col = self.moves.pop()               # 1. which column was played last (and remove it from history)
        self.heights[col] -= 1               # 2. column holds one fewer disc
        self.grid[self.heights[col]][col] = EMPTY   # 3. that height is now exactly the row to clear
        self.current = other(self.current)   # 4. give the turn back
    
    def __str__(self):
        """Print the board with the top row first."""
        symbols = {EMPTY: ".", P1: "X", P2: "O"}
        lines = []
        for r in range(ROWS - 1, -1, -1):            # 5, 4, 3, 2, 1, 0 → top row first
            row_text = " ".join(symbols[self.grid[r][c]] for c in range(COLS))
            lines.append(row_text)
        lines.append(" ".join(str(c) for c in range(COLS)))   # column numbers at the bottom
        return "\n".join(lines)

    def is_full(self):
        """True if all 42 cells are filled."""
        return len(self.moves) == ROWS * COLS
        

    def last_move_wins(self):
        """True if the most recent move made four in a row."""
        if not self.moves:                     # no moves yet → no win
            return False
        col = self.moves[-1]                   # column of the last move
        row = self.heights[col] - 1            # the disc sits just below the current height
        player = self.grid[row][col]           # who played it

        for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
            count = 1                          # the new disc itself
            for sign in (1, -1):               # walk forward, then backward
                r = row + sign * dr
                c = col + sign * dc
                while 0 <= r < ROWS and 0 <= c < COLS and self.grid[r][c] == player:
                    count += 1
                    r += sign * dr
                    c += sign * dc
            if count >= 4:
                return True
        return False

    def winner(self):
        """1 or 2 if that player won, 0 for a draw, None if the game isn't over."""
        if self.last_move_wins():
            return other(self.current)         # the player who just moved
        if self.is_full():
            return 0
        return None