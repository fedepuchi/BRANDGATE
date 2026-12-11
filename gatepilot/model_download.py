"""Descarga del modelo de la IA local (Qwen2.5-7B-Instruct en GGUF, licencia Apache-2.0) desde Hugging Face.

Copiado y adaptado de DATAPILOT (ADR 0003). Solo ocurre si la persona lo pide con el botón: es una descarga de
4,7 GB y la única conexión a internet que hace la IA local; después funciona sin conexión.

Garantías: reanudable (Range), tamaño y SHA-256 fijados en el código (y la revisión del repositorio fija por
commit, para que nadie pueda cambiar el archivo por debajo), y cada parte se escribe como ``.part`` y se
renombra solo cuando está verificada: una descarga a medias nunca parece un modelo instalado.
"""
from __future__ import annotations

import contextlib
import hashlib
import shutil
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import httpx

REPO = "Qwen/Qwen2.5-7B-Instruct-GGUF"
COMMIT = "bb5d59e06d9551d752d08b292a50eb208b07ab1f"  # revisión fija del repositorio (20-sep-2024)
BASE_URL = f"https://huggingface.co/{REPO}/resolve/{COMMIT}"
LICENSE = "Apache-2.0"
CHUNK = 1 << 20
RETRIES = 5
MIN_FREE_MARGIN = 512 * 1024 * 1024  # espacio libre que debe sobrar además del modelo


@dataclass(frozen=True)
class ModelFile:
    name: str
    size: int
    sha256: str


@dataclass(frozen=True)
class ModelManifest:
    label: str
    files: tuple[ModelFile, ...]

    @property
    def total_bytes(self) -> int:
        return sum(f.size for f in self.files)

    @property
    def first_file(self) -> str:
        return self.files[0].name


# Valores tomados de la API de Hugging Face (campo lfs.oid / lfs.size) para la revisión COMMIT.
Q4_K_M = ModelManifest("Qwen2.5-7B-Instruct (Q4_K_M)", (
    ModelFile("qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf", 3993201344,
              "dfce12e3862a5283ccfb88221b48480e58745165de856439950d0f22590580db"),
    ModelFile("qwen2.5-7b-instruct-q4_k_m-00002-of-00002.gguf", 689872288,
              "539cf93f78e887edea1c04e2d7d8cdaca9d01dae9c9025bcb8accbe29df3d72a"),
))
Q5_K_M = ModelManifest("Qwen2.5-7B-Instruct (Q5_K_M)", (
    ModelFile("qwen2.5-7b-instruct-q5_k_m-00001-of-00002.gguf", 3989841792,
              "42f6693004793ee6cf1b2b723f0273b10f86a3bb2a949bd9128d4cda5fb866cd"),
    ModelFile("qwen2.5-7b-instruct-q5_k_m-00002-of-00002.gguf", 1454989568,
              "beba9d4f2f5a1fe7d144dcae332e68b52c26705c5310dece2e5d1997e091e134"),
))
MANIFESTS = {"q4_k_m": Q4_K_M, "q5_k_m": Q5_K_M}
DEFAULT_MANIFEST = Q4_K_M


class DownloadError(RuntimeError):
    """La descarga falló; el mensaje está pensado para mostrarse al usuario."""


class Cancelled(Exception):
    """El usuario canceló. Lo descargado hasta ahora se conserva para reanudar."""


@dataclass
class Progress:
    phase: str  # downloading | verifying
    file: str
    done: int  # bytes descargados (de todos los archivos)
    total: int
    speed: float  # bytes/s (media móvil)
    eta: float | None  # segundos


ProgressFn = Callable[[Progress], None]


class ModelDownloader:
    def __init__(self, models_dir: Path, manifest: ModelManifest = DEFAULT_MANIFEST, base_url: str = BASE_URL,
                 disk_usage: Callable[[Path], object] = shutil.disk_usage, retry_wait: float = 1.0):
        self.dir = Path(models_dir)
        self.manifest = manifest
        self.base_url = base_url.rstrip("/")
        self._disk_usage = disk_usage
        self._retry_wait = retry_wait

    # -- estado ---------------------------------------------------------------------------------

    def _final(self, f: ModelFile) -> Path:
        return self.dir / f.name

    def _part(self, f: ModelFile) -> Path:
        return self.dir / (f.name + ".part")

    def installed(self) -> bool:
        """Barato (solo tamaños): el hash se verifica una vez, al terminar de bajar cada archivo."""
        return all(self._final(f).is_file() and self._final(f).stat().st_size == f.size for f in self.manifest.files)

    def downloaded_bytes(self) -> int:
        total = 0
        for f in self.manifest.files:
            for p in (self._final(f), self._part(f)):
                if p.is_file():
                    total += min(p.stat().st_size, f.size)
                    break
        return total

    def status(self) -> dict:
        return {"installed": self.installed(), "downloaded": self.downloaded_bytes(), "total": self.manifest.total_bytes,
                "label": self.manifest.label, "license": LICENSE, "files": [f.name for f in self.manifest.files]}

    # -- descarga -------------------------------------------------------------------------------

    @contextlib.contextmanager
    def _exclusive(self):
        """Un solo descargador a la vez por carpeta. Dos ventanas comparten los mismos `.part`:
        con dos escritores a la vez los archivos se pisan, uno borra el trabajo del otro y todo reinicia desde cero.
        Es un bloqueo del sistema operativo: se libera solo si el proceso muere (no deja archivos «colgados»)."""
        message = ("Ya hay otra descarga del modelo en curso en esta carpeta. "
                   "Espera a que termine: se guarda en el mismo lugar y se retoma sola.")
        fh = open(self.dir / ".download.lock", "a+b")  # noqa: SIM115 - vive mientras dura la descarga
        try:
            try:
                if sys.platform == "win32":
                    import msvcrt

                    if fh.seek(0, 2) == 0:
                        fh.write(b"0")
                        fh.flush()
                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise DownloadError(message) from exc
            yield
        finally:
            fh.close()  # soltar el archivo suelta el bloqueo

    def download(self, on_progress: ProgressFn, cancel: threading.Event | None = None) -> Path:
        """Baja (o completa) el modelo. Devuelve la ruta del primer archivo, que es la que se carga."""
        self.dir.mkdir(parents=True, exist_ok=True)
        with self._exclusive():
            return self._download(on_progress, cancel or threading.Event())

    def _download(self, on_progress: ProgressFn, cancel: threading.Event) -> Path:
        missing = self.manifest.total_bytes - self.downloaded_bytes()
        free = self._disk_usage(self.dir).free
        if free < missing + MIN_FREE_MARGIN:
            raise DownloadError(
                f"Falta espacio en disco: hacen falta {_gb(missing + MIN_FREE_MARGIN)} libres y hay {_gb(free)}.")
        tracker = _Speed(self.downloaded_bytes())
        with httpx.Client(follow_redirects=True, headers={"User-Agent": "BrandGate"},
                          timeout=httpx.Timeout(20.0, read=60.0)) as client:
            for f in self.manifest.files:
                if self._final(f).is_file() and self._final(f).stat().st_size == f.size:
                    continue
                self._fetch(client, f, on_progress, cancel, tracker)
        return self._final(self.manifest.files[0])

    def _fetch(self, client: httpx.Client, f: ModelFile, on_progress: ProgressFn, cancel: threading.Event,
               tracker: _Speed) -> None:
        part = self._part(f)
        for attempt in range(RETRIES):
            try:
                self._stream(client, f, part, on_progress, cancel, tracker)
                break
            except (httpx.TransportError, httpx.HTTPStatusError) as exc:
                transient = isinstance(exc, httpx.TransportError) or exc.response.status_code >= 500
                if not transient or attempt == RETRIES - 1:
                    raise DownloadError(_explain(exc)) from exc
                if cancel.wait(self._retry_wait * (2 ** attempt)):
                    raise Cancelled() from exc
        self._verify(f, part, on_progress, cancel, tracker)
        part.replace(self._final(f))

    def _stream(self, client, f: ModelFile, part: Path, on_progress, cancel, tracker) -> None:
        pos = part.stat().st_size if part.is_file() else 0
        if pos > f.size:
            part.unlink()
            pos = 0
        if pos == f.size:
            return
        headers = {"Range": f"bytes={pos}-"} if pos else {}
        with client.stream("GET", f"{self.base_url}/{f.name}", headers=headers) as resp:
            if resp.status_code == 416:  # el servidor dice que ya está completo/rango inválido: se rehace
                part.unlink(missing_ok=True)
                raise httpx.TransportError("rango inválido; se reintenta desde cero")
            resp.raise_for_status()
            if pos and resp.status_code != 206:  # ignoró Range: hay que empezar de cero
                pos = 0
            with part.open("ab" if pos else "wb") as fh:
                tracker.rewind(f, pos, self)
                for chunk in resp.iter_bytes(CHUNK):
                    if cancel.is_set():
                        raise Cancelled()
                    fh.write(chunk)
                    pos += len(chunk)
                    if pos > f.size:
                        raise DownloadError(f"El servidor envió más bytes de los esperados para {f.name}.")
                    tracker.add(len(chunk))
                    tracker.emit(on_progress, "downloading", f.name, self.manifest.total_bytes)
        if part.stat().st_size != f.size:
            raise httpx.TransportError("descarga incompleta")
        tracker.emit(on_progress, "downloading", f.name, self.manifest.total_bytes, force=True)  # llegó al 100 %

    def _verify(self, f: ModelFile, part: Path, on_progress, cancel, tracker) -> None:
        h = hashlib.sha256()
        tracker.emit(on_progress, "verifying", f.name, self.manifest.total_bytes, force=True)  # cambia la fase ya
        with part.open("rb") as fh:
            while chunk := fh.read(CHUNK):
                if cancel.is_set():
                    raise Cancelled()
                h.update(chunk)
                tracker.emit(on_progress, "verifying", f.name, self.manifest.total_bytes)
        if h.hexdigest() != f.sha256:
            part.unlink(missing_ok=True)
            raise DownloadError(f"«{f.name}» no coincide con la huella (SHA-256) esperada: se descartó. Vuelve a intentar.")

    def remove_partial(self) -> None:
        for f in self.manifest.files:
            self._part(f).unlink(missing_ok=True)


class _Speed:
    """Velocidad con media móvil y emisión de progreso limitada (~2 por segundo)."""

    def __init__(self, already: int):
        self.done = already
        self._samples: list[tuple[float, int]] = []
        self._last_emit = 0.0

    def rewind(self, f: ModelFile, pos: int, dl: ModelDownloader) -> None:
        before = sum(min(dl._final(x).stat().st_size, x.size) if dl._final(x).is_file() else 0
                     for x in dl.manifest.files if x is not f)
        self.done = before + pos
        self._samples = [(time.monotonic(), self.done)]

    def add(self, n: int) -> None:
        self.done += n
        now = time.monotonic()
        self._samples.append((now, self.done))
        while len(self._samples) > 2 and now - self._samples[0][0] > 6:
            self._samples.pop(0)

    def emit(self, on_progress: ProgressFn, phase: str, file: str, total: int, force: bool = False) -> None:
        now = time.monotonic()
        if not force and now - self._last_emit < 0.5:
            return
        self._last_emit = now
        speed = 0.0
        if len(self._samples) >= 2:
            (t0, d0), (t1, d1) = self._samples[0], self._samples[-1]
            speed = (d1 - d0) / (t1 - t0) if t1 > t0 else 0.0
        eta = (total - self.done) / speed if speed > 0 else None
        on_progress(Progress(phase, file, self.done, total, speed, eta))


def _gb(n: float) -> str:
    return f"{n / 1024 ** 3:.1f} GB"


def _explain(exc: Exception) -> str:
    if isinstance(exc, httpx.HTTPStatusError):
        return f"El servidor respondió {exc.response.status_code}. Prueba de nuevo más tarde."
    return "Se cortó la conexión con el servidor de descarga. Revisa tu internet y reintenta: se retoma donde quedó."


class DownloadJob:
    """Una descarga en segundo plano con su estado, para que la interfaz pueda consultarla."""

    def __init__(self, downloader: ModelDownloader, on_done: Callable[[], None]) -> None:
        self.downloader = downloader
        self._on_done = on_done
        self._cancel = threading.Event()
        self._thread: threading.Thread | None = None
        self.state = "idle"  # idle | downloading | verifying | done | error | cancelled
        self.error = ""
        self.done = downloader.downloaded_bytes()
        self.speed = 0.0

    @property
    def running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> None:
        if self.running:
            return
        self._cancel.clear()
        self.state, self.error = "downloading", ""
        self._thread = threading.Thread(target=self._run, daemon=True, name="brandgate-model-download")
        self._thread.start()

    def cancel(self) -> None:
        self._cancel.set()

    def join(self, timeout: float | None = None) -> None:
        if self._thread is not None:
            self._thread.join(timeout)

    def _progress(self, p: Progress) -> None:
        self.state, self.done, self.speed = p.phase, p.done, p.speed

    def _run(self) -> None:
        try:
            self.downloader.download(self._progress, self._cancel)
        except Cancelled:
            self.state = "cancelled"
        except DownloadError as exc:
            self.state, self.error = "error", str(exc)
        except Exception as exc:  # disco lleno a mitad, permisos…: se muestra, nunca tumba la app
            self.state, self.error = "error", f"{type(exc).__name__}: {str(exc)[:160]}"
        else:
            self.done = self.downloader.manifest.total_bytes
            self._on_done()
            self.state = "done"

    def status(self) -> dict[str, object]:
        m = self.downloader.manifest
        return {"state": self.state, "error": self.error, "done": self.done, "total": m.total_bytes,
                "speed": self.speed, "label": m.label, "license": LICENSE}
