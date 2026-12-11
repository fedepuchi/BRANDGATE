"""Dónde guarda sus cosas BrandGate en la computadora (registro de auditoría, ajustes y modelo)."""

from __future__ import annotations

import os
from pathlib import Path

from . import APP_NAME

LEGACY_NAME = "GatePilot"  # nombre anterior: si ya existe su carpeta, se sigue usando para no perder nada


def default_home() -> Path:
    env = os.environ.get("GATEPILOT_HOME", "").strip()
    if env:
        return Path(env).expanduser()
    new, old = Path.home() / APP_NAME, Path.home() / LEGACY_NAME
    return old if old.is_dir() and not new.exists() else new
