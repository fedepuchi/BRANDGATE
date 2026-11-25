import pytest

from gatepilot.pipeline import analyze, analyze_with_vault
from gatepilot.policy import action_for, effective_profile
from gatepilot.vault import Vault
from gatepilot.web.examples import EXAMPLES


def test_free_plan_forces_strict_profile():
    assert effective_profile("personal", "gratuito") == ("estricto", True)
    assert effective_profile("equilibrado", "pago") == ("equilibrado", False)
    assert effective_profile("estricto", "gratuito") == ("estricto", False)


def test_policy_table_follows_docs():
    assert action_for("credencial.api_key", "personal") == "bloquear"
    assert action_for("identificador.cedula", "equilibrado") == "ofuscar"
    assert action_for("identificador.cedula", "estricto") == "bloquear"
    assert action_for("identificador.nombre", "estricto") == "ofuscar"
    assert action_for("marketing.lista_contactos", "personal") == "bloquear"
    assert action_for("categoria.desconocida", "estricto") == "bloquear"  # cerrado ante lo desconocido


@pytest.mark.parametrize("ex", EXAMPLES, ids=lambda e: e["id"])
@pytest.mark.parametrize("lang", ["es", "en"])
def test_examples_behave_as_documented(ex, lang):
    result = analyze(ex[lang], profile="estricto", plan="gratuito", lang=lang)
    got = result.decision.action
    expected = ex["expect"]
    # "permitir" y "avisar" no impiden el envío: se comprueba la acción más fuerte.
    if expected == "permitir":
        assert got == "permitir", [f.category for f in result.findings]
    elif expected == "avisar":
        assert got == "avisar", [f.category for f in result.findings]
    else:
        assert got == expected, [(f.category, f.action) for f in result.findings]


def test_names_are_obfuscated_and_consistent_in_strict():
    text = "Responde a la reseña de Carlos Gómez. Luego escribe a Carlos Gómez de nuevo."
    # Segunda mención sin cue: solo la primera se detecta (nombres provisionales)
    result = analyze(text)
    assert result.decision.action == "ofuscar"
    assert "[PERSONA_1]" in result.sanitized_text
    assert "Carlos" not in result.sanitized_text


def test_same_value_same_marker_across_analyses_after_commit():
    vault = Vault()
    r1, scratch = analyze_with_vault("cliente Ana Pérez", vault=vault)
    vault.commit(scratch)
    r2, _ = analyze_with_vault("la gerente Luis Gómez y la cliente Ana Pérez", vault=vault)
    assert "[PERSONA_1]" in r2.sanitized_text and "[PERSONA_2]" in r2.sanitized_text
    assert r1.sanitized_text == "cliente [PERSONA_1]"


def test_analysis_does_not_dirty_the_vault_until_commit():
    vault = Vault()
    analyze_with_vault("cliente Ana Pérez", vault=vault)
    assert vault.values == {}


def test_canaries_never_reach_the_sanitized_text():
    canaries = ["8-777-7777", "ana.canario@example.com", "+507 6999-9999", "AIza" + "Z" * 35]
    text = (
        "Responde a la cliente Ana Canario: su cédula es 8-777-7777, correo ana.canario@example.com, "
        "tel +507 6999-9999, clave AIza" + "Z" * 35
    )
    result = analyze(text, profile="equilibrado", plan="pago")
    for c in canaries:
        assert c not in result.sanitized_text
    assert result.decision.action == "bloquear"  # hay una credencial


def test_balanced_profile_obfuscates_cedula_instead_of_blocking():
    result = analyze("cédula 8-000-0000 del cliente Ana Pérez", profile="equilibrado", plan="pago")
    assert result.decision.action == "ofuscar"
    assert "[CEDULA_1]" in result.sanitized_text and "[PERSONA_1]" in result.sanitized_text


def test_confirmation_is_required_without_local_ai():
    result = analyze("Dame ideas de posts para la semana del café, tono cercano")
    assert result.decision.action == "permitir"
    assert result.decision.requires_confirmation is True
    assert result.ai_local["available"] is False


def test_blocked_text_has_no_confirmation():
    result = analyze("token = EAAB0000000000000000000000000000")
    assert result.decision.action == "bloquear"
    assert result.decision.requires_confirmation is False
    assert "EAAB0000" not in result.sanitized_text


def test_rescan_fails_closed_if_something_remains(monkeypatch):
    """Si tras sanear aún queda un dato que la política ofuscaría, el envío se bloquea."""
    import gatepilot.pipeline as p

    original = p._collect
    calls = {"n": 0}

    def fake_collect(text):
        calls["n"] += 1
        return original(text)

    monkeypatch.setattr(p, "_collect", fake_collect)
    # Se fuerza un marcador que el detector vuelve a ver como correo: simulamos con un texto que se "escapa".
    monkeypatch.setattr(p.Vault, "marker_for", lambda self, category, value: "x@example.com", raising=True)
    result = p.analyze("correo ana@example.com", profile="estricto", plan="gratuito")
    assert result.decision.rescan_failed is True
    assert result.decision.action == "bloquear"


def test_english_messages():
    result = analyze("Say it is 100% guaranteed", lang="en")
    labels = [f.label for f in result.findings]
    assert "Verifiable advertising claim" in labels
