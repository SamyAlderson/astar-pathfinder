# astar-pathfinder

A* pathfinding on cost grids, backed by NumPy.

`astar_search` returns the cheapest list of cells between two points, on a grid
where every cell carries a positive traversal cost and walls are stored as
`inf`. Diagonal moves are optional and refuse to squeeze through the junction
of two walls.

## Install

```bash
pip install -r requirements.txt
```

The package itself is importable straight from the repository root; there is no
build step and nothing to publish.

## Command line demo

```bash
python -m src.main
```

```
S..........
*..........
*...###....
*...###....
*..........
**********G

15 steps, 15 cost (manhattan, 4-connected)
```

The same maze with eight neighbours, where the path slips diagonally along the
opening:

```bash
python -m src.main --diagonal --heuristic euclidean
```

```
S..........
.*.........
..*.###....
...*###....
...*.......
....******G

11 steps, 11 cost (euclidean, 8-connected)
```

`--heuristic` accepts `manhattan`, `euclidean` and `zero`; `zero` degrades the
search to Dijkstra, which is useful when you want to compare path costs.

## Library

```python
from src import Grid, NoPathError, astar_search

grid = Grid.from_ascii(
    [
        "..........",
        "..###.....",
        "..........",
    ]
)

path = astar_search(grid, start=(0, 0), goal=(2, 9))
print(path)
```

`astar_search` raises `NoPathError` (a `ValueError`) when the goal is
unreachable, and `ValueError` when the start or the goal is blocked or outside
the grid.

### Grids and costs

`Grid` takes any 2-D iterable, so a NumPy array works directly:

```python
from src import Grid

grid = Grid([[1, 1, 1], [float("inf"), 1, 1]])
grid.cost((0, 0))  # 1.0
grid.cost((1, 0))  # inf
```

Cells must be strictly positive, or `inf` for a wall. `Grid.from_ascii` turns
`#` into walls and every other character into a cost-one floor; a custom `wall`
character and a different `floor_cost` are accepted.

Costs are added per visited cell, so a cell costing `3` is three times as
expensive to cross as a cell costing `1`.

### Diagonal moves

`astar_search(..., diagonal=True)` allows the eight neighbours. A corner move is
rejected unless both orthogonal cells between the two positions are walkable,
which keeps paths from passing through the corner of a wall:

```python
grid = Grid.from_ascii([".#", "#."])
astar_search(grid, (0, 0), (1, 1), diagonal=True)  # raises NoPathError
```

Even with diagonals, costs stay counted per cell rather than per geometric
length. That keeps the arithmetic simple and matches grid movement.

## Tests

```bash
python -m pytest -q
```

The suite checks that paths are contiguous and walkable, that blocked and
out-of-bounds endpoints are rejected, and that the cost found by A* matches a
breadth-first reference on unit-cost grids. Diagonal moves are checked for both
the five-cell corner-to-corner route and the no-corner-cutting rule.

Two behaviours are worth knowing:

- the heuristic must be admissible. `manhattan` is safe for four-connected
  moves and `euclidean` for eight-connected moves. A heuristic that overestimates
  can return a suboptimal path.
- when several routes cost the same, the first one inserted into the frontier
  wins, so results are deterministic for a given grid.

## Licence

MIT. See [LICENSE](LICENSE).
