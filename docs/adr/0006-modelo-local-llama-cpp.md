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

## Consecuencias

- (+) Cero trabajo nuevo de motor para empezar; se parte de algo probado.
- (+) La decisión del modelo se apoya en números propios, no en reputación.
- (−) Qwen2.5-7B puede resultar lento o innecesariamente grande para una aduana.
- (−) Cambiar de modelo obliga a repasar los prompts y repetir la evaluación.
