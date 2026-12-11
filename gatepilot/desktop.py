"""Ventana propia de BrandGate (pywebview: WKWebView en macOS, WebView2 en Windows).

Sin pywebview, o si la ventana no se puede crear, la app se abre en el navegador.
"""

from __future__ import annotations

import threading
import time

import uvicorn

from . import APP_NAME
from .paths import default_home


def start_server(app: object, host: str, port: int) -> tuple[uvicorn.Server, threading.Thread]:
    """Arranca el servidor local en un hilo y espera a que esté escuchando."""
    server = uvicorn.Server(uvicorn.Config(app, host=host, port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True, name="brandgate-server")
    thread.start()
    deadline = time.monotonic() + 20
    while not server.started:
        if not thread.is_alive() or time.monotonic() > deadline:
            raise RuntimeError("El servidor local no arrancó (¿el puerto está ocupado?).")
        time.sleep(0.05)
    return server, thread


def open_window(url: str) -> bool:
    """Muestra la ventana y vuelve cuando se cierra. ``False`` si no se pudo crear."""
    try:
        import webview

        webview.create_window(APP_NAME, url, width=1240, height=840, min_size=(380, 600), text_select=True)
        storage = default_home() / "webview"  # recuerda idioma y tema entre arranques
        storage.mkdir(parents=True, exist_ok=True)
        webview.start(private_mode=False, storage_path=str(storage))
    except Exception as exc:
        print(f"No pude abrir la ventana ({type(exc).__name__}: {exc}). Uso el navegador.", flush=True)
        return False
    return True
