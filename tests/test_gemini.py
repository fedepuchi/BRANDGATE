import base64
import json

import httpx
import pytest

from gatepilot.providers import GeminiProvider, ProviderError, pick_model

KEY = "AIza" + "K" * 35


def client(handler):
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_key_goes_in_header_never_in_url_and_body_has_only_the_prompt():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["headers"] = request.headers
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "hola"}]}}]})

    p = GeminiProvider(KEY, "modelo-x", client=client(handler))
    out = p.generate("[PERSONA_1] pide un titular")
    assert out.text == "hola" and out.model == "modelo-x"
    assert KEY not in seen["url"]
    assert seen["headers"]["x-goog-api-key"] == KEY
    assert seen["url"].startswith("https://generativelanguage.googleapis.com/")
    assert seen["body"]["contents"][0]["parts"][0]["text"] == "[PERSONA_1] pide un titular"
    assert "generationConfig" not in seen["body"]


def test_image_output_is_parsed():
    png = base64.b64encode(b"\x89PNG-demo").decode()

    def handler(request):
        body = json.loads(request.content)
        assert body["generationConfig"]["responseModalities"] == ["TEXT", "IMAGE"]
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [
            {"text": "listo"}, {"inlineData": {"mimeType": "image/png", "data": png}}]}}]})

    out = GeminiProvider(KEY, "img", client=client(handler)).generate("logo", want_image=True)
    assert out.images[0].mime == "image/png" and out.images[0].data_b64 == png


def test_models_are_listed_not_pinned():
    def handler(request):
        assert request.url.path.endswith("/models")
        return httpx.Response(200, json={"models": [
            {"name": "models/a-flash", "supportedGenerationMethods": ["generateContent"]},
            {"name": "models/embed-x", "supportedGenerationMethods": ["embedContent"]},
            {"name": "models/b-image", "supportedGenerationMethods": ["generateContent"]},
        ]})

    p = GeminiProvider(KEY, client=client(handler))
    assert p.list_models() == ["a-flash", "b-image"]
    assert pick_model(p.list_models(), want_image=False) == "a-flash"
    assert pick_model(p.list_models(), want_image=True) == "b-image"
    assert pick_model(["embed-x"], want_image=False) is None


LIST = {"models": [
    {"name": f"models/{n}", "supportedGenerationMethods": ["generateContent"]}
    for n in ("gemini-2.5-flash", "gemini-3.8-flash-lite", "gemini-3.5-flash", "gemini-3.8-flash", "gemini-3.8-pro", "gemini-3.8-flash-image")
] + [{"name": "models/embed-x", "supportedGenerationMethods": ["embedContent"]}]}


def test_auto_model_prefers_the_lightest_fast_model_then_the_newest_flash():
    from gatepilot.providers import rank_models

    names = [m["name"].removeprefix("models/") for m in LIST["models"]]
    ranked = rank_models(names, want_image=False)
    # ligeros primero (responden en ~1 s), luego flash (el más nuevo primero), luego el resto; sin imagen ni embeddings
    assert ranked == ["gemini-3.8-flash-lite", "gemini-3.8-flash", "gemini-3.5-flash", "gemini-2.5-flash", "gemini-3.8-pro"]
    assert rank_models(["gemini-3.5-transcribe", "gemini-3.5-flash-lite"], want_image=False) == ["gemini-3.5-flash-lite"]
    assert rank_models(names, want_image=True) == ["gemini-3.8-flash-image"]


def test_model_list_is_sorted_newest_first():
    def handler(request):
        return httpx.Response(200, json=LIST)

    assert GeminiProvider(KEY, client=client(handler)).list_models()[0].startswith("gemini-3.8")


def test_auto_mode_skips_a_model_that_is_no_longer_available():
    tried = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=LIST)
        model = request.url.path.split("/models/")[1].split(":")[0]
        tried.append(model)
        if model != "gemini-3.5-flash":
            return httpx.Response(404, json={"error": {"message": f"This model models/{model} is no longer available to new users."}})
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "ok"}]}}]})

    out = GeminiProvider(KEY, client=client(handler)).generate("hola")
    assert out.model == "gemini-3.5-flash" and out.text == "ok"
    assert tried[0] == "gemini-3.8-flash-lite" and tried[-1] == "gemini-3.5-flash"


def test_auto_mode_moves_on_when_the_first_model_is_overloaded():
    tried = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=LIST)
        model = request.url.path.split("/models/")[1].split(":")[0]
        tried.append(model)
        if model == "gemini-3.8-flash-lite":
            return httpx.Response(503, json={"error": {"message": "This model is currently experiencing high demand."}})
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "ok"}]}}]})

    out = GeminiProvider(KEY, client=client(handler)).generate("hola")
    assert tried == ["gemini-3.8-flash-lite", "gemini-3.8-flash"] and out.model == "gemini-3.8-flash"


def test_if_every_candidate_is_overloaded_the_last_error_is_raised():
    def handler(request):
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=LIST)
        return httpx.Response(503, json={"error": {"message": "high demand"}})

    with pytest.raises(ProviderError) as exc:
        GeminiProvider(KEY, client=client(handler)).generate("hola")
    assert exc.value.status == 503


IMG_LIST = {"models": [
    {"name": f"models/{n}", "supportedGenerationMethods": ["generateContent"]}
    for n in ("gemini-3.8-flash", "gemini-3.8-flash-image", "gemini-3.1-flash-image")
]}


def _image_handler(images_by_model):
    tried = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=IMG_LIST)
        if request.url.path.endswith("/interactions"):
            return httpx.Response(404, json={"error": {"message": "not found"}})
        model = request.url.path.split("/models/")[1].split(":")[0]
        tried.append(model)
        parts = [{"text": f"texto de {model}"}]
        if images_by_model.get(model):
            parts.append({"inlineData": {"mimeType": "image/png", "data": "aGVsbG8="}})
        return httpx.Response(200, json={"candidates": [{"content": {"parts": parts}}]})

    return handler, tried


def test_image_request_tries_the_next_image_model_when_no_image_comes_back():
    handler, tried = _image_handler({"gemini-3.1-flash-image": True})
    out = GeminiProvider(KEY, client=client(handler)).generate("una taza", want_image=True)
    assert tried == ["gemini-3.8-flash-image", "gemini-3.1-flash-image"]
    assert out.model == "gemini-3.1-flash-image" and out.images


def test_if_no_model_returns_an_image_the_text_is_delivered_not_an_error():
    handler, tried = _image_handler({})
    out = GeminiProvider(KEY, client=client(handler)).generate("una taza", want_image=True)
    assert out.images == [] and out.text.startswith("texto de gemini-3.8-flash-image")
    assert len(tried) == 2  # solo hay dos modelos de imagen


def test_a_text_only_model_that_rejects_image_output_is_retried_for_text():
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        seen.append("generationConfig" in body)
        if "generationConfig" in body:
            return httpx.Response(400, json={"error": {"message": "response modalities not supported"}})
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "solo texto"}]}}]})

    out = GeminiProvider(KEY, "gemini-3.8-flash", client=client(handler)).generate("una taza", want_image=True)
    assert seen == [True, False] and out.text == "solo texto"


def test_a_model_chosen_by_the_user_is_never_replaced():
    tried = []

    def handler(request):
        tried.append(request.url.path)
        return httpx.Response(404, json={"error": {"message": "no longer available"}})

    with pytest.raises(ProviderError):
        GeminiProvider(KEY, "elegido", client=client(handler)).generate("hola")
    assert len(tried) == 1


def test_auto_mode_tries_other_models_on_quota_errors_and_then_shows_the_last_one():
    def handler(request):
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=LIST)
        return httpx.Response(429, json={"error": {"message": "quota"}})

    with pytest.raises(ProviderError) as exc:
        GeminiProvider(KEY, client=client(handler)).generate("hola")
    assert exc.value.status == 429


def test_errors_never_leak_the_key():
    def handler(request):
        return httpx.Response(429, json={"error": {"message": f"quota exceeded for {KEY}"}})

    with pytest.raises(ProviderError) as exc:
        GeminiProvider(KEY, "m", client=client(handler)).generate("hola")
    assert KEY not in str(exc.value) and "429" in str(exc.value)


def test_blocked_prompt_feedback_is_an_error():
    def handler(request):
        return httpx.Response(200, json={"promptFeedback": {"blockReason": "SAFETY"}})

    with pytest.raises(ProviderError, match="SAFETY"):
        GeminiProvider(KEY, "m", client=client(handler)).generate("hola")


# --- modelos de imagen nuevos (diciembre de 2026): nombre sin «image» y API de interacciones -----------------

NEW_LIST = {"models": [
    {"name": f"models/{n}", "supportedGenerationMethods": m}
    for n, m in (("gemini-3.8-flash", ["generateContent"]), ("gemini-nano-banana-2.1", ["createInteraction"]),
                 ("gemini-3.1-flash-image", ["generateContent"]))
]}


def test_nano_banana_models_count_as_image_models_even_without_generate_content():
    from gatepilot.providers.gemini import is_image_model, rank_models

    names = ["gemini-3.8-flash", "gemini-nano-banana-2.1", "gemini-3.1-flash-image", "imagen-1.0-generate"]
    assert rank_models(names, True) == ["gemini-3.1-flash-image", "gemini-nano-banana-2.1", "imagen-1.0-generate"]
    assert rank_models(names, False) == ["gemini-3.8-flash"] and is_image_model("gemini-nano-banana-2.1")


def test_models_without_generate_content_are_listed_when_they_are_image_models():
    handler = lambda request: httpx.Response(200, json=NEW_LIST)  # noqa: E731
    listed = GeminiProvider(KEY, client=client(handler)).list_models()
    assert "gemini-nano-banana-2.1" in listed and "gemini-3.8-flash" in listed


def test_image_comes_from_the_interactions_api_when_generate_content_returns_none():
    seen = {}
    only_new = {"models": [m for m in NEW_LIST["models"] if "3.1" not in m["name"]]}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=only_new)
        if request.url.path.endswith("/interactions"):
            seen["headers"], seen["body"] = request.headers, json.loads(request.content)
            return httpx.Response(200, json={"id": "i1", "steps": [{"type": "model_output", "content": [
                {"type": "text", "text": "listo"}, {"type": "image", "data": "aGVsbG8=", "mime_type": "image/png"}]}]})
        return httpx.Response(404, json={"error": {"message": "model not found for generateContent"}})

    out = GeminiProvider(KEY, client=client(handler)).generate("un logo azul", want_image=True)
    assert out.model == "gemini-nano-banana-2.1" and out.images[0].data_b64 == "aGVsbG8="
    assert seen["body"]["model"] == "gemini-nano-banana-2.1" and seen["body"]["input"] == "un logo azul"
    assert seen["body"]["response_format"]["type"] == "image" and seen["headers"]["x-goog-api-key"] == KEY
    assert KEY not in json.dumps(seen["body"])


def test_a_free_plan_quota_error_on_images_is_shown_not_hidden():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=NEW_LIST)
        return httpx.Response(429, json={"error": {"message": "Quota exceeded, limit: 0"}})

    with pytest.raises(ProviderError) as exc:
        GeminiProvider(KEY, client=client(handler)).generate("un logo azul", want_image=True)
    assert exc.value.status == 429 and "limit: 0" in str(exc.value)


def test_text_goes_to_the_next_model_when_the_first_has_no_free_quota():
    tried = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=LIST)
        tried.append(request.url.path)
        if len(tried) == 1:
            return httpx.Response(429, json={"error": {"message": "limit: 0"}})
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "ok"}]}}]})

    assert GeminiProvider(KEY, client=client(handler)).generate("hola").text == "ok" and len(tried) == 2


# --- clave en un archivo .env -----------------------------------------------------------------------------------

def _use_dotenv(monkeypatch, tmp_path, text):
    path = tmp_path / ".env"
    path.write_text(text, encoding="utf-8")
    monkeypatch.setattr("gatepilot.providers.gemini._dotenv_paths", lambda: [tmp_path / "no-esta" / ".env", path])


@pytest.mark.parametrize("line", [f"GEMINI_API_KEY={KEY}", f'export GEMINI_API_KEY="{KEY}"', f"GOOGLE_API_KEY='{KEY}'", f"  GEMINI_API_KEY = {KEY}  "])
def test_the_key_can_live_in_a_dotenv_file(monkeypatch, tmp_path, line):
    from gatepilot.providers.gemini import key_source, load_api_key

    _use_dotenv(monkeypatch, tmp_path, "# comentario\nOTRA=1\n" + line + "\n")
    assert load_api_key() == KEY and key_source() == "dotenv"


def test_dotenv_ignores_comments_empty_values_and_other_variables(monkeypatch, tmp_path):
    from gatepilot.providers.gemini import key_source, load_api_key

    _use_dotenv(monkeypatch, tmp_path, f"# GEMINI_API_KEY={KEY}\nGEMINI_API_KEY=\nQUOTEPILOT_API_KEY={KEY}\n")
    assert load_api_key() is None and key_source() is None


def test_environment_variable_wins_over_dotenv_and_keyring(monkeypatch, tmp_path, fake_keyring):
    from gatepilot.providers.gemini import key_source, load_api_key

    _use_dotenv(monkeypatch, tmp_path, "GEMINI_API_KEY=de-archivo-" + "x" * 20 + "\n")
    fake_keyring.store[("brandgate", "gemini")] = "del-llavero-" + "y" * 20
    assert key_source() == "dotenv" and load_api_key().startswith("de-archivo")
    monkeypatch.setenv("GEMINI_API_KEY", "de-entorno-" + "z" * 20)
    assert key_source() == "env" and load_api_key().startswith("de-entorno")


def test_the_dotenv_key_never_reaches_the_state_payload(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from gatepilot.web.app import create_app

    _use_dotenv(monkeypatch, tmp_path, f"GEMINI_API_KEY={KEY}\n")
    c = TestClient(create_app(token="t" * 20, home=tmp_path, port=8765), base_url="http://127.0.0.1:8765", client=("127.0.0.1", 1))
    r = c.get("/api/state", headers={"x-gatepilot-token": "t" * 20})
    assert r.json()["gemini_key_source"] == "dotenv" and KEY not in r.text


# --- lentitud real de los modelos nuevos (medida con una clave real el 2026-12-07) --------------------------------

def test_a_model_that_does_not_answer_in_time_moves_on_to_the_next_one():
    tried = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=LIST)
        tried.append(request.url.path)
        if len(tried) == 1:
            raise httpx.ReadTimeout("lento", request=request)
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "ok"}]}}]})

    out = GeminiProvider(KEY, client=client(handler)).generate("hola")
    assert out.text == "ok" and len(tried) == 2


def test_a_timeout_on_a_chosen_model_is_an_error_with_a_clear_message():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("lento", request=request)

    with pytest.raises(ProviderError) as exc:
        GeminiProvider(KEY, "gemini-3.8-flash", client=client(handler)).generate("hola")
    assert exc.value.status == 408 and "no respondió" in str(exc.value)


def test_long_google_errors_are_cut_at_a_sentence_without_links():
    msg = ("You exceeded your current quota, please check your plan and billing details. For more information on this error, "
           "head to: https://aistudio.google.com/docs/rate-limits.\n* Quota exceeded for metric: generativelanguage.googleapis.com/x")

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, json={"error": {"message": msg}})

    with pytest.raises(ProviderError) as exc:
        GeminiProvider(KEY, "m", client=client(handler)).generate("hola")
    assert str(exc.value) == "HTTP 429: You exceeded your current quota, please check your plan and billing details."


# --- modo automático con lanzamiento escalonado (modelos lentos) ---------------------------------------------

def test_a_slow_model_does_not_hold_back_a_faster_one(monkeypatch):
    import time

    monkeypatch.setattr("gatepilot.providers.gemini.HEDGE_SECONDS", 0.05)
    tried = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=LIST)
        model = request.url.path.split("/models/")[1].split(":")[0]
        tried.append(model)
        if len(tried) == 1:
            time.sleep(0.6)  # el primero es lento
            return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "lento"}]}}]})
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "rápido"}]}}]})

    t = time.monotonic()
    out = GeminiProvider(KEY, client=client(handler)).generate("hola")
    assert out.text == "rápido" and len(tried) == 2 and time.monotonic() - t < 0.5


def test_the_model_that_answered_last_time_goes_first_next_time():
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=LIST)
        model = request.url.path.split("/models/")[1].split(":")[0]
        seen.append(model)
        if model == "gemini-3.8-flash":  # el más nuevo no tiene cuota: responde el siguiente
            return httpx.Response(429, json={"error": {"message": "limit: 0"}})
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "ok"}]}}]})

    p = GeminiProvider(KEY, client=client(handler))
    p.generate("uno")
    winner = seen[-1]
    seen.clear()
    p.generate("dos")
    assert seen == [winner]


def test_image_requests_are_never_hedged_in_parallel(monkeypatch):
    monkeypatch.setattr("gatepilot.providers.gemini.HEDGE_SECONDS", 0.0)
    handler, tried = _image_handler({"gemini-3.1-flash-image": True})
    GeminiProvider(KEY, client=client(handler)).generate("una taza", want_image=True)
    assert tried == ["gemini-3.8-flash-image", "gemini-3.1-flash-image"]  # uno tras otro: cada imagen cuesta


# --- el llavero nunca cuelga la interfaz ------------------------------------------------------------------------

def test_a_keychain_that_waits_for_the_user_does_not_block_the_app(monkeypatch, fake_keyring):
    import threading
    import time

    from gatepilot.providers import gemini

    release = threading.Event()

    def slow_get(service, user):  # simula el aviso «¿permitir acceso al llavero?» sin responder
        release.wait(5)
        return KEY

    monkeypatch.setattr(fake_keyring, "get_password", slow_get)
    monkeypatch.setattr(gemini, "KEYRING_WAIT", 0.1)
    t = time.monotonic()
    assert gemini.load_api_key() is None and time.monotonic() - t < 1.0  # sigue sin clave, pero responde
    t = time.monotonic()
    assert gemini.load_api_key() is None and time.monotonic() - t < 0.2  # y no abre otra lectura mientras espera
    release.set()
    gemini._keyring_state["reader"].join(2)
    assert gemini.load_api_key() == KEY  # cuando se contesta el aviso, la clave aparece


def test_the_keychain_value_is_remembered_briefly(monkeypatch, fake_keyring):
    from gatepilot.providers import gemini

    monkeypatch.setattr(gemini, "KEYRING_CACHE", 60.0)
    calls = []
    monkeypatch.setattr(fake_keyring, "get_password", lambda s, u: calls.append(s) or KEY)
    assert gemini.load_api_key() == KEY and gemini.load_api_key() == KEY
    assert len(calls) == 1
    gemini.forget_cached_key()
    gemini.load_api_key()
    assert len(calls) == 2


def test_a_connection_that_google_drops_moves_on_to_the_next_model():
    tried = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=LIST)
        tried.append(request.url.path)
        if len(tried) == 1:
            raise httpx.RemoteProtocolError("Server disconnected without sending a response.", request=request)
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "ok"}]}}]})

    assert GeminiProvider(KEY, client=client(handler)).generate("hola").text == "ok" and len(tried) == 2


def test_if_every_model_drops_the_connection_the_error_is_clear_and_temporary():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=LIST)
        raise httpx.ConnectError("sin red", request=request)

    with pytest.raises(ProviderError) as exc:
        GeminiProvider(KEY, client=client(handler)).generate("hola")
    assert exc.value.status == 503 and "No se pudo conectar" in str(exc.value) and KEY not in str(exc.value)


def test_a_dropped_connection_while_listing_models_is_retried_once():
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(1)
        if len(calls) == 1:
            raise httpx.RemoteProtocolError("Server disconnected without sending a response.", request=request)
        return httpx.Response(200, json=LIST)

    assert "gemini-3.8-flash" in GeminiProvider(KEY, client=client(handler)).list_models() and len(calls) == 2
