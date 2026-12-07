"""Grid container and distance heuristics used by the A* search."""

from typing import Iterable, List, Sequence, Tuple

import numpy as np

Cell = Tuple[int, int]

BLOCKED = float("inf")

CARDINAL_STEPS: Tuple[Cell, ...] = ((1, 0), (-1, 0), (0, 1), (0, -1))

DIAGONAL_STEPS: Tuple[Cell, ...] = (
    (1, 0),
    (-1, 0),
    (0, 1),
    (0, -1),
    (1, 1),
    (1, -1),
    (-1, 1),
    (-1, -1),
)


def manhattan(a: Sequence[int], b: Sequence[int]) -> float:
    """L1 distance, admissible for 4-connected grids with unit costs."""
    return float(abs(a[0] - b[0]) + abs(a[1] - b[1]))


def euclidean(a: Sequence[int], b: Sequence[int]) -> float:
    """L2 distance, admissible for 8-connected grids with unit costs."""
    return float(np.hypot(a[0] - b[0], a[1] - b[1]))


def _check_cell(cell: Sequence[int]) -> Cell:
    if isinstance(cell, (str, bytes)):
        raise TypeError(f"a cell must be a pair of ints, got {cell!r}")
    try:
        row, col = cell
    except (TypeError, ValueError):
        raise TypeError(f"a cell must be a pair of ints, got {cell!r}") from None
    for coordinate in (row, col):
        if isinstance(coordinate, bool) or not isinstance(
            coordinate, (int, np.integer)
        ):
            raise TypeError(f"cell coordinates must be ints, got {cell!r}")
    return int(row), int(col)


class Grid:
    """A 2-D cost grid.

    Every cell holds a positive traversal cost. Blocked cells are stored as
    ``inf`` so that adding costs can never quietly route through a wall.
    """

    def __init__(self, costs: Iterable[Iterable[float]]) -> None:
        array = np.array(costs, dtype=float)
        if array.ndim != 2:
            raise ValueError(
                f"costs must be a 2-D array, got {array.ndim} dimension(s)"
            )
        if array.size == 0:
            raise ValueError("costs must not be empty")
        if not np.all((array > 0.0) | np.isinf(array)):
            raise ValueError("traversal costs must be strictly positive or inf")
        self._costs = array

    @classmethod
    def from_ascii(
        cls, rows: Iterable[str], wall: str = "#", floor_cost: float = 1.0
    ) -> "Grid":
        """Build a grid from ASCII art, one row of characters per line."""
        lines = [line for line in rows if line.strip()]
        if not lines:
            raise ValueError("ascii grid is empty")
        width = len(lines[0])
        if any(len(line) != width for line in lines):
            raise ValueError("all ascii rows must share the same width")
        if len(wall) != 1:
            raise ValueError("wall must be a single character")
        costs = [
            [BLOCKED if char == wall else floor_cost for char in line] for line in lines
        ]
        return cls(costs)

    @property
    def shape(self) -> Tuple[int, int]:
        return self._costs.shape

    @property
    def costs(self) -> np.ndarray:
        """Read-only view of the underlying cost matrix."""
        view = self._costs.view()
        view.flags.writeable = False
        return view

    def in_bounds(self, cell: Sequence[int]) -> bool:
        row, col = _check_cell(cell)
        height, width = self._costs.shape
        return 0 <= row < height and 0 <= col < width

    def walkable(self, cell: Sequence[int]) -> bool:
        row, col = _check_cell(cell)
        if not self.in_bounds((row, col)):
            return False
        return bool(np.isfinite(self._costs[row, col]))

    def cost(self, cell: Sequence[int]) -> float:
        """Traversal cost of a cell; ``inf`` for blocked or out-of-bounds cells."""
        row, col = _check_cell(cell)
        if not self.in_bounds((row, col)):
            return BLOCKED
        return float(self._costs[row, col])

    def neighbors(self, cell: Sequence[int], diagonal: bool = False) -> List[Cell]:
        """Walkable neighbours of ``cell``.

        With ``diagonal`` enabled a corner move is only allowed when both
        orthogonal cells it squeezes between are walkable, so the path never
        slips through the junction of two walls.
        """
        row, col = _check_cell(cell)
        steps = DIAGONAL_STEPS if diagonal else CARDINAL_STEPS
        found: List[Cell] = []
        for d_row, d_col in steps:
            candidate = (row + d_row, col + d_col)
            if not self.walkable(candidate):
                continue
            if d_row and d_col:
                if not (
                    self.walkable((row + d_row, col))
                    and self.walkable((row, col + d_col))
                ):
                    continue
            found.append(candidate)
        return found

    def __repr__(self) -> str:
        height, width = self._costs.shape
        return f"Grid({height}x{width})"
