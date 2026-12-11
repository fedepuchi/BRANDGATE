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
import queue
import re
import threading
import time
from pathlib import Path

import httpx

from ..paths import default_home
from .base import ImageOut, ProviderError, ProviderResult

BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
KEY_ENV_VARS = ("GATEPILOT_GEMINI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY")
_NOT_TEXT = ("embed", "tts", "live", "aqa", "robotics", "computer", "audio", "imagen", "veo", "transcribe", "speech")
IMAGE_HINTS = ("image", "imagen", "banana")  # «nano-banana» es el nombre de los modelos de imagen más nuevos
# Los modelos de imagen nuevos se documentan en la API de «interacciones» (diciembre de 2026). Sin probar con la API real.
INTERACTIONS_REVISION = "2026-05-20"
MAX_TRIES = 4  # cuántos modelos se prueban en modo automático antes de rendirse


KEYRING_SERVICES = ("brandgate", "gatepilot")  # el segundo es el nombre anterior
KEY_RX = re.compile(r"[A-Za-z0-9_\-.]{20,200}")


def _env_key() -> str | None:
    for name in KEY_ENV_VARS:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    return None


def _dotenv_paths() -> list[Path]:
    """Dónde se busca un archivo ``.env``: la carpeta de datos de la app, la carpeta actual y la raíz del proyecto."""
    return [default_home() / ".env", Path.cwd() / ".env", Path(__file__).resolve().parents[2] / ".env"]


def _dotenv_key() -> str | None:
    """La clave de un archivo ``.env`` (``GEMINI_API_KEY=...``), sin cargar nada más al entorno."""
    for path in _dotenv_paths():
        try:
            lines = path.read_text(encoding="utf-8-sig").splitlines()
        except OSError:
            continue
        for line in lines:
            line = line.strip().removeprefix("export ").strip()
            name, sep, value = line.partition("=")
            if sep and name.strip() in KEY_ENV_VARS and not line.startswith("#"):
                value = value.strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                    value = value[1:-1]
                if value.strip():
                    return value.strip()
    return None


KEYRING_WAIT = 3.0  # segundos que se espera al llavero antes de seguir sin él
KEYRING_CACHE = 30.0
_keyring_state: dict[str, object] = {"value": None, "at": -1e9, "reader": None}


def _read_keyring() -> str | None:
    try:
        import keyring

        for service in KEYRING_SERVICES:
            value = keyring.get_password(service, "gemini")
            if value and value.strip():
                return value.strip()
    except Exception:  # sin llavero o sin permiso: simplemente no hay clave guardada
        return None
    return None


def _stored_key() -> str | None:
    """La clave del llavero. macOS puede mostrar un aviso de permiso (pasa tras reinstalar una app firmada «ad hoc»)
    y la lectura se queda esperando a que se responda: se lee en un hilo, no se espera más de KEYRING_WAIT segundos
    y el resultado se recuerda un rato, para que la pantalla nunca quede colgada por eso."""
    state = _keyring_state
    reader = state["reader"]
    if isinstance(reader, threading.Thread) and reader.is_alive():
        return None  # sigue esperando una respuesta del usuario: no se abre otra lectura
    if time.monotonic() - float(state["at"]) < KEYRING_CACHE:  # type: ignore[arg-type]
        return state["value"]  # type: ignore[return-value]
    box: dict[str, str | None] = {}

    def work() -> None:
        box["v"] = _read_keyring()
        state["value"], state["at"] = box["v"], time.monotonic()

    thread = threading.Thread(target=work, daemon=True, name="brandgate-keyring")
    state["reader"] = thread
    thread.start()
    thread.join(KEYRING_WAIT)
    return box.get("v")


def forget_cached_key() -> None:
    _keyring_state.update(value=None, at=-1e9)


def load_api_key() -> str | None:
    """Variable de entorno, archivo ``.env`` o llavero del sistema (Llavero de macOS, Administrador de credenciales)."""
    return _env_key() or _dotenv_key() or _stored_key()


def key_source() -> str | None:
    if _env_key():
        return "env"
    if _dotenv_key():
        return "dotenv"
    return "keyring" if _stored_key() else None


def save_api_key(value: str) -> None:
    """Guarda la clave en el llavero del sistema. Nunca en archivos ni en el registro."""
    value = value.strip()
    if not KEY_RX.fullmatch(value):
        raise ValueError("formato")
    import keyring

    keyring.set_password(KEYRING_SERVICES[0], "gemini", value)
    forget_cached_key()


def delete_api_key() -> None:
    import keyring

    for service in KEYRING_SERVICES:
        try:
            keyring.delete_password(service, "gemini")
        except Exception:  # no había nada guardado con ese nombre
            continue
    forget_cached_key()


def is_image_model(name: str) -> bool:
    return any(h in name.lower() for h in IMAGE_HINTS)


def _version(name: str) -> tuple[int, ...]:
    """Número de versión dentro del nombre (``gemini-3.8-flash`` -> (3, 8)); sin número -> (0,)."""
    m = re.search(r"(\d+(?:\.\d+)*)", name)
    return tuple(int(x) for x in m.group(1).split(".")) if m else (0,)


def sort_models(models: list[str]) -> list[str]:
    """Más nuevos primero (orden estable entre los de igual versión)."""
    return sorted(models, key=_version, reverse=True)


def rank_models(models: list[str], want_image: bool) -> list[str]:
    """Candidatos para el modo automático, del mejor al peor, sin fijar nombres.

    Imagen: los de imagen, el más nuevo primero. Texto: primero los **ligeros** (*flash-lite*: medido con una clave real
    respondió en 1,2 s y sin «razonar», mientras los *flash* tardaban de 16 a más de 45 s), luego los *flash* y al
    final el resto; dentro de cada grupo, el más nuevo primero. Quien quiera más calidad elige un modelo a mano.
    """
    if want_image:
        return [m for m in sort_models(models) if is_image_model(m)]
    texty = [m for m in sort_models(models) if not is_image_model(m) and not any(t in m.lower() for t in _NOT_TEXT)]

    def group(m: str) -> int:
        low = m.lower()
        if "lite" in low:
            return 0
        return 1 if "flash" in low else 2

    return sorted(texty, key=group)  # estable: conserva «más nuevo primero» dentro de cada grupo


def pick_model(models: list[str], want_image: bool) -> str | None:
    ranked = rank_models(models, want_image)
    return ranked[0] if ranked else None


TRANSIENT = (408, 500, 502, 503, 504)  # saturado, caído o sin responder a tiempo: suele ser temporal
TEXT_TIMEOUT = 40.0  # segundos por modelo: los más nuevos tardan 15 a 45 s y alguno pasa de 60 s
IMAGE_TIMEOUT = 90.0
# Medido con una clave real el 2026-12-07: gemini-3.8/3.7/3.6/3.5-flash tardaban 15 s o más (varios, más de 45 s) y
# gemini-3-flash-preview, 1,2 s. Por eso, en texto, si un modelo no responde en HEDGE_SECONDS se lanza el siguiente
# SIN cancelar el anterior (gana el primero que responda) y se recuerda cuál ganó.
HEDGE_SECONDS = 5.0
TEXT_TRIES = 6
_last_good: dict[bool, str] = {}  # ¿imagen? -> modelo que respondió la última vez


def _try_next(exc: ProviderError) -> bool:
    """En modo automático se pasa al siguiente modelo si este ya no existe (404), está saturado (5xx) o no tiene
    cuota para esta clave (429: un modelo sin plan gratuito no la tiene y otro sí). Si ninguno sirve, se muestra
    el último error. Los bloqueos y los problemas de la clave no se esconden."""
    return exc.status in (404, 429) or exc.status in TRANSIENT or "no longer available" in str(exc).lower()


class GeminiProvider:
    name = "gemini"

    def __init__(self, api_key: str, model: str | None = None, *, client: httpx.Client | None = None,
                 base_url: str = BASE_URL, timeout: float = TEXT_TIMEOUT) -> None:
        if not api_key:
            raise ProviderError("Falta la clave de la API.")
        self._key = api_key
        self.model = model
        self._base = base_url.rstrip("/")
        self._timeout = timeout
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
        # Google agrega enlaces y listas de métricas: se deja solo la primera frase, completa.
        detail = detail.split("\n")[0].split(" For more information")[0].strip()
        if len(detail) > 240:
            detail = detail[:240].rsplit(" ", 1)[0] + "…"
        raise ProviderError(self._scrub(f"HTTP {response.status_code}: {detail}".strip()), status=response.status_code)

    # ------------------------------------------------------------------ API
    def list_models(self) -> list[str]:
        """Modelos que sirven para generar contenido, los más nuevos primero."""
        for attempt in range(2):  # una conexión cortada por Google se reintenta una vez
            try:
                response = self._client.get(f"{self._base}/models", headers=self._headers(), params={"pageSize": 200})
                break
            except httpx.HTTPError as exc:
                if attempt == 1:
                    raise ProviderError(self._scrub(f"No se pudo conectar: {type(exc).__name__}"), status=503) from exc
        self._raise_for(response)
        out = []
        for item in response.json().get("models", []):
            name = item.get("name", "").removeprefix("models/")
            # Los de imagen entran aunque no declaren generateContent: pueden atenderse por la API de interacciones.
            if name and ("generateContent" in item.get("supportedGenerationMethods", []) or is_image_model(name)):
                out.append(name)
        return sort_models(out)

    def _call(self, model: str, prompt: str, want_image: bool) -> ProviderResult:
        if not want_image:
            return self._call_once(model, prompt, False)
        text_result: ProviderResult | None = None
        first_error: ProviderError | None = None
        try:
            result = self._call_once(model, prompt, True)
            if result.images or not is_image_model(model):
                return result
            text_result = result
        except ProviderError as exc:
            if not is_image_model(model):
                if exc.status == 400:  # un modelo de solo texto rechaza pedir imágenes: se pide solo texto
                    return self._call_once(model, prompt, False)
                raise
            if exc.status not in (400, 404):
                raise
            first_error = exc
        # Un modelo de imagen que generateContent no atendió con imagen: API de interacciones.
        try:
            images = self._interaction_images(model, prompt)
        except ProviderError as exc:
            if exc.status in (401, 403, 429):  # cuota, plan o clave: es la causa real y hay que mostrarla
                raise
            images = []
        if images:
            return ProviderResult(text=text_result.text if text_result else "", images=images, model=model, provider=self.name)
        if text_result is not None:
            return text_result  # no vino imagen: se entrega el texto y la interfaz lo avisa
        assert first_error is not None
        raise first_error

    def _interaction_images(self, model: str, prompt: str) -> list[ImageOut]:
        """Imagen por POST /interactions, como describe la documentación de Google. Se lee de forma tolerante: se
        busca cualquier bloque ``{"type": "image", "data": ...}`` en la respuesta."""
        body = {"model": model, "input": prompt, "response_format": {"type": "image", "mime_type": "image/png"}}
        headers = {**self._headers(), "Api-Revision": INTERACTIONS_REVISION}
        try:
            response = self._client.post(f"{self._base}/interactions", headers=headers, json=body,
                                         timeout=max(self._timeout, IMAGE_TIMEOUT))
        except httpx.TimeoutException as exc:
            raise ProviderError(f"{model} no respondió a tiempo.", status=408) from exc
        except httpx.HTTPError as exc:
            raise ProviderError(self._scrub(f"No se pudo conectar: {type(exc).__name__}"), status=503) from exc
        self._raise_for(response)
        found: list[ImageOut] = []

        def walk(node: object) -> None:
            if isinstance(node, dict):
                if node.get("type") == "image" and isinstance(node.get("data"), str):
                    found.append(ImageOut(mime=node.get("mime_type") or node.get("mimeType") or "image/png", data_b64=node["data"]))
                else:
                    for value in node.values():
                        walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)

        walk(response.json())
        return found

    def _call_once(self, model: str, prompt: str, want_image: bool) -> ProviderResult:
        body: dict[str, object] = {"contents": [{"role": "user", "parts": [{"text": prompt}]}]}
        if want_image:
            body["generationConfig"] = {"responseModalities": ["TEXT", "IMAGE"]}
        timeout = max(self._timeout, IMAGE_TIMEOUT) if want_image else self._timeout
        try:
            response = self._client.post(f"{self._base}/models/{model}:generateContent", headers=self._headers(),
                                         json=body, timeout=timeout)
        except httpx.TimeoutException as exc:  # tardó demasiado: en modo automático se prueba el siguiente modelo
            raise ProviderError(f"{model} no respondió en {timeout:.0f} s.", status=408) from exc
        except httpx.HTTPError as exc:
            # Google a veces corta la conexión sin responder («Server disconnected»): es temporal y de ese modelo.
            raise ProviderError(self._scrub(f"No se pudo conectar: {type(exc).__name__}"), status=503) from exc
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

    def _hedged_text(self, candidates: list[str], prompt: str) -> ProviderResult:
        """Texto en modo automático: el primer modelo que responda gana. Si uno falla de forma recuperable se pasa
        al siguiente de inmediato; si solo tarda, se lanza el siguiente a los HEDGE_SECONDS y el lento sigue su curso."""
        results: queue.Queue[tuple[str, ProviderResult | None, ProviderError | None]] = queue.Queue()

        def attempt(model: str) -> None:
            try:
                results.put((model, self._call(model, prompt, False), None))
            except ProviderError as exc:
                results.put((model, None, exc))
            except Exception as exc:  # un fallo inesperado no debe dejar la solicitud esperando para siempre
                results.put((model, None, ProviderError(f"{type(exc).__name__} al llamar a {model}")))

        todo, running = list(candidates), 0
        last: ProviderError | None = None

        def launch() -> None:
            nonlocal running
            threading.Thread(target=attempt, args=(todo.pop(0),), daemon=True, name="brandgate-gemini").start()
            running += 1

        launch()
        while running:
            try:
                model, result, exc = results.get(timeout=HEDGE_SECONDS if todo else None)
            except queue.Empty:
                launch()
                continue
            running -= 1
            if exc is None and result is not None:
                _last_good[False] = model
                return result
            assert exc is not None
            last = exc
            if not _try_next(exc):
                raise exc
            if todo:
                launch()
        assert last is not None
        raise last

    def generate(self, prompt: str, *, want_image: bool = False, lang: str = "es") -> ProviderResult:
        if self.model:  # el usuario eligió un modelo: se usa ese y no otro
            return self._call(self.model, prompt, want_image)
        candidates = rank_models(self.list_models(), want_image)
        if not candidates:
            raise ProviderError(
                "No hay un modelo de imagen disponible para esta clave." if want_image
                else "No hay un modelo de texto disponible para esta clave."
            )
        favorite = _last_good.get(want_image)
        if favorite in candidates:  # el que respondió la última vez va primero
            candidates = [favorite, *[m for m in candidates if m != favorite]]
        if not want_image:
            return self._hedged_text(candidates[:TEXT_TRIES], prompt)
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
