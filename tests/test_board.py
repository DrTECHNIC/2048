"""Проверки общего движка и совместимости матричного интерфейса."""

import random
import unittest
from itertools import product
from unittest.mock import patch

from core.base import BaseGame2048
from core.board import (DIRECTIONS, empty_grid, empty_cells, flatten, to_grid,
                        move_board, has_moves)
from solvers.base import SolverBase2048


def reference_line(line):
    pending = [tile for tile in line if tile]
    merged = []
    score = 0
    while pending:
        tile = pending.pop(0)
        if pending and pending[0] == tile:
            tile += pending.pop(0)
            score += tile
        merged.append(tile)
    return merged + [0] * (4 - len(merged)), score


def reference_move(grid, direction):
    vertical = direction in ("up", "down")
    reverse = direction in ("right", "down")
    rows = [list(row) for row in (zip(*grid) if vertical else grid)]
    output = []
    score = 0
    for row in rows:
        merged, gained = reference_line(row[::-1] if reverse else row)
        output.append(merged[::-1] if reverse else merged)
        score += gained
    return ([list(row) for row in zip(*output)] if vertical else output), score


class BoardTests(unittest.TestCase):
    def test_conversion_is_independent(self):
        grid = empty_grid()
        grid[0][0] = 2
        self.assertEqual(grid[1][0], 0)
        board = flatten(grid)
        grid[0][0] = 4
        self.assertEqual(board[0], 2)
        converted = to_grid(board)
        converted[0][0] = 8
        self.assertEqual(board[0], 2)
        self.assertIsInstance(board, tuple)

    def test_all_lines_in_four_directions(self):
        for line in product((0, 2, 4, 8, 16), repeat=4):
            for direction in DIRECTIONS:
                grid = [list(line)] + [[0] * 4 for _ in range(3)]
                if direction in ("up", "down"):
                    grid = [list(row) for row in zip(*grid)]
                expected, points = reference_move(grid, direction)
                board = flatten(grid)
                result = move_board(board, direction)
                with self.subTest(line=line, direction=direction):
                    self.assertEqual(result.board, flatten(expected))
                    self.assertEqual(result.score, points)
                    self.assertEqual(result.changed, expected != grid)
                    self.assertEqual(board, flatten(grid))

    def test_random_full_boards(self):
        rng = random.Random(2048)
        for _ in range(300):
            grid = [[rng.choice((0, 2, 4, 8, 16, 32, 64)) for _ in range(4)] for _ in range(4)]
            board = flatten(grid)
            for direction in DIRECTIONS:
                expected, points = reference_move(grid, direction)
                result = move_board(board, direction)
                self.assertEqual((result.board, result.score), (flatten(expected), points))
                self.assertEqual(sum(board), sum(result.board))
            self.assertEqual(has_moves(board), any(move_board(board, d).changed for d in DIRECTIONS))

    def test_terminal_and_empty_boards(self):
        blocked = tuple(2 if (i // 4 + i % 4) % 2 == 0 else 4 for i in range(16))
        self.assertFalse(has_moves(blocked))
        self.assertFalse(has_moves((0,) * 16))
        self.assertTrue(has_moves((2,) + (0,) * 15))
        self.assertTrue(has_moves((2,) * 16))

    def test_invalid_direction_and_shape(self):
        board = (2,) + (0,) * 15
        self.assertEqual(move_board(board, "invalid"), (board, 0, False))
        with self.assertRaises(ValueError):
            flatten([[0] * 4] * 3)
        with self.assertRaises(ValueError):
            to_grid((0,) * 15)
        with self.assertRaises(ValueError):
            move_board((0,) * 15, "left")

    def test_empty_cells_order(self):
        grid = empty_grid()
        grid[0][1] = 2
        self.assertEqual(empty_cells(grid), [(i, j) for i in range(4) for j in range(4)
                                            if (i, j) != (0, 1)])


class CompatibilityTests(unittest.TestCase):
    def test_simulation_matches_game(self):
        grid = [[2, 2, 4, 4], [0, 8, 8, 2], [2, 0, 2, 0], [0, 0, 0, 0]]
        for direction in DIRECTIONS:
            game = BaseGame2048()
            game.grid = [row[:] for row in grid]
            solver = SolverBase2048()
            original = [row[:] for row in grid]
            simulated, score = solver.simulate_move_with_score(grid, direction)
            getattr(game, "move_" + direction)()
            self.assertEqual((game.grid, game.score), (simulated, score))
            self.assertEqual(grid, original)
            self.assertEqual(solver.score, 0)

    def test_only_changed_move_spawns(self):
        game = BaseGame2048()
        game.grid[0] = [2, 2, 0, 0]
        with patch.object(game, "add_random_tile") as spawn:
            self.assertTrue(game.make_move("left"))
            self.assertEqual(game.score, 4)
            self.assertFalse(game.make_move("left"))
            spawn.assert_called_once_with()

    def test_best_move_preserves_evaluation_and_ties(self):
        grid = [[2, 2, 4, 0], [0, 4, 8, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
        solver = SolverBase2048()
        candidates = []
        for direction in DIRECTIONS:
            matrix, _ = reference_move(grid, direction)
            if matrix != grid:
                candidates.append((direction, matrix, solver.evaluate_state(matrix)))
        expected = max(candidates, key=lambda candidate: candidate[2])
        self.assertEqual(solver.calculate_best_move(grid), expected)
        with patch.object(solver, "evaluate_state", return_value=0):
            self.assertEqual(solver.calculate_best_move(grid)[0], candidates[0][0])

    def test_empty_game_not_over_and_blocked_game_over(self):
        game = BaseGame2048()
        self.assertFalse(game.is_game_over())
        game.grid = [[2 if (i + j) % 2 == 0 else 4 for j in range(4)] for i in range(4)]
        self.assertFalse(game.make_move("left"))
        self.assertTrue(game.game_over)


if __name__ == "__main__":
    unittest.main()
