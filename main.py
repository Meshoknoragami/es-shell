"""Точка входа: сборка оболочки ЭС из независимых модулей."""
import argparse

from cli import ConsoleIO, explanation_repl
from conflict_resolution import STRATEGIES, get_strategy
from explanation import ExplanationComponent
from inference_engine import InferenceEngine
from knowledge_base import KnowledgeBase
from working_memory import WorkingMemory


def main() -> None:
    parser = argparse.ArgumentParser(description="Оболочка ЭС (продукционные правила)")
    parser.add_argument("--kb", default="kb_car.json", help="файл базы знаний (JSON)")
    parser.add_argument("--strategy", default="priority", choices=sorted(STRATEGIES),
                        help="стратегия разрешения конфликтов")
    args = parser.parse_args()

    kb = KnowledgeBase.load(args.kb)
    wm = WorkingMemory()
    for name, value in kb.initial_facts:                 # аналог deffacts
        wm.assert_fact(name, value, source="initial")

    engine = InferenceEngine(kb, wm, get_strategy(args.strategy), ConsoleIO())
    engine.run()

    print("\n--- Режим объяснения ---")
    explanation_repl(ExplanationComponent(wm))           # объяснение видит только WM


if __name__ == "__main__":
    main()
