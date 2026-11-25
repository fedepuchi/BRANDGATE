"""Proveedor de demostración: responde sin internet para poder ver el flujo completo.

Conserva en la respuesta los marcadores que recibe (``[PERSONA_1]``…) para que se vea la rehidratación, y
dibuja ilustraciones de ejemplo en SVG (una taza de café, un logo, una escena genérica). **No** es Gemini:
las respuestas son plantillas y las imágenes son dibujos locales, nunca imágenes generadas por IA.
"""

from __future__ import annotations

import base64
import hashlib
import html
import re

from .base import ImageOut, ProviderResult

_MARKER = re.compile(r"\[(?:PERSONA|EMAIL|TELEFONO|CEDULA|RUC|CUENTA|TARJETA|IBAN|IP)_\d+\]")
_HEX = re.compile(r"#[0-9A-Fa-f]{6}\b")
_EN_HINT = re.compile(r"(?i)\b(the|and|for|write|create|make|design|generate|with|your|our|please|logo for)\b")
_ES_HINT = re.compile(r"(?i)\b(para|con|una|el|la|los|las|que|de)\b")
_IMAGE = re.compile(r"(?i)\b(im[aá]gen(?:es)?|foto|ilustraci[oó]n|banner|p[oó]ster|image|picture|photo|illustration|poster)\b")
_LOGO = re.compile(r"(?i)\b(logo(?:tipo)?|identidad de marca|brand identity)\b")
_PALETTE = re.compile(r"(?i)\b(paleta|colores|palette|colou?rs)\b")
_COFFEE = re.compile(r"(?i)\b(taza|caf[eé]|coffee|cup|espresso|latte)\b")
_QUOTED = re.compile(r"[\"“«]([^\"”»]{2,40})[\"”»]")
# Dos o más palabras con mayúscula inicial seguidas (p. ej. «Café Cerro Verde»), que no abran la oración.
_CAP_RUN = re.compile(r"(?<![.!?¿¡]\s)(?<!^)\b([A-ZÁÉÍÓÚÑ][\wáéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][\wáéíóúñ]+)+)")
_NOT_BRANDS = {"Black Friday", "Cyber Monday", "Día Del Niño"}
_DEFAULT_COLORS = ["#1F6F5B", "#E9B44C", "#F4EFE6", "#2C3E50", "#D1495B"]
_COFFEE_COLORS = ["#F7F0E3", "#B98A57", "#5B3A29", "#FBF8F2", "#D9CDB8"]
_FONT = "system-ui,-apple-system,Segoe UI,sans-serif"


def _is_en(prompt: str) -> bool:
    return len(_EN_HINT.findall(prompt)) >= 2 and not _ES_HINT.search(prompt)


def _palette_for(prompt: str) -> list[str]:
    found = list(dict.fromkeys(c.upper() for c in _HEX.findall(prompt)))
    if len(found) >= 3:
        return found[:5]
    seed = int(hashlib.sha256(prompt.encode()).hexdigest()[:8], 16)
    base = _DEFAULT_COLORS[:]
    rot = seed % len(base)
    return (found + base[rot:] + base[:rot])[:5]


def _brand_name(prompt: str) -> str | None:
    m = _QUOTED.search(prompt)
    if m:
        return m.group(1).strip()
    m = re.search(r"(?:para|for)\s+([A-ZÁÉÍÓÚÑ][\wáéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][\wáéíóúñ]+){0,2})", prompt)
    if m and not _MARKER.fullmatch(m.group(1)):
        return m.group(1)
    for m in _CAP_RUN.finditer(prompt):
        if m.group(1) not in _NOT_BRANDS:
            return m.group(1)
    return None


def _luma(hex_color: str) -> float:
    r, g, b = (int(hex_color[i : i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _wrap(body: str, label: str) -> str:
    badge = (
        '<rect x="14" y="14" width="64" height="24" rx="12" fill="#000" opacity="0.4"/>'
        f'<text x="46" y="30.5" text-anchor="middle" font-family="{_FONT}" font-size="12" font-weight="700" '
        'letter-spacing="1" fill="#fff">DEMO</text>'
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400" role="img" '
        f'aria-label="{html.escape(label, quote=True)}">{body}{badge}</svg>'
    )


def _coffee_svg() -> str:
    """Una taza de café sobre una mesa de madera, con luz de la mañana."""
    body = (
        '<defs>'
        '<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F7F0E3"/><stop offset="1" stop-color="#EADCC4"/></linearGradient>'
        '<linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B98A57"/><stop offset="1" stop-color="#8E6238"/></linearGradient>'
        '<linearGradient id="beam" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF4CF" stop-opacity=".95"/><stop offset="1" stop-color="#FFF4CF" stop-opacity="0"/></linearGradient>'
        '</defs>'
        '<rect width="400" height="400" fill="url(#wall)"/>'
        '<polygon points="30,0 210,0 340,300 120,300" fill="url(#beam)"/>'
        '<rect y="262" width="400" height="138" fill="url(#wood)"/>'
        '<path d="M0 296h400M0 334h400M0 372h400" stroke="#6F4A28" stroke-opacity=".35" stroke-width="2"/>'
        '<ellipse cx="206" cy="322" rx="96" ry="14" fill="#3B2410" opacity=".28"/>'
        '<ellipse cx="200" cy="306" rx="88" ry="15" fill="#FBF8F2"/>'
        '<ellipse cx="200" cy="302" rx="62" ry="9" fill="#EDE5D6"/>'
        '<path d="M251 240q36 2 30 27-4 17-31 14" fill="none" stroke="#D9CDB8" stroke-width="12" stroke-linecap="round"/>'
        '<path d="M251 240q36 2 30 27-4 17-31 14" fill="none" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round"/>'
        '<path d="M144 226h112l-9 58q-47 24-94 0z" fill="#FFFFFF" stroke="#D9CDB8" stroke-width="2"/>'
        '<ellipse cx="200" cy="226" rx="56" ry="10" fill="#FFFFFF" stroke="#D9CDB8" stroke-width="2"/>'
        '<ellipse cx="200" cy="227" rx="49" ry="7.5" fill="#5B3A29"/>'
        '<path d="M178 205q-11-15 0-28t0-26M200 198q-11-15 0-28t0-26M222 205q-11-15 0-28t0-26" fill="none" stroke="#B9A98C" stroke-opacity=".7" stroke-width="5" stroke-linecap="round"/>'
    )
    return _wrap(body, "Taza de café sobre una mesa de madera")


def _brand_svg(name: str | None, colors: list[str], with_cup: bool) -> str:
    """Logo (con taza) o escena genérica (sin taza). Fondo = el color más claro; texto = el más oscuro."""
    ordered = sorted(colors[:5], key=_luma)
    dark, rest, light = ordered[0], ordered[1:-1] or [ordered[0]], ordered[-1]
    c1 = rest[0]
    c2 = rest[-1] if len(rest) > 1 else "#E9B44C"
    body = (
        f'<rect width="400" height="400" fill="{light}"/>'
        f'<circle cx="292" cy="104" r="34" fill="{c2}"/>'
        f'<polygon points="40,252 150,112 260,252" fill="{c1}"/>'
        f'<polygon points="170,252 272,142 372,252" fill="{dark}" opacity="0.92"/>'
        f'<rect x="40" y="248" width="320" height="8" rx="4" fill="{c1}"/>'
    )
    if with_cup:
        body += (
            f'<path d="M160 284h80l-7 36q-33 14-66 0z" fill="{c2}"/>'
            f'<path d="M240 292h12a13 13 0 0 1 0 26h-14" fill="none" stroke="{c2}" stroke-width="8"/>'
        )
    if name:
        label = html.escape(name[:24])
        size = 26 if len(name) <= 14 else 19
        y = 372 if with_cup else 340
        body += f'<text x="200" y="{y}" text-anchor="middle" font-family="{_FONT}" font-size="{size}" font-weight="700" fill="{dark}">{label}</text>'
    return _wrap(body, f"Logo de {name}" if name else "Ilustración de demostración")


def _svg_b64(svg: str) -> str:
    return base64.b64encode(svg.encode()).decode()


class DemoProvider:
    name = "demo"
    model = "demo-local"

    def __init__(self) -> None:
        self.requests: list[str] = []  # lo único que "salió": útil para comprobar que no hay valores crudos

    def generate(self, prompt: str, *, want_image: bool = False, lang: str = "es") -> ProviderResult:
        self.requests.append(prompt)
        en = lang == "en" or _is_en(prompt)
        markers = list(dict.fromkeys(_MARKER.findall(prompt)))
        person = next((m for m in markers if m.startswith("[PERSONA")), None)
        name = _brand_name(prompt)
        images: list[ImageOut] = []
        is_logo = bool(_LOGO.search(prompt))
        is_image = want_image or (bool(_IMAGE.search(prompt)) and not _PALETTE.search(prompt))  # want_image lo decide el servidor

        if is_logo or is_image:
            if not is_logo and _COFFEE.search(prompt):
                colors = _COFFEE_COLORS
                svg = _coffee_svg()
                what_es, what_en = "una taza de café sobre una mesa de madera con luz de la mañana", "a coffee cup on a wooden table in morning light"
            else:
                colors = _palette_for(prompt)
                svg = _brand_svg(name, colors, with_cup=is_logo)
                what_es, what_en = ("un logo", "a logo") if is_logo else ("una escena de ejemplo", "a sample scene")
            alt = ("Ilustración de demostración: " + what_en) if en else ("Ilustración de demostración: " + what_es)
            images.append(ImageOut(mime="image/svg+xml", data_b64=_svg_b64(svg), alt=alt))
            who_es = f" para {name}" if name and is_logo else ""
            who_en = f" for {name}" if name and is_logo else ""
            if en:
                text = (f"Demo illustration of {what_en}{who_en}. Palette: {', '.join(colors)}. "
                        "It is a local drawing, not an image generated by Gemini.")
            else:
                text = (f"Ilustración de demostración de {what_es}{who_es}. Paleta: {', '.join(colors)}. "
                        "Es un dibujo local, no una imagen generada por Gemini.")
        elif _PALETTE.search(prompt):
            text = ("Palette proposal:\n" if en else "Propuesta de paleta:\n") + "\n".join(f"- {c}" for c in _palette_for(prompt))
        elif re.search(r"(?i)\b(titular|headline)", prompt):
            heads = (["Start today, feel the difference", "Your best week begins here", "Small steps, big change",
                      "Try it free this week", "Made for you, made to last"] if en else
                     ["Empieza hoy y siente la diferencia", "Tu mejor semana comienza aquí", "Pequeños pasos, grandes cambios",
                      "Pruébalo esta semana", "Hecho para ti, hecho para durar"])
            text = ("Five headline options:\n" if en else "Cinco opciones de titular:\n") + "\n".join(f"{i}. {h}" for i, h in enumerate(heads, 1))
        elif re.search(r"(?i)\b(reseña|review)", prompt):
            who = person or ("there" if en else "")
            text = (f"Hi {who}, thank you for your feedback. We are sorry about the experience and want to fix it. "
                    "Please write to us so we can review your case.") if en else (
                f"Hola {who}, gracias por tu comentario. Lamentamos lo ocurrido y queremos resolverlo. "
                "Escríbenos para revisar tu caso.")
        elif re.search(r"(?i)\b(correo|mail|email|newsletter)", prompt):
            who = person or ("there" if en else "")
            text = (f"Subject: We miss you\n\nHi {who}, it has been a while! Here is an offer made for you. See you soon."
                    if en else f"Asunto: Te extrañamos\n\nHola {who}, ¡hace tiempo que no te vemos! Tenemos una propuesta para ti. Te esperamos.")
        else:
            text = ("Here is a first draft based on your request. Add the goal, audience and channel to make it sharper."
                    if en else "Aquí tienes un primer borrador a partir de tu pedido. Agrega el objetivo, la audiencia y el canal para afinarlo.")
        if markers:
            text += ("\n\nMarkers kept in this answer: " if en else "\n\nMarcadores que se conservaron en esta respuesta: ") + ", ".join(markers)
        return ProviderResult(text=text, images=images, model=self.model, provider=self.name, demo=True)
