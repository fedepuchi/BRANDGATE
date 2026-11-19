# ADR 0004 — Gemini como primer proveedor, tras un adaptador

**Estado:** Aceptado · 2026-11-18 (confirmado en F0.4; hoy el dueño usa el plan gratuito)

## Contexto

El usuario quiere usar la API de Gemini. Los proveedores cambian de modelos, precios y condiciones de datos con frecuencia (los términos de la API de Gemini tuvieron versiones distintas en 2024, 2025 y 2026). Además, lo que el proveedor hace con los datos depende del plan.

## Decisión

1. Toda comunicación con un proveedor pasa por un **adaptador** con interfaz común ([docs/07](../07-proveedores-api.md)). La aduana no conoce a Gemini.
2. **Gemini** es el primer adaptador, con la API y una clave de AI Studio. Vertex AI queda para la Fase 7 (F7.2): se evaluó en F0.4 y por ahora no hace falta.
3. **Ningún modelo se fija en el código:** se listan desde la API y se eligen en la configuración.
4. La clave vive en el **llavero del sistema** y se envía en una cabecera, solo al host del proveedor.
5. El **plan** (gratuito o de pago) lo declara el usuario; el plan gratuito fuerza el perfil Estricto. Hoy el dueño usa el gratuito y pasará a uno de pago en el futuro, sin fecha.

## Consecuencias

- (+) Cambiar o sumar proveedores no toca la aduana.
- (+) Un cambio de términos del proveedor se absorbe actualizando un perfil de datos, no código.
- (−) La interfaz común es el mínimo denominador; funciones específicas de un proveedor se exponen de a poco.
- (−) El perfil de datos depende de leer términos legales: requiere revisión periódica.
