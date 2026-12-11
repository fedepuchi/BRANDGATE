"""Construye BrandGate para Windows: carpeta autocontenida e instalador `BrandGate-Setup-<versión>.exe`.

    py -3.11 packaging\\build_windows.py                    # en tu PC (con NVIDIA comprueba también la GPU)
    py -3.11 packaging\\build_windows.py --skip-llama-check # en GitHub Actions (sin GPU)

Se ejecuta en Windows 10/11 x64 con internet. Adaptado de DATAPILOT (ADR 0003): el .exe es un lanzador mínimo y la
app corre en el Python "embebido" oficial con sus dependencias. llama.cpp va con CUDA 12.4 (RTX); el modelo de
4,7 GB no va dentro: se reutiliza el de DataPilot o se descarga desde la propia app.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import APP, BUILD, DIST, HERE, app_version, copy_app, download, run, sha256_file  # noqa: E402

PYTHON_VERSION = "3.11.9"  # la última 3.11 con instaladores binarios
# Huella SHA-256 del zip oficial de python.org (la misma que usa DATAPILOT).
EMBED_SHA256 = "009d6bf7e3b2ddca3d784fa09f90fe54336d5b60f0e0f305c37f400bf83cfd3b"
GET_PIP_URL = "https://bootstrap.pypa.io/get-pip.py"
CUDA_INDEX = "https://abetlen.github.io/llama-cpp-python/whl/cu124"
LLAMA_CPP_VERSION = "0.3.4"  # la última rueda estándar cp311 win_amd64 con CUDA 12.4 (ver DATAPILOT)
NVIDIA_PACKAGES = ["nvidia-cuda-runtime-cu12==12.4.*", "nvidia-cublas-cu12==12.4.*"]


def embed_url() -> str:
    return f"https://www.python.org/ftp/python/{PYTHON_VERSION}/python-{PYTHON_VERSION}-embed-amd64.zip"


def patched_pth(stem: str) -> str:
    """El modo embebido ignora PYTHONPATH y el directorio actual: todo lo que debe ver va listado acá."""
    return "\n".join([f"{stem}.zip", ".", "Lib\\site-packages", "..\\app", "import site", ""])


def support_files(version: str) -> dict[str, str]:
    return {
        "Diagnóstico.cmd": ('@echo off\r\nchcp 65001 >nul\r\ncd /d "%~dp0app"\r\n'
                            '"%~dp0python\\python.exe" -m gatepilot --selftest\r\necho.\r\npause\r\n'),
        # El Python incluido está firmado (PSF) y el .exe no: sirve si Windows bloquea el lanzador.
        "Abrir sin lanzador.cmd": ('@echo off\r\ncd /d "%~dp0app"\r\n'
                                   'start "" "%~dp0python\\pythonw.exe" -m gatepilot --window\r\n'),
        "LEEME.txt": (
            f"{APP} {version}\r\n\r\n"
            f"Doble clic en {APP}.exe.\r\n\r\n"
            "IA local: si ya tienes DataPilot, se usa su modelo. Si no, en «Este equipo» está el botón para descargarlo (4,7 GB).\r\n"
            "Gemini: en «Este equipo» pega tu clave; se guarda en el Administrador de credenciales de Windows.\r\n"
            "Acceso por wifi: en «Este equipo». Está apagado; actívalo solo en una red de confianza (Windows preguntará\r\n"
            "si permites la conexión: elige solo redes privadas).\r\n\r\n"
            f"Tus datos van en:  %USERPROFILE%\\{APP}      Registros:  %LOCALAPPDATA%\\{APP}\\logs\r\n"
            "Si algo no anda: ejecuta «Diagnóstico.cmd».\r\n\r\n"
            f"Si Windows bloquea {APP}.exe (Smart App Control o un antivirus, porque no está firmado), usa\r\n"
            "«Abrir sin lanzador.cmd»: abre lo mismo con el Python incluido.\r\n\r\n"
            "Es un piloto: reduce riesgos, pero no es infalible ni asesoramiento legal.\r\n"),
    }


def verify_signature(exe: Path) -> None:
    script = f"$s = Get-AuthenticodeSignature -LiteralPath '{exe}'; $s.Status.ToString() + '|' + $s.SignerCertificate.Subject"
    done = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script], capture_output=True, text=True)
    out = done.stdout.strip()
    if not out:  # pasa en algunos runners; la huella SHA-256 ya se comprobó
        print("   AVISO: no pude leer la firma; se confía en la huella SHA-256 fijada.", flush=True)
        return
    status, _, subject = out.partition("|")
    if status != "Valid" or "Python Software Foundation" not in subject:
        sys.exit(f"La firma de {exe.name} no es válida o no es de la Python Software Foundation: {out!r}")


def build_runtime(app: Path) -> Path:
    python_dir = app / "python"
    zip_path = BUILD / f"python-{PYTHON_VERSION}-embed-amd64.zip"
    download(embed_url(), zip_path)
    if sha256_file(zip_path) != EMBED_SHA256:
        sys.exit(f"La huella SHA-256 de {zip_path.name} no coincide con la esperada: no se usa ese archivo.")
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(python_dir)
    verify_signature(python_dir / "python.exe")
    pth = next(python_dir.glob("python*._pth"))
    pth.write_text(patched_pth(pth.name.split("._pth")[0]), encoding="utf-8")
    return python_dir / "python.exe"


def install_dependencies(py: Path) -> None:
    get_pip = BUILD / "get-pip.py"
    download(GET_PIP_URL, get_pip)
    run([str(py), str(get_pip), "--no-warn-script-location"])
    pip = [str(py), "-m", "pip", "install", "--no-warn-script-location", "--no-cache-dir"]
    run([*pip, "-r", str(HERE / "requirements.txt")])
    run([*pip, f"llama-cpp-python=={LLAMA_CPP_VERSION}", "--extra-index-url", CUDA_INDEX, "--only-binary=llama-cpp-python"])
    run([*pip, *NVIDIA_PACKAGES])  # DLL de CUDA: evita pedirle a la persona el CUDA Toolkit


def build_launcher(app: Path) -> None:
    venv = BUILD / "launcher-venv"
    run([sys.executable, "-m", "venv", str(venv)])
    vpy = venv / "Scripts" / "python.exe"
    run([str(vpy), "-m", "pip", "install", "--quiet", "pyinstaller"])
    run([str(vpy), "-m", "PyInstaller", "--noconfirm", "--onefile", "--noconsole", "--name", APP,
         "--icon", str(HERE / "brandgate.ico"), "--distpath", str(BUILD / "launcher-dist"),
         "--workpath", str(BUILD / "pyinstaller"), "--specpath", str(BUILD), str(HERE / "launcher.py")])
    shutil.copy2(BUILD / "launcher-dist" / f"{APP}.exe", app / f"{APP}.exe")


def find_iscc() -> str | None:
    import os

    found = shutil.which("iscc") or shutil.which("ISCC")
    if found:
        return found
    for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"), os.environ.get("LOCALAPPDATA")):
        for sub in ("Inno Setup 6", "Programs\\Inno Setup 6"):
            if base and (Path(base) / sub / "ISCC.exe").is_file():
                return str(Path(base) / sub / "ISCC.exe")
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--skip-llama-check", action="store_true", help="sin placa NVIDIA: no exigir cargar llama.cpp")
    parser.add_argument("--no-installer", action="store_true")
    args = parser.parse_args()
    if sys.platform != "win32":
        sys.exit("Este script construye la distribución de WINDOWS: córrelo en Windows o en GitHub Actions.")
    version = app_version()
    app = DIST / APP
    print(f"{APP} {version} - distribución de Windows\n[1/7] Preparar carpetas")
    BUILD.mkdir(exist_ok=True)
    shutil.rmtree(app, ignore_errors=True)
    app.mkdir(parents=True)
    print("[2/7] Python incluido")
    py = build_runtime(app)
    print("[3/7] Dependencias (llama.cpp con CUDA)")
    install_dependencies(py)
    print("[4/7] Código")
    (app / "app").mkdir(exist_ok=True)
    copy_app(app / "app")
    print("[5/7] Lanzador y archivos de apoyo")
    build_launcher(app)
    for name, content in support_files(version).items():
        # .cmd sin BOM (cmd.exe lo leería como parte del primer comando); .txt con BOM (Bloc de notas).
        (app / name).write_bytes(content.encode("utf-8-sig" if name.endswith(".txt") else "utf-8"))
    shutil.copy2(HERE / "THIRD_PARTY_LICENSES.md", app / "THIRD_PARTY_LICENSES.md")
    print("[6/7] Autodiagnóstico (si falla, no se publica)")
    run([str(py), "-m", "gatepilot", "--selftest", *(["--skip-llama"] if args.skip_llama_check else [])], cwd=str(app / "app"))
    print("[7/7] Instalador")
    if args.no_installer:
        print(f"\nListo: {app}\\{APP}.exe (carpeta portátil)")
        return 0
    iscc = find_iscc() or sys.exit("Falta Inno Setup 6 (winget install JRSoftware.InnoSetup).")
    run([iscc, f"/DAppVersion={version}", f"/DSourceDir={app}", f"/O{DIST}", str(HERE / "brandgate.iss")])
    setup = DIST / f"{APP}-Setup-{version}.exe"
    print(f"\nListo:\n  {setup}  ({setup.stat().st_size / 1e6:.0f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
