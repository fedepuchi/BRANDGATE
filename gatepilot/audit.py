"""Registro de auditoría local (F2.6): qué salió y por qué, **sin guardar valores crudos**.

Se guardan fecha, modo, perfil, decisión, categorías (conteos) y la huella SHA-256 del texto saneado.
"""

from __future__ import annotations

import hashlib
import json
import os
import threading
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path


def default_home() -> Path:
    return Path(os.environ.get("GATEPILOT_HOME", Path.home() / "GatePilot"))


class AuditLog:
    def __init__(self, home: Path | None = None) -> None:
        self.path = (home or default_home()) / "audit.jsonl"
        self._lock = threading.Lock()

    def record(self, *, mode: str, model: str, profile: str, plan: str, decision: str,
               sanitized_text: str, categories: list[str], confirmed: bool, sent: bool) -> dict[str, object]:
        entry: dict[str, object] = {
            "ts": datetime.now(UTC).isoformat(timespec="seconds"),
            "mode": mode,
            "model": model,
            "profile": profile,
            "plan": plan,
            "decision": decision,
            "categories": dict(Counter(categories)),
            "sent": sent,
            "confirmed": confirmed,
            "chars": len(sanitized_text),
            "sha256": hashlib.sha256(sanitized_text.encode()).hexdigest()[:16],
        }
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
            try:
                os.chmod(self.path, 0o600)
            except OSError:
                pass
        return entry

    def read(self, limit: int = 50) -> list[dict[str, object]]:
        if not self.path.exists():
            return []
        lines = self.path.read_text(encoding="utf-8").splitlines()[-limit:]
        out = []
        for line in lines:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return list(reversed(out))

    def clear(self) -> None:
        with self._lock:
            if self.path.exists():
                self.path.unlink()
