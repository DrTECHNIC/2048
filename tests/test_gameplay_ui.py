import tkinter as tk
import unittest
from unittest.mock import patch

from core.normal import NormalGame2048
from ui.game_ui import Game2048UI
from solvers.fast import PracticeFastUI
from solvers.slow import PracticeSlowUI


class GameplayUITests(unittest.TestCase):
    def make_ui(self, cls, *args):
        try:
            probe = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk display unavailable: {exc}")
        probe.destroy()
        app = cls(*args)
        self.addCleanup(app.window.destroy)
        app.window.withdraw()
        return app

    def test_game_starts_with_two_tiles(self):
        app = self.make_ui(Game2048UI, NormalGame2048())
        self.assertEqual(sum(value != 0 for row in app.game_logic.grid for value in row), 2)
        self.assertEqual(sum(cell.cget("text") == "2" for row in app.cells for cell in row), 2)
        self.assertEqual(str(app.score_label.cget("text")), "0")

    def test_victory_is_notified_once_and_reset(self):
        app = self.make_ui(Game2048UI, NormalGame2048())
        with patch("ui.game_ui.messagebox.showinfo") as info:
            for _ in range(2):
                app.game_logic.grid = [[1024, 1024, 0, 0]] + [[0]*4 for _ in range(3)]
                app.move("left")
            self.assertEqual(info.call_count, 1)
            app.start_game()
            app.game_logic.grid = [[1024, 1024, 0, 0]] + [[0]*4 for _ in range(3)]
            app.move("left")
            self.assertEqual(info.call_count, 2)

    def test_terminal_noop_displays_message(self):
        app = self.make_ui(Game2048UI, NormalGame2048())
        app.game_logic.grid = [[2 if (i+j) % 2 == 0 else 4 for j in range(4)] for i in range(4)]
        with patch.object(app, "show_game_over") as over:
            app.move("up")
            app.move("up")
            over.assert_called_once_with(0)
        self.assertTrue(app.game_logic.game_over)

    def test_slow_buttons_and_score(self):
        app = self.make_ui(PracticeSlowUI)
        app.place_tile(0, 0)
        self.assertEqual(str(app.apply_btn.cget("state")), "disabled")
        app.place_tile(0, 1)
        self.assertEqual(str(app.apply_btn.cget("state")), "normal")
        app.undo_placement()
        self.assertEqual(str(app.apply_btn.cget("state")), "disabled")
        self.assertEqual(str(app.undo_btn.cget("state")), "normal")
        app.place_tile(0, 1)
        app.apply_best_move()
        self.assertEqual(str(app.score_label.cget("text")), "Счёт: 4")
        app.reset_game()
        self.assertEqual(str(app.score_label.cget("text")), "Счёт: 0")
        self.assertEqual(str(app.undo_btn.cget("state")), "disabled")
        self.assertEqual(str(app.apply_btn.cget("state")), "disabled")

    def test_fast_instruction_and_score(self):
        app = self.make_ui(PracticeFastUI)
        app.place_tile(0, 0)
        self.assertIn("ещё одну", str(app.direction_label.cget("text")))
        app.place_tile(0, 1)
        self.assertEqual(str(app.score_label.cget("text")), "Счёт: 4")
        app.reset_game()
        self.assertEqual(str(app.score_label.cget("text")), "Счёт: 0")


if __name__ == "__main__":
    unittest.main()
