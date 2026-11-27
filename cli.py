"""Консольный интерфейс: ввод ответов и REPL объяснения."""


class ConsoleIO:
    """Реализация IO-интерфейса, который ожидает движок."""

    def ask_int(self, question: str, lo: int, hi: int) -> int:
        while True:
            try:
                val = int(input(f"{question} "))
            except ValueError:
                val = None
            if val is not None and lo <= val <= hi:
                return val
            print(f"Ошибка! Введите целое число от {lo} до {hi}.")

    def ask_choice(self, question: str, options: list) -> str:
        while True:
            val = input(f"{question} [{'/'.join(options)}] ").strip()
            if val in options:
                return val
            print(f"Ошибка! Введите одно из: {', '.join(options)}.")

    def notify(self, text: str) -> None:
        print(text)


HELP = ("Команды: facts — список фактов; trace — журнал вывода; "
        "explain <имя_факта> — объяснение; exit — выход.")


def explanation_repl(expl) -> None:
    print(HELP)
    while True:
        line = input("ЭС> ").strip()
        if not line:
            continue
        parts = line.split(maxsplit=1)
        cmd = parts[0].lower()
        if cmd in ("exit", "выход"):
            break
        if cmd in ("facts", "факты"):
            print(expl.facts_report())
        elif cmd in ("trace", "трасса"):
            print(expl.trace_report())
        elif cmd in ("explain", "объясни") and len(parts) > 1:
            print(expl.explain(parts[1]))
        else:
            print(HELP)
