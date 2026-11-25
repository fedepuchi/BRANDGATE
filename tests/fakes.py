"""IA local falsa para las pruebas: responde lo que se le indique y registra lo que «vio»."""

from __future__ import annotations

from gatepilot.engine import LocalAIUnavailable


class FakeAI:
    """Cumple el protocolo ``LocalAI`` sin cargar ningún modelo."""

    def __init__(self, replies: list[str] | str = "", status: str = "ready") -> None:
        self.replies = [replies] if isinstance(replies, str) else list(replies)
        self.status = status
        self.detail = ""
        self.model_name = "fake-qwen"
        self.calls: list[tuple[str, str]] = []  # (system, user): lo único que la IA "vio"

    def start(self) -> None:
        pass

    def chat(self, system: str, user: str, *, max_tokens: int = 300, temperature: float = 0.2) -> str:
        if self.status != "ready":
            raise LocalAIUnavailable(self.status)
        self.calls.append((system, user))
        reply = self.replies[min(len(self.calls) - 1, len(self.replies) - 1)]
        if isinstance(reply, Exception):
            raise reply
        return reply

