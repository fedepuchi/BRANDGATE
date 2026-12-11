# Proveedores de API

> **Estado:** borrador · 2026-11-17 · las condiciones del proveedor se verifican con la fuente oficial en [F0.4](../plan/fase-0-fundamentos.md#f04--verificar-las-condiciones-del-proveedor-gemini)

## Interfaz de proveedor

Todo proveedor se conecta mediante un adaptador con la misma interfaz, de modo que la aduana no sepa a quién le habla:

| Operación | Descripción |
|---|---|
| `generar(mensajes, opciones)` | Respuesta completa |
| `generar_flujo(mensajes, opciones)` | Respuesta en *streaming* (fragmentos) |
| `listar_modelos()` | Modelos disponibles para esa clave |
| `perfil_de_datos()` | Qué hace el proveedor con los datos según el plan declarado (ver abajo) |
| `estimar_tokens(texto)` | Para el control de costos y de longitud |

## Gemini (primer proveedor)

- **Qué API:** la API de Gemini con una clave de Google AI Studio. Alternativa a evaluar: Vertex AI en Google Cloud (otras garantías contractuales y de región) — se decide en F0.4; los adaptadores quedan separados.
- **Modelos:** los nombres y los precios cambian rápido y hubo varias generaciones de Gemini 3.x durante 2026. **No se fija ningún modelo en el código:** se lista desde la API y el usuario elige uno en la configuración; hay un modelo recomendado por defecto que se revisa en cada versión.
- **Autenticación:** clave en el **llavero del sistema** (`keyring`), enviada en una cabecera (`x-goog-api-key`), nunca en la URL, nunca en `.env`, logs, auditoría ni mensajes de error. Solo se envía al host de la API.
- **Errores y límites:** 429 con *backoff* exponencial, tiempos de espera, respuesta bloqueada por filtros de seguridad del proveedor, cuota agotada; mensajes claros al usuario.
- **Costos:** el uso se factura por tokens (los de «pensamiento» se cobran como salida). La app estima y muestra el consumo; un tope opcional.
- **Adjuntos:** en v1.0 solo se envía **texto extraído y saneado**, no los archivos originales ni imágenes de entrada.
- **Imágenes generadas (salida):** el dueño las usa con frecuencia (imágenes, logos). El adaptador recibe y entrega imágenes de los modelos de imagen de Gemini; su disponibilidad y cuota en el plan gratuito **no se confirmaron** y se verifican en F1.4.

## Qué hace el proveedor con los datos (verificado el 2026-11-18 en las páginas oficiales)

Fuentes leídas el 2026-11-18 (las direcciones de `ai.google.dev` ahora redirigen a `aistudio.google.com/docs/…`):

- [Gemini API Additional Terms of Service](https://ai.google.dev/gemini-api/terms): versión «Effective March 23, 2026».
- [Política de registros (logs)](https://ai.google.dev/gemini-api/docs/logs-policy).
- [Precios y plan gratuito](https://ai.google.dev/gemini-api/docs/pricing): **leída solo en parte** (la página es muy larga).
- [Gobernanza de datos de Vertex AI](https://cloud.google.com/vertex-ai/generative-ai/docs/data-governance).

| Tema | Plan gratuito («sin pago») | Plan de pago |
|---|---|---|
| Uso del contenido para mejorar los productos | **Sí:** Google usa lo que se envía y las respuestas para proveer, mejorar y desarrollar sus productos y tecnologías de aprendizaje automático | **No** (se rige por el anexo de procesamiento de datos) |
| Revisión humana | **Sí:** personas pueden leer, anotar y procesar entradas y salidas (según los términos, se desconectan de la cuenta, la clave y el proyecto antes de la revisión) | No indicada |
| Advertencia de los propios términos | «No enviar información sensible, confidencial o personal» | — |
| Registro y retención | — | Google registra prompts y respuestas **por un tiempo limitado**, solo para detectar y prevenir usos prohibidos y por obligaciones legales; **no indica un plazo fijo**; pueden almacenarse o cachearse **en cualquier país** donde Google o sus agentes tengan instalaciones |
| Excepciones | — | Con *Grounding with Google Search* o *Google Maps* los datos se guardan 30 días y pueden usarse para depuración y pruebas |
| Registros de la API (política de logs) | — | Activados por defecto para Generate Content en proyectos creados desde el 26-oct-2026 (solo con facturación); retención máxima de 55 días, configurable (7, 14, 28 o 55); no se usan para mejorar productos salvo que se comparta un dataset o se active el «Contributor Tier», que pasa a los términos del plan gratuito |
| Cómo se define «de pago» | — | El acceso es a través de un proyecto de Google Cloud con facturación activa (en AI Studio también cuentas empresariales de Workspace) |
| Edad y uso | Mayores de 18 años; uso profesional o comercial, no de consumo; no para práctica clínica ni consejo médico, legal o financiero; no para aplicaciones dirigidas a menores de 18 | Igual |
| UE, Suiza y Reino Unido | El plan gratuito no puede ofrecerse a usuarios de esas regiones | (No aplica: el mercado es Panamá) |
| **Vertex AI** (alternativa) | — | Google no entrena modelos con los datos del cliente sin su permiso; puede registrar prompts para detectar abusos; hay opciones de retención cero (con excepciones como *Grounding with Google Search*, 3 días, y Maps, 30 días); la residencia depende del endpoint (el global puede servir desde cualquier región) |

**Qué no se pudo confirmar:** el plazo del registro de abusos del plan de pago; la disponibilidad y la cuota de los **modelos de imagen** en el plan gratuito; los precios y modelos (las páginas cambian: hay cambios de precios anunciados para el 1-dic-2026 y el 1-ene-2027). El adaptador no fija ningún modelo.

### Consecuencias de diseño

1. **El plan se declara.** La API no informa de forma fiable si una clave es de pago, así que el usuario lo declara al configurar la clave. La app muestra el aviso correspondiente.
2. **Plan gratuito ⇒ perfil Estricto forzado** (sin datos personales ni confidenciales), con una explicación del motivo.
3. **Recomendación explícita** en la primera ejecución: para usar GatePilot con datos reales, usar un plan de pago; con el gratuito, solo datos sintéticos.
4. **Revisión periódica:** los términos cambian (hubo versiones en 2024, 2025 y 2026). El perfil de datos lleva fecha de verificación y la app recuerda revisarlo cada tres meses.
5. **Situación del dueño (decidido el 2026-11-18): plan gratuito ahora; plan de pago «en el futuro», sin fecha.** Mientras tanto el perfil efectivo es **Estricto** (se bloquean credenciales, datos personales y confidenciales; los nombres se sustituyen por marcadores): **ningún dato personal sale**, que es el propósito esencial del proyecto. Las pruebas con la API real se hacen **solo con datos sintéticos**.
6. **Con un plan de pago**, la aplicación recuerda configurar en el proyecto de Google Cloud la **retención mínima de registros** (7 días) y **no compartir datasets** ni activar el «Contributor Tier».

## Revisión de la documentación de Gemini (2026-12-07)

Un agente leyó las páginas oficiales (redirigidas a `aistudio.google.com/docs`). **Es un resumen de páginas web, con partes truncadas, y no se probó con una clave real:** se toma como pista, no como verdad.

- **Imágenes:** ningún modelo de imagen tiene plan gratuito (la tabla de precios dice «Not available» en *Free tier*). Los modelos de imagen vigentes serían `gemini-nano-banana-2.1` (el más nuevo; **sin «image» en el nombre**), `gemini-3.1-flash-image`, `gemini-3.1-flash-lite-image` y `gemini-3-pro-image`; `gemini-2.5-flash-image` queda como antiguo (cierre previsto en marzo de 2027) e Imagen 4 ya cerró.
- **Cómo se piden:** la guía de imágenes muestra la API de *interacciones* (`POST /v1beta/interactions`, con `response_format` y la cabecera `Api-Revision`), no `generateContent`. No se pudo confirmar si `generateContent` con `responseModalities` sigue sirviendo para estos modelos. El adaptador prueba primero `generateContent` y, si no vuelve una imagen, la API de interacciones, y lee el resultado de forma tolerante (`{"type":"image","data":…,"mime_type":…}`).
- **Texto:** modelos gratis en el plan gratuito: `gemini-3.8-flash` y `gemini-3.6-flash` (gratis hasta el 31-dic-2026; sus precios de pago se duplican el 1-ene-2027), `gemini-3.5-flash-lite` y `gemini-4-hydrogen`. `gemini-2.5-flash` y `gemini-2.5-pro` ya no se pueden elegir: sus llamadas se desvían a `gemini-3.5-flash-lite` y `gemini-3.8-flash`. `gemini-4-argon` se retira el 15-dic-2026.
- **Consecuencias en el código:** los modelos de imagen se reconocen por «image», «imagen» o «banana»; en modo automático también se pasa al siguiente modelo ante un 429 (un modelo sin plan gratuito responde con cuota cero y otro sí sirve); un error de cuota al pedir una imagen se muestra con la pista del plan.
- **Probado con una clave real (plan gratuito, 2026-12-07):** la clave se acepta y lista 49 modelos; las imágenes de Gemini respondieron **429 por cuota** (confirma que no están en el plan gratuito); el texto funciona de ida y vuelta (a Google salió `[PERSONA_1]` y la respuesta volvió con el nombre restituido). Latencias medidas para «Responde solo con OK»: `gemini-3-flash-preview` 1,2 s; `gemini-3.8-flash` y `gemini-3.5-flash`, 15 a 17 s; `gemini-3.7-flash` y `gemini-3.6-flash`, más de 20 s, a veces más de 45 s (pedir `thinkingLevel: low` no lo arregló; `minimal` da 400 en 3.8); `gemini-2.5-flash`, 404 («no longer available to new users»); los `omni`, 429. **Por eso, en texto, si un modelo no responde en 5 s se lanza el siguiente sin cancelar el anterior (gana el primero) y se recuerda cuál respondió;** con eso la prueba de conexión bajó de 136 s a 19 s. Las imágenes no se lanzan en paralelo (cada una cuesta).
- **Modelo «mínimo» por defecto (2026-12-07):** con un pedido de marketing real (3 titulares), `gemini-3.5-flash-lite` respondió en 1,2 s **sin razonamiento** (0 tokens de razonamiento) y los `flash`, entre 16 y más de 30 s gastando 700 a 800 tokens pensando; `gemini-3.5-transcribe` devuelve texto vacío. Por eso el modo automático prueba primero los modelos ligeros (*lite*), luego los *flash*, y excluye los de transcripción y voz. Para más calidad se elige un modelo a mano en la barra lateral.
- **Pendiente de confirmar con una clave de pago:** `supportedGenerationMethods` de los modelos de imagen, la forma exacta de la respuesta de imagen y el código y texto del error en el plan gratuito. Para eso: «Este equipo» → «Probar conexión» (y «Probar también una imagen»), o `python -m gatepilot --check-gemini [--image]`.

## Otros proveedores (Fase 7)

Cada uno necesita: adaptador, perfil de datos con fuente y fecha, servidor falso para pruebas y prueba de salida de red. No se agregan hasta cerrar la v1.0.

## Pruebas

- **Servidor Gemini falso** (`tests/fake_gemini.py`): imita los endpoints usados, registra los cuerpos recibidos y permite inyectar errores (429, 500, respuesta bloqueada, *streaming* partido).
- Prueba de humo con una clave real, manual y fuera del CI.
