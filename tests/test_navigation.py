"""Проверки жизненного цикла окон и фоновых игровых операций."""

import threading
import time
import tkinter as tk
import unittest
from unittest.mock import patch

from core.normal import NormalGame2048
from hubs.main_hub import MainHub
from ui.game_ui import Game2048UI


class BlockingGame(NormalGame2048):
    started = threading.Event()
    released = threading.Event()

    def make_move(self, direction):
        self.worker_thread = threading.get_ident()
        self.started.set()
        if not self.released.wait(5):
            raise RuntimeError("Ожидание теста превышено")
        self.score += 100
        return True


class FailingGame(NormalGame2048):
    def make_move(self, direction):
        self.score = 999
        raise RuntimeError("Ошибка тестовой операции")


class NavigationTests(unittest.TestCase):
    def setUp(self):
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest("Tk display unavailable: {}".format(exc))
        root.destroy()

    def wait_for(self, window, predicate):
        deadline = time.monotonic() + 5
        while not predicate() and time.monotonic() < deadline:
            window.update()
            time.sleep(0.005)
        self.assertTrue(predicate())

    def make_app(self, model):
        app = Game2048UI(model)
        self.addCleanup(app.close)
        app.window.withdraw()
        self.wait_for(app.window, lambda: not app.busy)
        return app

    def make_blocking_app(self):
        BlockingGame.started.clear()
        BlockingGame.released.clear()
        app = self.make_app(BlockingGame())
        self.addCleanup(BlockingGame.released.set)
        return app

    def test_all_modes_return_to_same_root_without_nested_loop(self):
        hub = MainHub()
        self.addCleanup(hub.close)
        with patch.object(tk.Toplevel, "mainloop", side_effect=AssertionError("nested loop")):
            for launch in (hub.run_normal, hub.run_easy, hub.run_hard,
                           hub.run_practice_fast, hub.run_practice_slow):
                launch()
                app = hub._active
                self.assertIsInstance(app.window, tk.Toplevel)
                self.assertIs(app.window.master, hub.window)
                self.assertEqual(hub.window.state(), "withdrawn")
                self.wait_for(hub.window, lambda: not app.busy)
                # Повторный вызов не должен создавать второй режим.
                launch()
                self.assertIs(hub._active, app)
                app.menu_btn.invoke()
                self.assertIsNone(hub._active)
                self.assertEqual(hub.window.state(), "normal")
                self.assertTrue(app._closed)

    def test_window_manager_close_returns_to_hub(self):
        hub = MainHub()
        self.addCleanup(hub.close)
        hub.run_practice_fast()
        app = hub._active
        # Выполняем тот же Tcl-обработчик, который зарегистрирован для кнопки закрытия.
        app.window.tk.call(app.window.protocol("WM_DELETE_WINDOW"))
        self.assertIsNone(hub._active)
        self.assertEqual(hub.window.state(), "normal")

    def test_pending_action_does_not_block_event_loop_or_accept_second_move(self):
        app = self.make_blocking_app()
        app.move("left")
        self.wait_for(app.window, BlockingGame.started.is_set)
        self.assertTrue(app.busy)
        self.assertEqual(app.game_logic.score, 0)
        self.assertTrue(all(str(button.cget("state")) == "disabled" for button in app._buttons))
        future = app._future
        app.move("right")
        app.start_game()
        self.assertIs(app._future, future)
        tick = []
        app.window.after(0, lambda: tick.append(True))
        self.wait_for(app.window, lambda: bool(tick))
        BlockingGame.released.set()
        self.wait_for(app.window, lambda: not app.busy)
        self.assertEqual(app.game_logic.score, 100)
        self.assertNotEqual(app.game_logic.worker_thread, threading.get_ident())
        self.assertEqual(str(app.score_label.cget("text")), "100")
        self.assertTrue(all(str(button.cget("state")) == "normal" for button in app._buttons))

    def test_close_during_action_drops_result(self):
        app = self.make_blocking_app()
        app.move("left")
        self.wait_for(app.window, BlockingGame.started.is_set)
        future = app._future
        app.close()
        self.assertTrue(app._closed)
        self.assertIsNone(app._poll_id)
        self.assertFalse(app.busy)
        BlockingGame.released.set()
        future.result(timeout=5)
        self.assertEqual(app.game_logic.score, 0)

    def test_failed_action_preserves_live_state_and_unlocks_controls(self):
        app = self.make_app(FailingGame())
        with patch("ui.base_ui.messagebox.showerror") as error:
            app.move("left")
            self.wait_for(app.window, lambda: not app.busy)
            error.assert_called_once()
        self.assertEqual(app.game_logic.score, 0)
        self.assertTrue(all(str(button.cget("state")) == "normal" for button in app._buttons))

    def test_close_hub_while_mode_is_open(self):
        hub = MainHub()
        hub.run_easy()
        app = hub._active
        hub.close()
        self.assertTrue(app._closed)
        self.assertIsNone(app._poll_id)
        self.assertFalse(app.busy)
        self.assertIsNone(hub._active)


if __name__ == "__main__":
    unittest.main()
