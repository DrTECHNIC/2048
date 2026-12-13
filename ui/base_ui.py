"""Общие виджеты и выполнение игровых операций вне потока Tkinter."""

import tkinter as tk
from tkinter import messagebox

from core.board import BOARD_SIZE
from .game_worker import GameWorker


class Base2048UI:
    """Базовый интерфейс игры с общими виджетами и управлением вычислениями."""

    COLORS = {
        0: ("#CDC1B4", "#CDC1B4", "#776E65"),
        2: ("#EEE4DA", "#EEE4DA", "#776E65"),
        4: ("#EDE0C8", "#EDE0C8", "#776E65"),
        8: ("#F2B179", "#F2B179", "#F9F6F2"),
        16: ("#F59563", "#F59563", "#F9F6F2"),
        32: ("#F67C5F", "#F67C5F", "#F9F6F2"),
        64: ("#F65E3B", "#F65E3B", "#F9F6F2"),
        128: ("#EDCF72", "#EDCF72", "#F9F6F2"),
        256: ("#EDCC61", "#EDCC61", "#F9F6F2"),
        512: ("#EDC850", "#EDC850", "#F9F6F2"),
        1024: ("#EDC53F", "#EDC53F", "#F9F6F2"),
        2048: ("#EDC22E", "#EDC22E", "#F9F6F2"),
        4096: ("#3C3A32", "#3C3A32", "#F9F6F2"),
        8192: ("#3C3A32", "#3C3A32", "#F9F6F2"),
    }
    BACKGROUND = "#FAF8EF"
    FOREGROUND = "#776E65"
    BUTTON_BACKGROUND = "#8F7A66"
    BUTTON_FOREGROUND = "#F9F6F2"
    POLL_INTERVAL_MS = 15

    def __init__(self, title="2048", parent=None):
        self._owns_root = parent is None
        self.window = tk.Tk() if self._owns_root else tk.Toplevel(parent)
        self.window.title(title)
        self.window.resizable(False, False)
        self.window.configure(bg=self.BACKGROUND)
        self._worker = None
        self._busy = False
        self._poll_id = None
        self._closed = False
        self._buttons = []
        self.status_label = None
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        self.window.bind("<Destroy>", self._on_destroy, add="+")

    @property
    def busy(self):
        return self._busy

    def create_header(self, parent):
        frame = tk.Frame(parent, bg=self.BACKGROUND)
        frame.pack(pady=10)
        tk.Label(frame, text="2048", font=("Arial", 24, "bold"),
                 bg=self.BACKGROUND, fg=self.FOREGROUND).pack(side=tk.LEFT, padx=20)
        score_frame = tk.Frame(frame, bg=self.BACKGROUND)
        score_frame.pack(side=tk.RIGHT, padx=20)
        tk.Label(score_frame, text="Счёт:", font=("Arial", 12),
                 bg=self.BACKGROUND, fg=self.FOREGROUND).pack()
        self.score_label = tk.Label(score_frame, text="0", font=("Arial", 16, "bold"),
                                    bg=self.BACKGROUND, fg=self.FOREGROUND)
        self.score_label.pack()
        return frame

    def create_board(self, parent, click_handler=None, size=80):
        """Создаёт поле; возвращает фрейм и матрицу виджетов плиток."""
        frame = tk.Frame(parent, bg="#BBADA0", padx=5, pady=5)
        frame.pack(pady=5)
        cells = []
        for i in range(BOARD_SIZE):
            row = []
            for j in range(BOARD_SIZE):
                cell = tk.Frame(frame, width=size, height=size, bg="#CDC1B4")
                cell.grid(row=i, column=j, padx=5, pady=5)
                cell.pack_propagate(False)
                label = tk.Label(cell, text="", font=("Arial", 20, "bold"),
                                 bg="#CDC1B4", fg=self.FOREGROUND)
                label.pack(expand=True, fill="both")
                if click_handler is not None:
                    for widget in (cell, label):
                        widget.bind("<Button-1>", lambda event, r=i, c=j: click_handler(r, c))
                row.append(label)
            cells.append(row)
        return frame, cells

    def create_grid(self, parent, click_handler=None):
        frame, self.cells = self.create_board(parent, click_handler)
        return frame

    def create_button(self, parent, text, command, **options):
        options.setdefault("font", ("Arial", 12))
        options.setdefault("bg", self.BUTTON_BACKGROUND)
        options.setdefault("fg", self.BUTTON_FOREGROUND)
        options.setdefault("relief", "raised")
        options.setdefault("bd", 2)
        return tk.Button(parent, text=text, command=command, **options)

    def create_controls(self, parent, move_handlers):
        frame = tk.Frame(parent, bg=self.BACKGROUND)
        frame.pack(pady=10)
        directions = (("↑", 0, 1, "up"), ("←", 1, 0, "left"),
                      ("↓", 1, 1, "down"), ("→", 1, 2, "right"))
        for text, row, col, direction in directions:
            button = self.create_button(frame, text, move_handlers[direction],
                                        font=("Arial", 16, "bold"), width=3)
            button.grid(row=row, column=col, padx=5, pady=2)
            self._buttons.append(button)
        return frame

    def create_new_game_button(self, parent, handler):
        button = self.create_button(parent, "Новая игра", handler)
        button.pack(pady=5)
        self._buttons.append(button)
        return button

    def create_status(self, parent):
        self.status_label = tk.Label(parent, text="", height=1,
                                     bg=self.BACKGROUND, fg=self.FOREGROUND)
        self.status_label.pack(pady=3)
        if not self._owns_root:
            self.menu_btn = self.create_button(parent, "В меню", self.close)
            self.menu_btn.pack(pady=5)

    def render_board(self, cells, grid):
        """Отображает матрицу, не изменяя игровое состояние."""
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                value = grid[i][j]
                bg, frame_bg, fg = self.COLORS.get(value, ("#3C3A32", "#3C3A32", "#F9F6F2"))
                label = cells[i][j]
                label.configure(text=str(value) if value else "", bg=bg, fg=fg)
                label.master.configure(bg=frame_bg)

    def update_grid_display(self, grid):
        self.render_board(self.cells, grid)

    def update_score(self, score):
        self.score_label.configure(text=str(score))

    def show_game_over(self, score):
        messagebox.showinfo("Игра окончена", "Игра окончена! Ваш счёт: {}".format(score),
                            parent=self.window)

    def _refresh_controls(self):
        state = tk.DISABLED if self.busy else tk.NORMAL
        for button in self._buttons:
            button.configure(state=state)
        if self.status_label is not None:
            self.status_label.configure(text="Вычисление…" if self.busy else "")

    def run_game_action(self, method, *args, on_done=None):
        """Передаёт операцию отдельному процессу, не блокируя цикл событий."""
        if self._closed or self.busy:
            return False
        try:
            if self._worker is None:
                self._worker = GameWorker()
            self._worker.request(self.game_logic, method, args)
        except Exception as exc:
            self._stop_worker()
            messagebox.showerror("Ошибка вычисления", str(exc), parent=self.window)
            return False
        self._busy = True
        self._refresh_controls()
        self._poll_id = self.window.after(self.POLL_INTERVAL_MS, self._poll_action, on_done)
        return True

    def _poll_action(self, on_done):
        self._poll_id = None
        if self._closed:
            return
        try:
            response = self._worker.poll()
        except (RuntimeError, OSError) as exc:
            self._stop_worker()
            self._refresh_controls()
            messagebox.showerror("Ошибка вычисления", str(exc), parent=self.window)
            return
        if response is None:
            self._poll_id = self.window.after(self.POLL_INTERVAL_MS, self._poll_action, on_done)
            return
        success, model, outcome = response
        self._busy = False
        if not success:
            self._refresh_controls()
            messagebox.showerror("Ошибка вычисления", model, parent=self.window)
            return
        self.game_logic.__dict__.update(model.__dict__)
        self.update_display()
        self._refresh_controls()
        if on_done is not None:
            on_done(outcome)

    def _stop_worker(self):
        if self._worker is not None:
            self._worker.close()
            self._worker = None
        self._busy = False

    def _on_destroy(self, event):
        if event.widget is not self.window or self._closed:
            return
        self._closed = True
        if self._poll_id is not None:
            self.window.after_cancel(self._poll_id)
            self._poll_id = None
        self._stop_worker()

    def close(self):
        if not self._closed:
            self.window.destroy()

    def run(self):
        if self._owns_root:
            self.window.mainloop()
