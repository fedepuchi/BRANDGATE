"""Modelos de datos de la aduana (ver docs/01-arquitectura.md).

Los valores originales de los datos sensibles **no** viajan en estos objetos: solo posiciones y
categorías. Los valores viven en la bóveda (``gatepilot.vault``).
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Action = Literal["permitir", "avisar", "ofuscar", "confirmar", "bloquear"]
Kind = Literal["dato", "legal", "calidad"]

# Precedencia fija: bloquear > confirmar > ofuscar > avisar > permitir (docs/03).
ACTION_ORDER: dict[str, int] = {"permitir": 0, "avisar": 1, "ofuscar": 2, "confirmar": 3, "bloquear": 4}


class Finding(BaseModel):
    id: str
    kind: Kind
    category: str
    start: int
    end: int
    confidence: float
    source: str = "regla"  # regla | heuristica
    severity: str = "media"  # baja | media | alta | critica
    label: str = ""
    reason: str = ""
    action: Action = "avisar"
    marker: str | None = None
    suggestion: str | None = None


class Decision(BaseModel):
    action: Action
    profile: str  # perfil efectivo
    profile_requested: str
    plan: str
    forced_by_plan: bool
    requires_confirmation: bool
    reasons: list[str] = Field(default_factory=list)  # ids de hallazgos
    summary: str = ""
    rescan_failed: bool = False


class AnalysisResult(BaseModel):
    findings: list[Finding]
    decision: Decision
    sanitized_text: str
    questions: list[dict[str, str]] = Field(default_factory=list)
    markers: dict[str, str] = Field(default_factory=dict)  # marcador -> categoría (sin valores)
    ai_local: dict[str, object] = Field(default_factory=dict)
    lang: str = "es"
