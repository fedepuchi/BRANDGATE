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


def test_auto_model_prefers_the_newest_flash_not_the_oldest():
    from gatepilot.providers import rank_models

    names = [m["name"].removeprefix("models/") for m in LIST["models"]]
    ranked = rank_models(names, want_image=False)
    # flash (el más nuevo primero), luego flash-lite, luego el resto; sin modelos de imagen ni de embeddings
    assert ranked == ["gemini-3.8-flash", "gemini-3.5-flash", "gemini-2.5-flash", "gemini-3.8-flash-lite", "gemini-3.8-pro"]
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
    assert tried[0] == "gemini-3.8-flash" and tried[-1] == "gemini-3.5-flash"


def test_auto_mode_moves_on_when_the_newest_model_is_overloaded():
    tried = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json=LIST)
        model = request.url.path.split("/models/")[1].split(":")[0]
        tried.append(model)
        if model == "gemini-3.8-flash":
            return httpx.Response(503, json={"error": {"message": "This model is currently experiencing high demand."}})
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "ok"}]}}]})

    out = GeminiProvider(KEY, client=client(handler)).generate("hola")
    assert tried == ["gemini-3.8-flash", "gemini-3.5-flash"] and out.model == "gemini-3.5-flash"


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


def test_auto_mode_does_not_hide_real_errors():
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
