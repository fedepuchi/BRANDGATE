"""Ajustes que se conservan entre arranques (``~/BrandGate/settings.json``). Nunca contiene claves ni datos."""

from __future__ import annotations

import json
from pathlib import Path

from .paths import default_home

DEFAULTS: dict[str, object] = {"lan": False}  # acceso por wifi: apagado salvo que se pida


def _path(home: Path | None) -> Path:
    return (home or default_home()) / "settings.json"


def load(home: Path | None = None) -> dict[str, object]:
    data = dict(DEFAULTS)
    try:
        stored = json.loads(_path(home).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return data
    if isinstance(stored, dict):
        data.update({k: v for k, v in stored.items() if k in DEFAULTS and isinstance(v, type(DEFAULTS[k]))})
    return data


def save(changes: dict[str, object], home: Path | None = None) -> dict[str, object]:
    data = load(home)
    data.update({k: v for k, v in changes.items() if k in DEFAULTS and isinstance(v, type(DEFAULTS[k]))})
    path = _path(home)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1), encoding="utf-8")
    return data
