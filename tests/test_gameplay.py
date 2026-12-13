import unittest
from itertools import product
from unittest.mock import patch

from core.base import BaseGame2048
from core.easy import EasyGame2048
from core.normal import NormalGame2048
from core.hard import HardGame2048
from solvers.base import SolverBase2048
from solvers.fast import PracticeFastGame
from solvers.slow import PracticeSlowGame


class GameRulesTests(unittest.TestCase):
    def test_start_and_restart(self):
        for game_type in (NormalGame2048, EasyGame2048, HardGame2048):
            with self.subTest(game=game_type.__name__):
                game = game_type()
                game.score = 100
                game.game_over = True
                game.start_game()
                tiles = [value for row in game.grid for value in row if value]
                self.assertEqual(tiles, [2, 2])
                self.assertEqual(game.score, 0)
                self.assertFalse(game.game_over)

    def test_merge_rules_and_score(self):
        cases = [([2, 2, 2, 2], [4, 4, 0, 0], 8),
                 ([2, 2, 4, 0], [4, 4, 0, 0], 4),
                 ([4, 0, 4, 4], [8, 4, 0, 0], 8),
                 ([0, 2, 0, 2], [4, 0, 0, 0], 4),
                 ([2, 4, 8, 16], [2, 4, 8, 16], 0)]
        for line, expected, points in cases:
            for direction in ("left", "right", "up", "down"):
                with self.subTest(line=line, direction=direction):
                    game = BaseGame2048()
                    incoming = line[::-1] if direction in ("right", "down") else line
                    outgoing = expected[::-1] if direction in ("right", "down") else expected
                    if direction in ("left", "right"):
                        game.grid[0] = incoming[:]
                        target = [outgoing] + [[0] * 4 for _ in range(3)]
                    else:
                        for index, value in enumerate(incoming):
                            game.grid[index][0] = value
                        target = [[value, 0, 0, 0] for value in outgoing]
                    getattr(game, "move_" + direction)()
                    self.assertEqual(game.grid, target)
                    self.assertEqual(game.score, points)

    def test_no_spawn_for_unchanged_or_invalid_move(self):
        game = BaseGame2048()
        game.grid[0][0] = 2
        with patch.object(game, "add_random_tile") as spawn:
            self.assertFalse(game.make_move("left"))
            self.assertFalse(game.make_move("invalid"))
            spawn.assert_not_called()
        self.assertEqual(game.score, 0)
        self.assertFalse(game.game_over)

    def test_successful_move_spawns_one_tile(self):
        game = BaseGame2048()
        game.grid[0] = [2, 2, 0, 0]
        with patch.object(game, "add_random_tile", wraps=game.add_random_tile) as spawn:
            self.assertTrue(game.make_move("left"))
            spawn.assert_called_once_with()
        self.assertEqual(sum(map(sum, game.grid)), 6)
        self.assertEqual(game.score, 4)

    def test_terminal_board_is_detected_on_noop(self):
        game = BaseGame2048()
        game.grid = [[2 if (i+j) % 2 == 0 else 4 for j in range(4)] for i in range(4)]
        self.assertFalse(game.make_move("up"))
        self.assertTrue(game.game_over)
        self.assertFalse(game.make_move("left"))
        game.start_game()
        self.assertFalse(game.game_over)

    def test_full_board_with_merge_is_not_terminal(self):
        game = BaseGame2048()
        game.grid = [[2 if (i+j) % 2 == 0 else 4 for j in range(4)] for i in range(4)]
        game.grid[0][1] = 2
        self.assertFalse(game.is_game_over())


class TrainerTests(unittest.TestCase):
    def test_simulation_matches_game_and_does_not_modify_input(self):
        solver = SolverBase2048()
        for line in product((0, 2, 4, 8), repeat=4):
            grid = [list(line), [2, 0, 2, 4], [0, 4, 0, 4], [8, 8, 0, 0]]
            original = [row[:] for row in grid]
            for direction in ("left", "right", "up", "down"):
                game = BaseGame2048()
                game.grid = [row[:] for row in grid]
                getattr(game, "move_" + direction)()
                new_grid, points = solver.simulate_move_with_score(grid, direction)
                self.assertEqual((new_grid, points), (game.grid, game.score))
                self.assertEqual(solver.simulate_move(grid, direction), game.grid)
                self.assertEqual(grid, original)
        self.assertEqual(solver.score, 0)

    def test_fast_score_and_reset(self):
        game = PracticeFastGame()
        self.assertTrue(game.place_tile(0, 0))
        self.assertEqual(game.score, 0)
        self.assertTrue(game.place_tile(0, 1))
        self.assertEqual(game.score, 4)
        self.assertEqual(sum(map(sum, game.grid)), 4)
        self.assertFalse(game.is_first_move)
        game.start_game()
        self.assertEqual(game.score, 0)
        self.assertTrue(game.is_first_move)
        self.assertFalse(game.game_over)

    def test_slow_preview_undo_and_confirmation(self):
        game = PracticeSlowGame()
        game.place_tile(0, 0)
        game.place_tile(0, 1)
        self.assertIsNotNone(game.best_move_state)
        self.assertEqual(game.score, 0)
        game.undo_placement()
        self.assertIsNone(game.best_move_state)
        self.assertFalse(game.apply_best_move())
        game.place_tile(0, 1)
        preview = [row[:] for row in game.best_move_state]
        self.assertTrue(game.apply_best_move())
        self.assertEqual(game.grid, preview)
        self.assertEqual(game.score, 4)
        self.assertFalse(game.apply_best_move())
        self.assertEqual(game.score, 4)
        game.start_game()
        self.assertEqual(game.score, 0)
        self.assertIsNone(game.best_move_state)

    def test_slow_replacement_of_pending_tile(self):
        game = PracticeSlowGame()
        game.place_tile(0, 0)
        game.place_tile(0, 1)
        game.place_tile(0, 2)
        self.assertEqual(game.placed_tiles, [(0, 1), (0, 2)])
        self.assertEqual(game.grid[0], [0, 2, 2, 0])
        self.assertEqual(game.score, 0)

    def test_invalid_coordinates_and_occupied_cells(self):
        for game_type in (PracticeFastGame, PracticeSlowGame):
            game = game_type()
            self.assertTrue(game.place_tile(0, 0))
            for i, j in ((-1, 0), (0, -1), (4, 0), (0, 4), (0.5, 0), (True, 0), (0, 0)):
                with self.subTest(game=game_type.__name__, i=i, j=j):
                    self.assertFalse(game.place_tile(i, j))
            self.assertEqual(sum(map(sum, game.grid)), 2)

    def test_fast_terminal_and_reset(self):
        game = PracticeFastGame()
        game.grid = [[2 if (i+j) % 2 == 0 else 4 for j in range(4)] for i in range(4)]
        game.grid[0][0] = 0
        game.is_first_move = False
        self.assertTrue(game.place_tile(0, 0))
        self.assertTrue(game.game_over)
        self.assertEqual(game.best_move_direction, "Нет возможных ходов")
        self.assertFalse(game.place_tile(0, 0))
        game.start_game()
        self.assertFalse(game.game_over)
        self.assertTrue(game.place_tile(0, 0))

    def test_slow_terminal_can_be_undone(self):
        game = PracticeSlowGame()
        game.grid = [[2 if (i+j) % 2 == 0 else 4 for j in range(4)] for i in range(4)]
        game.grid[0][0] = 0
        game.is_first_move = False
        game.place_tile(0, 0)
        self.assertTrue(game.game_over)
        self.assertIsNone(game.best_move_state)
        self.assertFalse(game.apply_best_move())
        game.undo_placement()
        self.assertFalse(game.game_over)
        self.assertEqual(game.grid[0][0], 0)


if __name__ == "__main__":
    unittest.main()
