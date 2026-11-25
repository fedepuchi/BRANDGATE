"""Detectores heurísticos de marketing: nombres, bases de contactos, información no pública, avisos
legales y calidad del prompt (docs/14-especializacion-marketing.md).

Son reglas simples y **provisionales**: la detección de nombres y de contexto será de la IA local (Fase 3).
Cubren español neutro e inglés.
"""

from __future__ import annotations

import re

from .patterns import Hit

# --------------------------------------------------------------------------- nombres (provisional)
_CAP = r"[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+"
_NAME = rf"({_CAP}(?:\s+(?:(?:de|del|la|las|los|y)\s+)*{_CAP}){{0,3}})"
_NAME_CUES = (
    r"(?i:señor(?:a|ita)?|sr\.?|sra\.?|srta\.?|dr\.?|dra\.?|lic\.?|ing\.?|gerente|gerenta|cliente|clienta|"
    r"representante|director(?:a)?|propietari[oa]|due[ñn][oa]|reseña de|rese[ñn]a de|de parte de|nombre|"
    r"mr\.?|mrs\.?|ms\.?|manager|representative|client|customer|owner|review by|review from|named|name)"
)
NAME = re.compile(rf"(?<![\wÁÉÍÓÚÑáéíóúñ]){_NAME_CUES}\s*[:\-]?\s+{_NAME}")
NAME_STOP = {
    "Panamá", "Panama", "Google", "Meta", "Instagram", "Facebook", "TikTok", "Gemini", "Black", "Friday",
    "Cyber", "Monday", "Café", "Cafe", "Navidad", "Mundial", "WhatsApp", "YouTube", "LinkedIn", "Cometa",
}


def find_names(text: str) -> list[Hit]:
    """Nombres que siguen a una palabra clave («cliente», «reseña de»…) y todas sus repeticiones en el texto.

    Si una persona se detecta una vez, cada aparición posterior (nombre completo o nombre de pila) también se
    protege: dejar una sola mención sin proteger anularía el resto.
    """
    hits: list[Hit] = []
    names: set[str] = set()
    for m in NAME.finditer(text):
        name = m.group(1)
        if name.split()[0] in NAME_STOP:
            continue
        names.add(name)
        hits.append(Hit("identificador.nombre", m.start(1), m.end(1), 0.66, "media", source="heuristica"))
    variants = set(names)
    for n in names:
        variants.update(tok for tok in n.split() if len(tok) >= 3 and tok[0].isupper() and tok not in NAME_STOP)
    taken = [(h.start, h.end) for h in hits]
    for v in sorted(variants, key=len, reverse=True):
        for m in re.finditer(rf"(?<![\wÁÉÍÓÚÑáéíóúñ]){re.escape(v)}(?![\wÁÉÍÓÚÑáéíóúñ])", text):
            if all(m.end() <= a or m.start() >= b for a, b in taken):
                taken.append((m.start(), m.end()))
                hits.append(Hit("identificador.nombre", m.start(), m.end(), 0.62, "media", source="heuristica"))
    return hits


# --------------------------------------------------------------------------- base de contactos
def find_contact_list(text: str, data_hits: list[Hit], threshold: int = 5) -> Hit | None:
    contacts = [h for h in data_hits if h.category in ("identificador.email", "identificador.telefono")]
    if len(contacts) < threshold:
        return None
    first = min(h.start for h in contacts)
    last = max(h.end for h in contacts)
    start = text.rfind("\n", 0, first) + 1
    nl = text.find("\n", last)
    end = len(text) if nl == -1 else nl
    # Cabecera tipo CSV justo encima de la primera fila.
    prev_end = start - 1
    if prev_end > 0:
        prev_start = text.rfind("\n", 0, prev_end) + 1
        prev = text[prev_start:prev_end]
        if re.search(r"(?i)(correo|e-?mail|nombre|name|tel[eé]fono|phone)", prev) and re.search(r"[,;\t|]", prev):
            start = prev_start
    n = len({text.count("\n", 0, h.start) for h in contacts})  # filas con al menos un contacto
    return Hit("marketing.lista_contactos", start, end, 0.95, "alta", detail=str(n))


def contact_schema(text: str, hit: Hit) -> str:
    block = text[hit.start : hit.end]
    lines = [ln for ln in block.split("\n") if ln.strip()]
    n = hit.detail or str(len(lines))
    if lines and re.search(r"(?i)(correo|e-?mail|nombre|name|tel[eé]fono|phone)", lines[0]) and not re.search(
        r"@|\+507", lines[0]
    ):
        columns = re.sub(r"\s*[,;\t|]\s*", ", ", lines[0].strip())
        return f"[LISTA DE CONTACTOS: {n} contactos; columnas: {columns}]"
    return f"[LISTA DE CONTACTOS: {n} contactos con correo o teléfono]"


# --------------------------------------------------------------------------- información no pública
LAUNCH = re.compile(
    r"(?i)\b(secret(?:[oa]s?)?|confidencial(?:es)?|no (?:es )?p[úu]blic[oa]s?|a[úu]n no (?:se )?(?:ha )?anunciad[oa]|"
    r"sin anunciar|embargo de prensa|bajo embargo|top secret|unannounced|not (?:yet )?(?:public|announced)|"
    r"confidential|embargoed|under embargo)\b"
)


def find_launch(text: str) -> list[Hit]:
    return [Hit("marketing.lanzamiento", m.start(), m.end(), 0.72, "alta", source="heuristica") for m in LAUNCH.finditer(text)]


# --------------------------------------------------------------------------- imágenes
IMAGE_CUE = re.compile(
    r"(?i)\b(im[aá]gen(?:es)?|fotos?|fotograf[ií]as?|retratos?|ilustraci[oó]n(?:es)?|banner|p[oó]ster|render|"
    r"image|picture|photo|illustration|poster|portrait)\b"
)


def find_real_person_in_image(text: str, data_hits: list[Hit]) -> list[Hit]:
    persons = [h for h in data_hits if h.category in ("identificador.nombre", "identificador.cedula")]
    cue = IMAGE_CUE.search(text)
    if cue and persons:
        return [Hit("marketing.persona_real_en_imagen", cue.start(), cue.end(), 0.8, "alta", kind="dato", source="heuristica")]
    return []


# --------------------------------------------------------------------------- avisos legales
CLAIM = re.compile(
    r"(?i)\b(100\s?%\s*garantizad[oa]s?|garantizad[oa]s?|resultados? asegurados?|sin riesgo|el mejor|la mejor|"
    r"los mejores|las mejores|n[úu]mero (?:1|uno)|el [úu]nico|milagros[oa]|sin efectos secundarios|"
    r"guaranteed|risk[- ]free|the best|number one|#1|miracle)\b"
)
HEALTH = re.compile(
    r"(?i)\b(cura(?:r|n|rá)?|sana(?:r)?|diabetes|c[áa]ncer|adelgaz\w+|baja(?:r)? de peso|sin dieta|medicinal|"
    r"cure[sd]?|diabetes|cancer|lose weight|weight loss)\b"
)
TESTIMONIAL_VERB = re.compile(
    r"(?i)\b(agrega|agregar|añade|a[ñn]adir|inventa|inventar|crea|crear|escribe|escribir|genera|generar|redacta|haz|pon|"
    r"add|invent|create|write|generate|make up)\b[^.\n]{0,50}\b(testimonios?|testimonials?|rese[ñn]as? falsas?|fake reviews?)\b"
)
OFFER = re.compile(
    r"(?i)\b(\d{1,3}\s?%\s*(?:de\s+)?(?:descuento|dto|off)|descuentos?|ofertas?|promoci[oó]n(?:es)?|rebajas?|2x1|"
    r"liquidaci[oó]n|discount|sale|promo(?:tion)?|\d{1,3}\s?%\s*off)\b"
)
VALIDITY = re.compile(
    r"(?i)\b(hasta el|v[áa]lid[oa]|vigencia|vigente|desde el|del \d|al \d|unidades|existencias|stock|hasta agotar|"
    r"\d{1,2}\s+de\s+(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)|"
    r"\d{1,2}/\d{1,2}(?:/\d{2,4})?|valid (?:until|through)|until|while supplies last|units)\b"
)
OTHER_BRAND_A = re.compile(
    r"(?i)\b(igual|parecid[oa]|id[ée]ntic[oa]|similar|copia|copiar|imita\w*|al estilo de|como el de|same as|similar to|copy|imitate)\b"
    r"[^.\n]{0,30}\b(logo(?:tipo)?|anuncio|marca|campaña|identidad|ad|brand|campaign)\b"
)
OTHER_BRAND_B = re.compile(
    r"(?i)\b(logo(?:tipo)?|anuncio|marca|campaña|ad|brand)\b[^.\n]{0,30}\b(parecid[oa]|igual|similar|id[ée]ntic[oa]|like|similar to)\b"
)
LOGO_TWEAK = re.compile(r"(?i)(cambiando (?:una|un|solo)|cambia(?:r)? (?:una|un)|ligeramente|un poco diferente|slightly|chang(?:e|ing) one)")
MINORS = re.compile(
    r"(?i)\b(ni[ñn]os?|ni[ñn]as?|menores|infantil(?:es)?|adolescentes?|de \d{1,2} a \d{1,2} a[ñn]os|kids?|children|teens?|minors?)\b"
)


def _first(rx: re.Pattern[str], text: str) -> re.Match[str] | None:
    return rx.search(text)


def find_legal(text: str) -> list[Hit]:
    hits: list[Hit] = []
    for m in CLAIM.finditer(text):
        hits.append(Hit("legal.afirmacion", m.start(), m.end(), 0.7, "media", kind="legal", source="heuristica"))
    for m in HEALTH.finditer(text):
        hits.append(Hit("legal.salud", m.start(), m.end(), 0.7, "alta", kind="legal", source="heuristica"))
    m = _first(TESTIMONIAL_VERB, text)
    if m:
        hits.append(Hit("legal.testimonio", m.start(), m.end(), 0.8, "alta", kind="legal", source="heuristica"))
    offer = _first(OFFER, text)
    if offer and not VALIDITY.search(text):
        hits.append(Hit("legal.oferta", offer.start(), offer.end(), 0.7, "media", kind="legal", source="heuristica"))
    m = _first(OTHER_BRAND_A, text) or _first(OTHER_BRAND_B, text)
    if m:
        is_logo = LOGO_CUE.search(text) is not None
        if is_logo and LOGO_TWEAK.search(text):
            hits.append(Hit("legal.marca_imitacion", m.start(), m.end(), 0.8, "alta", kind="legal", source="heuristica"))
        else:
            hits.append(Hit("legal.marca_ajena", m.start(), m.end(), 0.75, "media", kind="legal", source="heuristica"))
    for m in MINORS.finditer(text):
        hits.append(Hit("legal.menores", m.start(), m.end(), 0.7, "alta", kind="legal", source="heuristica"))
        break
    return hits


# --------------------------------------------------------------------------- calidad del prompt
STYLE_CUE = re.compile(
    r"(?i)(estilo|fondo|luz|light|ilustraci[oó]n|fotogr[aá]fic|minimalista|realista|3d|acuarela|formato|cuadrad|vertical|horizontal|"
    r"16:9|1:1|9:16|4:5|relaci[oó]n de aspecto|style|background|lighting|minimal|realistic|watercolor|square|portrait|landscape|aspect ratio)"
)
GENERATE_VERB = re.compile(
    r"(?i)\b(genera(?:r)?|crea(?:r)?|dise[ñn]a(?:r)?|haz(?:me)?|dibuja(?:r)?|necesito|quiero|generate|create|design|make|draw|render)\b"
)
LOGO_CUE = re.compile(r"(?i)\b(logo(?:tipo)?s?|identidad de marca|brand identity|logos?)\b")
LOGO_DETAIL = re.compile(
    r"(?i)(minimalista|estilo|colores?|paleta|moderno|cl[aá]sico|sector|concepto|style|colou?rs?|palette|modern|classic|concept|minimal|montañas|taza|mountains|cup)"
)
BRAND_COLORS = re.compile(r"(?i)(colores? de (?:la |mi |nuestra )?marca|brand colou?rs?|with the (?:brand )?colou?rs?)")
HEX = re.compile(r"#[0-9A-Fa-f]{6}\b")


def is_image_request(text: str) -> bool:
    """¿El pedido es para generar una imagen o un logo? Un logo siempre; una imagen si hay un verbo de
    generación o si el pedido empieza nombrando la imagen («Banner de…», «Imagen del…»)."""
    if LOGO_CUE.search(text):
        return True
    cue = IMAGE_CUE.search(text)
    if not cue:
        return False
    if GENERATE_VERB.search(text):
        return True
    return len(re.findall(r"\w+", text[: cue.start()])) <= 2


def _words(text: str) -> int:
    return len(re.findall(r"\w+", text))


def find_quality(text: str) -> list[tuple[Hit, list[str]]]:
    """Devuelve (hallazgo, claves de preguntas)."""
    out: list[tuple[Hit, list[str]]] = []
    n = _words(text)
    if n == 0:
        return out
    image = IMAGE_CUE.search(text)
    logo = LOGO_CUE.search(text)
    if n < 6 and not image and not logo:
        out.append((Hit("calidad.sin_objetivo", 0, 0, 0.8, "baja", kind="calidad", source="heuristica"), ["objetivo", "audiencia", "canal"]))
    if image and not logo and GENERATE_VERB.search(text) and not STYLE_CUE.search(text) and n < 14:
        out.append((Hit("calidad.imagen_incompleta", image.start(), image.end(), 0.75, "baja", kind="calidad", source="heuristica"),
                    ["estilo_imagen", "formato_imagen", "texto_imagen"]))
    if logo and n < 9 and not LOGO_DETAIL.search(text):
        out.append((Hit("calidad.logo_incompleto", logo.start(), logo.end(), 0.75, "baja", kind="calidad", source="heuristica"),
                    ["logo_nombre", "logo_concepto", "logo_sector"]))
    colors = BRAND_COLORS.search(text)
    if colors and not HEX.search(text):
        out.append((Hit("calidad.colores_sin_codigo", colors.start(), colors.end(), 0.8, "baja", kind="calidad", source="heuristica"),
                    ["colores_hex"]))
    return out
