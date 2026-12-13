"""
Базовый класс для решателей игры 2048
Содержит общую логику оценки состояния и симуляции ходов
"""

from core.board import BOARD_SIZE, empty_grid, flatten, to_grid, move_board
from core.heuristics import evaluate_board, monotonicity
from core.strategy import choose_move


class SolverBase2048:
    """
    Базовый класс для всех решателей 2048
    Предоставляет методы для симуляции ходов и оценки игровых состояний
    Может быть унаследован для создания различных стратегий решения
    """

    search_depth = 1
    search_seconds = 0.08
    search_nodes = 5000

    def __init__(self):
        """Инициализация базового решателя"""
        self.grid = empty_grid()
        self.score = 0
        self.game_over = False

    def simulate_move(self, grid, direction):
        """Возвращает поле после хода без появления новой плитки."""
        new_grid, _ = self.simulate_move_with_score(grid, direction)
        return new_grid

    def simulate_move_with_score(self, grid, direction):
        """Возвращает поле после хода и очки за объединения, не меняя grid."""
        result = move_board(flatten(grid), direction)
        return to_grid(result.board), result.score

    def can_place_tile(self, i, j):
        """Проверяет координаты и наличие свободной клетки."""
        return (type(i) is int and type(j) is int and
                0 <= i < BOARD_SIZE and 0 <= j < BOARD_SIZE and self.grid[i][j] == 0)

    def evaluate_state(self, grid):
        """Оценивает поле: большее значение предпочтительнее для игрока."""
        return evaluate_board(flatten(grid))

    def calculate_monotonicity(self, grid):
        """Возвращает оценку упорядоченности строк и столбцов."""
        return monotonicity(flatten(grid))

    def calculate_best_move(self, grid):
        """Возвращает направление, поле после хода и поисковую оценку."""
        board = flatten(grid)
        choice = choose_move(board, depth=self.search_depth,
                             seconds=self.search_seconds, max_nodes=self.search_nodes,
                             evaluate=lambda state: self.evaluate_state(to_grid(state)))
        if choice.choice is None:
            return None, None, -1
        return choice.choice, to_grid(move_board(board, choice.choice).board), choice.value
