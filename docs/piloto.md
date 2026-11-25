# Piloto visual

> **Estado:** primer piloto, 2026-11-25. Rama `piloto-visual`. **No es la v0.1**: es un recorrido completo y visible para probar la idea con datos ficticios. Lo que falta está en «Límites».

## Cómo se ejecuta

```bash
cd /Users/admin/Claude/gatepilot
uv venv --python 3.11 .venv && uv pip install --python .venv/bin/python -e ".[dev]"   # una sola vez
.venv/bin/python -m gatepilot
```

Abre el navegador en `http://127.0.0.1:<puerto>/?t=<token>`. Solo escucha en `127.0.0.1`; el token es de cada sesión. Pruebas y revisión de estilo:

```bash
.venv/bin/python -m pytest        # 104 pruebas, sin red ni GPU
.venv/bin/ruff check gatepilot tests
```

## Qué se ve y se puede probar

| Pieza | Qué hace |
|---|---|
| **Diseño** | Mismo lenguaje visual que DATAPILOT: chat cálido y minimalista, barra lateral, saludo con letra serif, tarjetas de «pasos» plegables y aprobación en línea |
| **Chat de revisión** | Escribes tu pedido y aparece como mensaje, con cada dato o aviso resaltado. Debajo, una tarjeta **«Revisión de la aduana»** con el estado (limpio, con avisos, protegido, requiere decisión, bloqueado), los hallazgos agrupados en datos, avisos legales y calidad del pedido, y el texto que se enviará |
| **Aprobación en línea** | Como el código en DATAPILOT: «GatePilot quiere enviar este texto…» con **Cancelar** / **Enviar** (`Ctrl+Enter` envía, `Esc` cancela). Sin IA local, cada envío pide aprobar el texto exacto ([decisión de F0.1](00-vision.md#decisiones-de-la-validación)) |
| **Texto que se enviará** | El texto ya protegido, con los marcadores (`[PERSONA_1]`) y los datos bloqueados a la vista |
| **Vista en vivo** | Mientras escribes, una píldora bajo el cuadro indica el estado del borrador |
| **Ejemplos** | Los casos de [casos-de-uso-marketing.md](casos-de-uso-marketing.md), en español y en inglés (19 de 20: falta el CU-07, que necesita adjuntos), en la barra lateral y como sugerencias de la portada |
| **Acciones** | «Quitar» el dato bloqueante; «Usar el esquema» en una base de contactos; preguntas de aclaración que se agregan al pedido; brief opcional |
| **Respuesta** | Los datos se restituyen **en local**; se puede ver con marcadores; imágenes generadas, paleta de colores en muestras y aviso de demostración |
| **Plan y perfil** | Con el plan gratuito el perfil efectivo es **Estricto** (se fuerza); con un plan de pago rigen Personal, Equilibrado o Estricto |
| **Auditoría** | Registro local de lo enviado, sin valores crudos: categorías, decisión y huella del texto |
| **Español neutro e inglés**, tema claro y oscuro | Alternables desde la barra superior |

## Modos de envío

- **Demostración** (por defecto): un proveedor local que responde con plantillas y dibuja logos e imágenes de ejemplo en SVG. No sale nada de la computadora.
- **Gemini**: se habilita si hay una clave en la variable de entorno `GEMINI_API_KEY` (o `GATEPILOT_GEMINI_API_KEY`) o en el llavero del sistema (`keyring`, servicio `gatepilot`, usuario `gemini`). La clave **nunca** llega al navegador ni se guarda en archivos. El modelo se lista desde la API (no se fija ninguno); en «Automático» se elige el más nuevo de la familia *flash* y, si Google responde que un modelo ya no está disponible o está saturado (error 5xx), se prueba el siguiente (hasta 4); los demás errores se muestran tal cual. Si se pide una imagen y el modelo responde solo con texto, se prueba el siguiente modelo de imagen y, si ninguno devuelve imagen, se muestra el texto con un aviso.

> Con el **plan gratuito** de Gemini, usa solo datos ficticios (decisión de F0.4).

## Qué cubre del plan

| Paso | Estado en el piloto |
|---|---|
| F1.3 Modelos de datos | Parcial: modelos de hallazgo, decisión y análisis; sin JSON Schema versionado |
| F1.4 Adaptador de Gemini | Parcial: texto e imágenes, cabecera de clave, errores sin filtrar la clave. **Probado con un servidor simulado y, por el dueño, con una clave real:** el primer intento mostró que el modo «Automático» elegía un modelo retirado para cuentas nuevas; ya elige el más nuevo y reintenta con el siguiente. **Según lo que pegó el dueño, ya llegó una respuesta de texto de Gemini; una imagen real generada por Gemini todavía no se confirmó** |
| F1.5 Pipeline y UI mínima | Hecho (y más): ver arriba |
| F2.1 Detectores por reglas | Parcial: tarjetas (Luhn), IBAN, cédula y RUC de Panamá, teléfonos +507, cuentas por contexto, correos, IP, claves y tokens, contraseñas, bases de contactos. **Los formatos de Panamá siguen por confirmar** |
| F2.2 Seudonimización | Parcial: marcadores consistentes y restitución, sin restituir dentro de URLs ni imágenes; **sin respuestas en streaming** |
| F2.3 Políticas | Parcial: tabla por perfil en el código; sin YAML ni listas de excepciones |
| F2.6 Auditoría | Mínima: registro local sin valores crudos |
| F3 IA local | **No:** los nombres y el contexto se detectan con reglas simples |
| F4 Mejora de prompts | Solo avisos y preguntas; **sin reescritura** |
| F5 Legal | Solo avisos heurísticos; **sin paquetes de reglas** ni revisión de un abogado |
| F2.5 Adjuntos, F1.6 Empaquetado, F6.x Producto | No |

Ningún paso del plan se da por cerrado con el piloto: sus criterios de «hecho» (corpus de evaluación, umbrales medidos, revisión legal) siguen pendientes.

## Límites que conviene tener presentes

1. **La detección de nombres es provisional.** Solo se detecta un nombre que sigue una palabra clave («cliente», «gerente», «reseña de»…) y sus repeticiones. Un nombre suelto no se detecta. Por eso la interfaz lo advierte. Esto lo resuelve la IA local de la Fase 3.
2. **Sin medir:** no hay corpus ni números de recall, precisión o latencia. Las pruebas comprueban que los casos documentados se comportan como se espera.
3. **Los avisos legales son heurísticos** (palabras como «garantizado» o «descuento») y las normas citadas siguen sin validar por un abogado.
4. **Una base de contactos pegada «de a partes»** no se acumula entre mensajes (riesgo R17).
5. **Textos en inglés:** las reglas cubren las expresiones más comunes, no todas.
6. **El proveedor de demostración no es una IA:** sirve para ver el flujo, no la calidad de las respuestas.

## Seguridad aplicada (de DATAPILOT)

Token de sesión en cada petición a la API, validación de `Host` y `Origin` (contra DNS *rebinding* y peticiones cruzadas), CSP estricta sin `unsafe-inline`, escape de todo texto dinámico (solo `textContent`), el servidor **recalcula** siempre el análisis antes de enviar (nunca confía en el texto saneado del navegador) y **cerrado ante el fallo**: tras proteger el texto se vuelve a escanear y, si queda algo, se bloquea.

## Pruebas que protegen lo importante

- Canarios (valores sembrados) que **no** deben aparecer en el texto que sale ni en el registro de auditoría.
- Nada llega al proveedor si el envío está bloqueado o falta la confirmación.
- La clave no aparece en URLs, errores ni respuestas de la API.
- No se restituye un dato dentro de un enlace o una imagen de la respuesta.
- Un caso por cada ejemplo documentado, en español y en inglés.
