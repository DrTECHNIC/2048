"""Сложный режим игры 2048."""

import random

from .base import BaseGame2048
from .board import BOARD_SIZE, flatten
from .strategy import choose_spawn


class HardGame2048(BaseGame2048):
    """Выбирает позицию появления двойки с учётом будущих ходов."""

    def add_random_tile(self):
        board = flatten(self.grid)
        if not any(board):
            index = random.randrange(len(board))
        else:
            index = choose_spawn(board, helpful=False).choice
        if index is not None:
            row, col = divmod(index, BOARD_SIZE)
            self.grid[row][col] = 2
