"""Запуск главного меню 2048."""

import sys
from tkinter import TclError

from hubs.main_hub import MainHub


def main():
    """Запускает приложение и возвращает код завершения."""
    try:
        MainHub().run()
    except TclError as exc:
        print("Не удалось запустить интерфейс: {}".format(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
