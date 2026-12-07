"""Run a small A* demo on an ASCII maze."""

import argparse
from typing import List, Sequence

from .astar import HEURISTICS, NoPathError, astar_search
from .grid import Grid

DEMO_ASCII = [
    "...........",
    "...........",
    "....###....",
    "....###....",
    "...........",
    "...........",
]

START = (0, 0)
GOAL = (5, 10)


def render(grid: Grid, path: Sequence[Sequence[int]], start, goal) -> List[str]:
    """Draw the grid with the path, marked as ``*``, laid over it."""
    rows = []
    height, width = grid.shape
    on_path = {(int(row), int(col)) for row, col in path}
    for row in range(height):
        line = []
        for col in range(width):
            if (row, col) == tuple(start):
                line.append("S")
            elif (row, col) == tuple(goal):
                line.append("G")
            elif (row, col) in on_path:
                line.append("*")
            elif not grid.walkable((row, col)):
                line.append("#")
            else:
                line.append(".")
        rows.append("".join(line))
    return rows


def run_demo(diagonal: bool = False, heuristic: str = "manhattan"):
    """Return the demo grid and the path the search found on it."""
    grid = Grid.from_ascii(DEMO_ASCII)
    path = astar_search(grid, START, GOAL, diagonal=diagonal, heuristic=heuristic)
    return grid, path


def main(argv: Sequence[str] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--diagonal",
        action="store_true",
        help="also allow 8-connected moves (no corner cutting)",
    )
    parser.add_argument(
        "--heuristic",
        choices=sorted(HEURISTICS),
        default="manhattan",
        help="distance estimate used to order the frontier",
    )
    args = parser.parse_args(argv)

    try:
        grid, path = run_demo(diagonal=args.diagonal, heuristic=args.heuristic)
    except NoPathError as error:
        print(f"no route: {error}")
        return 1

    print("\n".join(render(grid, path, START, GOAL)))
    steps = len(path) - 1
    cost = sum(grid.cost(cell) for cell in path[1:])
    print(
        f"\n{steps} steps, {cost:g} cost ({args.heuristic}, "
        f"{'8' if args.diagonal else '4'}-connected)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
