"""6x6 mini sudoku: date-seeded generator and unique-solution checker.

Boxes are 2 rows x 3 columns. The grid is a flat list of 36 cells, 0 = empty.
"""

import datetime as dt
import random

N = 6
BOX_R, BOX_C = 2, 3
TARGET_CLUES = 12  # standard difficulty


def _peers(idx):
    r, c = divmod(idx, N)
    br, bc = r - r % BOX_R, c - c % BOX_C
    ps = {r * N + i for i in range(N)} | {i * N + c for i in range(N)}
    ps |= {(br + i) * N + bc + j for i in range(BOX_R) for j in range(BOX_C)}
    ps.discard(idx)
    return tuple(ps)


PEERS = tuple(_peers(i) for i in range(N * N))


def _candidates(grid, idx):
    used = {grid[p] for p in PEERS[idx]}
    return [d for d in range(1, N + 1) if d not in used]


def _fill(grid, rng):
    try:
        idx = grid.index(0)
    except ValueError:
        return True
    cands = _candidates(grid, idx)
    rng.shuffle(cands)
    for d in cands:
        grid[idx] = d
        if _fill(grid, rng):
            return True
    grid[idx] = 0
    return False


def count_solutions(grid, limit=2):
    """Number of solutions (stops once `limit` is reached)."""
    grid = list(grid)
    best, best_cands = None, None
    for i, v in enumerate(grid):
        if v == 0:
            cands = _candidates(grid, i)
            if best is None or len(cands) < len(best_cands):
                best, best_cands = i, cands
                if len(cands) <= 1:
                    break
    if best is None:
        return 1
    total = 0
    for d in best_cands:
        grid[best] = d
        total += count_solutions(grid, limit - total)
        if total >= limit:
            break
    return total


def generate(date: dt.date):
    """(puzzle, solution) for the given day. The same date always gives the same result."""
    rng = random.Random(f"sudoku6-{date.isoformat()}")
    solution = [0] * (N * N)
    _fill(solution, rng)

    puzzle = list(solution)
    order = list(range(N * N))
    rng.shuffle(order)
    clues = N * N
    for idx in order:
        if clues <= TARGET_CLUES:
            break
        saved = puzzle[idx]
        puzzle[idx] = 0
        if count_solutions(puzzle) == 1:
            clues -= 1
        else:
            puzzle[idx] = saved
    return puzzle, solution
