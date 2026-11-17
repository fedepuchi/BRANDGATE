# ADR 0005 — Cerrado ante el fallo y humano en el circuito

**Estado:** Aceptado · 2026-11-17 (confirmado por el dueño en F0.1)

## Contexto

Una herramienta de protección que, al fallar, deja pasar todo, es peor que no tenerla: da una falsa sensación de seguridad. Por otro lado, una herramienta que decide sola y no deja ver qué hace pierde la confianza del usuario o se desactiva.

## Decisión

1. **Cerrado ante el fallo.** Si una etapa falla o el resultado es dudoso, se aplica la acción más restrictiva razonable; nunca se envía sin haber pasado por la aduana. No existe un camino de envío que la rodee.
2. **El texto exacto que sale es siempre visible** antes de enviar («Qué se enviará»).
3. **El usuario decide** lo que cambia el sentido del prompt (mejoras) o saca datos de la computadora (según su perfil). El perfil Personal es más permisivo; el Estricto, no.
4. **Re-escaneo final** de todo texto transformado, justo antes de enviar.
5. **Honestidad:** la interfaz declara que la detección no es infalible y muestra las tasas medidas.

## Consecuencias

- (+) Un fallo interno se vuelve un bloqueo visible, no una fuga silenciosa.
- (+) El usuario puede verificar y corregir.
- (−) Un fallo del modelo local puede interrumpir el uso. **Decidido en F0.1:** con el modelo caído se aplican solo las reglas, se avisa de forma visible y **cada envío pide confirmación explícita**, en todos los perfiles.
- (−) Más fricción en perfiles estrictos; se compensa con buenos perfiles y pocas interrupciones en el Equilibrado.
