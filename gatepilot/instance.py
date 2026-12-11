"""Una sola ventana de BrandGate a la vez: cada una cargaría el modelo entero en la memoria (de DATAPILOT)."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path
from typing import Any

from . import APP_NAME

NAME = "BrandGateSingleton"
_ERROR_ALREADY_EXISTS = 183


def acquire(name: str = NAME, lock_dir: Path | None = None) -> Any:
    """Devuelve un objeto que hay que mantener vivo mientras corre la app, o ``None`` si ya hay otra instancia."""
    if sys.platform == "win32":
        import ctypes

        kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
        handle = kernel32.CreateMutexW(None, False, f"Local\\{name}")
        if kernel32.GetLastError() == _ERROR_ALREADY_EXISTS:
            kernel32.CloseHandle(handle)
            return None
        return handle
    import fcntl

    fh = open((lock_dir or Path(tempfile.gettempdir())) / f"{name}-{os.getuid()}.lock", "w")  # noqa: SIM115
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.close()
        return None
    return fh


def tell_already_running() -> None:
    text = f"{APP_NAME} ya está abierto. Busca su ventana en la barra de tareas o en el Dock."
    if sys.platform == "win32":
        import ctypes

        ctypes.windll.user32.MessageBoxW(None, text, APP_NAME, 0x40)  # type: ignore[attr-defined]
    else:
        print(text, flush=True)
