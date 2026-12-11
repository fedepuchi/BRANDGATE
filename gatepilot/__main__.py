"""Arranca BrandGate: ``python -m gatepilot`` abre la aduana en el navegador (solo 127.0.0.1).

``--window`` usa una ventana propia (así se abren las apps instaladas). Con ``--lan``, o el ajuste «Acceso por
wifi», también escucha en tu red para abrirla desde el teléfono u otra computadora.
"""

from __future__ import annotations

import argparse
import ipaddress
import os
import secrets
import socket
import sys
import threading
import time
import webbrowser

import uvicorn

from . import APP_NAME, __version__, instance, settings
from .desktop import open_window, start_server
from .engine import LlamaLocalAI, find_model
from .web.app import create_app


def _free_port(start: int) -> int:
    for port in range(start, start + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise SystemExit(f"No hay un puerto libre cerca de {start}")


def lan_addresses() -> list[str]:
    """Direcciones privadas de esta computadora en la red local. No envía ningún paquete."""
    found: list[str] = []
    try:  # «conectar» un socket UDP solo elige la interfaz de salida; no sale nada a la red
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("192.0.2.1", 9))
            found.append(s.getsockname()[0])
    except OSError:
        pass
    try:
        found += [str(i[4][0]) for i in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)]
    except OSError:
        pass
    out: list[str] = []
    for raw in found:
        ip = ipaddress.ip_address(raw)
        if ip.is_private and not ip.is_loopback and not ip.is_link_local and raw not in out:
            out.append(raw)
    return out


def lan_hostnames() -> list[str]:
    name = socket.gethostname().lower()
    return [name] if "." in name else [name, f"{name}.local"]


def _local_ai() -> LlamaLocalAI | None:
    if os.environ.get("GATEPILOT_LOCAL_AI", "").lower() in ("off", "0", "no"):
        return None
    return LlamaLocalAI(find_model())


def main() -> None:
    parser = argparse.ArgumentParser(prog="gatepilot", description="BrandGate: aduana local de prompts de marketing (piloto)")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--window", action="store_true", help="abrir en una ventana propia")
    parser.add_argument("--no-browser", action="store_true", help="no abrir el navegador")
    parser.add_argument("--lan", action="store_true",
                        help="también escuchar en tu red wifi (otro dispositivo abre el enlace con la IP de esta computadora)")
    parser.add_argument("--version", action="version", version=f"{APP_NAME} {__version__}")
    parser.add_argument("--selftest", action="store_true", help="comprobar que la instalación está completa")
    parser.add_argument("--skip-llama", action="store_true", help="con --selftest: no exigir el motor de la IA local")
    parser.add_argument("--check-gemini", action="store_true",
                        help="probar la conexión con la API de Gemini (clave de GEMINI_API_KEY o del llavero)")
    parser.add_argument("--image", action="store_true", help="con --check-gemini: probar también una imagen (puede consumir cuota)")
    args = parser.parse_args()
    if args.check_gemini:
        from .gemini_check import check, render
        from .providers import GeminiProvider

        result = check(lambda key, model: GeminiProvider(key, model), image=args.image)
        print("\n".join(render(result)))
        sys.exit(0 if result["ok"] else 1)
    if args.selftest:
        from .selftest import run

        sys.exit(run(args.skip_llama))

    if args.window:
        lock = instance.acquire()  # hay que mantenerlo vivo mientras corre la app
        if lock is None:
            instance.tell_already_running()
            return

    lan = args.lan or bool(settings.load()["lan"])
    port = _free_port(args.port)
    if port != args.port:
        print(f"  El puerto {args.port} está ocupado (¿{APP_NAME} ya está abierto?). Uso el {port}.")
    token = secrets.token_urlsafe(24)
    ips = lan_addresses() if lan else []
    ai = _local_ai()
    app = create_app(token=token, port=port, local_ai=ai, ai_factory=_local_ai if ai is not None else None,
                     extra_hosts=[*ips, *lan_hostnames()] if lan else (),
                     lan_urls=[f"http://{ip}:{port}/?t={token}" for ip in ips] if lan else [])
    url = f"http://127.0.0.1:{port}/?t={token}"
    print(f"{APP_NAME} {__version__}" + ("" if args.window else f"\n  Abre: {url}"))
    if lan:
        for ip in ips:
            if not args.window:  # con ventana, el enlace se ve en la app y no queda en el registro
                print(f"  En tu red wifi: http://{ip}:{port}/?t={token}")
        if not ips:
            print("  No encontré la IP de tu wifi: revisa que estés conectado a la red.")
        print("  ⚠ Modo wifi: quien tenga este enlace puede usar BrandGate (y tu clave de Gemini) mientras esté abierto.\n"
              "    Úsalo solo en una red de confianza; el enlace viaja sin cifrar y cambia en cada arranque.")
    elif not args.window:
        print("  (solo escucha en 127.0.0.1; el token es de esta sesión)")
    host = "0.0.0.0" if lan else "127.0.0.1"  # noqa: S104
    if args.window:
        server, thread = start_server(app, host, port)
        if open_window(url):
            server.should_exit = True
            thread.join(5)
            if sys.stdout is not None:
                sys.stdout.flush()
            os._exit(0)  # llama.cpp puede abortar al liberar la GPU durante el apagado normal de Python
        webbrowser.open(url)
        thread.join()
        return
    if not args.no_browser:
        threading.Thread(target=lambda: (time.sleep(1.0), webbrowser.open(url)), daemon=True).start()
    uvicorn.run(app, host=host, port=port, log_level="warning")


if __name__ == "__main__":
    main()
