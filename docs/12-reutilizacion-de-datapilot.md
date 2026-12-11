# Reutilización de DATAPILOT

> **Estado:** **confirmado el 2026-11-18** ([F0.3](../plan/fase-0-fundamentos.md#f03--decidir-cómo-se-reutiliza-datapilot)) contra el código de DATAPILOT en el commit `527fb06` (2026-10-31, v0.3.0). Decisión: copiar ([ADR 0003](adr/0003-reutilizar-datapilot-por-copia.md), aceptado)
> Referencia: repositorio privado `fedepuchi/DATAPILOT`.

> **Copiado para las apps instalables (2026-12-02), desde el commit `1ac1acc` de DATAPILOT:** `model_download.py`, `instance.py`, el registro de las DLL de CUDA y el esquema de `packaging/` (Python incluido, lanzador de Windows, Inno Setup, `.app` y `.dmg`).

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

## Inventario verificado (DATAPILOT `527fb06`)

Todos los módulos de la tabla existen. Tamaño de lo que se copia, en líneas de código:

| Módulo | Líneas | Módulo | Líneas |
|---|---|---|---|
| `engine.py` | 159 | `history.py` | 243 |
| `engine_server.py` | 58 | `sources.py` | 482 |
| `llm_server.py` | 198 | `prepare.py` | 370 |
| `llm.py` | 53 | `recipes.py` | 166 |
| `orchestrator.py` | 149 | `updater.py` | 602 |
| `model_download.py` | 282 | `_overlay.py` | 229 |
| `selftest.py` | 157 | `web/app.py` | 348 |
| `instance.py` | 40 | `web/controller.py` | 739 |
| `config.py` | 116 | `web/launcher.py` | 133 |

**Lo que no se trae** (por no ejecutar código del modelo): `agent.py` (442), `guard.py` (201), `pyrunner.py` y `worker.py`.

Notas: `web/controller.py` (739 líneas) mezcla lógica propia de DATAPILOT (agente, aprobación de código), por eso se **adapta** y no se copia entero. Cada módulo copiado anota en su encabezado el commit de origen.

## Decisión: copiar o compartir

**Decidido el 2026-11-18 ([ADR 0003](adr/0003-reutilizar-datapilot-por-copia.md), aceptado):** copiar los módulos al empezar. Una librería compartida obliga a coordinar versiones entre dos repos privados que todavía cambian mucho. Cuando el motor, la descarga del modelo y el actualizador estén estables en ambos, extraer un paquete común (`localllm-core` o similar).

## Lecciones de DATAPILOT que se aplican desde el día uno

- **Windows se rompe distinto que Mac:** construir el `.exe` en la primera fase (F1.6), no al final.
- **Smart App Control** bloquea un `.exe` sin firma; el lanzador alternativo con el Python incluido lo esquiva. La firma de código está en el backlog de distribución.
- **Cuotas de GitHub Actions** en repos privados (2000 min/mes; Windows ×2, macOS ×10; 500 MB de artefactos): el CI corre en Linux por defecto, y los builds de Windows y Mac son manuales o por etiqueta.
- **Una pasada no es una tasa:** las evaluaciones con modelo real se repiten.
- **Medir con el modelo real**, no solo con el falso: los fallos de verdad aparecen ahí.
- **Auditar lo que sale por la red** con una prueba que tenga un control negativo.
