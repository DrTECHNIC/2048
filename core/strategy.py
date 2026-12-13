"""Поиск ходов и позиций появления двоек с ограниченным бюджетом."""

from math import inf, isfinite
from time import monotonic
from typing import NamedTuple, Optional, Union

from .board import Board, DIRECTIONS, move_board
from .heuristics import evaluate_board


class SearchChoice(NamedTuple):
    choice: Optional[Union[str, int]]
    value: float
    depth: int
    nodes: int


class _LimitReached(Exception):
    """Вычислительный бюджет исчерпан; незавершённая итерация отбрасывается."""


class _Search:
    def __init__(self, seconds, max_nodes, evaluate):
        self.deadline = monotonic() + seconds
        self.max_nodes = max_nodes
        self.nodes = 0
        self.evaluate = evaluate
        self.cache = {}

    def visit(self):
        if self.nodes >= self.max_nodes or monotonic() >= self.deadline:
            raise _LimitReached
        self.nodes += 1

    def expect_player(self, board, depth):
        self.visit()
        key = (board, depth, 'player')
        if key in self.cache:
            return self.cache[key]
        moves = [move_board(board, direction) for direction in DIRECTIONS]
        values = [self.expect_spawn(move.board, depth - 1)
                  for move in moves if move.changed]
        value = max(values) if values else self.evaluate(board)
        self.cache[key] = value
        return value

    def expect_spawn(self, board, depth):
        self.visit()
        key = (board, depth, 'spawn')
        if key in self.cache:
            return self.cache[key]
        if depth == 0:
            value = self.evaluate(board)
        else:
            children = list(_spawns(board))
            value = (sum(self.expect_player(child, depth) for _, child in children)
                     / len(children) if children else self.expect_player(board, depth))
        self.cache[key] = value
        return value

    def minimax_player(self, board, depth, alpha, beta, helpful):
        self.visit()
        moves = [move_board(board, direction) for direction in DIRECTIONS]
        legal = [move.board for move in moves if move.changed]
        if not legal:
            return self.evaluate(board)
        value = -inf
        for child in legal:
            if depth == 1:
                self.visit()
                candidate = self.evaluate(child)
            else:
                candidate = self.minimax_spawn(child, depth - 1, alpha, beta, helpful)
            value = max(value, candidate)
            alpha = max(alpha, value)
            if alpha >= beta:
                break
        return value

    def minimax_spawn(self, board, depth, alpha, beta, helpful):
        self.visit()
        children = list(_spawns(board))
        if not children:
            return self.minimax_player(board, depth, alpha, beta, helpful)
        value = -inf if helpful else inf
        for _, child in children:
            candidate = self.minimax_player(child, depth, alpha, beta, helpful)
            if helpful:
                value = max(value, candidate)
                alpha = max(alpha, value)
            else:
                value = min(value, candidate)
                beta = min(beta, value)
            if alpha >= beta:
                break
        return value


def _spawns(board):
    for index, tile in enumerate(board):
        if tile == 0:
            yield index, board[:index] + (2,) + board[index + 1:]


def _validate(depth, seconds, max_nodes):
    if type(depth) is not int or not 1 <= depth <= 6:
        raise ValueError('Глубина поиска должна быть от 1 до 6')
    if type(seconds) not in (int, float) or not isfinite(seconds) or seconds <= 0:
        raise ValueError('Время поиска должно быть положительным и конечным')
    if type(max_nodes) is not int or max_nodes < 1:
        raise ValueError('Лимит узлов должен быть положительным целым числом')


def choose_move(board: Board, *, depth=2, seconds=0.08, max_nodes=5000,
                evaluate=evaluate_board) -> SearchChoice:
    """Expectimax: случайная двойка равновероятна в каждой свободной клетке.

    Глубина измеряется числом ходов игрока, включая корневой. Последний ход
    оценивается до появления очередной двойки. При лимите сохраняется ответ
    последней полностью завершённой итерации (либо одноходовая оценка).
    """
    _validate(depth, seconds, max_nodes)
    search = _Search(seconds, max_nodes, evaluate)
    candidates = [(direction, move_board(board, direction)) for direction in DIRECTIONS]
    legal = [(direction, move.board) for direction, move in candidates if move.changed]
    if not legal:
        return SearchChoice(None, -1, 0, 0)
    immediate = {direction: evaluate(child) for direction, child in legal}
    choice, value = max(immediate.items(), key=lambda entry: entry[1])
    completed = 1
    for level in range(2, depth + 1):
        try:
            selected, estimate = max(
                ((direction, search.expect_spawn(child, level - 1))
                 for direction, child in legal),
                key=lambda entry: (entry[1], immediate[entry[0]]))
        except _LimitReached:
            break
        choice, value, completed = selected, estimate, level
    return SearchChoice(choice, value, completed, search.nodes)


def choose_spawn(board: Board, *, helpful: bool, depth=2, seconds=0.06,
                 max_nodes=4000, evaluate=evaluate_board) -> SearchChoice:
    """Выбирает размещение двойки: MAX для лёгкого, MIN для сложного режима."""
    _validate(depth, seconds, max_nodes)
    search = _Search(seconds, max_nodes, evaluate)
    candidates = list(_spawns(board))
    if not candidates:
        return SearchChoice(None, evaluate(board), 0, 0)
    select = max if helpful else min
    choice, value = select(((index, evaluate(child)) for index, child in candidates),
                           key=lambda entry: entry[1])
    completed = 0
    for level in range(1, depth + 1):
        alpha, beta = -inf, inf
        selected, estimate = None, -inf if helpful else inf
        try:
            for index, child in candidates:
                candidate = search.minimax_player(child, level, alpha, beta, helpful)
                if selected is None or (candidate > estimate if helpful else candidate < estimate):
                    selected, estimate = index, candidate
                if helpful:
                    alpha = max(alpha, estimate)
                else:
                    beta = min(beta, estimate)
        except _LimitReached:
            break
        choice, value, completed = selected, estimate, level
    return SearchChoice(choice, value, completed, search.nodes)
