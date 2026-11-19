# Fase 1 — Esqueleto técnico

**Meta:** que un prompt recorra el camino completo (interfaz → aduana simulada → Gemini → respuesta) con todas las piezas de infraestructura en su lugar, aunque la aduana todavía no detecte nada.
**Release:** v0.1 «Barrera» (primera mitad).
**Al terminar:** se puede escribir un prompt en una ventana local, ver «esto es lo que se enviará», recibir la respuesta de Gemini (real o simulada) y correr las pruebas sin GPU ni red. Existe un empaquetado de humo que abre la ventana en Windows y en Mac.
**Riesgo principal:** descubrir tarde los problemas de Windows (motor, firma, Smart App Control). Por eso el empaquetado de humo va en esta fase y no al final.

## Pasos

### F1.1 — Estructura del proyecto, herramientas y CI

**Tamaño:** S · **Área:** infraestructura · **Depende de:** F0.2 · **Requiere:** —

**Objetivo.** Dejar el repo listo para recibir código: estructura de paquetes, dependencias, pruebas y revisión automática.

**Tareas.**
- [ ] Crear `pyproject.toml` (Python 3.11), `requirements*.txt` y la estructura de paquetes de `docs/01-arquitectura.md`.
- [ ] Configurar `ruff` (formato y lint) y `pytest` (sin ventanas por defecto).
- [ ] Workflow de GitHub Actions con las pruebas. **Cuidado con las cuotas:** el repo es privado (2000 min/mes; macOS cuenta ×10, Windows ×2). Correr en Linux por defecto; Mac y Windows solo manual o en etiquetas.
- [ ] Convenciones: ramas `paso/F1.1-nombre`, commits en español, un PR por paso que cierra su issue.

**Entregables.** Árbol de carpetas vacío pero ejecutable, `pytest` verde con una prueba trivial, CI verde.

**Hecho cuando.** `pytest` y `ruff check` pasan en limpio en un clon nuevo, y el CI corre en menos de 3 minutos.

### F1.2 — Motor LLM local traído de DATAPILOT

**Tamaño:** M · **Área:** modelo-local · **Depende de:** F1.1, F0.3 · **Requiere:** Windows

**Objetivo.** Tener el motor local (llama.cpp con API tipo OpenAI en `127.0.0.1`) funcionando dentro de GatePilot, en Mac y en Windows.

**Tareas.**
- [ ] Copiar y adaptar `engine.py`, `engine_server.py`, `llm_server.py`, `llm.py`, `orchestrator.py` (ciclo de vida: arranca con la app, muere con ella).
- [ ] **No** depender de `llama_cpp.server` (roto en la 0.3.4 de Windows; ver `docs/12`). Usar solo `llama_cpp.Llama`.
- [ ] Verificar con un modelo real en Mac (Metal) y en la PC con la RTX 3060 (CUDA).
- [ ] Prueba con el servidor falso (`fake_llm`) para el CI.
- [ ] Soporte de salida estructurada (JSON por esquema/gramática) en el servidor propio — lo necesitan F3.3 y F4.4.

**Entregables.** Módulo `gatepilot/engine/` con pruebas; `--selftest` que comprueba el motor sin GPU.

**Hecho cuando.** Una petición de chat al motor local responde en ambas plataformas y una petición con esquema JSON devuelve JSON válido.

### F1.3 — Modelos de datos del análisis

**Tamaño:** M · **Área:** arquitectura · **Depende de:** F0.1, F1.1 · **Requiere:** —

**Objetivo.** Definir, sin IA, el «idioma común» de la aduana: qué es un hallazgo, una decisión, una política y una propuesta de mejora.

**Tareas.**
- [ ] Definir `Finding`, `Span`, `Decision`, `Policy`, `RewriteProposal`, `AnalysisResult` (ver `docs/01-arquitectura.md` y `docs/03`).
- [ ] Exportar JSON Schema versionado (lo usarán las gramáticas del motor local y las pruebas).
- [ ] Reglas de fusión de hallazgos solapados (sin IA).
- [ ] Pruebas de serialización y de compatibilidad entre versiones.

**Entregables.** Paquete `gatepilot/core/` + `schemas/*.json`.

**Hecho cuando.** Los esquemas están versionados y cualquier módulo posterior los importa en vez de inventar estructuras.

### F1.4 — Adaptador de Gemini y servidor Gemini falso

**Tamaño:** M · **Área:** proveedores · **Depende de:** F1.1, F0.4 · **Requiere:** —

**Objetivo.** Poder hablar con Gemini a través de una interfaz de proveedor intercambiable, y probarlo sin red.

**Tareas.**
- [ ] Interfaz `Provider` (generar, flujo/streaming, listar modelos, perfil de datos del proveedor).
- [ ] Implementación para la API de Gemini con `httpx`: clave en el **llavero del sistema** (`keyring`), nunca en `.env`, logs ni URLs; cabecera `x-goog-api-key`.
- [ ] Manejo de errores: 429 con *backoff*, tiempos de espera, respuesta bloqueada por seguridad, cuota agotada.
- [ ] Servidor Gemini falso para las pruebas (como `fake_llm.py` en DATAPILOT), con canarios para comprobar qué recibe.
- [ ] El modelo no se fija en el código: se lista desde la API y se elige en la configuración.
- [ ] **Salida de imágenes:** soportar los modelos de generación de imágenes de Gemini (el dueño genera imágenes y logos con frecuencia). **Confirmado para la v1.0 (2026-11-18).** Verificar su disponibilidad y su cuota en el plan gratuito, que **no se confirmaron**; si no hay acceso, el soporte queda listo y la generación de imágenes espera al plan de pago.

**Entregables.** `gatepilot/providers/` + `tests/fake_gemini.py`.

**Hecho cuando.** Una conversación con streaming funciona contra el servidor falso y, con una clave real, contra Gemini; la clave no aparece en ningún log.

### F1.5 — Pipeline extremo a extremo con análisis simulado y UI mínima

**Tamaño:** M · **Área:** ui · **Depende de:** F1.2, F1.3, F1.4 · **Requiere:** —

**Objetivo.** El «esqueleto andante»: todo el camino conectado, con un analizador de mentira que no detecta nada.

**Tareas.**
- [ ] Orquestador del pipeline (etapas de `docs/03`), con la aduana como paso **obligatorio** (*fail-closed*: si falla, no se envía).
- [ ] API local (FastAPI) con token de sesión, validación de `Host`/`Origin` y CSP estricta, traída de DATAPILOT.
- [ ] Ventana nativa (pywebview) con: caja de prompt, vista «esto es lo que se enviará», botón enviar, respuesta.
- [ ] Registro de eventos reproducible (si se recarga, no se pierde la conversación).

**Entregables.** `gatepilot/web/` y `gatepilot/pipeline.py`; prueba de punta a punta con los dos servidores falsos.

**Hecho cuando.** Un prompt escrito en la ventana llega al servidor Gemini falso solo después de pasar por la aduana simulada, y la prueba de punta a punta pasa en el CI.

### F1.6 — Empaquetado de humo (Windows y Mac)

**Tamaño:** M · **Área:** empaquetado · **Depende de:** F1.5 · **Requiere:** Windows

**Objetivo.** Descubrir cuanto antes los problemas de distribución (Python embebido, DLL de CUDA, SmartScreen, Smart App Control) con una app que todavía casi no hace nada.

**Tareas.**
- [ ] Adaptar `packaging/` de DATAPILOT: `.exe` + Python embebido + instalador, y `.app` + `.dmg`.
- [ ] Autodiagnóstico (`--selftest`) que corta el build si algo falta.
- [ ] Construir el `.exe` en la PC con Windows (o por Actions manual) y abrirlo.
- [ ] Anotar cada problema nuevo en `docs/12` y `docs/13`.

**Entregables.** Instalador mínimo que abre la ventana de F1.5; `packaging/README.md` propio.

**Hecho cuando.** La ventana abre desde el instalador en la PC con Windows y desde el `.dmg` en el Mac.
