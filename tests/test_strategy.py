"""Проверки эвристики, ограниченного поиска и режимов появления двоек."""

import unittest
from unittest.mock import patch

from core.board import DIRECTIONS, flatten, move_board, to_grid
from core.heuristics import evaluate_board, monotonicity
from core.strategy import choose_move, choose_spawn
from core.easy import EasyGame2048
from core.hard import HardGame2048
from solvers.base import SolverBase2048
from solvers.fast import PracticeFastGame
from solvers.slow import PracticeSlowGame


BOARD = (2, 4, 8, 16, 4, 8, 16, 32, 8, 16, 32, 64, 0, 2, 2, 0)
BLOCKED = tuple(2 if (i // 4 + i % 4) % 2 == 0 else 4 for i in range(16))


def children(board):
    return [(i, board[:i] + (2,) + board[i+1:]) for i, tile in enumerate(board) if not tile]


def player(board, depth, mode):
    legal = [move.board for move in (move_board(board, d) for d in DIRECTIONS) if move.changed]
    if not legal:
        return evaluate_board(board)
    return max(evaluate_board(child) if depth == 1 else spawn(child, depth-1, mode)
               for child in legal)


def spawn(board, depth, mode):
    values = [player(child, depth, mode) for _, child in children(board)]
    if not values:
        return player(board, depth, mode)
    if mode == 'chance':
        return sum(values) / len(values)
    return (max if mode == 'helpful' else min)(values)


class HeuristicTests(unittest.TestCase):
    def test_monotonicity_distinguishes_disorder(self):
        ordered = (2, 4, 8, 16) + (0,) * 12
        mixed = (2, 16, 4, 8) + (0,) * 12
        self.assertGreater(monotonicity(ordered), monotonicity(mixed))

    def test_rotational_symmetry(self):
        rotated = tuple(BOARD[(3-c)*4+r] for r in range(4) for c in range(4))
        self.assertEqual(evaluate_board(BOARD), evaluate_board(rotated))

    def test_terminal_penalty(self):
        self.assertLess(evaluate_board(BLOCKED), evaluate_board(BOARD))


class StrategyTests(unittest.TestCase):
    def test_expectimax_matches_reference(self):
        for board in (BOARD, (4, 8, 16, 32, 8, 16, 32, 64, 16, 32, 64, 128, 2, 2, 0, 4)):
            legal = [(d, move_board(board, d)) for d in DIRECTIONS if move_board(board, d).changed]
            expected = max(((d, spawn(m.board, 1, 'chance')) for d, m in legal), key=lambda x:(x[1], evaluate_board(move_board(board, x[0]).board)))
            actual = choose_move(board, depth=2, seconds=5, max_nodes=100000)
            self.assertEqual(actual.depth, 2)
            self.assertEqual(actual.choice, expected[0])
            self.assertAlmostEqual(actual.value, expected[1])

    def test_minimax_matches_reference(self):
        for helpful in (True, False):
            mode = 'helpful' if helpful else 'adversarial'
            expected = (max if helpful else min)(((i, player(child, 2, mode))
                                                 for i, child in children(BOARD)), key=lambda x:x[1])
            actual = choose_spawn(BOARD, helpful=helpful, depth=2, seconds=5, max_nodes=100000)
            self.assertEqual(actual.depth, 2)
            self.assertEqual(actual.choice, expected[0])
            self.assertAlmostEqual(actual.value, expected[1])

    def test_node_limit_retains_complete_iteration(self):
        expected = choose_move(BOARD, depth=1)
        actual = choose_move(BOARD, depth=3, seconds=5, max_nodes=1)
        self.assertEqual((actual.choice, actual.value, actual.depth),
                         (expected.choice, expected.value, expected.depth))
        self.assertLessEqual(actual.nodes, 1)
        for helpful in (True, False):
            actual = choose_spawn(BOARD, helpful=helpful, max_nodes=1)
            self.assertEqual(BOARD[actual.choice], 0)
            self.assertEqual(actual.depth, 0)
            self.assertLessEqual(actual.nodes, 1)

    def test_expired_time_retains_legal_move(self):
        with patch('core.strategy.monotonic', side_effect=[0, 10]):
            result = choose_move(BOARD, depth=3, seconds=1)
        self.assertEqual(result.depth, 1)
        self.assertTrue(move_board(BOARD, result.choice).changed)

    def test_terminal_and_full_board(self):
        self.assertIsNone(choose_move(BLOCKED).choice)
        self.assertIsNone(choose_move((0,) * 16).choice)
        self.assertIsNone(choose_spawn(BLOCKED, helpful=False).choice)

    def test_invalid_limits(self):
        for limits in ({'depth': 0}, {'depth': True}, {'depth': 7}, {'seconds': float('nan')},
                       {'seconds': 0}, {'max_nodes': 0}):
            with self.subTest(limits=limits), self.assertRaises(ValueError):
                choose_move(BOARD, **limits)

    def test_modes_spawn_only_one_two(self):
        for mode in (EasyGame2048, HardGame2048):
            game = mode()
            game.start_game()
            self.assertEqual(sorted(v for row in game.grid for v in row if v), [2,2])
            game.grid = to_grid(BOARD)
            game.add_random_tile()
            added = [(old, new) for old,new in zip(BOARD,flatten(game.grid)) if old != new]
            self.assertEqual(added, [(0,2)])
            game.grid = to_grid(BLOCKED)
            game.add_random_tile()
            self.assertEqual(flatten(game.grid), BLOCKED)

    def test_trainer_budgets(self):
        fast, slow = PracticeFastGame(), PracticeSlowGame()
        self.assertGreater(fast.search_depth, 1)
        self.assertGreater(slow.search_depth, fast.search_depth)
        self.assertGreater(slow.search_nodes, fast.search_nodes)
        self.assertGreater(slow.search_seconds, fast.search_seconds)

    def test_equal_expectation_prefers_immediate_position(self):
        board = (2, 2) + (0,) * 14
        selected = choose_move(board, depth=2, seconds=5, max_nodes=100000)
        self.assertEqual(selected.depth, 2)
        self.assertEqual(move_board(board, selected.choice).score, 4)

    def test_solver_compatibility(self):
        solver = SolverBase2048()
        solver.search_depth = 2
        grid = to_grid(BOARD)
        direction, state, _ = solver.calculate_best_move(grid)
        self.assertEqual(flatten(state), move_board(BOARD, direction).board)
        self.assertEqual(flatten(grid), BOARD)
        self.assertEqual(solver.score, 0)


if __name__ == '__main__':
    unittest.main()
