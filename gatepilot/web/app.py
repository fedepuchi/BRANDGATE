"""Servidor local de BrandGate (solo 127.0.0.1 salvo que se active el acceso por wifi).

Seguridad (como DATAPILOT): token secreto por sesión, validación de ``Host`` y ``Origin`` contra DNS
rebinding y peticiones cruzadas, y CSP estricta. La clave de Gemini nunca se envía al navegador.
"""

from __future__ import annotations

import hashlib
import secrets
from collections import Counter
from collections.abc import Callable, Iterable, Sequence
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .. import APP_NAME, __version__, settings
from ..audit import AuditLog
from ..core import i18n
from ..detectors.heuristics import is_image_request
from ..engine import LocalAI
from ..gemini_check import check as check_gemini
from ..model_download import DownloadJob, ModelDownloader
from ..paths import default_home
from ..pipeline import analyze_with_vault
from ..policy import PLANS, PROFILES, effective_profile
from ..providers import DemoProvider, GeminiProvider, Provider, ProviderError, load_api_key
from ..providers.gemini import delete_api_key, key_source, save_api_key
from ..rewrite import RewriteResult, rewrite_for_image, verify
from ..vault import Vault
from .examples import EXAMPLES

STATIC = Path(__file__).parent / "static"
CSP = (
    "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; "
    "object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
)


class AnalyzeRequest(BaseModel):
    text: str
    conversation_id: str = "default"
    lang: str = "es"


class SendRequest(AnalyzeRequest):
    mode: str = "demo"  # demo | gemini
    model: str | None = None
    confirm: bool = False
    use_english: bool = True  # pedidos de imagen o logo: la IA local los reescribe en inglés si puede
    english_prompt: str | None = None  # el que el navegador ya mostró; el servidor lo vuelve a verificar


class ConfigRequest(BaseModel):
    plan: str | None = None
    profile: str | None = None
    lang: str | None = None


class SettingsRequest(BaseModel):
    lan: bool


class KeyRequest(BaseModel):
    key: str


class CheckRequest(BaseModel):
    image: bool = False


LOOPBACK = ("127.0.0.1", "::1")


def is_local(request: Request) -> bool:
    """¿La petición viene de esta misma computadora? Se mira la dirección real, no el ``Host`` (se puede falsear)."""
    return request.client is not None and request.client.host in LOOPBACK


def require_local(request: Request) -> None:
    if not is_local(request):
        raise HTTPException(status_code=403, detail="solo desde la computadora donde corre BrandGate")


class ResetRequest(BaseModel):
    conversation_id: str = "default"


class AppState:
    def __init__(self, home: Path | None, provider_factory: Callable[..., Provider] | None,
                 ai: LocalAI | None = None, ai_factory: Callable[[], LocalAI] | None = None,
                 downloader: ModelDownloader | None = None, lan_urls: Sequence[str] = ()) -> None:
        self.plan = "gratuito"
        self.profile = "estricto"
        self.lang = "es"
        self.vaults: dict[str, Vault] = {}
        self.audit = AuditLog(home)
        self.provider_factory = provider_factory
        self.demo = DemoProvider()
        self.ai = ai
        self.ai_factory = ai_factory
        self.home = home or default_home()
        self.lan_urls = list(lan_urls)
        self.download = DownloadJob(downloader or ModelDownloader(self.home / "models"), self.reload_ai)

    def reload_ai(self) -> None:
        """Tras descargar el modelo, la IA local se vuelve a crear y a cargar sin reiniciar la app."""
        if self.ai_factory is not None:
            ai = self.ai_factory()
            ai.start()
            self.ai = ai

    def vault(self, conversation_id: str) -> Vault:
        return self.vaults.setdefault(conversation_id, Vault())


def _utf16_index_map(text: str) -> Callable[[int], int]:
    """Python indexa por puntos de código y JavaScript por unidades UTF-16: convierte entre ambos."""
    if all(ord(c) < 0x10000 for c in text):
        return lambda i: i
    prefix = [0]
    for ch in text:
        prefix.append(prefix[-1] + (2 if ord(ch) >= 0x10000 else 1))
    return lambda i: prefix[min(i, len(text))]


def _serialize(result, text: str) -> dict[str, object]:
    data = result.model_dump()
    to16 = _utf16_index_map(text)
    for f in data["findings"]:
        f["start"], f["end"] = to16(f["start"]), to16(f["end"])
    data["image_request"] = is_image_request(text)
    return data


def create_app(*, token: str, home: Path | None = None, port: int = 8765,
               provider_factory: Callable[..., Provider] | None = None, local_ai: LocalAI | None = None,
               extra_hosts: Iterable[str] = (), lan_urls: Sequence[str] = (),
               ai_factory: Callable[[], LocalAI] | None = None, downloader: ModelDownloader | None = None) -> FastAPI:
    app = FastAPI(title=APP_NAME, docs_url=None, redoc_url=None, openapi_url=None)
    state = AppState(home, provider_factory, local_ai, ai_factory, downloader, lan_urls)
    if local_ai is not None:
        local_ai.start()  # carga el modelo en segundo plano: el servidor responde desde el primer segundo
    app.state.gp = state
    # Solo estas direcciones exactas (contra DNS rebinding). Con ``--lan`` se suman las de tu red local.
    allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"} | {f"{h.lower()}:{port}" for h in extra_hosts}

    @app.middleware("http")
    async def guard(request: Request, call_next):  # type: ignore[no-untyped-def]
        host = request.headers.get("host", "").lower()
        if host not in allowed_hosts:
            return JSONResponse({"detail": "host no permitido"}, status_code=403)
        origin = request.headers.get("origin")
        if origin and origin.rstrip("/").lower() != f"http://{host}":
            return JSONResponse({"detail": "origen no permitido"}, status_code=403)
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = CSP
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.url.path.startswith("/api/") or request.url.path == "/":
            response.headers["Cache-Control"] = "no-store"
        return response

    def require_token(request: Request) -> None:
        given = request.headers.get("x-gatepilot-token", "")
        if not secrets.compare_digest(given.encode(), token.encode()):
            raise HTTPException(status_code=401, detail="token inválido")

    auth = [Depends(require_token)]

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(STATIC / "index.html")

    app.mount("/static", StaticFiles(directory=STATIC), name="static")

    def _state_payload(request: Request) -> dict[str, object]:
        eff, forced = effective_profile(state.profile, state.plan)
        local = is_local(request)
        source = key_source()
        ai = state.ai
        return {
            "app": APP_NAME,
            "version": __version__,
            "local_client": local,
            "plan": state.plan, "profile": state.profile, "effective_profile": eff, "forced_by_plan": forced,
            "plans": list(PLANS), "profiles": list(PROFILES),
            "gemini_key_present": source is not None,
            "gemini_key_source": source if local else None,
            "ai_local": {
                "available": ai is not None and ai.status == "ready",
                "status": ai.status if ai is not None else "off",
                "model": ai.model_name if ai is not None else "",
                "detail": ai.detail if ai is not None else "",
                "can_download": local and ai is not None and ai.status == "absent" and getattr(ai, "model_path", True) is None,
            },
            # El enlace con el token solo se muestra a quien está en esta computadora.
            "lan": {"active": bool(state.lan_urls), "enabled": settings.load(state.home)["lan"] if local else False,
                    "urls": state.lan_urls if local else []},
        }

    @app.get("/api/state", dependencies=auth)
    def get_state(request: Request) -> dict[str, object]:
        return _state_payload(request)

    local_only = [Depends(require_token), Depends(require_local)]

    @app.post("/api/settings", dependencies=local_only)
    def set_settings(req: SettingsRequest, request: Request) -> dict[str, object]:
        settings.save({"lan": req.lan}, state.home)  # se aplica al volver a abrir la app
        return _state_payload(request)

    @app.post("/api/key", dependencies=local_only)
    def set_key(req: KeyRequest, request: Request) -> dict[str, object]:
        try:
            save_api_key(req.key)
        except ValueError:
            return JSONResponse({"code": "bad_key"}, status_code=400)  # type: ignore[return-value]
        except Exception:  # sin llavero: nunca se devuelve el detalle (podría incluir la clave)
            return JSONResponse({"code": "keyring"}, status_code=500)  # type: ignore[return-value]
        return _state_payload(request)

    @app.delete("/api/key", dependencies=local_only)
    def remove_key(request: Request) -> dict[str, object]:
        try:
            delete_api_key()
        except Exception:
            return JSONResponse({"code": "keyring"}, status_code=500)  # type: ignore[return-value]
        return _state_payload(request)

    @app.post("/api/gemini/check", dependencies=local_only)
    def gemini_check(req: CheckRequest) -> dict[str, object]:
        """Prueba la conexión con la clave guardada, con textos fijos de prueba. La de imagen es aparte (puede costar)."""
        factory = state.provider_factory or (lambda key, model: GeminiProvider(key, model))
        return check_gemini(factory, image=req.image)

    @app.get("/api/model", dependencies=local_only)
    def model_status() -> dict[str, object]:
        return state.download.status()

    @app.post("/api/model/download", dependencies=local_only)
    def model_download() -> dict[str, object]:
        if state.ai is None:
            raise HTTPException(400, "la IA local está apagada")
        state.download.start()
        return state.download.status()

    @app.post("/api/model/cancel", dependencies=local_only)
    def model_cancel() -> dict[str, object]:
        state.download.cancel()
        return state.download.status()

    @app.post("/api/config", dependencies=auth)
    def set_config(req: ConfigRequest, request: Request) -> dict[str, object]:
        if req.plan is not None:
            if req.plan not in PLANS:
                raise HTTPException(400, "plan inválido")
            state.plan = req.plan
        if req.profile is not None:
            if req.profile not in PROFILES:
                raise HTTPException(400, "perfil inválido")
            state.profile = req.profile
        return _state_payload(request)

    @app.get("/api/examples", dependencies=auth)
    def examples() -> list[dict[str, str]]:
        return EXAMPLES

    @app.post("/api/analyze", dependencies=auth)
    def analyze(req: AnalyzeRequest) -> dict[str, object]:
        result, _ = analyze_with_vault(
            req.text, profile=state.profile, plan=state.plan, lang=req.lang, vault=state.vault(req.conversation_id)
        )
        return _serialize(result, req.text)

    @app.post("/api/rewrite", dependencies=auth)
    def rewrite(req: AnalyzeRequest) -> dict[str, object]:
        """Vista previa del prompt en inglés (solo pedidos de imagen o logo). No envía nada a ningún proveedor."""
        lang = req.lang if req.lang in i18n.LANGS else "es"
        result, scratch = analyze_with_vault(
            req.text, profile=state.profile, plan=state.plan, lang=lang, vault=state.vault(req.conversation_id)
        )
        if result.decision.action == "bloquear":
            return JSONResponse(  # type: ignore[return-value]
                {"code": "blocked", "message": i18n.ui_error("blocked", lang), "analysis": _serialize(result, req.text)},
                status_code=409,
            )
        if not is_image_request(req.text):
            return {"applies": False}
        rr = rewrite_for_image(state.ai, result.sanitized_text, vault=scratch, profile=state.profile, plan=state.plan)
        return {"applies": True, "ok": rr.ok, "prompt": rr.prompt, "note": rr.note, "model": rr.model, "ms": rr.ms}

    @app.get("/api/models", dependencies=auth)
    def models() -> dict[str, object]:
        key = load_api_key()
        if not key:
            return {"models": [], "error": "no_key"}
        try:
            provider = state.provider_factory(key, None) if state.provider_factory else GeminiProvider(key)
            return {"models": provider.list_models()}  # type: ignore[attr-defined]
        except ProviderError as exc:
            return {"models": [], "error": str(exc)}

    @app.post("/api/send", dependencies=auth)
    def send(req: SendRequest) -> dict[str, object]:
        lang = req.lang if req.lang in i18n.LANGS else "es"
        if not req.text.strip():
            raise HTTPException(400, "texto vacío")
        vault = state.vault(req.conversation_id)
        # Siempre se vuelve a analizar en el servidor: nunca se confía en el texto saneado que diga el navegador.
        result, scratch = analyze_with_vault(req.text, profile=state.profile, plan=state.plan, lang=lang, vault=vault)
        decision = result.decision
        categories = [f.category for f in result.findings if f.action != "permitir"]

        def audit(sent: bool, model: str = "", text: str | None = None) -> None:
            state.audit.record(mode=req.mode, model=model, profile=decision.profile, plan=state.plan,
                               decision=decision.action, sanitized_text=result.sanitized_text if text is None else text,
                               categories=categories, confirmed=req.confirm, sent=sent)

        if decision.action == "bloquear":
            audit(False)
            return JSONResponse(  # type: ignore[return-value]
                {"code": "blocked", "message": i18n.ui_error("blocked", lang), "analysis": _serialize(result, req.text)},
                status_code=409,
            )
        if decision.requires_confirmation and not req.confirm:
            return JSONResponse(  # type: ignore[return-value]
                {"code": "confirm", "message": i18n.ui_error("confirm", lang), "analysis": _serialize(result, req.text)},
                status_code=428,
            )

        want_image = is_image_request(req.text)
        prompt = result.sanitized_text
        english: dict[str, object] = {"requested": False, "used": False, "note": "", "model": "", "ms": 0}
        if want_image and req.use_english:
            # Lo que devuelva la IA local (o lo que traiga el navegador) se verifica aquí, nunca se da por bueno.
            if req.english_prompt:
                cand = req.english_prompt.strip()
                note = verify(cand, sanitized=result.sanitized_text, vault=scratch, profile=state.profile, plan=state.plan)
                rr = RewriteResult(note == "ok", cand if note == "ok" else "", note)
            else:
                rr = rewrite_for_image(state.ai, result.sanitized_text, vault=scratch, profile=state.profile, plan=state.plan)
            english.update(requested=True, used=rr.ok, note=rr.note, model=rr.model, ms=rr.ms)
            if rr.ok:
                prompt = rr.prompt
        provider: Provider
        if req.mode == "gemini":
            key = load_api_key()
            if not key:
                audit(False)
                return JSONResponse({"code": "no_key", "message": i18n.ui_error("no_key", lang)}, status_code=400)  # type: ignore[return-value]
            provider = state.provider_factory(key, req.model) if state.provider_factory else GeminiProvider(key, req.model)
        else:
            provider = state.demo
        try:
            reply = provider.generate(prompt, want_image=want_image, lang=lang)
        except ProviderError as exc:
            audit(False, text=prompt)
            message = i18n.ui_error("provider", lang, detail=str(exc))
            if want_image and exc.status in (403, 429):
                message += " " + i18n.ui_error("provider_image_plan", lang)
            elif exc.status in (408, 429, 500, 502, 503, 504):
                message += " " + i18n.ui_error("provider_busy", lang)
            return JSONResponse({"code": "provider", "message": message}, status_code=502)  # type: ignore[return-value]

        vault.commit(scratch)
        audit(True, reply.model, text=prompt)
        with_markers = reply.text
        segments, unresolved = vault.segments(reply.text)
        restored = "".join(p["v"] for p in segments)
        return {
            "sent_text": prompt,
            "english": english,
            "response_markers": with_markers,
            "response": restored,
            "segments": segments,
            "unresolved": unresolved,
            "images": [i.model_dump() for i in reply.images],
            "image_requested": want_image,
            "image_missing": want_image and not reply.images and not reply.demo,
            "model": reply.model,
            "provider": reply.provider,
            "demo": reply.demo,
            "analysis": _serialize(result, req.text),
            "sha256": hashlib.sha256(prompt.encode()).hexdigest()[:16],
        }

    @app.post("/api/reset", dependencies=auth)
    def reset(req: ResetRequest) -> dict[str, bool]:
        state.vaults.pop(req.conversation_id, None)
        return {"ok": True}

    @app.get("/api/audit", dependencies=auth)
    def get_audit(limit: int = 50) -> dict[str, object]:
        entries = state.audit.read(min(max(limit, 1), 200))
        totals = Counter()
        for e in entries:
            for cat, n in (e.get("categories") or {}).items():  # type: ignore[union-attr]
                totals[cat] += n
        return {"entries": entries, "totals": dict(totals)}

    @app.delete("/api/audit", dependencies=local_only)
    def clear_audit() -> dict[str, bool]:
        state.audit.clear()
        return {"ok": True}

    return app
