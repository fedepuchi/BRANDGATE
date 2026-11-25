"""Adaptador de la API de Gemini (docs/07-proveedores-api.md).

* La clave se envía en una cabecera (``x-goog-api-key``), nunca en la URL, y solo al host del proveedor.
* Ningún modelo se fija en el código: se lista desde la API y, en modo «Automático», se elige el más nuevo
  de la familia *flash*. Si Google responde que un modelo ya no está disponible o está saturado (5xx),
  se prueba el siguiente.
* **Probado con un servidor simulado y, por el dueño, con una clave real** (el primer intento reveló que la
  lista incluye modelos retirados para cuentas nuevas: de ahí el reintento).
"""

from __future__ import annotations

import os
import re

import httpx

from .base import ImageOut, ProviderError, ProviderResult

BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
KEY_ENV_VARS = ("GATEPILOT_GEMINI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY")
_NOT_TEXT = ("embed", "tts", "live", "aqa", "robotics", "computer", "audio", "imagen", "veo")
MAX_TRIES = 4  # cuántos modelos se prueban en modo automático antes de rendirse


def load_api_key() -> str | None:
    """Variable de entorno o llavero del sistema (si está instalado ``keyring``)."""
    for name in KEY_ENV_VARS:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    try:  # pragma: no cover - depende del sistema
        import keyring

        value = keyring.get_password("gatepilot", "gemini")
        return value.strip() if value else None
    except Exception:
        return None


def _version(name: str) -> tuple[int, ...]:
    """Número de versión dentro del nombre (``gemini-3.8-flash`` -> (3, 8)); sin número -> (0,)."""
    m = re.search(r"(\d+(?:\.\d+)*)", name)
    return tuple(int(x) for x in m.group(1).split(".")) if m else (0,)


def sort_models(models: list[str]) -> list[str]:
    """Más nuevos primero (orden estable entre los de igual versión)."""
    return sorted(models, key=_version, reverse=True)


def rank_models(models: list[str], want_image: bool) -> list[str]:
    """Candidatos para el modo automático, del mejor al peor, sin fijar nombres.

    Imagen: los que contienen «image». Texto: los demás que sirvan para texto, prefiriendo la familia *flash*
    (rápida y barata), luego *flash-lite* y al final el resto; dentro de cada grupo, el más nuevo primero.
    """
    if want_image:
        return [m for m in sort_models(models) if "image" in m.lower()]
    texty = [m for m in sort_models(models) if "image" not in m.lower() and not any(t in m.lower() for t in _NOT_TEXT)]

    def group(m: str) -> int:
        low = m.lower()
        if "flash" in low and "lite" not in low:
            return 0
        return 1 if "flash" in low else 2

    return sorted(texty, key=group)  # estable: conserva «más nuevo primero» dentro de cada grupo


def pick_model(models: list[str], want_image: bool) -> str | None:
    ranked = rank_models(models, want_image)
    return ranked[0] if ranked else None


TRANSIENT = (500, 502, 503, 504)  # el modelo está saturado o caído: suele ser temporal


def _try_next(exc: ProviderError) -> bool:
    """En modo automático se pasa al siguiente modelo si este ya no existe (404) o está saturado (5xx).
    Los demás errores (cuota, bloqueos, claves) no se esconden."""
    return exc.status == 404 or exc.status in TRANSIENT or "no longer available" in str(exc).lower()


class GeminiProvider:
    name = "gemini"

    def __init__(self, api_key: str, model: str | None = None, *, client: httpx.Client | None = None,
                 base_url: str = BASE_URL, timeout: float = 60.0) -> None:
        if not api_key:
            raise ProviderError("Falta la clave de la API.")
        self._key = api_key
        self.model = model
        self._base = base_url.rstrip("/")
        self._client = client or httpx.Client(timeout=timeout, trust_env=False)

    # ------------------------------------------------------------------ helpers
    def _headers(self) -> dict[str, str]:
        return {"x-goog-api-key": self._key, "Content-Type": "application/json"}

    def _scrub(self, text: str) -> str:
        return text.replace(self._key, "***")

    def _raise_for(self, response: httpx.Response) -> None:
        if response.status_code < 400:
            return
        detail = ""
        try:
            detail = response.json().get("error", {}).get("message", "")
        except Exception:
            detail = response.text[:200]
        raise ProviderError(self._scrub(f"HTTP {response.status_code}: {detail}".strip())[:300], status=response.status_code)

    # ------------------------------------------------------------------ API
    def list_models(self) -> list[str]:
        """Modelos que sirven para generar contenido, los más nuevos primero."""
        try:
            response = self._client.get(f"{self._base}/models", headers=self._headers(), params={"pageSize": 200})
        except httpx.HTTPError as exc:
            raise ProviderError(self._scrub(f"No se pudo conectar: {type(exc).__name__}")) from exc
        self._raise_for(response)
        out = []
        for item in response.json().get("models", []):
            if "generateContent" in item.get("supportedGenerationMethods", []):
                out.append(item["name"].removeprefix("models/"))
        return sort_models(out)

    def _call(self, model: str, prompt: str, want_image: bool) -> ProviderResult:
        try:
            return self._call_once(model, prompt, want_image)
        except ProviderError as exc:
            # Un modelo de solo texto rechaza pedir imágenes (400): se reintenta pidiendo solo texto.
            if want_image and exc.status == 400:
                return self._call_once(model, prompt, False)
            raise

    def _call_once(self, model: str, prompt: str, want_image: bool) -> ProviderResult:
        body: dict[str, object] = {"contents": [{"role": "user", "parts": [{"text": prompt}]}]}
        if want_image:
            body["generationConfig"] = {"responseModalities": ["TEXT", "IMAGE"]}
        try:
            response = self._client.post(f"{self._base}/models/{model}:generateContent", headers=self._headers(), json=body)
        except httpx.HTTPError as exc:
            raise ProviderError(self._scrub(f"No se pudo conectar: {type(exc).__name__}")) from exc
        self._raise_for(response)
        data = response.json()
        candidates = data.get("candidates") or []
        if not candidates:
            reason = (data.get("promptFeedback") or {}).get("blockReason", "sin respuesta")
            raise ProviderError(f"El proveedor no devolvió contenido ({reason}).")
        text_parts: list[str] = []
        images: list[ImageOut] = []
        for part in (candidates[0].get("content") or {}).get("parts", []):
            if "text" in part:
                text_parts.append(part["text"])
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                images.append(ImageOut(mime=inline.get("mimeType") or inline.get("mime_type") or "image/png", data_b64=inline["data"]))
        return ProviderResult(text="\n".join(text_parts).strip(), images=images, model=model, provider=self.name)

    def generate(self, prompt: str, *, want_image: bool = False, lang: str = "es") -> ProviderResult:
        if self.model:  # el usuario eligió un modelo: se usa ese y no otro
            return self._call(self.model, prompt, want_image)
        candidates = rank_models(self.list_models(), want_image)
        if not candidates:
            raise ProviderError(
                "No hay un modelo de imagen disponible para esta clave." if want_image
                else "No hay un modelo de texto disponible para esta clave."
            )
        last: ProviderError | None = None
        text_only: ProviderResult | None = None
        for model in candidates[:MAX_TRIES]:
            try:
                result = self._call(model, prompt, want_image)
            except ProviderError as exc:
                last = exc
                if not _try_next(exc):
                    raise
                continue
            if want_image and not result.images:
                text_only = text_only or result  # pidió una imagen y no vino: se prueba el siguiente modelo de imagen
                continue
            return result
        if text_only is not None:
            return text_only  # ningún modelo devolvió imagen: se entrega el texto y la interfaz lo avisa
        assert last is not None
        raise last
