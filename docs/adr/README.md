# Registros de decisiones de arquitectura (ADR)

Cada ADR deja por escrito una decisión que condiciona el diseño: el contexto, qué se decidió y qué consecuencias tiene. Si una decisión cambia, no se borra el ADR: se marca como *Reemplazado* y se escribe uno nuevo.

| N.º | Decisión | Estado | Se confirma en |
|---|---|---|---|
| [0001](0001-reglas-deciden-ia-aconseja.md) | Las reglas deciden; la IA aconseja | **Aceptado** (F0.1) | — |
| [0002](0002-seudonimizacion-con-marcadores.md) | Seudonimización reversible con marcadores | Propuesto | F2.2 |
| [0003](0003-reutilizar-datapilot-por-copia.md) | Reutilizar DATAPILOT por copia | **Aceptado** (F0.3) | — |
| [0004](0004-proveedor-gemini-con-adaptador.md) | Gemini como primer proveedor, tras un adaptador | **Aceptado** (F0.4) | — |
| [0005](0005-fail-closed-y-humano-en-el-circuito.md) | Cerrado ante el fallo y humano en el circuito | **Aceptado** (F0.1) | — |
| [0006](0006-modelo-local-llama-cpp.md) | Modelo local sobre llama.cpp; modelo a decidir con datos | Propuesto | F3.1 |

**Estados:** Propuesto → Aceptado → (Reemplazado | Descartado).
