import io
import unittest
from contextlib import redirect_stderr
from tkinter import TclError
from unittest.mock import patch

from main import main


class MainTests(unittest.TestCase):
    def test_normal_exit(self):
        with patch("main.MainHub") as hub:
            self.assertEqual(main(), 0)
            hub.return_value.run.assert_called_once_with()

    def test_display_error(self):
        output = io.StringIO()
        with patch("main.MainHub", side_effect=TclError("no display")), redirect_stderr(output):
            self.assertEqual(main(), 1)
        self.assertIn("no display", output.getvalue())

    def test_unexpected_error_is_not_hidden(self):
        with patch("main.MainHub", side_effect=RuntimeError("unexpected")):
            with self.assertRaisesRegex(RuntimeError, "unexpected"):
                main()
