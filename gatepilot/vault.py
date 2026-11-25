"""Bóveda local: seudonimización reversible con marcadores y rehidratación (ADR 0002).

Guarda en memoria, por conversación, la correspondencia ``marcador -> valor``. El mismo valor recibe
siempre el mismo marcador. **No** se rehidrata dentro de URLs ni de imágenes de la respuesta (vía de
exfiltración, docs/10-seguridad-y-amenazas.md).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

MARKER_NAMES = {
    "identificador.cedula": "CEDULA",
    "identificador.ruc": "RUC",
    "identificador.email": "EMAIL",
    "identificador.telefono": "TELEFONO",
    "identificador.nombre": "PERSONA",
    "tecnico.ip": "IP",
    "financiero.tarjeta": "TARJETA",
    "financiero.cuenta": "CUENTA",
    "financiero.iban": "IBAN",
}

_MARKER_RX = re.compile(
    r"\[\s*(" + "|".join(sorted(set(MARKER_NAMES.values()))) + r")[ _\-]?(\d+)\s*\]|"
    r"\b(" + "|".join(sorted(set(MARKER_NAMES.values()))) + r")_(\d+)\b",
    re.IGNORECASE,
)
# Zonas donde NUNCA se restituye un valor: enlaces e imágenes de markdown y direcciones sueltas.
_PROTECTED_RX = re.compile(r"!?\[[^\]]*\]\([^)]*\)|https?://\S+|www\.\S+")


def normalize(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lower())


@dataclass
class Vault:
    values: dict[str, str] = field(default_factory=dict)  # marcador -> valor original
    _by_value: dict[tuple[str, str], str] = field(default_factory=dict)
    _counters: dict[str, int] = field(default_factory=dict)

    def marker_for(self, category: str, value: str) -> str:
        name = MARKER_NAMES.get(category)
        if name is None:
            raise KeyError(category)
        key = (name, normalize(value))
        if key in self._by_value:
            return self._by_value[key]
        n = self._counters.get(name, 0) + 1
        self._counters[name] = n
        marker = f"[{name}_{n}]"
        self._by_value[key] = marker
        self.values[marker] = value
        return marker

    def fork(self) -> Vault:
        """Copia de trabajo: un análisis no ensucia la bóveda hasta que se envía."""
        other = Vault()
        other.values = dict(self.values)
        other._by_value = dict(self._by_value)
        other._counters = dict(self._counters)
        return other

    def commit(self, other: Vault) -> None:
        self.values = dict(other.values)
        self._by_value = dict(other._by_value)
        self._counters = dict(other._counters)

    def segments(self, text: str) -> tuple[list[dict[str, str]], list[str]]:
        """Parte la respuesta en trozos: ``text`` (tal cual), ``restored`` (valor restituido) y ``marker``
        (marcador sin resolver). Devuelve (trozos, marcadores sin resolver)."""
        protected = [(m.start(), m.end()) for m in _PROTECTED_RX.finditer(text)]
        unresolved: list[str] = []
        out: list[dict[str, str]] = []
        pos = 0

        def push(kind: str, value: str, marker: str = "") -> None:
            if kind == "text" and out and out[-1]["t"] == "text":
                out[-1]["v"] += value
            elif value or kind != "text":
                out.append({"t": kind, "v": value, "m": marker})

        for m in _MARKER_RX.finditer(text):
            if any(a <= m.start() < b for a, b in protected):
                continue
            name = (m.group(1) or m.group(3)).upper()
            num = m.group(2) or m.group(4)
            marker = f"[{name}_{int(num)}]"
            push("text", text[pos : m.start()])
            if marker in self.values:
                push("restored", self.values[marker], marker)
            else:
                unresolved.append(marker)
                push("marker", m.group(0), marker)
            pos = m.end()
        push("text", text[pos:])
        return out, unresolved

    def rehydrate(self, text: str) -> tuple[str, list[str]]:
        """Restituye los valores originales. Devuelve (texto, marcadores sin resolver)."""
        parts, unresolved = self.segments(text)
        return "".join(p["v"] for p in parts), unresolved
