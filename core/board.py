"""Механика перемещения плиток 2048 без состояния игры и интерфейса."""

from typing import NamedTuple, Tuple

BOARD_SIZE = 4
DIRECTIONS = ("up", "down", "left", "right")
Board = Tuple[int, ...]


class MoveResult(NamedTuple):
    board: Board
    score: int
    changed: bool


def _lines(vertical, reverse):
    lines = []
    for line in range(BOARD_SIZE):
        indices = tuple(offset * BOARD_SIZE + line if vertical
                        else line * BOARD_SIZE + offset
                        for offset in range(BOARD_SIZE))
        lines.append(indices[::-1] if reverse else indices)
    return tuple(lines)


_MOVE_LINES = {
    "left": _lines(False, False),
    "right": _lines(False, True),
    "up": _lines(True, False),
    "down": _lines(True, True),
}


def empty_grid():
    """Создаёт независимые строки пустого игрового поля."""
    return [[0] * BOARD_SIZE for _ in range(BOARD_SIZE)]


def flatten(grid) -> Board:
    """Преобразует матрицу 4×4 в неизменяемое представление."""
    if len(grid) != BOARD_SIZE or any(len(row) != BOARD_SIZE for row in grid):
        raise ValueError("Размер игрового поля должен быть 4×4")
    return tuple(tile for row in grid for tile in row)


def to_grid(board: Board):
    """Возвращает новую матрицу, независимую от поискового состояния."""
    if len(board) != BOARD_SIZE ** 2:
        raise ValueError("Игровое поле должно содержать 16 клеток")
    return [list(board[i:i + BOARD_SIZE]) for i in range(0, len(board), BOARD_SIZE)]


def empty_cells(grid):
    """Возвращает координаты свободных клеток в порядке строк."""
    return [(i, j) for i, row in enumerate(grid)
            for j, tile in enumerate(row) if tile == 0]


def _merge_line(line):
    tiles = [tile for tile in line if tile]
    merged = []
    score = 0
    i = 0
    while i < len(tiles):
        tile = tiles[i]
        if i + 1 < len(tiles) and tile == tiles[i + 1]:
            tile *= 2
            score += tile
            i += 1
        merged.append(tile)
        i += 1
    merged.extend([0] * (BOARD_SIZE - len(merged)))
    return merged, score


def move_board(board: Board, direction: str) -> MoveResult:
    """Выполняет ход без появления новой плитки; исходный кортеж не меняется.

    Некорректное направление считается отсутствием хода, как в игровой логике.
    Входное поле должно быть корректной конфигурацией из 16 клеток.
    """
    if len(board) != BOARD_SIZE ** 2:
        raise ValueError("Игровое поле должно содержать 16 клеток")
    if direction not in DIRECTIONS:
        return MoveResult(board, 0, False)
    output = list(board)
    score = 0
    for indices in _MOVE_LINES[direction]:
        merged, gained = _merge_line(board[i] for i in indices)
        score += gained
        for index, tile in zip(indices, merged):
            output[index] = tile
    result = tuple(output)
    return MoveResult(result, score, result != board)


def has_moves(board: Board) -> bool:
    """Проверяет наличие сдвига или объединения без симуляции четырёх ходов."""
    if len(board) != BOARD_SIZE ** 2:
        raise ValueError("Игровое поле должно содержать 16 клеток")
    if 0 in board:
        # Пустое поле также не содержит допустимых ходов.
        return any(board)
    for i, tile in enumerate(board):
        row, col = divmod(i, BOARD_SIZE)
        if col + 1 < BOARD_SIZE and tile == board[i + 1]:
            return True
        if row + 1 < BOARD_SIZE and tile == board[i + BOARD_SIZE]:
            return True
    return False
