import plistlib
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "packaging"))

import build_macos  # noqa: E402
import build_windows  # noqa: E402
import common  # noqa: E402
import launcher  # noqa: E402

from gatepilot import __version__  # noqa: E402


def test_version_is_read_from_the_package():
    assert common.app_version() == __version__


def test_copy_app_takes_everything_essential_and_no_caches(tmp_path):
    common.copy_app(tmp_path)
    for rel in common.REQUIRED_IN_APP:
        assert (tmp_path / rel).is_file()
    assert not list(tmp_path.rglob("__pycache__"))


def test_mac_bundle_metadata_and_launcher():
    info = plistlib.loads(build_macos.info_plist("9.9.9"))
    assert info["CFBundleName"] == "BrandGate" and info["CFBundleShortVersionString"] == "9.9.9"
    assert info["LSMultipleInstancesProhibited"] is True
    script = build_macos.launcher_script()
    assert "-m gatepilot --window" in script and "PYTHONDONTWRITEBYTECODE=1" in script
    assert "Library/Logs" in script  # los registros no crean la carpeta de datos antes de tiempo


def test_windows_embedded_python_can_see_the_app():
    assert "..\\app" in build_windows.patched_pth("python311").split("\n")
    files = build_windows.support_files("1.0")
    assert "--window" in files["Abrir sin lanzador.cmd"] and "--selftest" in files["Diagnóstico.cmd"]
    assert all(files[n].isascii() for n in files if n.endswith(".cmd") and "Diagn" not in n)


class FakeProcess:
    def __init__(self, code=None):
        self.code = code

    def wait(self, timeout=None):
        if self.code is None:
            raise subprocess.TimeoutExpired("x", timeout)
        return self.code


@pytest.fixture()
def installed(tmp_path):
    (tmp_path / "python").mkdir()
    (tmp_path / "python" / "pythonw.exe").write_bytes(b"")
    return tmp_path


def test_launcher_starts_the_window_and_leaves(installed):
    seen = {}

    def popen(cmd, **kw):
        seen["cmd"], seen["env"] = cmd, kw["env"]
        return FakeProcess()

    assert launcher.launch(installed, [], popen=popen, grace=0, log=installed / "l.log") == (0, None)
    assert seen["cmd"][1:] == ["-m", "gatepilot", "--window"] and "PYTHONPATH" not in seen["env"]


def test_launcher_explains_a_crash(installed):
    log = installed / "l.log"
    log.write_text("Traceback: se rompió\n", encoding="utf-8")
    code, message = launcher.launch(installed, [], popen=lambda *a, **k: FakeProcess(3), grace=0, log=log)
    assert code == 3 and "se rompió" in message


def test_launcher_without_python_asks_to_reinstall(tmp_path):
    code, message = launcher.launch(tmp_path, [])
    assert code == 1 and "Vuelve a instalar" in message


def test_the_installer_script_is_utf8_with_bom_so_inno_setup_reads_accents():
    raw = (Path(__file__).resolve().parent.parent / "packaging" / "brandgate.iss").read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf") and "Diagnóstico.cmd" in raw.decode("utf-8-sig")
