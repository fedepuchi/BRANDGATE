"""Servidor local de GatePilot (solo 127.0.0.1).

Seguridad (como DATAPILOT): token secreto por sesión, validación de ``Host`` y ``Origin`` contra DNS
rebinding y peticiones cruzadas, y CSP estricta. La clave de Gemini nunca se envía al navegador.
"""

from __future__ import annotations

import hashlib
import secrets
from collections import Counter
from collections.abc import Callable
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .. import __version__
from ..audit import AuditLog
from ..core import i18n
from ..detectors.heuristics import is_image_request
from ..engine import LocalAI
from ..pipeline import analyze_with_vault
from ..policy import PLANS, PROFILES, effective_profile
from ..providers import DemoProvider, GeminiProvider, Provider, ProviderError, load_api_key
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


class ResetRequest(BaseModel):
    conversation_id: str = "default"


class AppState:
    def __init__(self, home: Path | None, provider_factory: Callable[..., Provider] | None,
                 ai: LocalAI | None = None) -> None:
        self.plan = "gratuito"
        self.profile = "estricto"
        self.lang = "es"
        self.vaults: dict[str, Vault] = {}
        self.audit = AuditLog(home)
        self.provider_factory = provider_factory
        self.demo = DemoProvider()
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
               provider_factory: Callable[..., Provider] | None = None, local_ai: LocalAI | None = None) -> FastAPI:
    app = FastAPI(title="GatePilot", docs_url=None, redoc_url=None, openapi_url=None)
    state = AppState(home, provider_factory, local_ai)
    if local_ai is not None:
        local_ai.start()  # carga el modelo en segundo plano: el servidor responde desde el primer segundo
    app.state.gp = state
    allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    @app.middleware("http")
    async def guard(request: Request, call_next):  # type: ignore[no-untyped-def]
        host = request.headers.get("host", "")
        if host not in allowed_hosts:
            return JSONResponse({"detail": "host no permitido"}, status_code=403)
        origin = request.headers.get("origin")
        if origin and origin.rstrip("/") != f"http://{host}":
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

    def _state_payload() -> dict[str, object]:
        eff, forced = effective_profile(state.profile, state.plan)
        return {
            "version": __version__,
            "plan": state.plan, "profile": state.profile, "effective_profile": eff, "forced_by_plan": forced,
            "plans": list(PLANS), "profiles": list(PROFILES),
            "gemini_key_present": load_api_key() is not None,
            "ai_local": {
                "available": state.ai is not None and state.ai.status == "ready",
                "status": state.ai.status if state.ai is not None else "off",
                "model": state.ai.model_name if state.ai is not None else "",
                "detail": state.ai.detail if state.ai is not None else "",
            },
        }

    @app.get("/api/state", dependencies=auth)
    def get_state() -> dict[str, object]:
        return _state_payload()

    @app.post("/api/config", dependencies=auth)
    def set_config(req: ConfigRequest) -> dict[str, object]:
        if req.plan is not None:
            if req.plan not in PLANS:
                raise HTTPException(400, "plan inválido")
            state.plan = req.plan
        if req.profile is not None:
            if req.profile not in PROFILES:
                raise HTTPException(400, "perfil inválido")
            state.profile = req.profile
        return _state_payload()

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
            if exc.status in (429, 500, 502, 503, 504):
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

    @app.delete("/api/audit", dependencies=auth)
    def clear_audit() -> dict[str, bool]:
        state.audit.clear()
        return {"ok": True}

    return app
