"""Adaptador de la API de Gemini (docs/07-proveedores-api.md).

* La clave se envía en una cabecera (``x-goog-api-key``), nunca en la URL, y solo al host del proveedor.
* Ningún modelo se fija en el código: se lista desde la API y se elige.
* **No probado con una clave real todavía** (el piloto se probó con un servidor simulado).
"""

from __future__ import annotations

import os

import httpx

from .base import ImageOut, ProviderError, ProviderResult

BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
KEY_ENV_VARS = ("GATEPILOT_GEMINI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY")
_NOT_TEXT = ("embed", "tts", "live", "aqa", "robotics", "computer", "audio", "imagen", "veo")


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


def pick_model(models: list[str], want_image: bool) -> str | None:
    """Elige un modelo de la lista sin fijar nombres: imagen -> contiene «image»; texto -> prefiere «flash»."""
    if want_image:
        candidates = [m for m in models if "image" in m.lower()]
        return candidates[0] if candidates else None
    candidates = [m for m in models if "image" not in m.lower() and not any(t in m.lower() for t in _NOT_TEXT)]
    for m in candidates:
        if "flash" in m.lower():
            return m
    return candidates[0] if candidates else None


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
        raise ProviderError(self._scrub(f"HTTP {response.status_code}: {detail}".strip())[:300])

    # ------------------------------------------------------------------ API
    def list_models(self) -> list[str]:
        try:
            response = self._client.get(f"{self._base}/models", headers=self._headers(), params={"pageSize": 200})
        except httpx.HTTPError as exc:
            raise ProviderError(self._scrub(f"No se pudo conectar: {type(exc).__name__}")) from exc
        self._raise_for(response)
        out = []
        for item in response.json().get("models", []):
            if "generateContent" in item.get("supportedGenerationMethods", []):
                out.append(item["name"].removeprefix("models/"))
        return out

    def generate(self, prompt: str, *, want_image: bool = False, lang: str = "es") -> ProviderResult:
        model = self.model
        if not model:
            model = pick_model(self.list_models(), want_image)
            if not model:
                raise ProviderError(
                    "No hay un modelo de imagen disponible para esta clave." if want_image
                    else "No hay un modelo de texto disponible para esta clave."
                )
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
