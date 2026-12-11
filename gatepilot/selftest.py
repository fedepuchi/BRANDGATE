"""Autodiagnóstico: comprueba que una instalación está completa. El empaquetado no se publica si falla."""

from __future__ import annotations

import platform
import secrets
import socket
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

from . import APP_NAME, __version__


def _libs() -> str:
    import fastapi
    import httpx
    import pydantic
    import uvicorn

    return f"fastapi {fastapi.__version__}, uvicorn {uvicorn.__version__}, httpx {httpx.__version__}, pydantic {pydantic.__version__}"


def _window() -> str:
    import webview  # noqa: F401

    return "pywebview disponible"


def _keyring() -> str:
    import keyring

    backend = keyring.get_keyring()  # no lee ni escribe ningún secreto
    if type(backend).__module__.endswith(".fail"):
        raise RuntimeError("no hay llavero del sistema: no se podría guardar la clave de Gemini")
    return type(backend).__name__


def _llama() -> str:
    from .engine.local import register_cuda_dlls

    register_cuda_dlls()
    import llama_cpp

    gpu = getattr(llama_cpp, "llama_supports_gpu_offload", lambda: None)()
    return f"llama-cpp-python {llama_cpp.__version__}; GPU: {'sí' if gpu else 'no (usaría la CPU: lento)'}"


def _server() -> str:
    """Arranca el servidor de verdad en un puerto libre y recorre lo esencial de la aduana."""
    import httpx

    from .desktop import start_server
    from .web.app import create_app

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    token = secrets.token_urlsafe(16)
    with tempfile.TemporaryDirectory() as home:
        server, thread = start_server(create_app(token=token, port=port, home=Path(home)), "127.0.0.1", port)
        try:
            base, headers = f"http://127.0.0.1:{port}", {"x-gatepilot-token": token}
            with httpx.Client(base_url=base, timeout=20, trust_env=False) as c:
                for path in ("/", "/static/app.js", "/static/app.css", "/static/theme.js"):
                    c.get(path).raise_for_status()
                text = "Responde esta reseña de Carlos Gómez, cédula 8-000-0000"
                data = c.post("/api/analyze", headers=headers, json={"text": text}).raise_for_status().json()
                if "Carlos" in data["sanitized_text"] or "8-000-0000" in data["sanitized_text"]:
                    raise RuntimeError("la aduana dejó pasar datos personales")
                if c.get("/api/state").status_code != 401:
                    raise RuntimeError("la API responde sin token")
        finally:
            server.should_exit = True
            thread.join(10)
    return "la interfaz responde y la aduana protege los datos"


def run(skip_llama: bool = False) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
        except (AttributeError, OSError):
            pass
    print(f"{APP_NAME} {__version__} · Python {platform.python_version()} · {platform.system()} {platform.machine()}")
    checks: list[tuple[str, Callable[[], str]]] = [
        ("Bibliotecas", _libs), ("Ventana", _window), ("Llavero", _keyring), ("Servidor y aduana", _server),
    ]
    if not skip_llama:
        checks.append(("Motor de la IA local", _llama))
    failed = 0
    for name, check in checks:
        try:
            print(f"  [ OK ] {name}: {check()}", flush=True)
        except Exception as exc:
            failed += 1
            print(f"  [FALLA] {name}: {type(exc).__name__}: {exc}", flush=True)
    print("Todo correcto." if not failed else f"{failed} comprobación(es) fallaron.")
    return 1 if failed else 0
