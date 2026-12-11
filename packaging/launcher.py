"""Lanzador de BrandGate.exe (adaptado de DATAPILOT).

El .exe que ve la persona es este stub mínimo empaquetado con PyInstaller: arranca el Python incluido junto a él
(`python\\pythonw.exe -m gatepilot --window`) y, si la app se cae al arrancar, muestra el final del registro en un
cuadro de diálogo en vez de morir en silencio (no hay consola donde ver el error).
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

APP = "BrandGate"
CREATE_NO_WINDOW = 0x08000000
STARTUP_GRACE_SECONDS = 12.0


def log_path() -> Path:
    path = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / APP / "logs" / "launcher.log"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def tail(path: Path, lines: int = 12) -> str:
    try:
        return "\n".join(path.read_text(encoding="utf-8", errors="replace").splitlines()[-lines:])
    except OSError:
        return "(sin registro)"


def launch(here: Path, argv: list[str], popen=subprocess.Popen, grace: float = STARTUP_GRACE_SECONDS,
           log: Path | None = None) -> tuple[int, str | None]:
    """Arranca la app. Devuelve (código de salida, mensaje de error para mostrar o None)."""
    python, app = here / "python" / "pythonw.exe", here / "app"
    if not python.is_file():
        return 1, f"No encuentro python\\pythonw.exe junto a {APP}.exe. Vuelve a instalar {APP}."
    log = log or log_path()
    # PyInstaller --onefile deja variables internas (_PYI_*, _MEIPASS2) que no deben heredarse.
    env = {k: v for k, v in os.environ.items() if k not in {"PYTHONHOME", "PYTHONPATH", "_MEIPASS2"} and not k.startswith("_PYI")}
    env.update(PYTHONNOUSERSITE="1", PYTHONUTF8="1", PYTHONUNBUFFERED="1", PYINSTALLER_RESET_ENVIRONMENT="1")
    with log.open("ab") as fh:
        proc = popen([str(python), "-m", "gatepilot", "--window", *argv], cwd=str(app), env=env,
                     stdin=subprocess.DEVNULL, stdout=fh, stderr=fh, creationflags=CREATE_NO_WINDOW)
    try:
        code = proc.wait(timeout=grace)
    except subprocess.TimeoutExpired:
        return 0, None  # arrancó bien: el lanzador termina y la app sigue sola
    if code == 0:
        return 0, None  # p. ej. ya había otra ventana abierta
    return code, f"{APP} se cerró al arrancar (código {code}).\n\n{tail(log)}\n\nRegistro completo:\n{log}"


def main() -> int:
    code, message = launch(Path(sys.executable).resolve().parent, sys.argv[1:])
    if message:
        import ctypes

        ctypes.windll.user32.MessageBoxW(None, message, APP, 0x10)  # type: ignore[attr-defined]
    return code


if __name__ == "__main__":
    raise SystemExit(main())
