"""Piezas compartidas por los dos empaquetados (adaptado de DATAPILOT, ADR 0003)."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DIST = Path(os.environ.get("BRANDGATE_DIST") or ROOT / "dist")  # otra carpeta si hay una app abierta desde dist/
BUILD = ROOT / "build"
APP = "BrandGate"
PACKAGE = "gatepilot"  # nombre interno del paquete de Python
REQUIRED_IN_APP = [
    "gatepilot/__main__.py", "gatepilot/desktop.py", "gatepilot/selftest.py", "gatepilot/rewrite.py",
    "gatepilot/web/app.py", "gatepilot/web/static/index.html", "gatepilot/web/static/app.js",
    "gatepilot/web/static/app.css", "gatepilot/web/static/theme.js",
]


def app_version(root: Path = ROOT) -> str:
    text = (root / PACKAGE / "__init__.py").read_text(encoding="utf-8")
    return text.split('__version__ = "', 1)[1].split('"', 1)[0]


def run(cmd: list[str], **kw) -> None:
    print("   $", " ".join(f'"{c}"' if " " in c else c for c in cmd), flush=True)
    subprocess.run(cmd, check=True, **kw)


def download(url: str, dest: Path) -> None:
    print(f"   descargando {url}", flush=True)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=60) as resp, dest.open("wb") as fh:  # noqa: S310 - URLs fijas https
        shutil.copyfileobj(resp, fh)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def copy_app(app_dir: Path, root: Path = ROOT) -> None:
    """Copia el paquete (sin cachés ni pruebas) y verifica que no falte nada esencial."""
    target = app_dir / PACKAGE
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(root / PACKAGE, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store"))
    missing = [p for p in REQUIRED_IN_APP if not (app_dir / p).is_file()]
    if missing:
        sys.exit(f"Faltan archivos esenciales en el paquete: {missing}")
