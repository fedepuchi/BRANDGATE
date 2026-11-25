"""Proveedor de demostración: responde sin internet para poder ver el flujo completo.

Conserva en la respuesta los marcadores que recibe (``[PERSONA_1]``…) para que se vea la rehidratación, y
dibuja imágenes y logos de ejemplo en SVG. **No** es Gemini: las respuestas son plantillas.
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
_IMAGE = re.compile(r"(?i)\b(im[aá]gen(?:es)?|foto|ilustraci[oó]n|banner|p[oó]ster|logo(?:tipo)?|image|picture|photo|illustration|poster)\b")
_LOGO = re.compile(r"(?i)\b(logo(?:tipo)?|identidad de marca|brand identity)\b")
_PALETTE = re.compile(r"(?i)\b(paleta|colores|palette|colou?rs)\b")
_QUOTED = re.compile(r"[\"“«]([^\"”»]{2,40})[\"”»]")
_DEFAULT_COLORS = ["#1F6F5B", "#E9B44C", "#F4EFE6", "#2C3E50", "#D1495B"]


def _is_en(prompt: str) -> bool:
    return len(_EN_HINT.findall(prompt)) >= 2 and not re.search(r"(?i)\b(para|con|una|el|la|los|las|que)\b", prompt)


def _palette_for(prompt: str) -> list[str]:
    found = list(dict.fromkeys(c.upper() for c in _HEX.findall(prompt)))
    if len(found) >= 3:
        return found[:5]
    seed = int(hashlib.sha256(prompt.encode()).hexdigest()[:8], 16)
    base = _DEFAULT_COLORS[:]
    rot = seed % len(base)
    return (found + base[rot:] + base[:rot])[:5]


def _brand_name(prompt: str) -> str:
    m = _QUOTED.search(prompt)
    if m:
        return m.group(1).strip()
    m = re.search(r"(?:para|for)\s+([A-ZÁÉÍÓÚÑ][\wáéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][\wáéíóúñ]+){0,2})", prompt)
    return m.group(1) if m else "Tu marca"


def _luma(hex_color: str) -> float:
    r, g, b = (int(hex_color[i : i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _svg(name: str, colors: list[str], scene: bool) -> str:
    # Fondo = el color más claro; texto y montaña = el más oscuro; el resto, acentos.
    ordered = sorted(colors[:5], key=_luma)
    c4, rest, c3 = ordered[0], ordered[1:-1] or [ordered[0]], ordered[-1]
    c1 = rest[0]
    c2 = rest[-1] if len(rest) > 1 else "#E9B44C"
    title = html.escape(name[:22])
    body = (
        f'<rect width="400" height="400" rx="28" fill="{c3}"/>'
        f'<circle cx="290" cy="120" r="46" fill="{c2}"/>'
        f'<polygon points="30,300 150,140 270,300" fill="{c1}"/>'
        f'<polygon points="170,300 280,180 380,300" fill="{c4}" opacity="0.92"/>'
        f'<rect x="30" y="296" width="340" height="8" rx="4" fill="{c1}"/>'
    )
    if not scene:
        body += (
            f'<path d="M150 322h100v20a28 28 0 0 1-28 28h-44a28 28 0 0 1-28-28z" fill="{c2}"/>'
            f'<path d="M250 330h14a14 14 0 0 1 0 28h-14" fill="none" stroke="{c2}" stroke-width="8"/>'
        )
    label = title if not scene else html.escape("Imagen de demostración")
    body += f'<text x="200" y="392" text-anchor="middle" font-family="system-ui,sans-serif" font-size="22" font-weight="700" fill="{c4}">{label}</text>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400" role="img">{body}</svg>'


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
        colors = _palette_for(prompt)
        name = _brand_name(prompt)
        images: list[ImageOut] = []

        if (want_image or _IMAGE.search(prompt)) and not _PALETTE.search(prompt) or _LOGO.search(prompt):
            is_logo = bool(_LOGO.search(prompt))
            svg = _svg(name, colors, scene=not is_logo)
            images.append(ImageOut(mime="image/svg+xml", data_b64=base64.b64encode(svg.encode()).decode(),
                                   alt="Logo de demostración" if is_logo else "Imagen de demostración"))
            if en:
                text = (f"Here is a demo {'logo' if is_logo else 'image'} for {name}. Palette: {', '.join(colors)}. "
                        "This is a local placeholder, not a Gemini image.")
            else:
                text = (f"Aquí tienes {'un logo' if is_logo else 'una imagen'} de demostración para {name}. "
                        f"Paleta: {', '.join(colors)}. Es un ejemplo local, no una imagen de Gemini.")
        elif _PALETTE.search(prompt):
            text = ("Palette proposal:\n" if en else "Propuesta de paleta:\n") + "\n".join(f"- {c}" for c in colors)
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
