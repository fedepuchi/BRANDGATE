import httpx
from fastapi.testclient import TestClient

from gatepilot.gemini_check import check, render
from gatepilot.providers import GeminiProvider
from gatepilot.web.app import create_app

KEY = "AIza" + "C" * 35
TOKEN = "token-de-prueba-123"
H = {"x-gatepilot-token": TOKEN}
MODELS = {"models": [{"name": f"models/{n}", "supportedGenerationMethods": ["generateContent"]}
                     for n in ("gemini-3.8-flash", "gemini-3.1-flash-image")]}
OK_TEXT = {"candidates": [{"content": {"parts": [{"text": "OK"}]}}]}
OK_IMAGE = {"candidates": [{"content": {"parts": [{"inlineData": {"mimeType": "image/png", "data": "aGk="}}]}}]}


def factory(handler):
    return lambda key, model: GeminiProvider(key, model, client=httpx.Client(transport=httpx.MockTransport(handler)))


def handler_for(text=(200, OK_TEXT), image=(200, OK_IMAGE)):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=MODELS)
        status, body = image if "image" in request.url.path else text
        return httpx.Response(status, json=body)

    return handler


def test_check_without_a_key_says_so():
    assert check(factory(handler_for()))["error"] == "no_key"


def test_check_reports_text_and_lists_image_models_without_spending_an_image(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    seen = []

    def handler(request):
        seen.append(request.url.path)
        return handler_for()(request)

    result = check(factory(handler))
    assert result["ok"] and result["models"] == 2 and result["text"]["model"] == "gemini-3.8-flash"
    assert result["image_models"] == ["gemini-3.1-flash-image"] and result["image"] is None
    assert not any("image:generate" in p or "flash-image" in p for p in seen)  # no se pidió ninguna imagen


def test_image_check_is_opt_in_and_reports_the_free_plan_problem(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    quota = (429, {"error": {"message": "Quota exceeded, limit: 0"}})
    result = check(factory(handler_for(image=quota)), image=True)
    assert result["text"]["ok"] and result["image"]["ok"] is False and result["image"]["status"] == 429 and not result["ok"]
    assert any("limit: 0" in line for line in render(result))
    assert KEY not in str(result)


def test_bad_key_is_reported_at_the_model_list(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    bad = factory(lambda request: httpx.Response(400, json={"error": {"message": "API key not valid"}}))
    result = check(bad)
    assert result["stage"] == "models" and result["status"] == 400
    assert render(result)[0].startswith("✗")


def test_endpoint_is_local_only_and_never_returns_the_key(tmp_path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    app = create_app(token=TOKEN, home=tmp_path, port=8765, provider_factory=factory(handler_for()))
    local = TestClient(app, base_url="http://127.0.0.1:8765", client=("127.0.0.1", 5000))
    r = local.post("/api/gemini/check", headers=H, json={})
    assert r.status_code == 200 and r.json()["ok"] is True and KEY not in r.text
    remote = TestClient(app, base_url="http://127.0.0.1:8765", client=("192.168.1.9", 5000))
    assert remote.post("/api/gemini/check", headers=H, json={}).status_code == 403
