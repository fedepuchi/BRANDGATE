# GatePilot — guía para sesiones de Claude Code

**Qué es:** aduana local entre las personas y las IA en la nube (Gemini primero). Un modelo local revisa cada prompt antes de enviarlo: protege datos sensibles, mejora el prompt y avisa de temas legales. Misma filosofía que DATAPILOT (`fedepuchi/DATAPILOT`, privado), problema distinto.

**Estado:** planificación. **No hay código.** No empezar a programar sin que el usuario lo pida: primero se cierra la Fase 0.

## Dónde está todo

- `plan/00-indice.md` — el plan: 8 fases, 50 pasos (`F<fase>.<paso>`).
- `plan/fase-N-*.md` — cada paso con objetivo, tareas, entregables y «hecho cuando». **Es la fuente de verdad;** los issues de GitHub se generan a partir de estos archivos.
- `docs/` — diseño. `docs/adr/` — decisiones.
- `ROADMAP.md` — versiones.

## Reglas del proyecto

- **Idioma:** español. En los documentos, español neutro. Los textos de la interfaz de la app, en español rioplatense (voseo: «Revisá», «Confirmá»).
- **Las reglas deciden, la IA aconseja** (ADR 0001). Nada en el diseño debe permitir que la salida de un modelo relaje una decisión de las reglas.
- **Cerrado ante el fallo** (ADR 0005). Nunca agregar un camino de envío que no pase por la aduana.
- **Nunca datos reales** en el repo, ni en pruebas, ni en ejemplos. Solo datos sintéticos y canarios.
- **No es asesoramiento legal.** No escribir afirmaciones legales en la interfaz fuera de la lista aprobada (F5.4/F5.5). Las referencias normativas de `docs/06` están sin validar.
- **Secretos:** claves de API en el llavero del sistema; nunca en `.env`, logs, auditoría ni repo.
- **Repo privado:** no sugerir hacerlo público ni poner tokens en instaladores o workflows.
- **Cuotas de GitHub Actions:** repo privado con 2000 min/mes (macOS ×10, Windows ×2); CI en Linux por defecto.
- **Medir antes de afirmar:** una pasada no es una tasa; ver `docs/11-evaluacion.md`.

## Flujo de trabajo

1. Elegir un paso (`F<n>.<m>`) cuyas dependencias estén cerradas.
2. Rama `paso/F1.1-nombre-corto`; commits en español; un PR por paso que cierra su issue.
3. Cumplir el «Hecho cuando» del paso; si cambia una decisión, actualizar el ADR o `docs/13`.
4. Si se edita un paso en `plan/`, actualizar también su issue.

## Equipos del usuario

Desarrolla en Mac con Apple Silicon (Metal). El `.exe` se prueba en una PC con Windows y RTX 3060. Un problema que solo aparece en Windows hay que reproducirlo antes de arreglarlo.
