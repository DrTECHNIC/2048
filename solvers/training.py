"""Игровая логика тренажёров без зависимости от Tkinter."""

from core.board import empty_grid
from .base import SolverBase2048


class PracticeFastGame(SolverBase2048):
    """Автоматически применяет рекомендуемый ход после размещения двойки."""

    search_depth = 2
    search_seconds = 0.08
    search_nodes = 5000

    def __init__(self):
        super().__init__()
        self.placed_tiles = 0
        self.is_first_move = True
        self.best_move_direction = ""

    def start_game(self):
        self.grid = empty_grid()
        self.score = 0
        self.game_over = False
        self.placed_tiles = 0
        self.is_first_move = True
        self.best_move_direction = ""

    def place_tile(self, i, j):
        """Размещает двойку и применяет ход после заполнения текущего лимита."""
        if self.game_over or not self.can_place_tile(i, j):
            return False
        self.grid[i][j] = 2
        self.placed_tiles += 1
        if self.placed_tiles == (2 if self.is_first_move else 1):
            self.calculate_and_apply_best_move()
            self.is_first_move = False
            self.placed_tiles = 0
        return True

    def calculate_and_apply_best_move(self):
        best_move, _, _ = self.calculate_best_move(self.grid)
        if best_move is None:
            self.game_over = True
            self.best_move_direction = "Нет возможных ходов"
            return
        self.grid, gained = self.simulate_move_with_score(self.grid, best_move)
        self.score += gained
        self.best_move_direction = best_move
        self.game_over = False


class PracticeSlowGame(SolverBase2048):
    """Позволяет менять размещение двойки и подтверждать рекомендуемый ход."""

    search_depth = 3
    search_seconds = 0.25
    search_nodes = 20000

    def __init__(self):
        super().__init__()
        self.placed_tiles = []
        self.is_first_move = True
        self.best_move_state = None
        self.best_move_direction = ""

    def start_game(self):
        self.grid = empty_grid()
        self.score = 0
        self.game_over = False
        self.placed_tiles = []
        self.is_first_move = True
        self.best_move_state = None
        self.best_move_direction = ""

    def place_tile(self, i, j):
        """Размещает двойку, при необходимости заменяя самую старую неподтверждённую."""
        if not self.can_place_tile(i, j):
            return False
        max_tiles = 2 if self.is_first_move else 1
        if len(self.placed_tiles) >= max_tiles:
            old_i, old_j = self.placed_tiles.pop(0)
            self.grid[old_i][old_j] = 0
        self.grid[i][j] = 2
        self.placed_tiles.append((i, j))
        if len(self.placed_tiles) == max_tiles:
            self.calculate_best_move_internal()
        return True

    def undo_placement(self):
        if not self.placed_tiles:
            return
        i, j = self.placed_tiles.pop()
        self.grid[i][j] = 0
        self.best_move_state = None
        self.best_move_direction = ""
        self.game_over = False

    def calculate_best_move_internal(self):
        best_move, best_state, _ = self.calculate_best_move(self.grid)
        self.game_over = best_move is None
        self.best_move_direction = best_move or "Нет возможных ходов"
        self.best_move_state = best_state

    def apply_best_move(self):
        if self.best_move_state is None:
            return False
        self.grid, gained = self.simulate_move_with_score(self.grid, self.best_move_direction)
        self.score += gained
        self.placed_tiles.clear()
        self.is_first_move = False
        self.best_move_state = None
        self.best_move_direction = ""
        self.game_over = False
        return True
