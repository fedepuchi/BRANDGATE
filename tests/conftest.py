"""Las pruebas nunca tocan el llavero real del sistema ni las claves del entorno."""

import sys
import types

import pytest


@pytest.fixture(autouse=True)
def fake_keyring(monkeypatch):
    store: dict[tuple[str, str], str] = {}
    module = types.ModuleType("keyring")
    module.get_password = lambda service, user: store.get((service, user))
    module.set_password = lambda service, user, value: store.__setitem__((service, user), value)

    def delete_password(service, user):
        del store[(service, user)]

    module.delete_password = delete_password
    module.store = store
    monkeypatch.setitem(sys.modules, "keyring", module)
    for name in ("GEMINI_API_KEY", "GATEPILOT_GEMINI_API_KEY", "GOOGLE_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr("gatepilot.providers.gemini._dotenv_paths", lambda: [])  # ni el .env real del proyecto
    from gatepilot.providers import gemini

    gemini._last_good.clear()  # el modelo «recordado» no se cuela de una prueba a otra
    gemini.forget_cached_key()
    gemini._keyring_state["reader"] = None
    monkeypatch.setattr(gemini, "KEYRING_CACHE", 0.0)  # sin memoria entre pruebas
    return module
