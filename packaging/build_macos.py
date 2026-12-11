"""Construye BrandGate para macOS (Apple Silicon): `BrandGate.app` autocontenida y un `.dmg`.

    python3 packaging/build_macos.py                 # .app + .dmg
    python3 packaging/build_macos.py --no-dmg        # solo la .app

Adaptado de DATAPILOT (ADR 0003): la app corre en un Python completo incluido dentro de ella, con las dependencias
instaladas y llama.cpp con Metal (rueda precompilada: no hace falta Xcode). Firma «ad hoc» salvo --sign-identity.
El modelo de 4,7 GB no va dentro: se reutiliza el de DATAPILOT o se descarga desde la propia app.
"""

from __future__ import annotations

import argparse
import plistlib
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import APP, BUILD, DIST, HERE, app_version, copy_app, download, run, sha256_file  # noqa: E402

PBS_TAG = "20261020"
PBS_FILE = f"cpython-3.11.17+{PBS_TAG}-aarch64-apple-darwin-install_only.tar.gz"
PBS_SHA256 = "b36ef2159678e88cfa91bc5047670352722c6a104111c7a7ba8b8b418ac29733"
LLAMA_CPP_VERSION = "0.3.19"
METAL_INDEX = "https://abetlen.github.io/llama-cpp-python/whl/metal"
BUNDLE_ID = "com.brandgate.app"
MIN_MACOS = "12.0"
PRUNE = ["lib/python3.11/test", "lib/python3.11/idlelib", "lib/python3.11/turtledemo",
         "lib/python3.11/config-3.11-darwin", "lib/python3.11/ensurepip"]
PRUNE_SITE = ["PyObjCTest", "pip", "pip-*.dist-info", "setuptools", "setuptools-*.dist-info", "pkg_resources",
              "_distutils_hack", "distutils-precedence.pth"]


def runtime_url() -> str:
    return f"https://github.com/astral-sh/python-build-standalone/releases/download/{PBS_TAG}/{PBS_FILE.replace('+', '%2B')}"


def info_plist(version: str) -> bytes:
    return plistlib.dumps({
        "CFBundleName": APP,
        "CFBundleDisplayName": APP,
        "CFBundleIdentifier": BUNDLE_ID,
        "CFBundleVersion": version,
        "CFBundleShortVersionString": version,
        "CFBundlePackageType": "APPL",
        "CFBundleExecutable": APP,
        "CFBundleIconFile": APP,
        "CFBundleDevelopmentRegion": "es",
        "LSMinimumSystemVersion": MIN_MACOS,
        "LSApplicationCategoryType": "public.app-category.productivity",
        "LSMultipleInstancesProhibited": True,  # cada instancia cargaría el modelo entero en la memoria
        "NSHighResolutionCapable": True,
        # La interfaz es una página local (http://127.0.0.1).
        "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True},
        "NSLocalNetworkUsageDescription": "Solo si activas «Acceso por wifi», para abrir BrandGate desde otro dispositivo.",
        "NSHumanReadableCopyright": "BrandGate. Todos los derechos reservados. Licencias de terceros en THIRD_PARTY_LICENSES.md",
    })


def launcher_script() -> str:
    """Contents/MacOS/BrandGate. `exec` deja el mismo proceso ejecutando Python: el Dock y el menú siguen siendo
    los de la .app. Los registros van a ~/Library/Logs para no crear carpetas de datos antes de tiempo."""
    return (
        "#!/bin/bash\n"
        'DIR="$(cd "$(dirname "$0")" && pwd)"\n'
        "unset PYTHONHOME PYTHONPATH\n"
        # Sin escribir .pyc: la .app está firmada y cualquier archivo nuevo dentro rompe el sello.
        "export PYTHONNOUSERSITE=1 PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1\n"
        'cd "$DIR/../Resources/app" || exit 1\n'
        'case "$1" in --selftest|--version|--help|-h) exec "$DIR/python3.11" -m gatepilot "$@" ;; esac\n'
        f'LOGS="$HOME/Library/Logs/{APP}"\n'
        'mkdir -p "$LOGS"\n'
        'exec "$DIR/python3.11" -m gatepilot --window "$@" >> "$LOGS/launcher.log" 2>&1\n'
    )


def readme_text(version: str) -> str:
    return (
        f"{APP} {version} para Mac (Apple Silicon: M1 o posterior)\n\n"
        f"Instalar: arrastra {APP} a la carpeta Aplicaciones y ábrelo.\n\n"
        "La primera vez macOS puede decir que no puede verificar al desarrollador (esta versión no está notarizada):\n"
        f"  abre {APP} una vez y luego ve a Ajustes del Sistema > Privacidad y seguridad > «Abrir igualmente».\n\n"
        "IA local: si ya tienes DataPilot, se usa su modelo. Si no, en «Este equipo» está el botón para descargarlo (4,7 GB).\n"
        "Gemini: en «Este equipo» pega tu clave; se guarda en el Llavero de macOS.\n"
        "Acceso por wifi: en «Este equipo». Está apagado; actívalo solo en una red de confianza.\n\n"
        f"Tus datos van en:  ~/{APP}      Registros:  ~/Library/Logs/{APP}\n"
        f"Si algo no anda, desde Terminal:  /Applications/{APP}.app/Contents/MacOS/{APP} --selftest\n\n"
        "Es un piloto: reduce riesgos, pero no es infalible ni asesoramiento legal.\n"
        "Licencias de terceros: THIRD_PARTY_LICENSES.md\n"
    )


def fetch_runtime() -> Path:
    tarball = BUILD / PBS_FILE
    if not tarball.is_file() or sha256_file(tarball) != PBS_SHA256:
        download(runtime_url(), tarball)
    if sha256_file(tarball) != PBS_SHA256:
        sys.exit(f"La huella SHA-256 de {PBS_FILE} no coincide con la esperada: no se usa.")
    print("   huella SHA-256 verificada", flush=True)
    target = BUILD / "pbs"
    shutil.rmtree(target, ignore_errors=True)
    target.mkdir(parents=True)
    with tarfile.open(tarball) as tf:
        tf.extractall(target, filter="data")
    return target / "python"


def lay_out_runtime(pbs: Path, contents: Path) -> Path:
    """`bin/python3.11` -> Contents/MacOS/ y `lib/` -> Contents/lib/: el intérprete busca `../lib` desde donde está."""
    (contents / "MacOS").mkdir(parents=True, exist_ok=True)
    py = contents / "MacOS" / "python3.11"
    shutil.copy2(pbs / "bin" / "python3.11", py)
    shutil.copytree(pbs / "lib", contents / "lib", symlinks=True, dirs_exist_ok=True)
    for rel in PRUNE:
        shutil.rmtree(contents / rel, ignore_errors=True)
    return py


def install_dependencies(py: Path) -> None:
    uv = shutil.which("uv") or sys.exit("Hace falta uv (brew install uv).")
    base = [uv, "pip", "install", "--python", str(py), "--break-system-packages"]
    run([*base, "-r", str(HERE / "requirements.txt")])
    run([*base, f"llama-cpp-python=={LLAMA_CPP_VERSION}", "--extra-index-url", METAL_INDEX,
         "--only-binary", "llama-cpp-python", "--index-strategy", "unsafe-best-match"])


def prune_site_packages(site: Path) -> int:
    doomed = [p for pattern in PRUNE_SITE for p in site.glob(pattern)]
    doomed += [p for p in (site / "numpy").rglob("tests") if p.is_dir()]
    for path in doomed:
        if path.is_dir():
            shutil.rmtree(path, ignore_errors=True)
        else:
            path.unlink(missing_ok=True)
    return len(doomed)


def build_icns(dest: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        iconset = Path(tmp) / f"{APP}.iconset"
        iconset.mkdir()
        for size in (16, 32, 128, 256, 512):
            for scale, suffix in ((1, ""), (2, "@2x")):
                subprocess.run(["sips", "-z", str(size * scale), str(size * scale), str(HERE / "brandgate.png"),
                                "--out", str(iconset / f"icon_{size}x{size}{suffix}.png")], check=True, capture_output=True)
        run(["iconutil", "-c", "icns", str(iconset), "-o", str(dest)])


def is_macho(path: Path) -> bool:
    try:
        with path.open("rb") as fh:
            return fh.read(4) in {b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\xbe\xba\xfe\xca"}
    except OSError:
        return False


def sign(app: Path, identity: str) -> None:
    """Firma cada binario nativo y luego la .app. Con `-` (ad hoc) basta para esta Mac; para repartirla sin avisos de
    Gatekeeper hacen falta un Developer ID y la notarización."""
    hardened: list[str] = []
    if identity != "-":
        entitlements = BUILD / "entitlements.plist"
        entitlements.write_bytes(plistlib.dumps({"com.apple.security.cs.allow-unsigned-executable-memory": True,
                                                 "com.apple.security.cs.disable-library-validation": True}))
        hardened = ["--options", "runtime", "--timestamp", "--entitlements", str(entitlements)]
    machos = sorted(p for p in app.rglob("*") if p.is_file() and not p.is_symlink() and is_macho(p))
    print(f"   firmando {len(machos)} binarios nativos", flush=True)
    for i in range(0, len(machos), 40):
        subprocess.run(["codesign", "--force", "--sign", identity, *hardened, *map(str, machos[i:i + 40])],
                       check=True, capture_output=True)
    run(["codesign", "--force", "--sign", identity, *hardened, str(app)])
    run(["codesign", "--verify", "--deep", "--strict", str(app)])


def selftest(app: Path) -> None:
    with tempfile.TemporaryDirectory() as home:
        env = {"HOME": home, "GATEPILOT_HOME": str(Path(home) / APP), "PATH": "/usr/bin:/bin"}
        run([str(app / "Contents" / "MacOS" / APP), "--selftest"], env=env)
    run(["codesign", "--verify", "--deep", "--strict", str(app)])  # ejecutarla no puede haber roto el sello


def make_dmg(app: Path, version: str) -> Path:
    target = DIST / f"{APP}-{version}-macos-arm64.dmg"
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / APP
        stage.mkdir()
        shutil.copytree(app, stage / app.name, symlinks=True)
        (stage / "Aplicaciones").symlink_to("/Applications")
        (stage / "LEEME.txt").write_text(readme_text(version), encoding="utf-8")
        shutil.copy2(HERE / "THIRD_PARTY_LICENSES.md", stage / "THIRD_PARTY_LICENSES.md")
        target.unlink(missing_ok=True)
        run(["hdiutil", "create", "-volname", APP, "-srcfolder", str(stage), "-ov", "-format", "UDZO",
             "-imagekey", "zlib-level=9", str(target)], stdout=subprocess.DEVNULL)
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--no-dmg", action="store_true")
    parser.add_argument("--sign-identity", default="-")
    args = parser.parse_args()
    if sys.platform != "darwin" or subprocess.run(["uname", "-m"], capture_output=True, text=True).stdout.strip() != "arm64":
        sys.exit("Este script debe correrse en un Mac con Apple Silicon.")
    version = app_version()
    app = DIST / f"{APP}.app"
    contents = app / "Contents"
    print(f"{APP} {version} - distribución de macOS\n[1/7] Preparar carpetas")
    BUILD.mkdir(exist_ok=True)
    shutil.rmtree(app, ignore_errors=True)
    (contents / "Resources").mkdir(parents=True)
    print("[2/7] Python incluido")
    py = lay_out_runtime(fetch_runtime(), contents)
    print("[3/7] Dependencias (llama.cpp con Metal)")
    install_dependencies(py)
    shutil.rmtree(contents / "bin", ignore_errors=True)
    site = next((contents / "lib").glob("python3.*/site-packages"))
    print(f"   quitadas {prune_site_packages(site)} rutas innecesarias")
    print("[4/7] Código, icono y lanzador")
    copy_app(contents / "Resources" / "app")
    (site / "brandgate-app.pth").write_text("../../../Resources/app\n", encoding="utf-8")
    run([str(py), "-m", "compileall", "-q", "-j", "0", str(contents / "lib"), str(contents / "Resources" / "app")],
        stdout=subprocess.DEVNULL)
    (contents / "Info.plist").write_bytes(info_plist(version))
    launcher = contents / "MacOS" / APP
    launcher.write_text(launcher_script(), encoding="utf-8")
    launcher.chmod(0o755)
    build_icns(contents / "Resources" / f"{APP}.icns")
    shutil.copy2(HERE / "THIRD_PARTY_LICENSES.md", contents / "Resources" / "THIRD_PARTY_LICENSES.md")
    print("[5/7] Firmar")
    sign(app, args.sign_identity)
    print("[6/7] Autodiagnóstico (si falla, no se publica)")
    selftest(app)
    print("[7/7] Crear el .dmg")
    results = [app] if args.no_dmg else [app, make_dmg(app, version)]
    print("\nListo:")
    for path in results:
        size = sum(f.stat().st_size for f in path.rglob("*") if f.is_file()) if path.is_dir() else path.stat().st_size
        print(f"  {path}  ({size / 1e6:.0f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
