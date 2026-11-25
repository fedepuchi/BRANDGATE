"""Detectores deterministas de datos: expresiones regulares + validadores (docs/04-datos-sensibles.md).

Los formatos de Panamá (cédula, RUC, teléfonos +507) están **por confirmar** en F2.1: la cédula no tiene
dígito verificador público, así que se apoya en el formato y en palabras de contexto.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

MIN_CONFIDENCE = 0.5


@dataclass
class Hit:
    category: str
    start: int
    end: int
    confidence: float
    severity: str = "media"
    kind: str = "dato"
    source: str = "regla"
    detail: str = ""


# --------------------------------------------------------------------------- validadores
def luhn_ok(digits: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def iban_ok(value: str) -> bool:
    s = re.sub(r"\s+", "", value).upper()
    if not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{10,30}", s):
        return False
    moved = s[4:] + s[:4]
    numeric = "".join(str(int(c, 36)) for c in moved)
    return int(numeric) % 97 == 1


def _context(text: str, start: int, pattern: str, window: int = 45) -> bool:
    return re.search(pattern, text[max(0, start - window) : start], re.IGNORECASE) is not None


# --------------------------------------------------------------------------- patrones
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}")

_PROV = r"(?:1[0-3]|0?[1-9])"
CEDULA = re.compile(
    rf"(?<![\w\-])(?:{_PROV}-(?:AV|PI)-\d{{1,4}}-\d{{1,6}}|{_PROV}-\d{{1,4}}-\d{{1,6}}|(?:PE|E|N)-\d{{1,4}}-\d{{1,6}})(?![\w\-])"
)
CEDULA_CTX = r"(c[eé]dula|\bced\.?|\bcip\b|identidad|documento|\bid\b|identity|\bid card)"

RUC = re.compile(
    r"(?i)(?<![\w])RUC\b[\s:#\-]*([0-9A-Za-z]{1,6}(?:-[0-9A-Za-z]{1,6}){1,4})(?:\s*(?:DV|D\.V\.)[\s:\-]*\d{1,2})?"
)

CARD = re.compile(r"(?<![\d\-])(?:\d[ \-]?){12,18}\d(?![\d\-])")
IBAN = re.compile(r"(?<![A-Za-z0-9])[A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]{4}){2,7}(?:[ ]?[A-Z0-9]{1,4})?(?![A-Za-z0-9])")
ACCOUNT = re.compile(
    r"(?i)(?:cuenta|cta\.?|account|acct|\bACH\b)\b[^\d\n]{0,25}?(\d[\d\- ]{6,22}\d)"
)

PHONE_PA_INTL = re.compile(r"(?<![\w+])\+507[\s\-]?\(?\d{3,4}\)?[\s\-]?\d{4}(?!\d)")
PHONE_PA_MOBILE_SEP = re.compile(r"(?<![\d\-+])6\d{3}[\s\-]\d{4}(?![\d\-])")
PHONE_PA_MOBILE_RAW = re.compile(r"(?<![\d\-+])6\d{7}(?![\d\-])")
PHONE_PA_LAND = re.compile(r"(?<![\d\-+])[2-9]\d{2}[\s\-]\d{4}(?![\d\-])")  # solo con palabra de contexto
PHONE_INTL = re.compile(r"(?<![\w+])\+(?!507)\d{1,3}[\s\-]?\(?\d{2,4}\)?[\s\-]?\d{3,4}[\s\-]?\d{3,4}(?!\d)")
PHONE_CTX = r"(tel[eé]?f?\.?|\bcel\.?|celular|m[oó]vil|whatsapp|wsp|llam\w*|contacto|phone|mobile|call|\btel\b)"

IPV4 = re.compile(r"(?<![\d.])(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?![\d.])")

KEY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Google", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("AWS", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("Slack", re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}\b")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\b")),
    ("OpenAI", re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}\b")),
    ("Meta", re.compile(r"\bEAA[A-Za-z0-9]{20,}\b")),
    ("SendGrid", re.compile(r"\bSG\.[A-Za-z0-9_\-]{16,}\.[A-Za-z0-9_\-]{16,}\b")),
    ("Mailchimp", re.compile(r"\b[0-9a-f]{32}-us\d{1,2}\b")),
]
PEM = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)")
GENERIC_SECRET = re.compile(
    r"(?i)\b(?:api[_\- ]?key|access[_\- ]?token|token|secret|bearer|clave de api)\b\s*[:=]\s*[\"']?([A-Za-z0-9_\-.]{16,})"
)
PASSWORD = re.compile(r"(?i)\b(?:contrase[ñn]a|password|passwd|pwd|clave)\s*[:=]\s*[\"']?(\S{4,})")
URL_CRED = re.compile(r"https?://[^\s:@/]+:[^\s@/]+@[^\s]+")


# --------------------------------------------------------------------------- detectores
def find_emails(text: str) -> list[Hit]:
    return [Hit("identificador.email", m.start(), m.end(), 0.98) for m in EMAIL.finditer(text)]


def find_cedulas(text: str) -> list[Hit]:
    hits = []
    for m in CEDULA.finditer(text):
        conf = 0.62
        parts = m.group(0).split("-")
        looks_like_date = (
            len(parts) == 3 and parts[2].isdigit() and len(parts[2]) == 4 and parts[2][:2] in ("19", "20")
            and parts[0].isdigit() and int(parts[0]) <= 31 and parts[1].isdigit() and int(parts[1]) <= 12
        )
        if _context(text, m.start(), CEDULA_CTX):
            conf = 0.95
        elif looks_like_date:
            conf = 0.25
        hits.append(Hit("identificador.cedula", m.start(), m.end(), conf, "alta"))
    return hits


def find_ruc(text: str) -> list[Hit]:
    return [Hit("identificador.ruc", m.start(), m.end(), 0.92, "alta") for m in RUC.finditer(text)]


def find_cards(text: str) -> list[Hit]:
    hits = []
    for m in CARD.finditer(text):
        digits = re.sub(r"\D", "", m.group(0))
        if 13 <= len(digits) <= 19 and len(set(digits)) > 1 and luhn_ok(digits):
            hits.append(Hit("financiero.tarjeta", m.start(), m.end(), 0.96, "critica"))
    return hits


def find_iban(text: str) -> list[Hit]:
    return [
        Hit("financiero.iban", m.start(), m.end(), 0.95, "alta") for m in IBAN.finditer(text) if iban_ok(m.group(0))
    ]


def find_accounts(text: str) -> list[Hit]:
    return [Hit("financiero.cuenta", m.start(1), m.end(1), 0.86, "alta") for m in ACCOUNT.finditer(text)]


def find_phones(text: str) -> list[Hit]:
    hits: list[Hit] = []
    for m in PHONE_PA_INTL.finditer(text):
        hits.append(Hit("identificador.telefono", m.start(), m.end(), 0.95))
    for m in PHONE_INTL.finditer(text):
        hits.append(Hit("identificador.telefono", m.start(), m.end(), 0.8))
    for m in PHONE_PA_MOBILE_SEP.finditer(text):
        conf = 0.9 if _context(text, m.start(), PHONE_CTX) else 0.72
        hits.append(Hit("identificador.telefono", m.start(), m.end(), conf))
    for rx in (PHONE_PA_MOBILE_RAW, PHONE_PA_LAND):
        for m in rx.finditer(text):
            if _context(text, m.start(), PHONE_CTX):
                hits.append(Hit("identificador.telefono", m.start(), m.end(), 0.86))
    return hits


def find_ips(text: str) -> list[Hit]:
    return [Hit("tecnico.ip", m.start(), m.end(), 0.8, "baja") for m in IPV4.finditer(text)]


def find_credentials(text: str) -> list[Hit]:
    hits: list[Hit] = []
    for name, rx in KEY_PATTERNS:
        for m in rx.finditer(text):
            hits.append(Hit("credencial.api_key", m.start(), m.end(), 0.97, "critica", detail=name))
    for m in PEM.finditer(text):
        hits.append(Hit("credencial.pem", m.start(), m.end(), 0.99, "critica"))
    for m in GENERIC_SECRET.finditer(text):
        hits.append(Hit("credencial.api_key", m.start(1), m.end(1), 0.8, "critica", detail="genérica"))
    for m in PASSWORD.finditer(text):
        hits.append(Hit("credencial.password", m.start(1), m.end(1), 0.82, "critica"))
    for m in URL_CRED.finditer(text):
        hits.append(Hit("credencial.url", m.start(), m.end(), 0.95, "critica"))
    return hits


DETECTORS = (
    find_credentials, find_cards, find_iban, find_accounts, find_ruc, find_cedulas, find_phones, find_emails, find_ips,
)

# Prioridad al resolver solapamientos: la categoría más específica y grave gana.
PRIORITY = {
    "credencial": 100, "financiero": 90, "identificador.ruc": 85, "identificador.cedula": 80,
    "identificador.email": 75, "identificador.telefono": 70, "tecnico": 50, "identificador.nombre": 40,
}


def priority(category: str) -> int:
    if category in PRIORITY:
        return PRIORITY[category]
    return PRIORITY.get(category.split(".")[0], 10)


def resolve_overlaps(hits: list[Hit]) -> list[Hit]:
    """Se queda con el hallazgo más específico cuando dos se pisan; devuelve ordenado por posición."""
    accepted: list[Hit] = []
    for h in sorted(hits, key=lambda x: (-priority(x.category), -(x.end - x.start), x.start)):
        if h.end > h.start and all(h.end <= a.start or h.start >= a.end for a in accepted):
            accepted.append(h)
        elif h.end == h.start:
            accepted.append(h)
    return sorted(accepted, key=lambda x: (x.start, x.end))


def run_data_detectors(text: str) -> list[Hit]:
    hits: list[Hit] = []
    for fn in DETECTORS:
        hits.extend(h for h in fn(text) if h.confidence >= MIN_CONFIDENCE)
    return resolve_overlaps(hits)
