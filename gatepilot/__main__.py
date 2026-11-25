"""Arranca el piloto: ``python -m gatepilot`` abre la aduana en el navegador (solo 127.0.0.1)."""

from __future__ import annotations

import argparse
import os
import secrets
import socket
import threading
import time
import webbrowser

import uvicorn

from . import __version__
from .engine import LlamaLocalAI, find_model
from .web.app import create_app


def _free_port(start: int) -> int:
    for port in range(start, start + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise SystemExit(f"No hay un puerto libre cerca de {start}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="gatepilot", description="GatePilot: aduana local de prompts (piloto visual)")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true", help="no abrir el navegador")
    args = parser.parse_args()

    port = _free_port(args.port)
    token = secrets.token_urlsafe(24)
    ai = None if os.environ.get("GATEPILOT_LOCAL_AI", "").lower() in ("off", "0", "no") else LlamaLocalAI(find_model())
    app = create_app(token=token, port=port, local_ai=ai)
    url = f"http://127.0.0.1:{port}/?t={token}"
    print(f"GatePilot {__version__}\n  Abre: {url}\n  (solo escucha en 127.0.0.1; el token es de esta sesión)")
    if not args.no_browser:
        threading.Thread(target=lambda: (time.sleep(1.0), webbrowser.open(url)), daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")


if __name__ == "__main__":
    main()
