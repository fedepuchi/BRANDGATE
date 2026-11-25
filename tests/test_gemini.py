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
