import pytest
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
    assert r.status_code == 200 and "GatePilot" in r.text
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
