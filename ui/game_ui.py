"""Интерфейс обычного, лёгкого и сложного режимов игры 2048."""

import tkinter as tk
from tkinter import messagebox

from .base_ui import Base2048UI


class Game2048UI(Base2048UI):
    """Связывает игровую логику, отображение и управление с клавиатуры."""

    def __init__(self, game_logic, title="2048", parent=None):
        super().__init__(title, parent)
        self.game_logic = game_logic
        self._won = False
        self.setup_ui()
        self.window.bind("<Key>", self.key_handler)
        self.start_game()

    def setup_ui(self):
        frame = tk.Frame(self.window, padx=10, pady=10, bg=self.BACKGROUND)
        frame.pack()
        self.create_header(frame)
        self.create_grid(frame)
        self.create_controls(frame, {direction: lambda d=direction: self.move(d)
                                     for direction in ("up", "down", "left", "right")})
        self.create_new_game_button(frame, self.start_game)
        self.create_status(frame)
        self.update_display()

    def start_game(self):
        self.run_game_action("start_game", on_done=self._on_restart)

    def _on_restart(self, _):
        self._won = False

    def move(self, direction):
        if not self.game_logic.game_over:
            self.run_game_action("make_move", direction, on_done=self._on_move)

    def _on_move(self, moved):
        if moved and not self._won and any(value >= 2048 for row in self.game_logic.grid
                                           for value in row):
            self._won = True
            messagebox.showinfo("Победа", "Вы собрали плитку 2048! Можно продолжить игру.",
                                parent=self.window)
        if not self._closed and self.game_logic.game_over:
            self.show_game_over(self.game_logic.score)

    def key_handler(self, event):
        keys = {"up": "up", "w": "up", "ц": "up", "down": "down", "s": "down", "ы": "down",
                "left": "left", "a": "left", "ф": "left", "right": "right", "d": "right", "в": "right"}
        direction = keys.get(event.keysym.lower()) or keys.get(event.char.lower())
        if direction is not None:
            self.move(direction)
            return "break"

    def _refresh_controls(self):
        super()._refresh_controls()
        if self.game_logic.game_over:
            for button in self._buttons[:-1]:
                button.configure(state=tk.DISABLED)

    def update_display(self):
        self.update_grid_display(self.game_logic.grid)
        self.update_score(self.game_logic.score)
