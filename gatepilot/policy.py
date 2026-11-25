"""Motor de políticas determinista (ADR 0001): convierte hallazgos en acciones según el perfil.

Las reglas deciden; la IA aconseja. Con el plan gratuito de Gemini el perfil efectivo es **Estricto**
(docs/07-proveedores-api.md): Google puede usar y revisar lo que se envía y pide no enviar datos personales.
"""

from __future__ import annotations

from .core.models import ACTION_ORDER, Action, Finding

PROFILES = ("personal", "equilibrado", "estricto")
PLANS = ("gratuito", "pago")

# categoría (o familia con '*') -> (personal, equilibrado, estricto). Tabla de docs/03-pipeline-de-analisis.md.
TABLE: dict[str, tuple[Action, Action, Action]] = {
    "credencial.*": ("bloquear", "bloquear", "bloquear"),
    "financiero.*": ("ofuscar", "ofuscar", "bloquear"),
    "identificador.cedula": ("ofuscar", "ofuscar", "bloquear"),
    "identificador.ruc": ("ofuscar", "ofuscar", "bloquear"),
    "identificador.nombre": ("avisar", "ofuscar", "ofuscar"),
    "identificador.telefono": ("avisar", "ofuscar", "ofuscar"),
    "identificador.email": ("avisar", "ofuscar", "ofuscar"),
    "tecnico.*": ("avisar", "ofuscar", "ofuscar"),
    "marketing.lista_contactos": ("bloquear", "bloquear", "bloquear"),
    "marketing.lanzamiento": ("avisar", "confirmar", "bloquear"),
    "marketing.persona_real_en_imagen": ("avisar", "confirmar", "bloquear"),
    "legal.menores": ("avisar", "confirmar", "confirmar"),
    "legal.marca_imitacion": ("avisar", "confirmar", "confirmar"),
    "legal.*": ("avisar", "avisar", "avisar"),
    "calidad.*": ("avisar", "avisar", "avisar"),
}


def effective_profile(profile: str, plan: str) -> tuple[str, bool]:
    """Devuelve (perfil efectivo, forzado por el plan)."""
    if profile not in PROFILES:
        profile = "estricto"
    if plan != "pago":
        return "estricto", profile != "estricto"
    return profile, False


def action_for(category: str, profile: str) -> Action:
    idx = PROFILES.index(profile)
    row = TABLE.get(category) or TABLE.get(category.split(".")[0] + ".*")
    if row is None:
        return "bloquear" if profile == "estricto" else "confirmar"  # categoría desconocida: lo más restrictivo
    return row[idx]


def assign_actions(findings: list[Finding], profile: str) -> None:
    for f in findings:
        f.action = action_for(f.category, profile)


def strongest(findings: list[Finding]) -> Action:
    best: Action = "permitir"
    for f in findings:
        if ACTION_ORDER[f.action] > ACTION_ORDER[best]:
            best = f.action
    return best
