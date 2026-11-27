# -*- coding: utf-8 -*-
"""База знаний: загрузка продукционных правил из JSON и их валидация."""
import json
from dataclasses import dataclass, field
from typing import Any, List

VALID_OPS = {"eq", "in", "lt", "le", "gt", "ge", "exists", "missing", "not_value"}
VALID_ACTIONS = {"assert", "set", "ask", "print"}
SYM = {"lt": "<", "le": "<=", "gt": ">", "ge": ">="}


@dataclass
class Condition:
    fact: str
    op: str = "eq"
    value: Any = None


@dataclass
class Action:
    kind: str          # assert | set | ask | print
    payload: Any


@dataclass
class Rule:
    rid: str
    priority: int
    conditions: List[Condition]
    actions: List[Action]
    text: str = ""     # IF-THEN представление для объяснения


class KnowledgeBase:
    """Набор правил + начальные факты (аналог deffacts)."""

    def __init__(self, rules: List[Rule], initial_facts: List[List[Any]]) -> None:
        self.rules = rules
        self.initial_facts = initial_facts
        self._index = {r.rid: r for r in rules}

    @classmethod
    def load(cls, path: str) -> "KnowledgeBase":
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        rules, seen = [], set()
        for item in data["rules"]:
            rid = item["id"]
            if rid in seen:
                raise ValueError(f"Дубликат id правила: {rid}")
            seen.add(rid)
            conds = [Condition(c["fact"], c.get("op", "eq"), c.get("value"))
                     for c in item["if"]]
            for c in conds:
                if c.op not in VALID_OPS:
                    raise ValueError(f"{rid}: неизвестный оператор {c.op}")
            actions = []
            for a in item["then"]:
                kind = next(iter(a))
                if kind not in VALID_ACTIONS:
                    raise ValueError(f"{rid}: неизвестное действие {kind}")
                actions.append(Action(kind, a[kind]))
            rule = Rule(rid, int(item.get("priority", 0)), conds, actions)
            rule.text = cls._describe(rule)
            rules.append(rule)
        return cls(rules, data.get("initial_facts", []))

    def get(self, rid: str) -> Rule:
        return self._index[rid]

    @staticmethod
    def _describe(rule: Rule) -> str:
        """Текстовое IF-THEN представление правила (для компоненты объяснения)."""
        parts = []
        for c in rule.conditions:
            if c.op == "missing":
                parts.append(f"нет факта {c.fact}")
            elif c.op == "exists":
                parts.append(f"есть {c.fact}")
            elif c.op == "not_value":
                parts.append(f"нет {c.fact} = {c.value}")
            elif c.op == "in":
                parts.append(f"{c.fact} ∈ {c.value}")
            elif c.op == "eq":
                parts.append(f"{c.fact} = {c.value}")
            else:
                parts.append(f"{c.fact} {SYM[c.op]} {c.value}")
        acts = []
        for a in rule.actions:
            if a.kind in ("assert", "set"):
                acts.append(f"{a.payload[0]} = {a.payload[1]}")
            elif a.kind == "ask":
                acts.append(f"спросить {a.payload['fact']}")
            else:
                acts.append("вывести сообщение")
        return "IF " + " AND ".join(parts) + " THEN " + " AND ".join(acts)