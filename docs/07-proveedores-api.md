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

## Otros proveedores (Fase 7)

Cada uno necesita: adaptador, perfil de datos con fuente y fecha, servidor falso para pruebas y prueba de salida de red. No se agregan hasta cerrar la v1.0.

## Pruebas

- **Servidor Gemini falso** (`tests/fake_gemini.py`): imita los endpoints usados, registra los cuerpos recibidos y permite inyectar errores (429, 500, respuesta bloqueada, *streaming* partido).
- Prueba de humo con una clave real, manual y fuera del CI.
