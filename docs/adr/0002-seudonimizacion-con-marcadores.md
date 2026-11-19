# ADR 0002 — Seudonimización reversible con marcadores

**Estado:** Propuesto · 2026-11-17

## Contexto

Para proteger un dato hay varias técnicas: eliminarlo, generalizarlo, sustituirlo por un valor falso o por un marcador. Además se quiere que el usuario reciba una respuesta **completa**, es decir, que los valores originales se restituyan al volver.

## Decisión

Por defecto, **sustituir por marcadores tipados y estables** (`[PERSONA_1]`, `[CUENTA_2]`) y guardar la correspondencia en una **bóveda local por conversación**. La respuesta se rehidrata en local. Los valores sintéticos con el mismo formato quedan como **opción** para pedidos en que el formato importa.

Reglas asociadas:

- El mismo valor recibe siempre el mismo marcador dentro de una conversación.
- La bóveda vive en memoria; persistirla es opcional y va cifrada con una clave del llavero del sistema.
- No se rehidrata dentro de URLs ni de imágenes de la respuesta.
- El reescritor de prompts trabaja sobre el texto ya con marcadores.

## Consecuencias

- (+) Reversible y comprobable (se puede verificar que todos los marcadores sobrevivan).
- (+) El modelo del proveedor entiende que es un dato oculto y no lo confunde con uno real.
- (−) Se pierde el formato del dato; algunos pedidos (validar un RUC) necesitan la opción sintética.
- (−) El proveedor puede alterar o traducir un marcador; hace falta tolerancia en la rehidratación.
- (−) **Es seudonimización, no anonimización:** el texto saneado puede seguir identificando por contexto y, en muchos regímenes, sigue siendo dato personal. Debe decirse así en la documentación y en la interfaz.
