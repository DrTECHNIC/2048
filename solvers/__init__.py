"""Игровая логика тренажёров и совместимые точки импорта интерфейса."""

from .training import PracticeFastGame, PracticeSlowGame
from ui.solver_ui import PracticeFastUI, PracticeSlowUI

__all__ = ["PracticeFastGame", "PracticeSlowGame", "PracticeFastUI", "PracticeSlowUI"]
