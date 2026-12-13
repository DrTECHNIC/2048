"""
Базовый класс игры 2048
Содержит управление игровым состоянием и появлением плиток
"""

import random

from .board import DIRECTIONS, empty_grid, empty_cells, flatten, to_grid, move_board, has_moves


class BaseGame2048:
    """Управляет состоянием игры; перемещение плиток выполняет общий движок."""

    def __init__(self):
        self.grid = empty_grid()
        self.score = 0
        self.game_over = False

    def start_game(self):
        """Сбрасывает игру и размещает две начальные двойки."""
        self.grid = empty_grid()
        self.score = 0
        self.game_over = False
        self.add_random_tile()
        self.add_random_tile()

    def add_random_tile(self):
        """Размещает двойку в случайной свободной клетке."""
        cells = empty_cells(self.grid)
        if cells:
            i, j = random.choice(cells)
            self.grid[i][j] = 2

    def make_move(self, direction):
        """Выполняет допустимый ход, добавляет плитку и обновляет состояние игры."""
        if self.game_over or direction not in DIRECTIONS:
            return False
        moved = self._move(direction)
        if moved:
            self.add_random_tile()
        self.game_over = self.is_game_over()
        return moved

    def _move(self, direction):
        result = move_board(flatten(self.grid), direction)
        if result.changed:
            self.grid = to_grid(result.board)
            self.score += result.score
        return result.changed

    def move_left(self):
        """Перемещает плитки влево без добавления новой плитки."""
        self._move("left")

    def move_right(self):
        """Перемещает плитки вправо без добавления новой плитки."""
        self._move("right")

    def move_up(self):
        """Перемещает плитки вверх без добавления новой плитки."""
        self._move("up")

    def move_down(self):
        """Перемещает плитки вниз без добавления новой плитки."""
        self._move("down")

    def is_game_over(self):
        """Проверяет окончание начатой игры (пустое поле ещё не начато)."""
        board = flatten(self.grid)
        return any(board) and not has_moves(board)
