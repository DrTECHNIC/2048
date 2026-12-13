"""
Базовый класс для решателей игры 2048
Содержит общую логику оценки состояния и симуляции ходов
"""

from core.base import BaseGame2048


class SolverBase2048:
    """
    Базовый класс для всех решателей 2048
    Предоставляет методы для симуляции ходов и оценки игровых состояний
    Может быть унаследован для создания различных стратегий решения
    """

    def __init__(self):
        """Инициализация базового решателя"""
        self.grid = [[0 for _ in range(4)] for _ in range(4)]
        self.score = 0
        self.game_over = False

    def simulate_move(self, grid, direction):
        """Возвращает поле после хода без появления новой плитки."""
        new_grid, _ = self.simulate_move_with_score(grid, direction)
        return new_grid

    def simulate_move_with_score(self, grid, direction):
        """Возвращает поле после хода и очки за объединения, не меняя grid."""
        game = BaseGame2048()
        game.grid = [list(row) for row in grid]
        if direction in ("left", "right", "up", "down"):
            getattr(game, "move_" + direction)()
        return game.grid, game.score

    def can_place_tile(self, i, j):
        """Проверяет координаты и наличие свободной клетки."""
        return (type(i) is int and type(j) is int and
                0 <= i < 4 and 0 <= j < 4 and self.grid[i][j] == 0)

    def evaluate_state(self, grid):
        """
        Оценка состояния игрового поля с использованием эвристик
        Возвращает числовую оценку - чем выше, тем лучше состояние для игрока
        """
        score = 0
        empty_cells = 0
        max_tile = 0

        # Предпочтение пустым клеткам (больше возможностей для маневра)
        for i in range(4):
            for j in range(4):
                if grid[i][j] == 0:
                    empty_cells += 1
                else:
                    if grid[i][j] > max_tile:
                        max_tile = grid[i][j]

                    # Предпочтение большим числам в углах (стратегия угла)
                    if (i == 0 or i == 3) and (j == 0 or j == 3):
                        score += grid[i][j] * 10
                    else:
                        score += grid[i][j]

        # Монотонность - предпочтение упорядоченным строкам/столбцам
        monotonicity = self.calculate_monotonicity(grid)

        score += empty_cells * 100
        score += max_tile * 20
        score += monotonicity * 5

        return score

    def calculate_monotonicity(self, grid):
        """
        Вычисление монотонности строк и столбцов
        Возвращает оценку монотонности - чем выше, тем более упорядочено поле
        """
        monotonicity = 0

        # Проверка строк на монотонность (слева направо и справа налево)
        for i in range(4):
            for j in range(3):
                if grid[i][j] >= grid[i][j + 1]:
                    monotonicity += 1
                if grid[i][3 - j] >= grid[i][2 - j]:
                    monotonicity += 1

        # Проверка столбцов на монотонность (сверху вниз и снизу вверх)
        for j in range(4):
            for i in range(3):
                if grid[i][j] >= grid[i + 1][j]:
                    monotonicity += 1
                if grid[3 - i][j] >= grid[2 - i][j]:
                    monotonicity += 1

        return monotonicity

    def calculate_best_move(self, grid):
        """
        Вычисление лучшего хода для данного состояния поля
        Возвращает кортеж (направление, новое_состояние, оценка)
        """
        best_score = -1
        best_move = None
        best_state = None

        # Проверка всех возможных ходов
        for direction in ["up", "down", "left", "right"]:
            new_state = self.simulate_move(grid, direction)
            if new_state != grid:  # Ход возможен только если состояние изменилось
                score = self.evaluate_state(new_state)
                if score > best_score:
                    best_score = score
                    best_move = direction
                    best_state = new_state

        return best_move, best_state, best_score
