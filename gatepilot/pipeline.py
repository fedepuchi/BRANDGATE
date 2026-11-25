"""Pipeline de la aduana: detecta, decide, sanea y vuelve a escanear (docs/03-pipeline-de-analisis.md).

Cerrado ante el fallo (ADR 0005): después de sanear, el texto final se escanea otra vez; si aún queda un dato
que la política bloquearía u ofuscaría, el envío se bloquea.
"""

from __future__ import annotations

from .core import i18n
from .core.models import AnalysisResult, Decision, Finding
from .detectors import heuristics as H
from .detectors.patterns import Hit, run_data_detectors
from .policy import assign_actions, effective_profile, strongest
from .vault import MARKER_NAMES, Vault

AI_LOCAL = {
    "available": False,
    "note_es": "Los datos personales se detectan solo con reglas (piloto). Cada envío pide confirmación explícita.",
    "note_en": "Personal data is detected with rules only (pilot). Every send needs explicit confirmation.",
}


def _collect(text: str) -> tuple[list[Hit], list[tuple[Hit, list[str]]]]:
    data = run_data_detectors(text)
    names = H.find_names(text)
    # Los nombres no pueden pisar datos más específicos (p. ej. dentro de un correo).
    from .detectors.patterns import resolve_overlaps

    data = resolve_overlaps(data + names)
    contact_list = H.find_contact_list(text, data)
    if contact_list is not None:
        data = [h for h in data if not (h.start >= contact_list.start and h.end <= contact_list.end)]
        data.append(contact_list)
    data.extend(H.find_real_person_in_image(text, data))
    data.extend(H.find_launch(text))
    legal = H.find_legal(text)
    quality = H.find_quality(text)
    return data + legal, quality


def _to_finding(hit: Hit, idx: int, lang: str, text: str) -> Finding:
    detail = {"n": hit.detail or "?"} if hit.category == "marketing.lista_contactos" else {}
    suggestion = H.contact_schema(text, hit) if hit.category == "marketing.lista_contactos" else None
    return Finding(
        id=f"f{idx}",
        kind=hit.kind,  # type: ignore[arg-type]
        category=hit.category,
        start=hit.start,
        end=hit.end,
        confidence=round(hit.confidence, 2),
        source=hit.source,
        severity=hit.severity,
        label=i18n.label(hit.category, lang),
        reason=i18n.reason(hit.category, lang, **detail),
        suggestion=suggestion,
    )


def leftover_data(text: str, *, profile: str = "estricto", plan: str = "gratuito") -> list[str]:
    """Categorías de datos que la política ofuscaría o bloquearía y que siguen visibles en ``text``."""
    eff, _ = effective_profile(profile, plan)
    probe = [_to_finding(h, 0, "es", text) for h in _collect(text)[0] if h.kind == "dato"]
    assign_actions(probe, eff)
    return [p.category for p in probe if p.action in ("ofuscar", "bloquear")]


def analyze_with_vault(
    text: str, *, profile: str = "estricto", plan: str = "gratuito", lang: str = "es", vault: Vault | None = None
) -> tuple[AnalysisResult, Vault]:
    lang = lang if lang in i18n.LANGS else "es"
    scratch = vault.fork() if vault is not None else Vault()
    eff, forced = effective_profile(profile, plan)

    hits, quality = _collect(text)
    findings: list[Finding] = []
    questions: list[dict[str, str]] = []
    for i, hit in enumerate(sorted(hits, key=lambda h: (h.start, h.end)), start=1):
        findings.append(_to_finding(hit, i, lang, text))
    base = len(findings)
    for j, (hit, keys) in enumerate(quality, start=1):
        findings.append(_to_finding(hit, base + j, lang, text))
        for k in keys:
            q = i18n.question(k, lang)
            if q not in questions:
                questions.append(q)

    assign_actions(findings, eff)

    # Saneamiento: de atrás hacia adelante para no mover las posiciones.
    sanitized = text
    markers: dict[str, str] = {}
    for f in sorted((f for f in findings if f.kind == "dato"), key=lambda f: f.start, reverse=True):
        if f.action == "ofuscar" and f.category in MARKER_NAMES:
            f.marker = scratch.marker_for(f.category, text[f.start : f.end])
            markers[f.marker] = f.category
            sanitized = sanitized[: f.start] + f.marker + sanitized[f.end :]
        elif f.action == "bloquear":
            tag = MARKER_NAMES.get(f.category) or f.category.split(".")[-1].upper()
            sanitized = sanitized[: f.start] + f"[BLOQUEADO: {tag}]" + sanitized[f.end :]

    action = strongest(findings)
    rescan_failed = False
    if action != "bloquear":
        # Re-escaneo del texto final: nada que la política ofuscaría o bloquearía debe quedar a la vista.
        if leftover_data(sanitized, profile=profile, plan=plan):
            rescan_failed = True
            action = "bloquear"

    blocking = [f for f in findings if f.action == "bloquear"]
    if rescan_failed:
        summary = i18n.summary("rescan", lang)
    elif action == "bloquear":
        summary = i18n.summary("bloquear_1" if len(blocking) == 1 else "bloquear", lang, n=len(blocking))
    elif action == "confirmar":
        summary = i18n.summary("confirmar", lang)
    elif action == "ofuscar":
        n_obf = len([f for f in findings if f.action == "ofuscar"])
        summary = i18n.summary("ofuscar_1" if n_obf == 1 else "ofuscar", lang, n=n_obf)
    elif any(f.action == "avisar" for f in findings):
        summary = i18n.summary("avisos", lang)
    else:
        summary = i18n.summary("limpio", lang)

    decision = Decision(
        action=action,
        profile=eff,
        profile_requested=profile,
        plan=plan,
        forced_by_plan=forced,
        requires_confirmation=action != "bloquear",  # sin IA local: confirmación en cada envío
        reasons=[f.id for f in findings if f.action in ("bloquear", "confirmar", "ofuscar")],
        summary=summary,
        rescan_failed=rescan_failed,
    )
    ai = {"available": AI_LOCAL["available"], "note": AI_LOCAL["note_en" if lang == "en" else "note_es"]}
    result = AnalysisResult(
        findings=findings, decision=decision, sanitized_text=sanitized, questions=questions,
        markers=markers, ai_local=ai, lang=lang,
    )
    return result, scratch


def analyze(text: str, **kw: object) -> AnalysisResult:
    return analyze_with_vault(text, **kw)[0]  # type: ignore[arg-type]
