import pytest
from fakes import FakeAI

from gatepilot.detectors.heuristics import is_image_request
from gatepilot.pipeline import analyze_with_vault
from gatepilot.rewrite import clean_output, rewrite_for_image, verify
from gatepilot.vault import Vault

CUP_ES = "Genera una imagen de una taza de café sobre una mesa de madera, luz de la mañana"
CUP_EN = ("A steaming ceramic cup of coffee on a rustic wooden table, soft golden morning light, shallow depth "
          "of field, warm brown tones, cozy mood, product photography.")
ARGS = {"profile": "estricto", "plan": "gratuito"}


def prepared(text: str):
    result, scratch = analyze_with_vault(text, vault=Vault(), **ARGS)
    return result.sanitized_text, scratch


# --- ¿es un pedido de imagen? ------------------------------------------------------------------------------

@pytest.mark.parametrize("text", [
    CUP_ES, "Generate an image of a coffee cup", 'Diseña un logo para "Café Cerro Verde"',
    "Banner de Black Friday que diga \"50 % de descuento\"", "Imagen del nuevo modelo de zapatilla",
])
def test_image_requests_are_recognised(text):
    assert is_image_request(text)


@pytest.mark.parametrize("text", [
    "Agrega 3 testimonios de clientes satisfechos, con nombre y foto", "Escribe 5 titulares para clases de yoga",
    "Propón una paleta de 5 colores para una marca de café", "Redacta un correo para estos clientes",
    "Escribe un texto para acompañar la imagen del banner de verano",
])
def test_text_requests_are_not_rewritten_as_images(text):
    assert not is_image_request(text)


# --- limpieza de lo que devuelve el modelo -----------------------------------------------------------------

@pytest.mark.parametrize("raw,expected", [
    ("  A red car.  ", "A red car."),
    ("```\nA red car.\n```", "A red car."),
    ("Prompt: A red car.", "A red car."),
    ('"A red car."', "A red car."),
    ("Here is the prompt:\nA red car.", "A red car."),
    ('A logo with "Café Cerro Verde" on it.', 'A logo with "Café Cerro Verde" on it.'),
])
def test_clean_output(raw, expected):
    assert clean_output(raw) == expected


# --- verificación: las reglas deciden, no la IA ------------------------------------------------------------

def test_verify_accepts_a_clean_prompt():
    sanitized, scratch = prepared(CUP_ES)
    assert verify(CUP_EN, sanitized=sanitized, vault=scratch, **ARGS) == "ok"


def test_verify_rejects_empty_and_too_long():
    sanitized, scratch = prepared(CUP_ES)
    assert verify("ok", sanitized=sanitized, vault=scratch, **ARGS) == "empty"
    assert verify("word " * 400, sanitized=sanitized, vault=scratch, **ARGS) == "too_long"


def test_verify_requires_the_same_markers():
    sanitized, scratch = prepared("Diseña un logo para la clienta María López, estilo cálido")
    assert "[PERSONA_1]" in sanitized
    good = "A warm birthday card illustration for [PERSONA_1], soft pastel colors, joyful mood, clean layout."
    assert verify(good, sanitized=sanitized, vault=scratch, **ARGS) == "ok"
    assert verify(good.replace("[PERSONA_1]", "her"), sanitized=sanitized, vault=scratch, **ARGS) == "markers_lost"
    assert verify(good + " Also [PERSONA_2].", sanitized=sanitized, vault=scratch, **ARGS) == "markers_invented"


def test_verify_rejects_any_raw_value_even_when_rewritten_in_english():
    sanitized, scratch = prepared("Diseña un logo para la clienta María López, estilo cálido")
    leak = "A warm birthday illustration for María López [PERSONA_1], pastel colors, joyful mood, clean layout."
    assert verify(leak, sanitized=sanitized, vault=scratch, **ARGS) == "leaked"


def test_verify_rescans_for_new_personal_data():
    sanitized, scratch = prepared(CUP_ES)
    with_email = CUP_EN + " Contact ana.perez@example.com for details."
    assert verify(with_email, sanitized=sanitized, vault=scratch, **ARGS) == "data_found"


# --- reescritura con IA falsa ------------------------------------------------------------------------------

def test_rewrite_returns_the_verified_english_prompt():
    sanitized, scratch = prepared(CUP_ES)
    ai = FakeAI(CUP_EN)
    out = rewrite_for_image(ai, sanitized, vault=scratch, **ARGS)
    assert out.ok and out.prompt == CUP_EN and out.note == "ok" and out.model == "fake-qwen"
    assert len(ai.calls) == 1


def test_the_local_ai_only_sees_the_protected_text_never_raw_values():
    text = "Diseña un logo para la clienta María López, estilo cálido"
    sanitized, scratch = prepared(text)
    ai = FakeAI("A warm birthday card for [PERSONA_1], pastel colors, joyful mood, clean layout.")
    out = rewrite_for_image(ai, sanitized, vault=scratch, **ARGS)
    assert out.ok
    seen = " ".join(system + user for system, user in ai.calls)
    assert "María" not in seen and "López" not in seen and "[PERSONA_1]" in seen


def test_rewrite_without_a_ready_ai_reports_unavailable():
    sanitized, scratch = prepared(CUP_ES)
    assert rewrite_for_image(None, sanitized, vault=scratch, **ARGS).note == "unavailable"
    assert rewrite_for_image(FakeAI(CUP_EN, status="loading"), sanitized, vault=scratch, **ARGS).note == "unavailable"


def test_rewrite_retries_once_when_a_marker_is_lost_then_succeeds():
    sanitized, scratch = prepared("Diseña un logo para la clienta María López, estilo cálido")
    ai = FakeAI(["A warm birthday card for her, pastel colors, joyful mood, clean layout.",
                 "A warm birthday card for [PERSONA_1], pastel colors, joyful mood, clean layout."])
    out = rewrite_for_image(ai, sanitized, vault=scratch, **ARGS)
    assert out.ok and len(ai.calls) == 2


def test_rewrite_never_retries_after_a_leak_and_discards_the_result():
    sanitized, scratch = prepared("Diseña un logo para la clienta María López, estilo cálido")
    ai = FakeAI("A warm birthday card for María López [PERSONA_1], pastel colors, joyful mood, clean layout.")
    out = rewrite_for_image(ai, sanitized, vault=scratch, **ARGS)
    assert not out.ok and out.note == "leaked" and out.prompt == "" and len(ai.calls) == 1


def test_rewrite_survives_a_crashing_model():
    sanitized, scratch = prepared(CUP_ES)
    out = rewrite_for_image(FakeAI([RuntimeError("boom")]), sanitized, vault=scratch, **ARGS)
    assert not out.ok and out.note == "error"


def test_verify_keeps_hex_colors_and_quoted_texts():
    text = 'Banner de Black Friday que diga "50 % de descuento, solo hoy", colores #1E3A8A y #F59E0B'
    sanitized, scratch = prepared(text)
    good = ('A Black Friday banner with the text "50 % de descuento, solo hoy" in bold letters, the color #1E3A8A '
            "and the color #f59e0b, high contrast, clean modern layout.")
    assert verify(good, sanitized=sanitized, vault=scratch, **ARGS) == "ok"
    assert verify(good.replace("#1E3A8A", "navy"), sanitized=sanitized, vault=scratch, **ARGS) == "hex_lost"
    translated = good.replace('"50 % de descuento, solo hoy"', '"50% off, today only"')
    assert verify(translated, sanitized=sanitized, vault=scratch, **ARGS) == "quotes_lost"


def test_rewrite_retries_when_the_slogan_was_translated():
    text = 'Banner de Black Friday que diga "50 % de descuento, solo hoy", fondo negro'
    sanitized, scratch = prepared(text)
    bad = 'A Black Friday banner that says "50% off, today only", black background, bold type, high contrast.'
    good = 'A Black Friday banner with the text "50 % de descuento, solo hoy", black background, bold type, high contrast.'
    ai = FakeAI([bad, good])
    out = rewrite_for_image(ai, sanitized, vault=scratch, **ARGS)
    assert out.ok and out.prompt == good and len(ai.calls) == 2


def test_verify_rejects_hex_colors_the_user_never_gave():
    sanitized, scratch = prepared('Diseña un logo para "Heladería Polar", colores azul y blanco')
    invented = 'A minimalist logo for "Heladería Polar" in the color #1E3A8A on white, clean flat vector shapes.'
    assert verify(invented, sanitized=sanitized, vault=scratch, **ARGS) == "hex_invented"
    named = 'A minimalist logo for "Heladería Polar" in blue and white, clean flat vector shapes.'
    assert verify(named, sanitized=sanitized, vault=scratch, **ARGS) == "ok"


def test_the_system_prompt_contains_no_concrete_hex_color_the_model_could_copy():
    from gatepilot.rewrite import HEX_RX, SYSTEM

    assert HEX_RX.findall(SYSTEM) == []


def test_hex_codes_are_only_mentioned_to_the_model_when_the_user_gave_them():
    ai = FakeAI(CUP_EN)
    sanitized, scratch = prepared(CUP_ES)
    rewrite_for_image(ai, sanitized, vault=scratch, **ARGS)
    assert "hex" not in " ".join(ai.calls[0]).lower()
    ai = FakeAI("A banner in the color #1E3A8A, clean layout, bold shapes, bright mood.")
    sanitized, scratch = prepared("Crea un banner de verano, color #1E3A8A")
    assert rewrite_for_image(ai, sanitized, vault=scratch, **ARGS).ok and "#1E3A8A" in ai.calls[0][1]


def test_the_system_prompt_forbids_inventing_lettering_inside_the_image():
    from gatepilot.rewrite import SYSTEM

    assert "ONLY if the user wrote that exact text between double quotes" in SYSTEM and "text overlays" in SYSTEM


def test_verify_rejects_lettering_the_user_never_asked_for():
    sanitized, scratch = prepared("Genera una imagen de una taza de café, para un post de Café Cerro Verde")
    invented = 'A steaming cup of coffee on a wooden table, the text "Café Cerro Verde" in script at the bottom, warm light.'
    assert verify(invented, sanitized=sanitized, vault=scratch, **ARGS) == "quotes_invented"
    plain = "A steaming cup of coffee on a wooden table, warm morning light, cozy mood, clean composition without any text."
    assert verify(plain, sanitized=sanitized, vault=scratch, **ARGS) == "ok"


def test_rewrite_retries_asking_for_no_text_when_lettering_was_invented():
    sanitized, scratch = prepared("Genera una imagen de una taza de café, para un post de Café Cerro Verde")
    bad = 'A cup of coffee on a table, the text "Café Cerro Verde" at the bottom, soft light, cozy mood, clean layout.'
    good = "A cup of coffee on a wooden table, soft light, cozy mood, clean layout, no text anywhere in the image."
    ai = FakeAI([bad, good])
    out = rewrite_for_image(ai, sanitized, vault=scratch, **ARGS)
    assert out.ok and out.prompt == good and len(ai.calls) == 2
    assert "NO text" in ai.calls[1][1] and "NO text" not in ai.calls[0][1]
