# Reutilización de DATAPILOT

> **Estado:** borrador · 2026-11-17 · se confirma en [F0.3](../plan/fase-0-fundamentos.md#f03--decidir-cómo-se-reutiliza-datapilot) contra el código vigente de DATAPILOT
> Referencia: repositorio privado `fedepuchi/DATAPILOT`.

## Qué comparten y qué no

|  | DATAPILOT | GatePilot |
|---|---|---|
| Idea | IA local que **hace el trabajo** con tus datos | IA local que **vigila** lo que sale hacia una IA en la nube |
| Modelo local | Escribe y ejecuta código Python | Clasifica, extrae y reescribe; **no ejecuta nada** |
| Conexión a internet | Solo descarga del modelo y actualizaciones | Además, la llamada al proveedor (texto saneado) |
| Interfaz | Chat con pasos, aprobación de código | Redacción con hallazgos, diff y vista de lo que se enviará |
| Riesgo principal | Código que hace daño | Fuga de datos por un falso negativo |

## Qué se trae

| Módulo de DATAPILOT | Acción | Dónde | Notas |
|---|---|---|---|
| `engine.py`, `engine_server.py`, `llm_server.py`, `llm.py` | **Copiar y adaptar** | F1.2 | Servidor propio sobre `llama_cpp.Llama`. **Lección:** `llama_cpp.server` de la 0.3.4 (última rueda CUDA) no funciona; no volver a depender de él. Añadir salida estructurada por esquema |
| `orchestrator.py` | Adaptar | F1.2, F1.5 | Ciclo de vida del motor (arranca con la app, muere con ella) |
| `web/app.py`, `web/controller.py`, `web/static/` | **Reutilizar la base** | F1.5 | Token por sesión, `Host`/`Origin`, CSP, SSE, registro de eventos reproducible; la interfaz se rediseña |
| `model_download.py`, `selftest.py`, `instance.py`, `config.py` | Copiar | F6.5 | Descarga con reanudación y SHA-256, instancia única |
| `history.py` | Adaptar | F6.4 | Pasa a guardar la versión saneada; cifrado opcional |
| `sources.py` | **Reutilizar** | F2.5 | Word, PowerPoint, Excel, CSV; sumar PDF y texto oculto/metadatos |
| `prepare.py`, `recipes.py` | **Inspiración** | F4.6 | Reglas previas al modelo y recetas probadas → plantillas de prompt |
| `updater.py`, `_overlay.py`, `packaging/build_update.py` | Reutilizar | F6.7 | Repo privado: cada equipo necesita un token de GitHub de solo lectura |
| `packaging/` (`build_windows.py`, `build_macos.py`, Inno Setup) | Reutilizar | F1.6, F6.7 | Construir temprano para descubrir problemas de Windows |
| `tests/fake_llm.py`, `tests/test_offline.py` | Reutilizar como patrón | F1.4, F6.6 | Servidor falso y auditoría con control negativo |
| `scripts/eval_model.py` | Inspiración | F3.1, F3.6 | Batería con modelo real |

## Qué no se trae

| Módulo | Motivo |
|---|---|
| `agent.py`, `pyrunner.py`, `worker.py`, `guard.py` | GatePilot no escribe ni ejecuta código del modelo |
| Recetas de Office para el agente | Específicas de DATAPILOT |
| Datos de ejemplo de ventas | No aplican |

## Decisión: copiar o compartir

**Propuesta ([ADR 0003](adr/0003-reutilizar-datapilot-por-copia.md)):** copiar los módulos al empezar. Una librería compartida obliga a coordinar versiones entre dos repos privados que todavía cambian mucho. Cuando el motor, la descarga del modelo y el actualizador estén estables en ambos, extraer un paquete común (`localllm-core` o similar).

## Lecciones de DATAPILOT que se aplican desde el día uno

- **Windows se rompe distinto que Mac:** construir el `.exe` en la primera fase (F1.6), no al final.
- **Smart App Control** bloquea un `.exe` sin firma; el lanzador alternativo con el Python incluido lo esquiva. La firma de código está en el backlog de distribución.
- **Cuotas de GitHub Actions** en repos privados (2000 min/mes; Windows ×2, macOS ×10; 500 MB de artefactos): el CI corre en Linux por defecto, y los builds de Windows y Mac son manuales o por etiqueta.
- **Una pasada no es una tasa:** las evaluaciones con modelo real se repiten.
- **Medir con el modelo real**, no solo con el falso: los fallos de verdad aparecen ahí.
- **Auditar lo que sale por la red** con una prueba que tenga un control negativo.
