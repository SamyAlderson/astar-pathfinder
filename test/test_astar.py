"""Tests for the A* implementation."""

import unittest
from collections import deque

import numpy as np

from src.astar import HEURISTICS, NoPathError, astar_search, reconstruct_path
from src.grid import Grid, euclidean, manhattan
from src.main import GOAL, START, render, run_demo


def bfs_distance(grid, start, goal, diagonal=False):
    """Reference distance for unit-cost grids, used to check optimality."""
    queue = deque([(tuple(start), 0)])
    seen = {tuple(start)}
    while queue:
        cell, steps = queue.popleft()
        if cell == tuple(goal):
            return steps
        for neighbour in grid.neighbors(cell, diagonal=diagonal):
            if neighbour not in seen:
                seen.add(neighbour)
                queue.append((neighbour, steps + 1))
    return None


class GridTestCase(unittest.TestCase):
    def grid(self, *rows):
        return Grid.from_ascii(rows)

    def assertValidPath(self, grid, path, start, goal, diagonal=False):
        """A path is valid when it is contiguous, walkable and hits the goal."""
        self.assertEqual(tuple(path[0]), tuple(start))
        self.assertEqual(tuple(path[-1]), tuple(goal))
        for cell in path:
            self.assertTrue(grid.walkable(cell), f"{cell} is not walkable")
        for previous, current in zip(path, path[1:]):
            self.assertIn(
                tuple(current),
                grid.neighbors(previous, diagonal=diagonal),
                f"{previous} -> {current} is not a legal move",
            )


class TestPathfinding(GridTestCase):
    def test_start_equals_goal_returns_single_cell(self):
        grid = self.grid("...", "...")
        self.assertEqual(astar_search(grid, (1, 1), (1, 1)), [(1, 1)])

    def test_straight_corridor(self):
        grid = self.grid(".......")
        path = astar_search(grid, (0, 0), (0, 6))
        self.assertEqual(path, [(0, col) for col in range(7)])

    def test_detour_around_wall_is_optimal(self):
        grid = self.grid("..#..", "..#..", ".....")
        path = astar_search(grid, (0, 0), (0, 4))
        self.assertValidPath(grid, path, (0, 0), (0, 4))
        self.assertEqual(len(path) - 1, bfs_distance(grid, (0, 0), (0, 4)))

    def test_goal_walled_in_raises(self):
        grid = self.grid(".....", ".###.", ".#.#.", ".###.", ".....")
        with self.assertRaises(NoPathError):
            astar_search(grid, (0, 0), (2, 2))

    def test_no_path_error_is_a_value_error(self):
        grid = self.grid(".#.", ".#.", ".#.")
        with self.assertRaises(NoPathError):
            astar_search(grid, (0, 0), (0, 2))
        self.assertTrue(issubclass(NoPathError, ValueError))

    def test_blocked_start_raises(self):
        grid = self.grid("#..", "...")
        with self.assertRaises(ValueError) as raised:
            astar_search(grid, (0, 0), (1, 2))
        self.assertIn("blocked", str(raised.exception))

    def test_blocked_goal_raises(self):
        grid = self.grid("..#", "...")
        with self.assertRaises(ValueError) as raised:
            astar_search(grid, (0, 0), (0, 2))
        self.assertIn("blocked", str(raised.exception))

    def test_out_of_bounds_start_raises(self):
        grid = self.grid("...", "...")
        with self.assertRaises(ValueError) as raised:
            astar_search(grid, (-1, 0), (1, 1))
        self.assertIn("outside", str(raised.exception))

    def test_goal_out_of_bounds_raises(self):
        grid = self.grid("...", "...")
        with self.assertRaises(ValueError):
            astar_search(grid, (0, 0), (2, 0))

    def test_diagonal_corner_to_corner(self):
        grid = self.grid(*(5 * ["....."]))
        path = astar_search(grid, (0, 0), (4, 4), diagonal=True)
        self.assertEqual(path, [(step, step) for step in range(5)])
        self.assertEqual(len(path) - 1, 4)

    def test_diagonal_does_not_squeeze_between_walls(self):
        grid = self.grid(".#", "#.")
        with self.assertRaises(NoPathError):
            astar_search(grid, (0, 0), (1, 1), diagonal=True)

    def test_diagonal_path_matches_breadth_first_distance(self):
        grid = self.grid("..#..", "..#..", ".....")
        path = astar_search(grid, (0, 0), (0, 4), diagonal=True)
        self.assertValidPath(grid, path, (0, 0), (0, 4), diagonal=True)
        self.assertEqual(len(path) - 1, bfs_distance(grid, (0, 0), (0, 4), True))

    def test_expensive_shortcut_is_dropped_for_a_cheap_detour(self):
        grid = Grid([[1, 9, 1], [1, 1, 1]])
        path = astar_search(grid, (0, 0), (0, 2))
        self.assertValidPath(grid, path, (0, 0), (0, 2))
        self.assertEqual(path, [(0, 0), (1, 0), (1, 1), (1, 2), (0, 2)])

    def test_unknown_heuristic_raises(self):
        grid = self.grid("...")
        with self.assertRaises(ValueError) as raised:
            astar_search(grid, (0, 0), (0, 2), heuristic="chebyshev")
        self.assertIn("unknown heuristic", str(raised.exception))

    def test_zero_heuristic_still_finds_the_goal(self):
        grid = self.grid("..#..", "..#..", ".....")
        path = astar_search(grid, (0, 0), (0, 4), heuristic="zero")
        self.assertValidPath(grid, path, (0, 0), (0, 4))
        self.assertEqual(len(path) - 1, 8)

    def test_custom_callable_heuristic(self):
        grid = self.grid("....")
        path = astar_search(grid, (0, 0), (0, 3), heuristic=lambda a, b: 0.0)
        self.assertEqual(path, [(0, col) for col in range(4)])

    def test_grid_must_be_a_grid_instance(self):
        with self.assertRaises(TypeError):
            astar_search([["."]], (0, 0), (0, 0))


class TestGrid(unittest.TestCase):
    def test_from_ascii_shape_and_walkability(self):
        grid = Grid.from_ascii(["..#", "..."])
        self.assertEqual(grid.shape, (2, 3))
        self.assertTrue(grid.walkable((0, 0)))
        self.assertFalse(grid.walkable((0, 2)))
        self.assertEqual(grid.cost((1, 1)), 1.0)
        self.assertEqual(grid.cost((0, 2)), float("inf"))

    def test_from_ascii_rejects_ragged_rows(self):
        with self.assertRaises(ValueError):
            Grid.from_ascii(["..", "..."])

    def test_from_ascii_rejects_empty_input(self):
        with self.assertRaises(ValueError):
            Grid.from_ascii([])

    def test_from_ascii_rejects_multi_character_wall(self):
        with self.assertRaises(ValueError):
            Grid.from_ascii(["..."], wall="##")

    def test_costs_must_be_two_dimensional(self):
        with self.assertRaises(ValueError):
            Grid([1, 2, 3])

    def test_costs_must_be_positive(self):
        with self.assertRaises(ValueError):
            Grid([[1, 0], [1, 1]])

    def test_cost_matrix_is_read_only(self):
        grid = Grid([[1, 1], [1, 1]])
        with self.assertRaises(ValueError):
            grid.costs[0, 0] = 5

    def test_neighbours_of_a_corner(self):
        grid = Grid.from_ascii(["...", "...", "..."])
        self.assertEqual(grid.neighbors((0, 0)), [(1, 0), (0, 1)])

    def test_in_bounds_and_cost_outside(self):
        grid = Grid.from_ascii(["..."])
        self.assertFalse(grid.in_bounds((1, 0)))
        self.assertEqual(grid.cost((5, 5)), float("inf"))

    def test_cells_must_be_integers(self):
        grid = Grid.from_ascii(["..."])
        with self.assertRaises(TypeError):
            grid.walkable((0.5, 0))
        with self.assertRaises(TypeError):
            grid.walkable("ab")


class TestHeuristics(unittest.TestCase):
    def test_manhattan(self):
        self.assertEqual(manhattan((0, 0), (3, 4)), 7.0)

    def test_euclidean(self):
        self.assertEqual(euclidean((0, 0), (3, 4)), 5.0)

    def test_registry_keys(self):
        self.assertEqual(sorted(HEURISTICS), ["euclidean", "manhattan", "zero"])

    def test_reconstruct_path_walks_backwards(self):
        came_from = {(0, 1): (0, 0), (0, 2): (0, 1)}
        self.assertEqual(reconstruct_path(came_from, (0, 2)), [(0, 0), (0, 1), (0, 2)])


class TestDemo(GridTestCase):
    def test_demo_finds_an_optimal_route(self):
        grid, path = run_demo()
        self.assertValidPath(grid, path, START, GOAL)
        self.assertEqual(len(path) - 1, bfs_distance(grid, START, GOAL))

    def test_demo_with_diagonals_is_valid(self):
        grid, path = run_demo(diagonal=True, heuristic="euclidean")
        self.assertValidPath(grid, path, START, GOAL, diagonal=True)

    def test_render_marks_start_goal_and_path(self):
        grid, path = run_demo()
        lines = render(grid, path, START, GOAL)
        self.assertEqual(len(lines), grid.shape[0])
        self.assertEqual(lines[START[0]][START[1]], "S")
        self.assertEqual(lines[GOAL[0]][GOAL[1]], "G")
        self.assertEqual(lines[2].count("#"), 3)

    def test_numpy_grid_is_accepted(self):
        grid = Grid(np.array([[1, 1, 1], [np.inf, 1, np.inf]]))
        path = astar_search(grid, (0, 0), (0, 2))
        self.assertEqual(path, [(0, 0), (0, 1), (0, 2)])


if __name__ == "__main__":
    unittest.main()
