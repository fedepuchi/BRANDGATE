import pytest
from fakes import FakeAI
from fastapi.testclient import TestClient

from gatepilot.providers import ProviderResult
from gatepilot.web.app import create_app

TOKEN = "token-de-prueba-123"
PORT = 8765
H = {"x-gatepilot-token": TOKEN}


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GATEPILOT_GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    app = create_app(token=TOKEN, home=tmp_path, port=PORT)
    return TestClient(app, base_url=f"http://127.0.0.1:{PORT}")


def test_index_and_static_are_served_with_strict_csp(client):
    r = client.get("/")
    assert r.status_code == 200 and "BrandGate" in r.text
    assert "default-src 'self'" in r.headers["content-security-policy"]
    assert "unsafe-inline" not in r.headers["content-security-policy"]
    assert client.get("/static/app.js").status_code == 200


def test_api_requires_token(client):
    assert client.get("/api/state").status_code == 401
    assert client.get("/api/state", headers={"x-gatepilot-token": "mal"}).status_code == 401
    assert client.get("/api/state", headers=H).status_code == 200


def test_host_and_origin_are_validated(client):
    evil = TestClient(client.app, base_url="http://evil.example:8765")
    assert evil.get("/api/state", headers=H).status_code == 403
    r = client.get("/api/state", headers={**H, "origin": "http://evil.example"})
    assert r.status_code == 403
    ok = client.get("/api/state", headers={**H, "origin": f"http://127.0.0.1:{PORT}"})
    assert ok.status_code == 200


def test_state_never_exposes_the_key(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "AIza" + "S" * 35)
    r = client.get("/api/state", headers=H)
    assert r.json()["gemini_key_present"] is True
    assert "AIza" not in r.text


def test_config_free_plan_forces_strict(client):
    r = client.post("/api/config", headers=H, json={"plan": "gratuito", "profile": "personal"}).json()
    assert r["effective_profile"] == "estricto" and r["forced_by_plan"] is True
    r = client.post("/api/config", headers=H, json={"plan": "pago", "profile": "equilibrado"}).json()
    assert r["effective_profile"] == "equilibrado" and r["forced_by_plan"] is False
    assert client.post("/api/config", headers=H, json={"plan": "x"}).status_code == 400


def test_analyze_returns_utf16_offsets_for_emoji(client):
    text = "🙂🙂 cliente Ana Pérez"
    r = client.post("/api/analyze", headers=H, json={"text": text}).json()
    f = next(x for x in r["findings"] if x["category"] == "identificador.nombre")
    # En JavaScript cada 🙂 ocupa 2 unidades: el nombre empieza en 2+2+1+8 = 13
    assert f["start"] == 13 and f["end"] == 22


def test_send_blocked_returns_409_and_never_calls_the_provider(client):
    r = client.post("/api/send", headers=H, json={"text": "token = EAAB0000000000000000000000000000", "confirm": True})
    assert r.status_code == 409 and r.json()["code"] == "blocked"
    assert client.app.state.gp.demo.requests == []


def test_send_requires_explicit_confirmation(client):
    r = client.post("/api/send", headers=H, json={"text": "Dame ideas de posts para la semana del café"})
    assert r.status_code == 428 and r.json()["code"] == "confirm"
    assert client.app.state.gp.demo.requests == []


def test_send_demo_obfuscates_and_rehydrates_end_to_end(client):
    text = "Responde a la reseña de Carlos Gómez: \"me cobraron de más\""
    r = client.post("/api/send", headers=H, json={"text": text, "confirm": True, "conversation_id": "c1"})
    assert r.status_code == 200
    data = r.json()
    sent = client.app.state.gp.demo.requests[-1]
    assert "Carlos" not in sent and "[PERSONA_1]" in sent  # lo que "salió"
    assert "Carlos Gómez" in data["response"] and "[PERSONA_1]" in data["response_markers"]  # restituido en local
    assert data["unresolved"] == []
    assert client.get("/api/audit", headers=H).json()["entries"][0]["sent"] is True


def test_audit_log_has_no_raw_values(client, tmp_path):
    client.post("/api/send", headers=H, json={"text": "reseña de Carlos Gómez, cédula 8-777-7777", "confirm": True})
    raw = (tmp_path / "audit.jsonl").read_text(encoding="utf-8")
    assert "8-777-7777" not in raw and "Carlos" not in raw
    assert '"sent": false' in raw  # bloqueado por la cédula en el perfil Estricto


def test_demo_generates_a_logo_image(client):
    r = client.post("/api/send", headers=H, json={"text": 'Diseña un logo para "Café Cerro Verde", estilo minimalista', "confirm": True})
    img = r.json()["images"][0]
    assert img["mime"] == "image/svg+xml" and r.json()["demo"] is True


def test_gemini_mode_without_key_is_a_clear_error(client):
    r = client.post("/api/send", headers=H, json={"text": "Dame ideas de posts para el café", "confirm": True, "mode": "gemini"})
    assert r.status_code == 400 and r.json()["code"] == "no_key"


def test_gemini_mode_sends_only_sanitized_text(tmp_path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "AIza" + "S" * 35)
    seen = {}

    class Fake:
        name = "gemini"

        def __init__(self, key, model=None):
            seen["key"] = key

        def generate(self, prompt, *, want_image=False, lang="es"):
            seen["prompt"] = prompt
            return ProviderResult(text="Hola [PERSONA_1]", model="fake", provider="gemini")

        def list_models(self):
            return ["m1"]

    app = create_app(token=TOKEN, home=tmp_path, port=PORT, provider_factory=Fake)
    c = TestClient(app, base_url=f"http://127.0.0.1:{PORT}")
    r = c.post("/api/send", headers=H, json={"text": "Responde a la cliente Ana Pérez", "confirm": True, "mode": "gemini"})
    assert r.status_code == 200
    assert "Ana" not in seen["prompt"] and "[PERSONA_1]" in seen["prompt"]
    assert r.json()["response"] == "Hola Ana Pérez"
    assert "AIza" not in r.text
    assert c.get("/api/models", headers=H).json()["models"] == ["m1"]


def test_response_flags_when_an_image_was_requested_but_not_returned(tmp_path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "AIza" + "S" * 35)

    class TextOnly:
        name = "gemini"

        def __init__(self, key, model=None):
            pass

        def generate(self, prompt, *, want_image=False, lang="es"):
            return ProviderResult(text="No puedo generar imágenes", model="gemini-x", provider="gemini")

    app = create_app(token=TOKEN, home=tmp_path, port=PORT, provider_factory=TextOnly)
    c = TestClient(app, base_url=f"http://127.0.0.1:{PORT}")
    r = c.post("/api/send", headers=H, json={"text": "Genera una imagen de una taza de café", "confirm": True, "mode": "gemini"}).json()
    assert r["image_requested"] is True and r["image_missing"] is True and r["images"] == []
    ok = c.post("/api/send", headers=H, json={"text": "Dame ideas de posts para el café", "confirm": True, "mode": "gemini"}).json()
    assert ok["image_requested"] is False and ok["image_missing"] is False


def test_overloaded_provider_gets_a_helpful_message(tmp_path, monkeypatch):
    from gatepilot.providers import ProviderError

    monkeypatch.setenv("GEMINI_API_KEY", "AIza" + "S" * 35)

    class Busy:
        name = "gemini"

        def __init__(self, key, model=None):
            pass

        def generate(self, prompt, *, want_image=False, lang="es"):
            raise ProviderError("HTTP 503: high demand", status=503)

    app = create_app(token=TOKEN, home=tmp_path, port=PORT, provider_factory=Busy)
    c = TestClient(app, base_url=f"http://127.0.0.1:{PORT}")
    r = c.post("/api/send", headers=H, json={"text": "Dame ideas de posts para el café", "confirm": True, "mode": "gemini"})
    assert r.status_code == 502 and r.json()["code"] == "provider"
    assert "503" in r.json()["message"] and "temporal" in r.json()["message"]
    assert "AIza" not in r.text


def test_reset_clears_the_conversation_vault(client):
    client.post("/api/send", headers=H, json={"text": "Responde a la cliente Ana Pérez", "confirm": True, "conversation_id": "z"})
    assert client.app.state.gp.vaults["z"].values
    client.post("/api/reset", headers=H, json={"conversation_id": "z"})
    assert "z" not in client.app.state.gp.vaults


# --- prompt en inglés para imágenes (IA local) -------------------------------------------------------------

CUP_EN = ("A steaming ceramic cup of coffee on a rustic wooden table, soft golden morning light, shallow depth "
          "of field, warm brown tones, cozy mood, product photography.")
CUP_ES = "Genera una imagen de una taza de café sobre una mesa de madera, luz de la mañana"


def ai_client(tmp_path, monkeypatch, ai):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GATEPILOT_GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    app = create_app(token=TOKEN, home=tmp_path, port=PORT, local_ai=ai)
    return TestClient(app, base_url=f"http://127.0.0.1:{PORT}")


def test_state_reports_the_local_ai(tmp_path, monkeypatch, client):
    assert client.get("/api/state", headers=H).json()["ai_local"] == {
        "available": False, "status": "off", "model": "", "detail": "", "can_download": False}
    c = ai_client(tmp_path, monkeypatch, FakeAI(CUP_EN))
    st = c.get("/api/state", headers=H).json()["ai_local"]
    assert st["available"] is True and st["status"] == "ready" and st["model"] == "fake-qwen"


def test_rewrite_endpoint_previews_the_english_prompt(tmp_path, monkeypatch):
    ai = FakeAI(CUP_EN)
    c = ai_client(tmp_path, monkeypatch, ai)
    r = c.post("/api/rewrite", headers=H, json={"text": CUP_ES}).json()
    assert r["applies"] and r["ok"] and r["prompt"] == CUP_EN and r["note"] == "ok"
    assert c.app.state.gp.demo.requests == []  # una vista previa no envía nada a ningún proveedor
    assert c.post("/api/rewrite", headers=H, json={"text": "Escribe 5 titulares para clases de yoga"}).json() == {"applies": False}
    assert len(ai.calls) == 1  # un texto que no es de imagen ni se le pasa a la IA


def test_rewrite_endpoint_refuses_blocked_requests(tmp_path, monkeypatch):
    ai = FakeAI(CUP_EN)
    c = ai_client(tmp_path, monkeypatch, ai)
    r = c.post("/api/rewrite", headers=H, json={"text": "Genera un logo, token = EAAB0000000000000000000000000000"})
    assert r.status_code == 409 and ai.calls == []


def test_send_uses_the_english_prompt_for_image_requests(tmp_path, monkeypatch):
    c = ai_client(tmp_path, monkeypatch, FakeAI(CUP_EN))
    r = c.post("/api/send", headers=H, json={"text": CUP_ES, "confirm": True}).json()
    assert r["sent_text"] == CUP_EN and c.app.state.gp.demo.requests[-1] == CUP_EN
    assert r["english"]["requested"] and r["english"]["used"] and r["english"]["model"] == "fake-qwen"
    assert r["images"][0]["mime"] == "image/svg+xml"  # la demostración también entiende el prompt en inglés


def test_send_accepts_the_preview_without_asking_the_ai_again(tmp_path, monkeypatch):
    ai = FakeAI(CUP_EN)
    c = ai_client(tmp_path, monkeypatch, ai)
    r = c.post("/api/send", headers=H, json={"text": CUP_ES, "confirm": True, "english_prompt": CUP_EN}).json()
    assert r["sent_text"] == CUP_EN and ai.calls == []


def test_a_tampered_english_prompt_with_a_raw_value_is_never_sent(tmp_path, monkeypatch):
    c = ai_client(tmp_path, monkeypatch, FakeAI(CUP_EN))
    text = "Diseña un logo para la clienta María López, estilo cálido"
    evil = "A birthday card for María López [PERSONA_1], pastel colors, joyful mood, clean layout."
    r = c.post("/api/send", headers=H, json={"text": text, "confirm": True, "english_prompt": evil}).json()
    sent = c.app.state.gp.demo.requests[-1]
    assert "María" not in sent and "López" not in sent and "[PERSONA_1]" in sent
    assert r["english"] == {"requested": True, "used": False, "note": "leaked", "model": "", "ms": 0}


def test_a_leaking_local_ai_falls_back_to_the_protected_spanish_text(tmp_path, monkeypatch):
    leak = "A birthday card for María López [PERSONA_1], pastel colors, joyful mood, clean layout."
    c = ai_client(tmp_path, monkeypatch, FakeAI(leak))
    text = "Diseña un logo para la clienta María López, estilo cálido"
    r = c.post("/api/send", headers=H, json={"text": text, "confirm": True}).json()
    sent = c.app.state.gp.demo.requests[-1]
    assert "María" not in sent and sent == r["sent_text"] and r["english"]["used"] is False


def test_english_can_be_turned_off_per_send(tmp_path, monkeypatch):
    ai = FakeAI(CUP_EN)
    c = ai_client(tmp_path, monkeypatch, ai)
    r = c.post("/api/send", headers=H, json={"text": CUP_ES, "confirm": True, "use_english": False}).json()
    assert r["sent_text"] == CUP_ES and r["english"]["requested"] is False and ai.calls == []


def test_without_a_ready_local_ai_the_spanish_text_is_sent_with_a_note(client):
    r = client.post("/api/send", headers=H, json={"text": CUP_ES, "confirm": True}).json()
    assert r["sent_text"] == CUP_ES and r["english"]["used"] is False and r["english"]["note"] == "unavailable"


def test_text_requests_that_mention_an_image_are_not_rewritten(tmp_path, monkeypatch):
    ai = FakeAI(CUP_EN)
    c = ai_client(tmp_path, monkeypatch, ai)
    text = "Escribe un texto para acompañar la imagen del banner de verano"
    r = c.post("/api/send", headers=H, json={"text": text, "confirm": True}).json()
    assert r["sent_text"] == text and r["image_requested"] is False and ai.calls == []


def test_audit_fingerprint_is_of_the_text_that_actually_left(tmp_path, monkeypatch):
    import hashlib

    c = ai_client(tmp_path, monkeypatch, FakeAI(CUP_EN))
    c.post("/api/send", headers=H, json={"text": CUP_ES, "confirm": True})
    entry = c.get("/api/audit", headers=H).json()["entries"][0]
    assert entry["sha256"] == hashlib.sha256(CUP_EN.encode()).hexdigest()[:16] and entry["chars"] == len(CUP_EN)


# --- acceso desde la red wifi (--lan) -----------------------------------------------------------------------

def lan_client(tmp_path, hosts=("192.168.129.75", "Federico.local")):
    app = create_app(token=TOKEN, home=tmp_path, port=PORT, extra_hosts=hosts)
    return app


def test_lan_hosts_are_allowed_only_when_listed(tmp_path):
    app = lan_client(tmp_path)
    for host in ("192.168.129.75", "federico.local", "FEDERICO.LOCAL"):
        c = TestClient(app, base_url=f"http://{host}:{PORT}")
        assert c.get("/api/state", headers=H).status_code == 200
    for host in ("192.168.129.76", "evil.example", "10.0.0.5"):
        c = TestClient(app, base_url=f"http://{host}:{PORT}")
        assert c.get("/api/state", headers=H).status_code == 403
    assert TestClient(app, base_url="http://192.168.129.75:9999").get("/api/state", headers=H).status_code == 403


def test_lan_access_still_needs_the_token_and_a_matching_origin(tmp_path):
    c = TestClient(lan_client(tmp_path), base_url=f"http://192.168.129.75:{PORT}")
    assert c.get("/api/state").status_code == 401
    assert c.get("/api/state", headers={"x-gatepilot-token": "mal"}).status_code == 401
    assert c.get("/api/state", headers={**H, "origin": f"http://192.168.129.75:{PORT}"}).status_code == 200
    assert c.get("/api/state", headers={**H, "origin": "http://evil.example"}).status_code == 403


def test_without_lan_a_network_address_is_refused(tmp_path):
    app = create_app(token=TOKEN, home=tmp_path, port=PORT)
    c = TestClient(app, base_url=f"http://192.168.129.75:{PORT}")
    assert c.get("/api/state", headers=H).status_code == 403
