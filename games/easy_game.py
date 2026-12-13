"""Самостоятельный запуск режима Easy игры 2048."""

if __package__ in (None, ""):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.easy import EasyGame2048
from ui.game_ui import Game2048UI


if __name__ == "__main__":
    Game2048UI(EasyGame2048(), "2048 - Easy").run()
