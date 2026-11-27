"""Рабочая память (Working Memory): факты + журнал трассировки вывода.
Единственный источник данных для компоненты объяснения."""
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class Fact:
    """Один факт рабочей памяти."""
    fid: int                      # порядковый номер (для стратегии recency)
    name: str
    value: Any
    source: str                   # 'initial' | 'user' | 'rule'
    rule_id: Optional[str] = None
    note: Optional[str] = None    # текст вопроса, если факт получен от пользователя


@dataclass
class TraceEntry:
    """Запись журнала: какое правило сработало, на каких посылках, что вывело."""
    step: int
    rule_id: str
    rule_text: str                # человекочитаемое IF-THEN (кладёт движок)
    premises: List[Fact]
    conclusions: List[Fact]
    strategy: str


class WorkingMemory:
    """Хранилище фактов (имя -> список значений, как multi-fact в CLIPS) и журнал."""

    def __init__(self) -> None:
        self._facts: Dict[str, List[Fact]] = {}
        self._journal: List[TraceEntry] = []
        self._counter: int = 0

    # --- запись ---
    def assert_fact(self, name: str, value: Any, source: str = "rule",
                    rule_id: Optional[str] = None, note: Optional[str] = None) -> Fact:
        self._counter += 1
        fact = Fact(self._counter, name, value, source, rule_id, note)
        self._facts.setdefault(name, []).append(fact)
        return fact

    def set_fact(self, name: str, value: Any, **kw) -> Fact:
        """Заменяет все прежние значения факта (аналог retract + assert)."""
        self._facts.pop(name, None)
        return self.assert_fact(name, value, **kw)

    def add_trace(self, entry: TraceEntry) -> None:
        self._journal.append(entry)

    # --- чтение (используется движком И объяснением) ---
    def facts(self, name: str) -> List[Fact]:
        return list(self._facts.get(name, []))

    def values(self, name: str) -> List[Any]:
        return [f.value for f in self._facts.get(name, [])]

    def has(self, name: str) -> bool:
        return bool(self._facts.get(name))

    def all_facts(self) -> List[Fact]:
        return sorted((f for lst in self._facts.values() for f in lst),
                      key=lambda f: f.fid)

    @property
    def journal(self) -> List[TraceEntry]:
        return list(self._journal)

    def entry_by_fact(self, fid: int) -> Optional[TraceEntry]:
        """Находит запись журнала, породившую факт с данным fid."""
        for entry in self._journal:
            if any(f.fid == fid for f in entry.conclusions):
                return entry
        return None