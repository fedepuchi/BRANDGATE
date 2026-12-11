"""Textos de la aduana en español neutro e inglés (docs/00-vision.md: idiomas decididos en F0.2)."""

from __future__ import annotations

LANGS = ("es", "en")

# categoría -> (etiqueta es, etiqueta en, razón es, razón en)
CATEGORIES: dict[str, tuple[str, str, str, str]] = {
    "identificador.cedula": (
        "Cédula", "ID card (cédula)",
        "Tiene el formato de una cédula de identidad personal de Panamá.",
        "Matches the format of a Panamanian personal ID card (cédula).",
    ),
    "identificador.ruc": (
        "RUC", "Tax ID (RUC)",
        "Número de contribuyente (RUC), con o sin dígito verificador.",
        "Taxpayer number (RUC), with or without check digits.",
    ),
    "identificador.email": (
        "Correo electrónico", "Email address",
        "Dirección de correo de una persona o empresa.",
        "Email address of a person or company.",
    ),
    "identificador.telefono": (
        "Teléfono", "Phone number",
        "Número de teléfono (formato de Panamá o internacional).",
        "Phone number (Panama or international format).",
    ),
    "identificador.nombre": (
        "Nombre de una persona", "Person name",
        "Parece el nombre de una persona. Detección provisional: los nombres se detectan con reglas simples (la IA local aún no los revisa).",
        "Looks like a person's name. Provisional detection: names are found with simple rules (the local AI does not check them yet).",
    ),
    "tecnico.ip": (
        "Dirección IP", "IP address",
        "Dirección IP: puede identificar un equipo o una red.",
        "IP address: it can identify a device or network.",
    ),
    "financiero.tarjeta": (
        "Tarjeta de pago", "Payment card",
        "Número de tarjeta con dígito verificador válido (Luhn).",
        "Card number with a valid check digit (Luhn).",
    ),
    "financiero.cuenta": (
        "Cuenta bancaria", "Bank account",
        "Número de cuenta indicado por el contexto («cuenta», «ACH»…).",
        "Account number identified by context (“account”, “ACH”…).",
    ),
    "financiero.iban": (
        "IBAN", "IBAN",
        "IBAN con dígitos de control válidos.",
        "IBAN with valid check digits.",
    ),
    "credencial.api_key": (
        "Clave o token de acceso", "Access key or token",
        "Clave de API o token: da acceso a una cuenta o servicio.",
        "API key or token: it grants access to an account or service.",
    ),
    "credencial.password": (
        "Contraseña", "Password",
        "Contraseña escrita en el texto.",
        "Password written in the text.",
    ),
    "credencial.pem": (
        "Clave privada", "Private key",
        "Bloque de clave privada (PEM).",
        "Private key block (PEM).",
    ),
    "credencial.url": (
        "URL con usuario y clave", "URL with credentials",
        "Dirección con usuario y contraseña incluidos.",
        "Address with a username and password embedded.",
    ),
    "marketing.lista_contactos": (
        "Base de contactos", "Contact list",
        "Hay {n} contactos (correos o teléfonos). Una tabla de contactos no se envía cruda: puedes enviar el esquema, una muestra ficticia o agregados.",
        "There are {n} contacts (emails or phones). A contact table is never sent raw: send the schema, a fictitious sample or aggregates.",
    ),
    "marketing.lanzamiento": (
        "Información no pública", "Non-public information",
        "Menciona algo secreto o aún no anunciado (por ejemplo, un lanzamiento). Puedes generalizarlo.",
        "Mentions something secret or not yet announced (for example, a launch). You can generalize it.",
    ),
    "marketing.persona_real_en_imagen": (
        "Imagen de una persona real", "Image of a real person",
        "Pides una imagen donde aparece una persona identificable. Usa una persona ficticia o describe un tipo de persona.",
        "You ask for an image with an identifiable person. Use a fictitious person or describe a type of person.",
    ),
    "legal.afirmacion": (
        "Afirmación publicitaria comprobable", "Verifiable advertising claim",
        "Las afirmaciones como «el mejor» o «garantizado» deben poder comprobarse (Ley 45 de 2007, a validar).",
        "Claims like “the best” or “guaranteed” must be provable (Law 45 of 2007, to be validated).",
    ),
    "legal.salud": (
        "Afirmación de salud", "Health claim",
        "Prometer curas o resultados de salud es delicado: puede ser publicidad engañosa o de un rubro regulado.",
        "Promising cures or health results is sensitive: it may be misleading advertising or a regulated sector.",
    ),
    "legal.testimonio": (
        "Testimonio inventado", "Invented testimonial",
        "Inventar testimonios de clientes es un riesgo legal y de reputación. Usa testimonios reales y autorizados.",
        "Inventing customer testimonials is a legal and reputational risk. Use real, authorized testimonials.",
    ),
    "legal.oferta": (
        "Oferta sin vigencia", "Offer without validity",
        "Las ofertas deben indicar su duración o las unidades mínimas (Ley 45 de 2007, art. 64, a validar). Agrega fechas y unidades.",
        "Offers must state their duration or minimum units (Law 45 of 2007, art. 64, to be validated). Add dates and units.",
    ),
    "legal.marca_ajena": (
        "Parecido con otra marca", "Resemblance to another brand",
        "Imitar el estilo o los anuncios de otra marca puede infringir derechos (propiedad intelectual, a validar).",
        "Imitating another brand's style or ads may infringe rights (intellectual property, to be validated).",
    ),
    "legal.marca_imitacion": (
        "Logo que imita una marca", "Logo that imitates a brand",
        "Un logo casi igual al de otra marca puede confundirse con una marca registrada. Pide un concepto original.",
        "A logo almost identical to another brand's can be confused with a registered mark. Ask for an original concept.",
    ),
    "legal.menores": (
        "Público menor de edad", "Underage audience",
        "La publicidad dirigida a menores tiene reglas más estrictas (a validar con un abogado).",
        "Advertising aimed at minors has stricter rules (to be validated with a lawyer).",
    ),
    "calidad.sin_objetivo": (
        "Pedido sin objetivo ni contexto", "Request without goal or context",
        "El pedido es muy corto: faltan objetivo, audiencia y canal. Responde las preguntas para mejorar el resultado.",
        "The request is very short: goal, audience and channel are missing. Answer the questions to improve the result.",
    ),
    "calidad.imagen_incompleta": (
        "Imagen sin estilo ni formato", "Image without style or format",
        "Falta el estilo, el formato o el texto exacto que debe aparecer en la imagen.",
        "Style, format or the exact text to appear in the image is missing.",
    ),
    "calidad.logo_incompleto": (
        "Logo sin concepto ni sector", "Logo without concept or sector",
        "Para un buen logo conviene indicar el nombre, el concepto, el sector, el estilo y los colores.",
        "For a good logo, state the name, concept, sector, style and colors.",
    ),
    "calidad.colores_sin_codigo": (
        "Colores sin códigos", "Colors without codes",
        "Indica los colores en hexadecimal (por ejemplo #1F6F5B) para que no se interpreten.",
        "Give colors in hexadecimal (for example #1F6F5B) so they are not guessed.",
    ),
}

# Preguntas de aclaración: clave -> (es, en, prefijo es, prefijo en)
QUESTIONS: dict[str, tuple[str, str, str, str]] = {
    "objetivo": ("¿Qué quieres lograr y cómo se mide?", "What do you want to achieve and how is it measured?", "Objetivo: ", "Goal: "),
    "audiencia": ("¿A quién se dirige el mensaje?", "Who is the message for?", "Audiencia: ", "Audience: "),
    "canal": ("¿En qué canal y con qué formato se publica?", "Which channel and format will it use?", "Canal y formato: ", "Channel and format: "),
    "tono": ("¿Qué tono tiene la marca?", "What tone does the brand use?", "Tono: ", "Tone: "),
    "estilo_imagen": ("¿Qué estilo visual quieres (fotográfico, ilustración, minimalista…)?", "Which visual style do you want (photo, illustration, minimalist…)?", "Estilo: ", "Style: "),
    "formato_imagen": ("¿Qué formato necesitas (cuadrado, vertical, horizontal)?", "Which format do you need (square, vertical, horizontal)?", "Formato: ", "Format: "),
    "texto_imagen": ("¿Qué texto exacto debe aparecer en la imagen, si alguno?", "What exact text should appear in the image, if any?", "Texto en la imagen: ", "Text in the image: "),
    "colores_hex": ("¿Cuáles son los colores en hexadecimal?", "What are the colors in hexadecimal?", "Colores (hex): ", "Colors (hex): "),
    "logo_nombre": ("¿Cuál es el nombre de la marca?", "What is the brand name?", "Nombre de la marca: ", "Brand name: "),
    "logo_concepto": ("¿Qué concepto o idea debe transmitir el logo?", "What concept or idea should the logo convey?", "Concepto: ", "Concept: "),
    "logo_sector": ("¿De qué sector es la marca?", "Which sector is the brand in?", "Sector: ", "Sector: "),
}

SUMMARY: dict[str, tuple[str, str]] = {
    "limpio": ("Sin hallazgos: listo para enviar.", "No findings: ready to send."),
    "avisos": ("Hay avisos, pero nada que impida el envío.", "There are notices, but nothing prevents sending."),
    "ofuscar": ("Se protegerán {n} datos con marcadores antes de enviar.", "{n} data items will be protected with markers before sending."),
    "ofuscar_1": ("Se protegerá 1 dato con un marcador antes de enviar.", "1 data item will be protected with a marker before sending."),
    "confirmar": ("Hay algo que solo tú puedes decidir: confirma antes de enviar.", "There is something only you can decide: confirm before sending."),
    "bloquear": ("No se puede enviar: hay {n} datos que bloquean el envío.", "Cannot send: {n} items block the sending."),
    "bloquear_1": ("No se puede enviar: hay 1 dato que bloquea el envío.", "Cannot send: 1 item blocks the sending."),
    "rescan": ("Bloqueado por seguridad: tras proteger el texto aún quedaba un dato sensible.", "Blocked for safety: a sensitive item remained after protecting the text."),
}

UI_ERRORS: dict[str, tuple[str, str]] = {
    "blocked": ("El envío está bloqueado. Quita o reemplaza los datos marcados.", "Sending is blocked. Remove or replace the flagged data."),
    "confirm": ("Falta tu confirmación explícita para enviar.", "Your explicit confirmation to send is missing."),
    "no_key": ("No hay una clave de Gemini configurada en este equipo.", "No Gemini key is configured on this computer."),
    "provider": ("El proveedor no pudo responder: {detail}", "The provider could not answer: {detail}"),
    "provider_image_plan": ("Puede que tu plan no incluya imágenes: según la documentación de Google, la generación de imágenes de Gemini no está en el plan gratuito. Pide el texto o la descripción, o pasa a un plan de pago.",
                            "Your plan may not include images: according to Google's documentation, Gemini image generation is not in the free plan. Ask for the text or a description, or move to a paid plan."),
    "provider_busy": ("Suele ser temporal: vuelve a intentarlo en unos minutos o elige otro modelo en la barra lateral.",
                      "This is usually temporary: try again in a few minutes or pick another model in the sidebar."),
}


def _i(lang: str) -> int:
    return 1 if lang == "en" else 0


def label(category: str, lang: str = "es") -> str:
    entry = CATEGORIES.get(category)
    return entry[_i(lang)] if entry else category


def reason(category: str, lang: str = "es", **fmt: object) -> str:
    entry = CATEGORIES.get(category)
    text = entry[2 + _i(lang)] if entry else ""
    return text.format(**fmt) if fmt else text


def summary(key: str, lang: str = "es", **fmt: object) -> str:
    text = SUMMARY[key][_i(lang)]
    return text.format(**fmt) if fmt else text


def question(key: str, lang: str = "es") -> dict[str, str]:
    es, en, pes, pen = QUESTIONS[key]
    return {"key": key, "text": en if lang == "en" else es, "prefix": pen if lang == "en" else pes}


def ui_error(key: str, lang: str = "es", **fmt: object) -> str:
    text = UI_ERRORS[key][_i(lang)]
    return text.format(**fmt) if fmt else text
