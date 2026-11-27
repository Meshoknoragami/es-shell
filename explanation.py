"""Компонента объяснения. НЕ зависит от МЛВ и БЗ: читает только рабочую
память (факты + журнал трассировки), поэтому связана с ними слабо."""
from typing import List, Optional, Set

from working_memory import WorkingMemory


class ExplanationComponent:
    def __init__(self, wm: WorkingMemory) -> None:
        self.wm = wm

    def explain(self, name: str) -> str:
        """Рекурсивное объяснение «как получен факт» по журналу WM."""
        facts = self.wm.facts(name)
        if not facts:
            return f"Факт '{name}' отсутствует в рабочей памяти."
        lines: List[str] = []
        seen: Set[int] = set()
        for fact in facts:
            self._explain_fact(fact, 0, lines, seen)
        return "\n".join(lines)

    def _explain_fact(self, fact, depth: int, lines: List[str], seen: Set[int]) -> None:
        pad = "    " * depth
        if fact.fid in seen:
            lines.append(f"{pad}{fact.name} = {fact.value} (см. выше)")
            return
        seen.add(fact.fid)
        if fact.source == "user":
            lines.append(f"{pad}{fact.name} = {fact.value} — ответ пользователя "
                         f"на вопрос: «{fact.note}»")
            return
        if fact.source == "initial":
            lines.append(f"{pad}{fact.name} = {fact.value} — начальный факт")
            return
        entry = self.wm.entry_by_fact(fact.fid)
        if entry is None:
            lines.append(f"{pad}{fact.name} = {fact.value} — источник неизвестен")
            return
        lines.append(f"{pad}{fact.name} = {fact.value} — выведено правилом "
                     f"{entry.rule_id} (шаг {entry.step}, стратегия {entry.strategy}):")
        lines.append(f"{pad}    {entry.rule_text}")
        for premise in entry.premises:
            self._explain_fact(premise, depth + 1, lines, seen)

    def facts_report(self) -> str:
        return "\n".join(f"[f{f.fid}] {f.name} = {f.value}  ({f.source})"
                         for f in self.wm.all_facts())

    def trace_report(self) -> str:
        return "\n".join(
            f"шаг {e.step} [{e.strategy}] {e.rule_id}: {e.rule_text} "
            f"=> {', '.join(f.name for f in e.conclusions)}"
            for e in self.wm.journal)
