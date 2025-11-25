from __future__ import annotations

from collections.abc import Callable, Iterable


class DungeonMaster:
    """Very small wrapper around an LLM for narrating combat.

    The implementation is intentionally lightweight so that the project does
    not *require* external dependencies.  By default it simply concatenates
    events into a short narration.  If you wish, you can plug in a real
    OpenAI client by providing a custom ``narrate_func``.
    """

    def __init__(self, narrate_func: Callable[[str], str] | None = None) -> None:
        self._narrate_func = narrate_func or self._default_narrate

    def narrate_combat(self, events: Iterable[str]) -> str:
        """Return a narration string for a sequence of combat events."""
        text = "\n".join(events)
        prompt = f"Narrate the following combat in a dramatic but concise way:\n{text}"
        return self._narrate_func(prompt)

    @staticmethod
    def _default_narrate(prompt: str) -> str:
        """Fallback narration that does not call any external API."""
        return f"[DungeonMaster narration]\n{prompt}\n(Connect a real LLM client to improve this.)"
