"""Проверки изоляции и жизненного цикла дочернего процесса."""

import multiprocessing as mp
import os
import time
import unittest

from core.normal import NormalGame2048
from ui.game_worker import GameWorker


class WorkerGame(NormalGame2048):
    def identify(self):
        self.score += 1
        return os.getpid()

    def fail(self):
        self.score = 999
        raise ValueError("test error")

    def crash(self):
        os._exit(1)


class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.worker = GameWorker()
        self.addCleanup(self.worker.close)

    def response(self):
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            response = self.worker.poll()
            if response is not None:
                return response
            time.sleep(0.005)
        self.fail("Рабочий процесс не ответил")

    def test_isolation_and_reuse(self):
        game = WorkerGame()
        self.worker.request(game, "identify", ())
        success, updated, pid = self.response()
        self.assertTrue(success)
        self.assertNotEqual(pid, os.getpid())
        self.assertEqual(game.score, 0)
        self.assertEqual(updated.score, 1)
        self.worker.request(updated, "identify", ())
        success, updated, next_pid = self.response()
        self.assertTrue(success)
        self.assertEqual(next_pid, pid)
        self.assertEqual(updated.score, 2)

    def test_error_does_not_prevent_next_operation(self):
        game = WorkerGame()
        self.worker.request(game, "fail", ())
        success, message, _ = self.response()
        self.assertFalse(success)
        self.assertIn("test error", message)
        self.assertEqual(game.score, 0)
        self.worker.request(game, "identify", ())
        self.assertTrue(self.response()[0])

    def test_unexpected_exit_and_cleanup(self):
        pid = self.worker._process.pid
        self.worker.request(WorkerGame(), "crash", ())
        with self.assertRaisesRegex(RuntimeError, "без результата"):
            self.response()
        self.worker.close()
        self.worker.close()
        self.assertNotIn(pid, [child.pid for child in mp.active_children()])

    def test_reject_overlapping_requests(self):
        self.worker.request(WorkerGame(), "identify", ())
        with self.assertRaises(RuntimeError):
            self.worker.request(WorkerGame(), "identify", ())
        self.assertTrue(self.response()[0])
