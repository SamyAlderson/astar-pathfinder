"""A* search over a :class:`~src.grid.Grid`."""

import heapq
from itertools import count
from typing import Callable, Dict, List, Optional, Sequence

from .grid import Cell, Grid, euclidean, manhattan

HeuristicFn = Callable[[Sequence[int], Sequence[int]], float]

HEURISTICS: Dict[str, HeuristicFn] = {
    "manhattan": manhattan,
    "euclidean": euclidean,
    "zero": lambda a, b: 0.0,
}


class NoPathError(ValueError):
    """Raised when the goal cannot be reached from the start."""


def _resolve_heuristic(heuristic) -> HeuristicFn:
    if callable(heuristic):
        return heuristic
    try:
        return HEURISTICS[heuristic]
    except KeyError:
        known = ", ".join(sorted(HEURISTICS))
        raise ValueError(
            f"unknown heuristic {heuristic!r}, use one of: {known}"
        ) from None


def reconstruct_path(came_from: Dict[Cell, Cell], current: Cell) -> List[Cell]:
    """Walk ``came_from`` backwards and return the path from start to ``current``."""
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path


def astar_search(
    grid: Grid,
    start: Sequence[int],
    goal: Sequence[int],
    diagonal: bool = False,
    heuristic: Optional[object] = "manhattan",
) -> List[Cell]:
    """Return the cheapest path from ``start`` to ``goal``.

    ``f`` scores are ordered by ``g`` plus the heuristic, and ties are broken by
    insertion order so that a given grid always yields the same path.

    Raises :class:`NoPathError` when the goal is unreachable, and ``ValueError``
    when the start or the goal itself is blocked or outside the grid.
    """
    if not isinstance(grid, Grid):
        raise TypeError(f"grid must be a Grid instance, got {type(grid).__name__}")
    for label, cell in (("start", start), ("goal", goal)):
        if not grid.in_bounds(cell):
            raise ValueError(f"{label} {tuple(cell)} is outside the grid {grid.shape}")
        if not grid.walkable(cell):
            raise ValueError(f"{label} {tuple(cell)} is blocked")

    start_cell: Cell = (int(start[0]), int(start[1]))
    goal_cell: Cell = (int(goal[0]), int(goal[1]))
    if start_cell == goal_cell:
        return [start_cell]

    distance = _resolve_heuristic(heuristic)

    tie_break = count()
    open_set = [(distance(start_cell, goal_cell), next(tie_break), 0.0, start_cell)]
    best_cost: Dict[Cell, float] = {start_cell: 0.0}
    came_from: Dict[Cell, Cell] = {}

    while open_set:
        _, _, queued_cost, node = heapq.heappop(open_set)
        if queued_cost > best_cost.get(node, float("inf")):
            continue  # stale entry, a cheaper route to this node was found
        if node == goal_cell:
            return reconstruct_path(came_from, node)

        for neighbour in grid.neighbors(node, diagonal=diagonal):
            tentative = queued_cost + grid.cost(neighbour)
            if tentative < best_cost.get(neighbour, float("inf")):
                best_cost[neighbour] = tentative
                came_from[neighbour] = node
                priority = tentative + distance(neighbour, goal_cell)
                heapq.heappush(
                    open_set, (priority, next(tie_break), tentative, neighbour)
                )

    raise NoPathError(
        f"no path from {start_cell} to {goal_cell} "
        f"({'diagonal' if diagonal else 'cardinal'} moves)"
    )
