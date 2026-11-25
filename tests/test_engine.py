import time

import pytest

from gatepilot.engine import LlamaLocalAI, LocalAIUnavailable, find_model


def wait_until_settled(ai, seconds=3.0):
    end = time.monotonic() + seconds
    while ai.status == "loading" and time.monotonic() < end:
        time.sleep(0.01)


class FakeLlama:
    def create_chat_completion(self, messages, max_tokens, temperature, top_p):
        assert messages[0]["role"] == "system" and messages[1]["role"] == "user"
        return {"choices": [{"message": {"content": "  hola  "}}]}


def test_find_model_prefers_the_env_path(tmp_path, monkeypatch):
    f = tmp_path / "mi-modelo.gguf"
    f.write_bytes(b"x")
    monkeypatch.setenv("GATEPILOT_MODEL_PATH", str(f))
    assert find_model() == f
    monkeypatch.setenv("GATEPILOT_MODEL_PATH", str(tmp_path / "no-existe.gguf"))
    assert find_model() is None


def test_find_model_loads_split_models_from_the_first_shard(tmp_path, monkeypatch):
    monkeypatch.delenv("GATEPILOT_MODEL_PATH", raising=False)
    monkeypatch.setenv("GATEPILOT_HOME", str(tmp_path))
    models = tmp_path / "models"
    models.mkdir()
    for name in ("m-00002-of-00002.gguf", "m-00001-of-00002.gguf"):
        (models / name).write_bytes(b"x")
    assert find_model() == models / "m-00001-of-00002.gguf"


def test_missing_model_means_absent():
    ai = LlamaLocalAI(None)
    ai.start()
    assert ai.status == "absent" and "modelo" in ai.detail


def test_model_loads_in_the_background_and_answers(tmp_path):
    f = tmp_path / "qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf"
    ai = LlamaLocalAI(f, loader=lambda path, n_ctx: FakeLlama())
    assert ai.model_name == "qwen2.5-7b-instruct-q4_k_m" and ai.status == "idle"
    ai.start()
    wait_until_settled(ai)
    assert ai.status == "ready"
    assert ai.chat("sistema", "usuario") == "hola"


def test_chat_before_ready_raises(tmp_path):
    ai = LlamaLocalAI(tmp_path / "m.gguf", loader=lambda path, n_ctx: FakeLlama())
    with pytest.raises(LocalAIUnavailable):
        ai.chat("s", "u")


def test_load_failures_are_reported_not_raised(tmp_path):
    def boom(path, n_ctx):
        raise RuntimeError("sin memoria")

    ai = LlamaLocalAI(tmp_path / "m.gguf", loader=boom)
    ai.start()
    wait_until_settled(ai)
    assert ai.status == "error" and "sin memoria" in ai.detail

    def no_lib(path, n_ctx):
        raise ImportError("llama_cpp")

    ai2 = LlamaLocalAI(tmp_path / "m.gguf", loader=no_lib)
    ai2.start()
    wait_until_settled(ai2)
    assert ai2.status == "absent" and "llama-cpp-python" in ai2.detail
