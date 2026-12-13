"""Точка входа в slow-тренажёр 2048 и совместимые имена классов."""

if __package__ in (None, ""):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from solvers.training import PracticeSlowGame
from ui.solver_ui import PracticeSlowUI

__all__ = ["PracticeSlowGame", "PracticeSlowUI"]


if __name__ == "__main__":
    PracticeSlowUI().run()
