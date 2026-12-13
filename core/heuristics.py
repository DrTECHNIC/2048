"""Эвристическая оценка игрового поля для поиска ходов."""

from .board import BOARD_SIZE, Board, has_moves


def _lines(board):
    for index in range(BOARD_SIZE):
        yield board[index * BOARD_SIZE:(index + 1) * BOARD_SIZE]
        yield board[index::BOARD_SIZE]


def monotonicity(board: Board) -> int:
    """Отрицательная стоимость нарушения монотонности строк и столбцов."""
    penalty = 0
    for line in _lines(board):
        levels = [tile.bit_length() - 1 for tile in line if tile]
        increasing = decreasing = 0
        for left, right in zip(levels, levels[1:]):
            increasing += max(0, right - left)
            decreasing += max(0, left - right)
        penalty += min(increasing, decreasing)
    return -penalty


def evaluate_board(board: Board) -> float:
    """Оценивает состояние; большее значение предпочтительнее для игрока."""
    if not has_moves(board):
        return -1000000.0 if any(board) else 0.0

    smoothness = 0
    merges = 0
    for line in _lines(board):
        levels = [tile.bit_length() - 1 for tile in line if tile]
        for left, right in zip(levels, levels[1:]):
            smoothness += abs(left - right)
            merges += left == right

    largest = max(board)
    corner = largest in (board[0], board[3], board[12], board[15])
    return (board.count(0) * 28 + monotonicity(board) * 9
            - smoothness * 2 + merges * 7
            + (largest.bit_length() - 1) * (12 if corner else 4))
