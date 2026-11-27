"""Стратегии разрешения конфликтов (паттерн «Стратегия»).
Активация = правило, все условия которого выполнены в рабочей памяти."""
import random
from dataclasses import dataclass
from typing import List

from knowledge_base import Rule
from working_memory import Fact, WorkingMemory


@dataclass
class Activation:
    rule: Rule
    matched: List[Fact]   # факты, удовлетворившие условиям
    seq: int              # порядок появления активации (для FIFO/LIFO)


class Strategy:
    name = "base"

    def resolve(self, agenda: List[Activation], wm: WorkingMemory) -> Activation:
        raise NotImplementedError


class PriorityStrategy(Strategy):
    """По приоритету правила (аналог salience в CLIPS)."""
    name = "priority"

    def resolve(self, agenda, wm):
        return max(agenda, key=lambda a: (a.rule.priority,
                                          len(a.rule.conditions), a.rule.rid))


class SpecificityStrategy(Strategy):
    """Более специфичное правило (больше условий) — раньше."""
    name = "specificity"

    def resolve(self, agenda, wm):
        return max(agenda, key=lambda a: (len(a.rule.conditions),
                                          a.rule.priority, a.rule.rid))


class RecencyStrategy(Strategy):
    """По новизне данных: чьи посылки добавлены в WM позже (аналог LEX/MEA)."""
    name = "recency"

    def resolve(self, agenda, wm):
        return max(agenda, key=lambda a: (max((f.fid for f in a.matched), default=0),
                                          a.rule.priority, a.rule.rid))


class FIFOStrategy(Strategy):
    """Первая появившаяся активация (аналог breadth в CLIPS)."""
    name = "fifo"

    def resolve(self, agenda, wm):
        return min(agenda, key=lambda a: a.seq)


class LIFOStrategy(Strategy):
    """Последняя появившаяся активация (аналог depth в CLIPS)."""
    name = "lifo"

    def resolve(self, agenda, wm):
        return max(agenda, key=lambda a: a.seq)


class RandomStrategy(Strategy):
    """Случайный выбор (аналог random в CLIPS)."""
    name = "random"

    def resolve(self, agenda, wm):
        return random.choice(agenda)


STRATEGIES = {s.name: s for s in (PriorityStrategy, SpecificityStrategy,
                                  RecencyStrategy, FIFOStrategy,
                                  LIFOStrategy, RandomStrategy)}


def get_strategy(name: str) -> Strategy:
    if name not in STRATEGIES:
        raise ValueError(f"Неизвестная стратегия: {name}")
    return STRATEGIES[name]()