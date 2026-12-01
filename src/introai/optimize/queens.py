"""Local search on n queens, for the experiments of lesson 4.1 (reference only).

One queen stands in each column; a board is the list of their rows. ``h`` is the
number of pairs of queens that attack each other (same row or same diagonal), so a
solution has h = 0. These functions count attacks directly, which is much faster
than the general CSP of lessons 3.4–3.6 (1000 queens give half a million pairs).
"""

from __future__ import annotations

import random


def attacking_pairs(rows: list[int]) -> int:
    """How many pairs of queens attack each other."""
    n = len(rows)
    return sum(
        1
        for a in range(n)
        for b in range(a + 1, n)
        if rows[a] == rows[b] or abs(rows[a] - rows[b]) == b - a
    )


def hill_climbing_queens(rng: random.Random, n: int = 8, sideways: int = 0) -> tuple[bool, int]:
    """Steepest descent on h from a random board (AIMA §4.1.1).

    A move puts one queen elsewhere in its column; ties between the best moves are
    broken at random. With ``sideways`` > 0, up to that many moves in a row may keep
    h the same. Returns (solved, number of moves made).
    """
    rows = [rng.randrange(n) for _ in range(n)]
    h = attacking_pairs(rows)
    steps = flat = 0
    while h > 0:
        best, moves = None, []
        for col in range(n):
            for row in range(n):
                if row == rows[col]:
                    continue
                candidate = rows[:]
                candidate[col] = row
                value = attacking_pairs(candidate)
                if best is None or value < best:
                    best, moves = value, [candidate]
                elif value == best:
                    moves.append(candidate)
        if best > h or (best == h and flat >= sideways):
            return False, steps
        flat = flat + 1 if best == h else 0
        rows, h = rng.choice(moves), best
        steps += 1
    return True, steps


def min_conflicts_queens(n: int, rng: random.Random, max_steps: int = 100_000) -> int | None:
    """Min-conflicts (AIMA Fig. 6.8) on n queens; the number of steps, or None.

    Each step picks a random conflicted queen and moves it to a row with the fewest
    conflicts in its column (ties at random).
    """
    rows = [rng.randrange(n) for _ in range(n)]
    in_row, up, down = [0] * n, [0] * (2 * n), [0] * (2 * n)
    for col, row in enumerate(rows):
        in_row[row] += 1
        up[row + col] += 1
        down[row - col + n] += 1

    def conflicts(col: int, row: int) -> int:
        own = 3 if rows[col] == row else 0
        return in_row[row] + up[row + col] + down[row - col + n] - own

    for step in range(max_steps):
        conflicted = [col for col in range(n) if conflicts(col, rows[col]) > 0]
        if not conflicted:
            return step
        col = rng.choice(conflicted)
        counts = [conflicts(col, row) for row in range(n)]
        fewest = min(counts)
        row = rng.choice([r for r in range(n) if counts[r] == fewest])
        old = rows[col]
        in_row[old] -= 1
        up[old + col] -= 1
        down[old - col + n] -= 1
        rows[col] = row
        in_row[row] += 1
        up[row + col] += 1
        down[row - col + n] += 1
    return None
