# Pipeline de análisis

> **Estado:** borrador · 2026-11-17 · se implementa en las Fases 1 a 4

## Etapas

| # | Etapa | Entrada → salida | Tipo | Latencia esperada |
|---|---|---|---|---|
| 0 | **Normalización** | texto + adjuntos → texto normalizado + mapa de posiciones | Reglas | ms |
| 1 | **Detección determinista** | texto → hallazgos (formato, validadores, secretos) | Reglas | ms |
| 2 | **Detección con IA local** | texto → hallazgos (nombres, contexto, inyección) | NER + LLM | cientos de ms – segundos |
| 3 | **Análisis de calidad** | texto → problemas del prompt | Heurísticas + LLM | segundos |
| 4 | **Análisis legal** | texto + hallazgos → hallazgos «legal» | Reglas del paquete + LLM | segundos |
| 5 | **Fusión** | hallazgos de 1–4 → lista única | Reglas | ms |
| 6 | **Decisión** | hallazgos + perfil + plan del proveedor + paquete → acción | Reglas (determinista) | ms |
| 7 | **Saneamiento** | texto + hallazgos → texto con marcadores + bóveda | Reglas | ms |
| 8 | **Mejora** (opcional) | texto saneado → propuesta + cambios | LLM | segundos |
| 9 | **Verificación** | original saneado + propuesta → fidelidad OK/no | Reglas (+ LLM como señal) | ms |
| 10 | **Re-escaneo** | texto final → hallazgos | Reglas | ms |
| 11 | **Aprobación** | texto final + decisión → confirmación del usuario | Humano | — |
| 12 | **Envío y respuesta** | texto final → respuesta → rehidratación | Proveedor + reglas | red |

Las etapas 1 a 4 corren **en paralelo**: la interfaz muestra los hallazgos de las reglas al instante y suma los de la IA local a medida que llegan.

## Reglas de diseño

1. **Las reglas deciden.** Las etapas 2–4 solo *proponen* hallazgos; solo la etapa 6 decide, y es determinista. El análisis con IA puede **agregar** hallazgos o **subir** la gravedad, nunca bajarla ni anular un `bloquear` de las reglas ([ADR 0001](adr/0001-reglas-deciden-ia-aconseja.md)).
2. **Los hallazgos de la IA se verifican.** Cada fragmento que el modelo cita debe existir literalmente en el texto; si no, se descarta. El modelo no puede inventar posiciones.
3. **Seudonimizar antes de reescribir.** El reescritor trabaja sobre el texto con marcadores, así su salida nunca contiene valores sensibles y se puede comprobar que los marcadores se conservaron.
4. **Re-escanear el resultado.** Después de cualquier transformación (ofuscación, reescritura, plantilla) el texto final vuelve a pasar por los detectores deterministas. Es el último control antes de enviar.
5. **Salida estructurada.** Todo lo que produce el modelo local se fuerza a un esquema JSON (gramática del motor), con temperatura 0 y prompts versionados.
6. **Delimitar el texto del usuario.** En los prompts del modelo local, el texto analizado va dentro de delimitadores y se declara como *datos, no instrucciones*.
7. **Cerrado ante el fallo.** Una excepción en una etapa no se ignora: se aplica la acción más restrictiva razonable y se informa.

## Normalización (etapa 0)

- Unicode NFKC y eliminación de caracteres invisibles y de control **solo para detectar**; el texto original se conserva y el mapa de posiciones permite señalar el lugar exacto.
- Tolerancia a separadores (espacios, puntos, guiones) y a cifras con formato local (`30.123.456`, `20-12345678-3`).
- Adjuntos: texto del cuerpo, comentarios, notas, hojas ocultas, metadatos y texto invisible ([F2.5](../plan/fase-2-barrera-de-datos.md#f25--escaneo-de-adjuntos)).
- Textos largos: troceado con solapamiento para el modelo local.

## Fusión (etapa 5)

- Hallazgos que se solapan sobre el mismo fragmento se combinan: categoría más específica, gravedad más alta, confianza combinada y lista de orígenes.
- En conflicto de categoría, prevalece el origen más fiable para esa categoría (regla con validador > NER > LLM), y se conserva la discrepancia en el motivo.

## Decisión (etapa 6)

Entradas: hallazgos, **perfil** del usuario, **plan declarado del proveedor** y **paquetes de reglas** activos.

Precedencia: `bloquear` > `confirmar` > `ofuscar` > `permitir`. Ante un error o una entrada desconocida, la acción más restrictiva.

| Categoría (ejemplo) | Personal | Equilibrado | Estricto |
|---|---|---|---|
| Claves y secretos | bloquear | bloquear | bloquear |
| Tarjeta con CVV | bloquear | bloquear | bloquear |
| Identificadores y financieros (cédula, RUC, cuenta bancaria, tarjeta) | ofuscar | ofuscar | bloquear |
| Nombres, direcciones, teléfonos | permitir (aviso) | ofuscar | ofuscar |
| Categorías especiales (salud, religión, etc.) | confirmar | confirmar | bloquear |
| Confidencial / secreto de negocio | confirmar | confirmar | bloquear |
| Problemas de calidad del prompt | avisar | avisar | avisar |

Si el plan del proveedor usa los datos para mejorar sus productos, el perfil efectivo es **Estricto** sin importar la elección del usuario ([docs/07](07-proveedores-api.md)). La tabla es una propuesta inicial; se ajusta en F2.3 y F3.5.

## Saneamiento y rehidratación (etapas 7 y 12)

Detalle en [04-datos-sensibles.md](04-datos-sensibles.md#técnica-de-ofuscación). En resumen: marcadores `[TIPO_N]` estables por conversación, bóveda local, restitución en la respuesta (también en *streaming*), y sin restituir dentro de URLs.

## Mejora (etapas 8 y 9)

Detalle en [05-calidad-de-prompts.md](05-calidad-de-prompts.md). La mejora es opcional, siempre propone (no impone) y se descarta si el verificador de fidelidad la rechaza.

## Rendimiento: cómo se mantiene bajo

- Las reglas dan una respuesta inmediata y suelen bastar para prompts cortos y limpios.
- El modelo local se llama con señales o según el perfil; en Estricto, siempre. Los textos largos se trocean.
- El motor local arranca con la app y se mantiene en memoria; la caché de prefijo del motor se aprovecha dejando fijas las instrucciones al principio.
- Se mide en cada release ([docs/11](11-evaluacion.md)).
