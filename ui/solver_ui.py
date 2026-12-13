"""Единый интерфейс быстрого и медленного тренажёров."""

import tkinter as tk

from core.board import empty_grid
from .base_ui import Base2048UI


class Solver2048UI(Base2048UI):
    """Общие элементы тренажёров: поле, счёт, подсказка и перезапуск."""

    DIRECTION_TEXT = {"up": "Ход: ВВЕРХ", "down": "Ход: ВНИЗ",
                      "left": "Ход: ВЛЕВО", "right": "Ход: ВПРАВО"}

    def __init__(self, title="2048 Solver", parent=None):
        super().__init__(title, parent)

    def setup_ui(self):
        frame = tk.Frame(self.window, padx=10, pady=10, bg=self.BACKGROUND)
        frame.pack()
        tk.Label(frame, text=self.window.title(), font=("Arial", 16, "bold"),
                 bg=self.BACKGROUND, fg=self.FOREGROUND).pack(pady=5)
        self.score_label = tk.Label(frame, font=("Arial", 12, "bold"),
                                    bg=self.BACKGROUND, fg=self.FOREGROUND)
        self.score_label.pack()
        self.direction_label = self.create_direction_display(frame)
        self.setup_fields(frame)
        self.create_new_game_button(frame, self.reset_game)
        self.create_status(frame)
        self.update_display()
        self._refresh_controls()

    def create_direction_display(self, parent, initial_text=""):
        label = tk.Label(parent, text=initial_text, font=("Arial", 14, "bold"), height=2,
                         bg=self.BACKGROUND, fg=self.FOREGROUND)
        label.pack(pady=5)
        return label

    def create_preview_grid(self, parent, title="Предпросмотр"):
        tk.Label(parent, text=title, font=("Arial", 12, "bold"),
                 bg=self.BACKGROUND, fg=self.FOREGROUND).pack()
        _, cells = self.create_board(parent)
        return cells

    def update_preview_grid(self, preview_cells, grid):
        self.render_board(preview_cells, grid)

    def create_control_buttons(self, parent, button_configs):
        frame = tk.Frame(parent, bg=self.BACKGROUND)
        frame.pack(pady=5)
        buttons = {}
        for index, (text, command, state) in enumerate(button_configs):
            button = self.create_button(frame, text, command, state=state)
            button.grid(row=0, column=index, padx=5)
            buttons[text] = button
        return buttons

    def update_direction_display(self, direction_label, direction):
        direction_label.configure(text=self.DIRECTION_TEXT.get(direction, direction))

    def update_score(self, score):
        self.score_label.configure(text="Счёт: {}".format(score))

    def place_tile(self, i, j):
        if self.game_logic.can_place_tile(i, j):
            self.run_game_action("place_tile", i, j)

    def reset_game(self):
        self.run_game_action("start_game")

    def setup_fields(self, parent):
        self.create_grid(parent, self.place_tile)

    def update_display(self):
        self.update_grid_display(self.game_logic.grid)
        self.update_score(self.game_logic.score)
        self.update_direction_display(self.direction_label, self.instruction())

    def instruction(self):
        return "Разместите двойки на поле"


class PracticeFastUI(Solver2048UI):
    """Тренажёр с автоматическим применением рекомендуемого хода."""

    def __init__(self, parent=None):
        from solvers.training import PracticeFastGame
        super().__init__("2048 Practice - Fast", parent)
        self.game_logic = PracticeFastGame()
        self.setup_ui()

    def place_tile(self, i, j):
        if not self.game_logic.game_over:
            super().place_tile(i, j)

    def instruction(self):
        game = self.game_logic
        if game.best_move_direction:
            return game.best_move_direction
        return "Разместите ещё одну двойку" if game.placed_tiles else "Разместите две двойки на поле"


class PracticeSlowUI(Solver2048UI):
    """Тренажёр с предпросмотром, отменой размещения и подтверждением хода."""

    def __init__(self, parent=None):
        from solvers.training import PracticeSlowGame
        super().__init__("2048 Practice - Slow", parent)
        self.game_logic = PracticeSlowGame()
        self.setup_ui()

    def setup_fields(self, parent):
        frame = tk.Frame(parent, bg=self.BACKGROUND)
        frame.pack()
        left = tk.Frame(frame, bg=self.BACKGROUND)
        left.pack(side=tk.LEFT, padx=10)
        right = tk.Frame(frame, bg=self.BACKGROUND)
        right.pack(side=tk.LEFT, padx=10)
        tk.Label(left, text="Текущая игра", font=("Arial", 12, "bold"),
                 bg=self.BACKGROUND, fg=self.FOREGROUND).pack()
        self.left_grid_frame = self.create_grid(left, self.place_tile)
        self.left_cells = self.cells
        self.undo_btn = self.create_control_buttons(left, [("Отменить", self.undo_placement,
                                                             tk.DISABLED)])["Отменить"]
        self.right_cells = self.create_preview_grid(right, "После рекомендуемого хода")
        self.right_grid_frame = self.right_cells[0][0].master.master
        self.apply_btn = self.create_control_buttons(right, [("Применить", self.apply_best_move,
                                                              tk.DISABLED)])["Применить"]

    def undo_placement(self):
        if self.game_logic.placed_tiles:
            self.run_game_action("undo_placement")

    def apply_best_move(self):
        if self.game_logic.best_move_state is not None:
            self.run_game_action("apply_best_move")

    def _refresh_controls(self):
        super()._refresh_controls()
        self.undo_btn.configure(state=tk.NORMAL if not self.busy and self.game_logic.placed_tiles
                                else tk.DISABLED)
        self.apply_btn.configure(state=tk.NORMAL if not self.busy and
                                 self.game_logic.best_move_state is not None else tk.DISABLED)

    def instruction(self):
        game = self.game_logic
        if game.best_move_direction:
            return game.best_move_direction
        if game.is_first_move:
            return "Разместите ещё одну двойку" if game.placed_tiles else "Разместите две двойки на поле"
        return "Разместите следующую двойку"

    def update_display(self):
        super().update_display()
        self.update_preview_grid(self.right_cells, self.game_logic.best_move_state or empty_grid())
