"""Ajustes de este equipo: clave de Gemini, acceso por wifi y descarga del modelo. Solo desde la propia computadora."""

import hashlib

import httpx
import pytest
from fakes import FakeAI
from fastapi.testclient import TestClient

from gatepilot import settings
from gatepilot.model_download import ModelDownloader, ModelFile, ModelManifest
from gatepilot.web.app import create_app

TOKEN = "token-de-prueba-123"
PORT = 8765
H = {"x-gatepilot-token": TOKEN}
KEY = "AIza" + "Q" * 35
LAN_URL = f"http://192.168.1.20:{PORT}/?t={TOKEN}"


def make(tmp_path, client_ip="127.0.0.1", **kw):
    app = create_app(token=TOKEN, home=tmp_path, port=PORT, **kw)
    return TestClient(app, base_url=f"http://127.0.0.1:{PORT}", client=(client_ip, 50000))


def test_key_is_saved_in_the_keyring_and_never_returned(tmp_path, fake_keyring):
    c = make(tmp_path)
    r = c.post("/api/key", headers=H, json={"key": f"  {KEY}  "})
    assert r.status_code == 200 and r.json()["gemini_key_source"] == "keyring" and KEY not in r.text
    assert fake_keyring.store == {("brandgate", "gemini"): KEY}
    assert not any(KEY in p.read_text(errors="ignore") for p in tmp_path.rglob("*") if p.is_file())
    r = c.delete("/api/key", headers=H)
    assert r.json()["gemini_key_present"] is False and fake_keyring.store == {}


def test_a_key_saved_under_the_old_name_still_works(tmp_path, fake_keyring):
    fake_keyring.store[("gatepilot", "gemini")] = KEY
    assert make(tmp_path).get("/api/state", headers=H).json()["gemini_key_present"] is True


@pytest.mark.parametrize("bad", ["corta", "con espacios " * 4, "x" * 300])
def test_strange_keys_are_rejected_without_echo(tmp_path, fake_keyring, bad):
    r = make(tmp_path).post("/api/key", headers=H, json={"key": bad})
    assert r.status_code == 400 and r.json() == {"code": "bad_key"} and fake_keyring.store == {}


@pytest.mark.parametrize("method,path,body", [
    ("post", "/api/key", {"key": KEY}), ("delete", "/api/key", None), ("post", "/api/settings", {"lan": True}),
    ("get", "/api/model", None), ("post", "/api/model/download", None), ("delete", "/api/audit", None),
])
def test_device_settings_are_refused_from_another_device_even_with_a_forged_host(tmp_path, method, path, body):
    c = make(tmp_path, client_ip="192.168.1.50")  # el Host dice 127.0.0.1, pero la dirección real es otra
    r = c.request(method.upper(), path, headers=H, json=body)
    assert r.status_code == 403
    assert c.request(method.upper(), path, json=body).status_code == 401  # y sin token, ni eso


def test_the_wifi_link_with_the_token_is_only_shown_on_this_computer(tmp_path):
    local = make(tmp_path, lan_urls=[LAN_URL]).get("/api/state", headers=H).json()
    assert local["local_client"] is True and local["lan"]["urls"] == [LAN_URL]
    remote = make(tmp_path, client_ip="192.168.1.50", lan_urls=[LAN_URL]).get("/api/state", headers=H)
    assert remote.json()["local_client"] is False and remote.json()["lan"]["urls"] == [] and LAN_URL not in remote.text


def test_wifi_setting_is_remembered(tmp_path):
    assert settings.load(tmp_path) == {"lan": False}
    r = make(tmp_path).post("/api/settings", headers=H, json={"lan": True})
    assert r.json()["lan"]["enabled"] is True and settings.load(tmp_path) == {"lan": True}


def test_broken_settings_file_falls_back_to_safe_defaults(tmp_path):
    (tmp_path / "settings.json").write_text('{"lan": "sí", "otra": 1', encoding="utf-8")
    assert settings.load(tmp_path) == {"lan": False}
    (tmp_path / "settings.json").write_text('{"lan": "sí", "otra": 1}', encoding="utf-8")
    assert settings.load(tmp_path) == {"lan": False}


# --- descarga del modelo (contra un servidor simulado) ------------------------------------------------------

DATA = b"modelo-de-mentira" * 100


def fake_downloader(tmp_path, monkeypatch, sha=None):
    manifest = ModelManifest("Prueba", (ModelFile("m-00001-of-00001.gguf", len(DATA), sha or hashlib.sha256(DATA).hexdigest()),))
    real = httpx.Client

    def client(*args, **kw):
        kw["transport"] = httpx.MockTransport(lambda request: httpx.Response(200, content=DATA))
        return real(*args, **kw)

    monkeypatch.setattr("gatepilot.model_download.httpx.Client", client)
    return ModelDownloader(tmp_path / "models", manifest, base_url="https://example.invalid", retry_wait=0)


class AbsentAI(FakeAI):
    model_path = None


def test_downloading_the_model_loads_the_local_ai(tmp_path, monkeypatch):
    created = []

    def factory():
        ai = FakeAI("ok")
        created.append(ai)
        return ai

    c = make(tmp_path, local_ai=AbsentAI(status="absent"), ai_factory=factory, downloader=fake_downloader(tmp_path, monkeypatch))
    assert c.get("/api/state", headers=H).json()["ai_local"]["can_download"] is True
    assert c.post("/api/model/download", headers=H).status_code == 200
    c.app.state.gp.download.join(5)
    status = c.get("/api/model", headers=H).json()
    assert status["state"] == "done" and status["done"] == status["total"] == len(DATA)
    assert (tmp_path / "models" / "m-00001-of-00001.gguf").read_bytes() == DATA
    assert created and c.get("/api/state", headers=H).json()["ai_local"]["status"] == "ready"


def test_a_corrupted_download_is_discarded(tmp_path, monkeypatch):
    c = make(tmp_path, local_ai=AbsentAI(status="absent"), downloader=fake_downloader(tmp_path, monkeypatch, sha="0" * 64))
    c.post("/api/model/download", headers=H)
    c.app.state.gp.download.join(5)
    status = c.get("/api/model", headers=H).json()
    assert status["state"] == "error" and "SHA-256" in status["error"]
    assert not (tmp_path / "models" / "m-00001-of-00001.gguf").exists()


def test_download_is_not_offered_when_the_local_ai_is_turned_off(tmp_path):
    c = make(tmp_path)
    assert c.get("/api/state", headers=H).json()["ai_local"]["can_download"] is False
    assert c.post("/api/model/download", headers=H).status_code == 400
