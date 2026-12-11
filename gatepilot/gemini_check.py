"""Prueba de conexión con la API de Gemini: lo primero que hay que mirar cuando «algo no anda» con la clave o el plan.

Solo envía textos de prueba fijos (nada de la persona) y nunca devuelve ni imprime la clave. La prueba de imagen es
aparte porque puede consumir cuota o cobrarse en un plan de pago.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

from .providers import Provider, ProviderError
from .providers.gemini import load_api_key, rank_models

TEXT_PROMPT = "Responde solo con la palabra OK."
IMAGE_PROMPT = "A simple flat blue circle on a plain white background."


def _failure(exc: ProviderError) -> dict[str, Any]:
    return {"ok": False, "error": str(exc), "status": exc.status}


def check(provider_factory: Callable[..., Provider], *, image: bool = False) -> dict[str, Any]:
    key = load_api_key()
    if not key:
        return {"ok": False, "error": "no_key"}
    provider: Any = provider_factory(key, None)
    result: dict[str, Any] = {"ok": False, "models": 0, "image_models": [], "text": None, "image": None}
    try:
        models = provider.list_models()
    except ProviderError as exc:
        return {**result, **_failure(exc), "stage": "models"}
    result.update(models=len(models), image_models=rank_models(models, True)[:3])
    started = time.monotonic()
    try:
        reply = provider.generate(TEXT_PROMPT, want_image=False)
        result["text"] = {"ok": True, "model": reply.model, "ms": int((time.monotonic() - started) * 1000)}
    except ProviderError as exc:
        result["text"] = _failure(exc)
    if image:
        started = time.monotonic()
        try:
            reply = provider.generate(IMAGE_PROMPT, want_image=True)
            result["image"] = {"ok": bool(reply.images), "model": reply.model, "text_only": not reply.images,
                               "ms": int((time.monotonic() - started) * 1000)}
        except ProviderError as exc:
            result["image"] = _failure(exc)
    result["ok"] = bool(result["text"]["ok"]) and (not image or bool(result["image"]["ok"]))
    return result


def render(result: dict[str, Any]) -> list[str]:
    """El resultado en líneas legibles (para la terminal)."""
    if result.get("error") == "no_key":
        return ["✗ No hay clave de Gemini (variable GEMINI_API_KEY o «Este equipo» en la app)."]
    if result.get("stage") == "models":
        return [f"✗ La clave no obtuvo la lista de modelos: {result['error']}"]
    lines = [f"✓ Clave aceptada: {result['models']} modelos disponibles"]
    text = result["text"]
    lines.append(f"✓ Texto: respondió {text['model']} en {text['ms'] / 1000:.1f} s" if text["ok"] else f"✗ Texto: {text['error']}")
    lines.append("Modelos de imagen en tu lista: " + ", ".join(result["image_models"]) if result["image_models"]
                 else "Tu clave no lista modelos de imagen.")
    img = result["image"]
    if img is not None:
        if img["ok"]:
            lines.append(f"✓ Imagen: la generó {img['model']} en {img['ms'] / 1000:.1f} s")
        elif img.get("text_only"):
            lines.append(f"✗ Imagen: {img['model']} respondió solo con texto")
        else:
            lines.append(f"✗ Imagen: {img['error']}")
    return lines
