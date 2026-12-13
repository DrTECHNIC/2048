"""Самостоятельный запуск режима Hard игры 2048."""

if __package__ in (None, ""):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.hard import HardGame2048
from ui.game_ui import Game2048UI


if __name__ == "__main__":
    Game2048UI(HardGame2048(), "2048 - Hard").run()
