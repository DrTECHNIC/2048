"""Самостоятельный запуск режима Normal игры 2048."""

if __package__ in (None, ""):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.normal import NormalGame2048
from ui.game_ui import Game2048UI


if __name__ == "__main__":
    Game2048UI(NormalGame2048(), "2048 - Normal").run()
