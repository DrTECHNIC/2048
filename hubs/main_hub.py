"""Главное меню пяти режимов 2048."""

import tkinter as tk
from tkinter import messagebox, ttk

if __package__ in (None, ""):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.easy import EasyGame2048
from core.hard import HardGame2048
from core.normal import NormalGame2048
from ui.base_ui import Base2048UI
from ui.game_ui import Game2048UI
from ui.solver_ui import PracticeFastUI, PracticeSlowUI


class MainHub:
    """Владеет единственным корневым окном и открывает режимы как Toplevel."""

    def __init__(self):
        self.window = tk.Tk()
        self.window.title("2048 Game Hub")
        self.window.resizable(False, False)
        self.window.configure(bg=Base2048UI.BACKGROUND)
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        self._active = None
        self._closing = False
        self.setup_ui()

    def setup_ui(self):
        bg = Base2048UI.BACKGROUND
        fg = Base2048UI.FOREGROUND
        frame = tk.Frame(self.window, padx=25, pady=20, bg=bg)
        frame.pack(fill="both", expand=True)
        tk.Label(frame, text="2048 Game Collection", font=("Arial", 24, "bold"),
                 bg=bg, fg=fg).pack(pady=(0, 10))
        tk.Label(frame, text="Выберите режим игры:", font=("Arial", 12),
                 bg=bg, fg=fg).pack(pady=5)
        modes = (("Обычная версия", self.run_normal), ("Лёгкая версия", self.run_easy),
                 ("Сложная версия", self.run_hard), ("Тренажёр (медленный)", self.run_practice_slow),
                 ("Тренажёр (быстрый)", self.run_practice_fast))
        for text, command in modes:
            tk.Button(frame, text=text, command=command, width=25, height=2,
                      font=("Arial", 12), bg=Base2048UI.BUTTON_BACKGROUND,
                      fg=Base2048UI.BUTTON_FOREGROUND, bd=2).pack(pady=4)
        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=10)
        tk.Label(frame, text="Управление", font=("Arial", 12, "bold"),
                 bg=bg, fg=fg).pack()
        tk.Label(frame, text="Стрелки, WASD или ЦФЫВ — перемещение плиток.\n"
                            "В тренажёрах нажимайте на свободные клетки.",
                 font=("Arial", 10), bg=bg, fg=fg, justify="left").pack(pady=8)
        tk.Button(frame, text="Выход", command=self.close, bg="#BBADA0",
                  fg="white", width=12).pack(pady=(5, 0))

    def _open(self, factory):
        if self._active is not None:
            return
        before = set(self.window.winfo_children())
        try:
            app = factory()
        except Exception as exc:
            for child in self.window.winfo_children():
                if child not in before:
                    child.destroy()
            messagebox.showerror("Ошибка запуска", str(exc), parent=self.window)
            return
        self._active = app
        app.window.protocol("WM_DELETE_WINDOW", lambda: self.on_game_close(app))
        app.window.bind("<Destroy>", lambda event: self._mode_destroyed(event, app), add="+")
        self.window.withdraw()

    def run_normal(self):
        self._open(lambda: Game2048UI(NormalGame2048(), "2048 - Normal", self.window))

    def run_easy(self):
        self._open(lambda: Game2048UI(EasyGame2048(), "2048 - Easy", self.window))

    def run_hard(self):
        self._open(lambda: Game2048UI(HardGame2048(), "2048 - Hard", self.window))

    def run_practice_fast(self):
        self._open(lambda: PracticeFastUI(self.window))

    def run_practice_slow(self):
        self._open(lambda: PracticeSlowUI(self.window))

    def on_game_close(self, app):
        if self._active is app:
            app.close()

    def _mode_destroyed(self, event, app):
        if event.widget is app.window and self._active is app:
            self._active = None
            if not self._closing:
                self.window.deiconify()

    def on_solver_close(self, app):
        self.on_game_close(app)

    def close(self):
        self._closing = True
        if self._active is not None:
            self._active.close()
            self._active = None
        self.window.destroy()

    def run(self):
        self.window.mainloop()


if __name__ == "__main__":
    MainHub().run()
