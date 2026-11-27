"""Механизм логического вывода (МЛВ): прямой вывод по рабочей памяти.
Не хранит собственных данных о выводе — всё пишет в WorkingMemory."""
import re
from typing import List, Optional, Tuple

from conflict_resolution import Activation, Strategy
from knowledge_base import Condition, KnowledgeBase, Rule
from working_memory import Fact, TraceEntry, WorkingMemory


class InferenceEngine:
    """Цикл «сопоставление -> разрешение конфликтов -> срабатывание»."""

    def __init__(self, kb: KnowledgeBase, wm: WorkingMemory,
                 strategy: Strategy, io) -> None:
        self.kb, self.wm, self.strategy, self.io = kb, wm, strategy, io

    def run(self) -> None:
        fired = set()          # рефракция: каждое правило срабатывает один раз
        seq = 0
        while True:
            agenda = []
            for rule in self.kb.rules:
                if rule.rid in fired:
                    continue
                ok, matched = self._match_rule(rule)
                if ok:
                    seq += 1
                    agenda.append(Activation(rule, matched, seq))
            if not agenda:
                break
            act = self.strategy.resolve(agenda, self.wm)
            fired.add(act.rule.rid)
            self._fire(act)

    # --- сопоставление условий с рабочей памятью ---
    def _match(self, cond: Condition) -> Tuple[bool, List[Fact]]:
        facts = self.wm.facts(cond.fact)
        if cond.op == "missing":
            return (not facts, [])
        if cond.op == "not_value":
            return (all(f.value != cond.value for f in facts), [])
        if cond.op == "exists":
            return (bool(facts), facts)
        preds = {
            "eq": lambda v: v == cond.value,
            "in": lambda v: v in cond.value,
            "lt": lambda v: isinstance(v, (int, float)) and v < cond.value,
            "le": lambda v: isinstance(v, (int, float)) and v <= cond.value,
            "gt": lambda v: isinstance(v, (int, float)) and v > cond.value,
            "ge": lambda v: isinstance(v, (int, float)) and v >= cond.value,
        }
        matched = [f for f in facts if preds[cond.op](f.value)]
        return (bool(matched), matched)

    def _match_rule(self, rule: Rule) -> Tuple[bool, List[Fact]]:
        matched: List[Fact] = []
        for cond in rule.conditions:          # условия соединены операцией И
            ok, part = self._match(cond)
            if not ok:
                return (False, [])
            matched.extend(part)
        return (True, matched)

    # --- срабатывание правила ---
    def _fire(self, act: Activation) -> None:
        conclusions: List[Fact] = []
        for action in act.rule.actions:
            if action.kind in ("assert", "set"):
                name, value = action.payload
                fn = self.wm.assert_fact if action.kind == "assert" else self.wm.set_fact
                conclusions.append(fn(name, value, source="rule", rule_id=act.rule.rid))
            elif action.kind == "ask":
                p = action.payload
                if p["kind"] == "int":
                    value = self.io.ask_int(p["question"], p["min"], p["max"])
                else:
                    value = self.io.ask_choice(p["question"], p["options"])
                conclusions.append(self.wm.assert_fact(
                    p["fact"], value, source="user",
                    rule_id=act.rule.rid, note=p["question"]))
            else:  # print
                self.io.notify(self._render(action.payload))
        self.wm.add_trace(TraceEntry(len(self.wm.journal) + 1, act.rule.rid,
                                     act.rule.text, act.matched, conclusions,
                                     self.strategy.name))

    def _render(self, text: str) -> str:
        """Подставляет значения фактов в шаблон сообщения {имя_факта}."""
        def sub(m):
            vals = self.wm.values(m.group(1))
            return str(vals[0]) if vals else m.group(0)
        return re.sub(r"\{([^{}]+)\}", sub, text)
