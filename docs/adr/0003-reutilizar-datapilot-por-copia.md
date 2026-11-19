# ADR 0003 — Reutilizar DATAPILOT por copia

**Estado:** Aceptado · 2026-11-18 (confirmado por el dueño en F0.3)

## Contexto

GatePilot necesita el motor LLM local, la base de la interfaz web, la descarga del modelo, el actualizador y el empaquetado, que ya existen y están probados en DATAPILOT (repositorio privado `fedepuchi/DATAPILOT`). Ambos proyectos cambian rápido y están a cargo de la misma persona.

Opciones:

1. **Copiar** los módulos y dejar que diverjan.
2. **Librería compartida** (un tercer repositorio o paquete) usada por los dos.
3. **Monorepo** con los dos productos.

## Decisión

**Copiar al comienzo** (opción 1), según la tabla de [docs/12](../12-reutilizacion-de-datapilot.md). Extraer una librería común (opción 2) cuando el motor, la descarga del modelo y el actualizador sean estables en ambos proyectos y se arreglen los mismos errores dos veces.

El usuario pidió explícitamente un repositorio separado.

## Consecuencias

- (+) Cada producto avanza sin coordinar versiones.
- (+) Sin dependencias entre repos privados (que complican el CI y la distribución).
- (−) Los arreglos del motor (p. ej. el de `llama_cpp.server`) hay que portarlos a mano.
- (−) Riesgo de divergencia; se mitiga anotando en `docs/12` de qué commit de DATAPILOT viene cada módulo.
