"""Точка входа в fast-тренажёр 2048 и совместимые имена классов."""

if __package__ in (None, ""):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from solvers.training import PracticeFastGame
from ui.solver_ui import PracticeFastUI

__all__ = ["PracticeFastGame", "PracticeFastUI"]


if __name__ == "__main__":
    PracticeFastUI().run()
