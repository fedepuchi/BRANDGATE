"""Motor de IA local con llama.cpp (ADR 0006: Qwen2.5-7B-Instruct como modelo de referencia).

* El modelo se carga **en segundo plano** al arrancar (tarda unos segundos) y se usa en el propio equipo.
* Reutiliza el modelo que DATAPILOT ya descargó (``~/DataPilot/models``) para no duplicar 4,7 GB; el propio va en ``~/BrandGate/models``.
* ``GATEPILOT_MODEL_PATH`` fija otro archivo ``.gguf``; ``GATEPILOT_LOCAL_AI=off`` apaga la IA local.
* Estados: ``idle`` (sin arrancar) · ``loading`` · ``ready`` · ``absent`` (no hay modelo o falta
  ``llama-cpp-python``) · ``error``.
"""

from __future__ import annotations

import os
import re
import sys
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any, Protocol

from ..paths import default_home


class LocalAIUnavailable(RuntimeError):
    """La IA local todavía no está lista (cargando, ausente o con error)."""


class LocalAI(Protocol):
    status: str
    detail: str
    model_name: str

    def start(self) -> None: ...

    def chat(self, system: str, user: str, *, max_tokens: int = 300, temperature: float = 0.2) -> str: ...


def _first_shard(files: list[Path]) -> Path | None:
    """Un GGUF partido en varios archivos se carga desde el primero; los demás se ignoran."""
    for f in files:
        m = re.search(r"-(\d{5})-of-(\d{5})\.gguf$", f.name)
        if m is None or m.group(1) == "00001":
            return f
    return None


def find_model() -> Path | None:
    env = os.environ.get("GATEPILOT_MODEL_PATH", "").strip()
    if env:
        p = Path(env).expanduser()
        return p if p.is_file() else None
    for folder in (default_home() / "models", Path.home() / "DataPilot" / "models"):
        if folder.is_dir():
            found = _first_shard(sorted(folder.glob("*.gguf")))
            if found is not None:
                return found
    return None


def register_cuda_dlls() -> None:
    """Windows: registra las DLL de CUDA que traen los paquetes ``nvidia-*-cu12`` de pip (como en DATAPILOT)."""
    if sys.platform != "win32":
        return
    for base in map(Path, sys.path):
        for bin_dir in (base / "nvidia").glob("*/bin"):
            os.add_dll_directory(str(bin_dir))  # type: ignore[attr-defined]
            os.environ["PATH"] = f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}"


def _default_loader(path: Path, n_ctx: int) -> Any:
    register_cuda_dlls()
    from llama_cpp import Llama  # import perezoso: solo hace falta si hay un modelo

    return Llama(model_path=str(path), n_ctx=n_ctx, n_gpu_layers=-1, verbose=False)


class LlamaLocalAI:
    def __init__(self, model_path: Path | None, *, n_ctx: int = 4096,
                 loader: Callable[[Path, int], Any] | None = None) -> None:
        self.model_path = model_path
        self.model_name = model_path.name.split("-0000")[0].removesuffix(".gguf") if model_path else ""
        self.status = "idle"
        self.detail = ""
        self._n_ctx = n_ctx
        self._loader = loader or _default_loader
        self._llm: Any = None
        self._lock = threading.Lock()  # llama.cpp no es seguro con varios hilos a la vez

    def start(self) -> None:
        if self.status in ("loading", "ready"):
            return
        if self.model_path is None:
            self.status, self.detail = "absent", "No se encontró el modelo en esta computadora."
            return
        self.status = "loading"
        threading.Thread(target=self._load, daemon=True, name="gatepilot-local-ai").start()

    def _load(self) -> None:
        try:
            llm = self._loader(self.model_path, self._n_ctx)  # type: ignore[arg-type]
        except ImportError:
            self.status, self.detail = "absent", "Falta llama-cpp-python (pip install llama-cpp-python)."
        except Exception as exc:
            self.status, self.detail = "error", f"{type(exc).__name__}: {str(exc)[:160]}"
        else:
            self._llm = llm
            self.status, self.detail = "ready", ""

    def chat(self, system: str, user: str, *, max_tokens: int = 300, temperature: float = 0.2) -> str:
        if self.status != "ready" or self._llm is None:
            raise LocalAIUnavailable(self.status)
        with self._lock:
            out = self._llm.create_chat_completion(
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                max_tokens=max_tokens, temperature=temperature, top_p=0.9,
            )
        return str(out["choices"][0]["message"]["content"]).strip()
