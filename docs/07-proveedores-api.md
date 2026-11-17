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
- **Adjuntos:** en v1.0 solo se envía **texto extraído y saneado**, no los archivos originales ni imágenes.

## Qué hace el proveedor con los datos (verificado por búsqueda el 2026-11-17; confirmar en la fuente oficial en F0.4)

| Tema | Plan gratuito («sin pago») | Plan de pago |
|---|---|---|
| Uso del contenido para mejorar los productos | **Sí:** Google puede usar lo que se envía y las respuestas para proveer, mejorar y desarrollar sus productos y tecnologías de aprendizaje automático | Las versiones de 2025 de los términos decían que **no**; la versión vigente desde marzo de 2026 habla de registro por un tiempo limitado para detectar usos prohibidos y obligaciones legales. **Confirmar el texto actual** |
| Revisión humana | **Sí:** personas pueden leer, anotar y procesar entradas y salidas | A confirmar |
| Recomendación de los propios términos | No enviar información sensible, confidencial o personal | — |
| Cómo se define «de pago» | — | Por tener facturación activa en el proyecto de Cloud asociado a la clave |
| EEE, Suiza y Reino Unido | Las versiones de 2024 y 2025 aplicaban los términos de pago también a la cuota gratuita en esas regiones; **confirmar el texto vigente** | Igual que el resto |

Fuentes consultadas: [Gemini API Additional Terms of Service](https://ai.google.dev/gemini-api/terms) y sus versiones archivadas, y la página de [precios](https://ai.google.dev/gemini-api/docs/pricing). La búsqueda no devolvió el texto completo de las disposiciones vigentes, por eso este cuadro es provisional.

### Consecuencias de diseño

1. **El plan se declara.** La API no informa de forma fiable si una clave es de pago, así que el usuario lo declara al configurar la clave. La app muestra el aviso correspondiente.
2. **Plan gratuito ⇒ perfil Estricto forzado** (sin datos personales ni confidenciales), con una explicación del motivo.
3. **Recomendación explícita** en la primera ejecución: para usar GatePilot con datos reales, usar un plan de pago. A confirmar en F0.4.
4. **Revisión periódica:** los términos cambian (hubo versiones en 2024, 2025 y 2026). El perfil de datos lleva fecha de verificación y la app recuerda revisarlo cada tres meses.
5. **Situación del dueño (2026-11-17): plan gratuito.** Mientras sea así, el perfil efectivo es **Estricto** (se bloquean credenciales, datos personales y confidenciales; los nombres se ofuscan) y las pruebas con la API real se hacen **solo con datos sintéticos**. Para trabajar con datos reales hay que pasar a un plan de pago; la decisión de cuándo queda en F0.4.

## Otros proveedores (Fase 7)

Cada uno necesita: adaptador, perfil de datos con fuente y fecha, servidor falso para pruebas y prueba de salida de red. No se agregan hasta cerrar la v1.0.

## Pruebas

- **Servidor Gemini falso** (`tests/fake_gemini.py`): imita los endpoints usados, registra los cuerpos recibidos y permite inyectar errores (429, 500, respuesta bloqueada, *streaming* partido).
- Prueba de humo con una clave real, manual y fuera del CI.
