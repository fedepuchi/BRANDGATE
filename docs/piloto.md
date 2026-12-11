# Piloto visual

> **Estado:** primer piloto, 2026-11-25. Rama `piloto-visual`. **No es la v0.1**: es un recorrido completo y visible para probar la idea con datos ficticios. Lo que falta está en «Límites».

## Cómo se ejecuta

```bash
cd /Users/admin/Claude/gatepilot
uv venv --python 3.11 .venv && uv pip install --python .venv/bin/python -e ".[dev]"   # una sola vez
.venv/bin/python -m gatepilot
```

Abre el navegador en `http://127.0.0.1:<puerto>/?t=<token>`. Por defecto solo escucha en `127.0.0.1`; el token es de cada sesión. Para abrirlo desde el teléfono u otra computadora de tu **red wifi**:

```bash
.venv/bin/python -m gatepilot --lan
```

Imprime un enlace por cada dirección de tu red (por ejemplo `http://192.168.1.20:8765/?t=…`) y lo abres desde el otro dispositivo, conectado al mismo wifi. Detalles en «Acceso por wifi». Pruebas y revisión de estilo:

```bash
.venv/bin/python -m pytest        # 210 pruebas, sin red ni GPU (la IA local se simula)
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
| **IA local y prompt en inglés** | Con un modelo local, los pedidos de **imagen o logo** se reescriben en inglés (los generadores lo entienden mejor) y la tarjeta de revisión muestra **los dos textos**: tu pedido protegido y el prompt en inglés que se enviará, con lo que tardó la IA local. Se apaga con un interruptor en Ajustes. Ver «IA local» abajo |
| **Español neutro e inglés**, tema claro y oscuro | Alternables desde la barra superior |

## Apps instaladas (Mac y Windows)

El producto se llama **BrandGate**. Las apps (`.dmg` y `Setup.exe`, ver [packaging/README.md](../packaging/README.md)) abren una **ventana propia** (también se puede con `python -m gatepilot --window`). En el botón **«Este equipo»** de la barra lateral:

- **Clave de Gemini:** se pega ahí y se guarda en el Llavero de macOS o el Administrador de credenciales de Windows; nunca en archivos ni en el registro, y la página no puede volver a leerla.
- **IA local:** estado y, si no hay modelo, botón para descargarlo (4,7 GB, con reanudación y huella SHA-256; copiado de DATAPILOT).
- **Acceso por wifi:** interruptor (apagado por defecto) que se aplica al volver a abrir la app, y el enlace para el otro dispositivo.

Estos ajustes (y borrar la auditoría) **solo se aceptan desde la propia computadora**: se mira la dirección real de quien pide, no el `Host`. Si el enlace venció (cada arranque crea uno nuevo) o el programa no responde, la página lo dice con claridad; antes parecía que la IA local estaba apagada.

Datos: `~/BrandGate` (si ya existía `~/GatePilot`, se sigue usando).

## IA local: prompt en inglés para imágenes

Al arrancar, GatePilot carga **en segundo plano** un modelo local con `llama-cpp-python` (la píldora de la barra lateral pasa de «cargando…» a «lista»; en un Mac M1 Pro tarda unos 12 a 15 s). Busca el modelo, en este orden, en `GATEPILOT_MODEL_PATH`, `~/GatePilot/models` y `~/DataPilot/models` (reutiliza el Qwen2.5-7B-Instruct de DATAPILOT, sin duplicar 4,7 GB). `GATEPILOT_LOCAL_AI=off` lo apaga. Para instalarlo en un Mac con Metal:

```bash
uv pip install --python .venv/bin/python "llama-cpp-python==0.3.19" \
  --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/metal
```

Cómo funciona la reescritura (`gatepilot/rewrite.py`):

1. Solo se aplica a pedidos **de imagen o logo** (un texto que apenas menciona «la imagen del banner» no se reescribe).
2. La IA local ve **solo el texto ya protegido** (con `[PERSONA_1]`…), nunca los valores crudos.
3. Lo que devuelve **no se cree** ([ADR 0001](adr/0001-reglas-deciden-ia-aconseja.md)): se verifica que conserve los marcadores, los colores hexadecimales y los textos entre comillas (un eslogan no se traduce), que no invente marcadores, que no contenga **ningún valor crudo** y que, al volver a escanearlo, no deje datos que la política ofuscaría o bloquearía. Si falla algo recuperable se reintenta una vez; si no, se **envía el texto protegido en español** con un aviso.
4. Antes de enviar, el servidor vuelve a verificar el prompt que trae el navegador: un prompt manipulado con un dato crudo nunca sale.
5. Medido a mano en un M1 Pro (Metal): **2,6 a 5 s** por reescritura. Esto es una impresión, no una evaluación: no hay corpus ni métrica de calidad (F3.1).

## Modos de envío

- **Demostración** (por defecto): un proveedor local que responde con plantillas y dibuja logos e imágenes de ejemplo en SVG. No sale nada de la computadora.
- **Gemini**: se habilita si hay una clave en la variable de entorno `GEMINI_API_KEY` (o `GATEPILOT_GEMINI_API_KEY` o `GOOGLE_API_KEY`), en un archivo `.env` (en la carpeta de datos de la app —`~/BrandGate`, o `~/GatePilot` si ya existía—, en la carpeta actual o en la raíz del proyecto; hay un `.env.example`) o en el llavero del sistema (servicio `brandgate`, usuario `gemini`; también el nombre anterior `gatepilot`). **Una app abierta con doble clic no hereda las variables de entorno de una terminal:** ahí hay que usar «Este equipo» o el `.env`. La clave **nunca** llega al navegador ni se guarda en archivos. El modelo se lista desde la API (no se fija ninguno); en «Automático» se elige el más nuevo de la familia *flash* y, si Google responde que un modelo ya no está disponible o está saturado (error 5xx), se prueba el siguiente (hasta 4); ante un error de cuota (429) también se prueba el siguiente; los demás errores se muestran tal cual. Si se pide una imagen y el modelo responde solo con texto, se prueba el siguiente modelo de imagen y, si ninguno devuelve imagen, se muestra el texto con un aviso.

> Con el **plan gratuito** de Gemini, usa solo datos ficticios (decisión de F0.4).

**Probar que la API funciona:** en «Este equipo» → «Probar conexión» (lista de modelos y una respuesta de texto de prueba) y «Probar también una imagen» (puede consumir cuota). Lo mismo desde la terminal: `python -m gatepilot --check-gemini [--image]`. Solo envía textos de prueba fijos y nunca muestra la clave. **Las imágenes de Gemini no están en el plan gratuito** según su documentación (ver [docs/07](07-proveedores-api.md#revisión-de-la-documentación-de-gemini-2026-12-07)).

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
| F3 IA local | **Solo la reescritura en inglés de pedidos de imagen** (motor local con carga en segundo plano). **No** detecta datos: los nombres y el contexto se siguen detectando con reglas simples; sin medición ni elección formal del modelo (F3.1) |
| F4 Mejora de prompts | Solo avisos y preguntas; **sin reescritura** |
| F5 Legal | Solo avisos heurísticos; **sin paquetes de reglas** ni revisión de un abogado |
| F2.5 Adjuntos, F1.6 Empaquetado, F6.x Producto | No |

Ningún paso del plan se da por cerrado con el piloto: sus criterios de «hecho» (corpus de evaluación, umbrales medidos, revisión legal) siguen pendientes.

## Límites que conviene tener presentes

1. **La detección de nombres es provisional.** Solo se detecta un nombre que sigue una palabra clave («cliente», «gerente», «reseña de»…) y sus repeticiones. Un nombre suelto no se detecta. Por eso la interfaz lo advierte. Esto lo resolverá la IA local de la Fase 3 (hoy solo reescribe pedidos de imagen).
2. **Sin medir:** no hay corpus ni números de recall, precisión o latencia. Las pruebas comprueban que los casos documentados se comportan como se espera.
3. **Los avisos legales son heurísticos** (palabras como «garantizado» o «descuento») y las normas citadas siguen sin validar por un abogado.
4. **Una base de contactos pegada «de a partes»** no se acumula entre mensajes (riesgo R17).
5. **Textos en inglés:** las reglas cubren las expresiones más comunes, no todas.
6. **El proveedor de demostración no es una IA:** sirve para ver el flujo, no la calidad de las respuestas.
7. **Un modelo de 7B se equivoca:** puede describir mal un color hexadecimal o añadir detalles que no pediste. Por eso la tarjeta muestra el prompt en inglés antes de enviar; si no te gusta, apaga el interruptor o edita tu pedido. El prompt en inglés todavía no se puede editar a mano.
8. **Si la IA local aún carga** cuando envías, o no hay modelo, se envía tu pedido protegido en español (y se avisa).

## Acceso por wifi (`--lan`)

- **Es opt-in.** Sin `--lan` el servidor escucha solo en `127.0.0.1`. Con `--lan` escucha en todas las interfaces, pero **solo atiende** los nombres que coinciden con la IP de tu red y con el nombre de la computadora (`.local`); cualquier otro `Host` recibe 403 (protección contra DNS *rebinding*). El token sigue siendo obligatorio en cada petición.
- **Qué implica:** quien esté en tu red y tenga el enlace (con el token) puede usar GatePilot **y tu clave de Gemini** mientras esté abierto, y ver el registro de auditoría. El enlace viaja por `http` **sin cifrar**: un tercero en la misma red podría leerlo. Úsalo solo en una red de confianza (no en un wifi público ni de un hotel) y cierra el programa al terminar. El token cambia en cada arranque.
- **Primera vez en macOS:** el sistema pregunta si Python puede «aceptar conexiones entrantes»; hay que permitirlo. Si el otro dispositivo no conecta, revisa que esté en el mismo wifi y que la red no aísle los dispositivos entre sí (algunos wifi de invitados lo hacen).
- **Límite conocido:** desde un dispositivo por `http` en la red, el navegador no deja usar el portapapeles, así que el botón «Copiar» no funciona allí (sí en la propia computadora).

## Seguridad aplicada (de DATAPILOT)

Token de sesión en cada petición a la API, validación de `Host` y `Origin` (contra DNS *rebinding* y peticiones cruzadas), CSP estricta sin `unsafe-inline`, escape de todo texto dinámico (solo `textContent`), el servidor **recalcula** siempre el análisis antes de enviar (nunca confía en el texto saneado del navegador) y **cerrado ante el fallo**: tras proteger el texto se vuelve a escanear y, si queda algo, se bloquea.

## Pruebas que protegen lo importante

- Canarios (valores sembrados) que **no** deben aparecer en el texto que sale ni en el registro de auditoría.
- Nada llega al proveedor si el envío está bloqueado o falta la confirmación.
- La clave no aparece en URLs, errores ni respuestas de la API.
- No se restituye un dato dentro de un enlace o una imagen de la respuesta.
- Un caso por cada ejemplo documentado, en español y en inglés.
