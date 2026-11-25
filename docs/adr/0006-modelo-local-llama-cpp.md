# ADR 0006 — Modelo local sobre llama.cpp; el modelo se elige con datos

**Estado:** Propuesto (la parte del modelo queda **pendiente** hasta F3.1) · 2026-11-17

## Contexto

DATAPILOT ya integra llama.cpp mediante `llama-cpp-python` con un servidor propio (`llm_server.py`), con Metal en Mac y CUDA en Windows, y usa Qwen2.5-7B-Instruct. Las tareas de GatePilot (clasificar, extraer, reescribir en JSON) son más acotadas que las de DATAPILOT, por lo que un modelo más chico podría bastar. Hay modelos más nuevos que Qwen2.5 y no se sabe cuál rinde mejor en español neutro y en inglés.

## Decisión

1. **Motor:** llama.cpp mediante `llama-cpp-python`, con el servidor propio; **no** `llama_cpp.server`.
2. **Salida estructurada** por esquema/gramática en todo análisis.
3. **Modelo de referencia provisional:** Qwen2.5-7B-Instruct Q4_K_M (el de DATAPILOT).
4. **La elección definitiva y la del modelo «ligero» se toman en F3.1** con una batería medida en las dos máquinas, y quedan registradas en este ADR.
5. Prompts del modelo local **versionados** y con pruebas.

## Nota del piloto (2026-11-25)

El piloto carga el modelo **dentro del mismo proceso** con la clase `Llama` de `llama-cpp-python` 0.3.19 (Metal en Mac), en un hilo de segundo plano y con un candado (llama.cpp no admite llamadas simultáneas). Es la misma biblioteca que envuelve el servidor propio de DATAPILOT, no `llama_cpp.server`. Qwen2.5-7B-Instruct Q4_K_M reescribe un pedido de imagen en 2,6 a 5 s en un M1 Pro. **Sigue pendiente** (F3.1): medir, elegir el modelo definitivo, decidir si el motor pasa a un proceso aparte (aislar caídas y memoria) y la salida estructurada.

## Consecuencias

- (+) Cero trabajo nuevo de motor para empezar; se parte de algo probado.
- (+) La decisión del modelo se apoya en números propios, no en reputación.
- (−) Qwen2.5-7B puede resultar lento o innecesariamente grande para una aduana.
- (−) Cambiar de modelo obliga a repasar los prompts y repetir la evaluación.
