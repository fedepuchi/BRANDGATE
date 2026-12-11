# BrandGate (repo GatePilot) — guía para sesiones de Claude Code

**Nombre del producto:** BrandGate (2026-12-02). El repositorio de GitHub es `fedepuchi/BRANDGATE` (antes GATEPILOT; GitHub redirige el nombre viejo); el paquete `gatepilot/` y las variables `GATEPILOT_*` conservan el nombre interno. Apps instalables: `packaging/README.md`.

**Qué es:** aduana local entre las personas y las IA en la nube (Gemini primero). Un modelo local revisa cada prompt antes de enviarlo: protege datos sensibles, mejora el prompt y avisa de temas legales. Misma filosofía que DATAPILOT (`fedepuchi/DATAPILOT`, privado), problema distinto. **Especializado en marketing** (ver `docs/14`).

**Estado (2026-11-25):** el usuario pidió empezar el código hasta tener un **piloto visual**; ya está fusionado en `main` (PR #52; paquete `gatepilot/`; PR #54: IA local que reescribe en inglés los pedidos de imagen; la rama `feat/brandgate-instaladores` suma nombre BrandGate, acceso por wifi y apps `.dmg`/`.exe`, 210 pruebas; interfaz con el lenguaje visual de DATAPILOT). Ver `docs/piloto.md` para lo que hace, lo que cubre del plan y sus límites. Ejecutar: `.venv/bin/python -m gatepilot`; probar: `.venv/bin/python -m pytest`. **Ningún paso del plan se da por cerrado con el piloto.** Las imágenes del modo demostración son dibujos locales en SVG, nunca «generadas por IA».

## Dónde está todo

- `plan/00-indice.md` — el plan: 8 fases, 51 pasos (`F<fase>.<paso>`).
- `plan/fase-N-*.md` — cada paso con objetivo, tareas, entregables y «hecho cuando». **Es la fuente de verdad;** los issues de GitHub se generan a partir de estos archivos.
- `docs/` — diseño. `docs/adr/` — decisiones.
- `ROADMAP.md` — versiones.

## Reglas del proyecto

- **Idioma:** español. En los documentos, español neutro. **El dueño está en Panamá**: no asumir Argentina ni español rioplatense. La interfaz y los prompts de GatePilot van en **español neutro (tuteo) e inglés**.
- **Las reglas deciden, la IA aconseja** (ADR 0001). Nada en el diseño debe permitir que la salida de un modelo relaje una decisión de las reglas.
- **Cerrado ante el fallo** (ADR 0005). Nunca agregar un camino de envío que no pase por la aduana.
- **Nunca datos reales** en el repo, ni en pruebas, ni en ejemplos. Solo datos sintéticos y canarios.
- **No es asesoramiento legal.** No escribir afirmaciones legales en la interfaz fuera de la lista aprobada (F5.4/F5.5). Las referencias normativas de `docs/06` están sin validar.
- **Secretos:** claves de API en el llavero del sistema; nunca en `.env`, logs, auditoría ni repo.
- **Repo privado:** no sugerir hacerlo público ni poner tokens en instaladores o workflows.
- **Cuotas de GitHub Actions:** repo privado con 2000 min/mes (macOS ×10, Windows ×2); CI en Linux por defecto.
- **Medir antes de afirmar:** una pasada no es una tasa; ver `docs/11-evaluacion.md`.

## Decisiones validadas por el dueño (F0.1, 2026-11-17)

- Usuario inicial: el dueño; luego profesionales y equipos (no se construye modo equipo en la v1.0).
- **El dueño usa hoy el plan gratuito de Gemini** → perfil efectivo **Estricto**; las pruebas con la API real, **solo con datos sintéticos**. El perfil por defecto es **Equilibrado** y rige con un plan de pago.
- Toda la Fase 7 (proxy, otros proveedores, navegador, modo equipo, modelo propio, imágenes) queda **fuera de la v1.0**; las imágenes se bloquean.
- Mejora de prompts **apagada por defecto** hasta que el A/B de F4.7 la justifique.
- Modelo local caído: **solo reglas + aviso + confirmación explícita en cada envío**.
- Prioridad M (imprescindible) además de lo ya marcado: preguntas de aclaración (RF-09) e historial local (RF-19).
- Los 10 principios y los 7 no-objetivos de `docs/00-vision.md` están confirmados.
- **Mercado: Panamá** (corrige una suposición inicial errónea de Argentina). Normas de referencia, aún sin validar por un abogado: Ley 81 de 2019 (datos personales, autoridad ANTAI) y Ley 45 de 2007 (publicidad, ACODECO). Datos de formato local: cédula de identidad personal, RUC con dígito verificador, cuentas bancarias, teléfonos +507. UE y otros países, fuera por ahora.
- **Idiomas:** interfaz y prompts en español neutro (tuteo) e inglés.
- **Licencia:** todos los derechos reservados (sin archivo de licencia).
- **Propósito esencial (palabras del dueño):** «que la IA local revise antes de enviar el prompt a la API para que no haya datos personales». Con el plan gratuito de Gemini (el que se usa ahora; el de pago, «en el futuro») el perfil es Estricto.
- **Tareas más frecuentes:** imágenes, textos y logos y colores de marca; uso **general**, no atado a una plataforma. La v1.0 recibe y muestra imágenes generadas (confirmado el 2026-11-18); las imágenes de entrada se bloquean.
- Estado de F0 (2026-11-18): F0.1 a F0.5 y F0.7 cerradas (los 20 casos de `docs/casos-de-uso-marketing.md` están confirmados). Solo queda F0.6 (abogado): consulta preparada, falta un profesional.

## Especialización en marketing (decidida el 2026-11-17)

- **GatePilot es solo para marketing**: no prometer ni diseñar cobertura de otros rubros. El núcleo técnico es el mismo; cambian los contenidos (prompt base, brief, plantillas, errores de prompt, datos críticos, temas legales). Detalle en `docs/14-especializacion-marketing.md`.
- Usuarios: equipo de marketing de una empresa y freelancer o community manager. Agencias y e-commerce, fuera por ahora.
- «Prompt inicial» = **prompt base interno** (analizador y reescritor) + **brief de arranque** opcional. Pendiente: instrucción de sistema hacia Gemini (F4.6).
- Una **base de contactos** (CSV/Excel/tabla con correos y teléfonos) nunca se envía cruda.
- Nunca inventar cifras, testimonios ni estadísticas al reescribir un prompt.

## Flujo de trabajo

1. Elegir un paso (`F<n>.<m>`) cuyas dependencias estén cerradas.
2. Rama `paso/F1.1-nombre-corto`; commits en español; un PR por paso que cierra su issue.
3. Cumplir el «Hecho cuando» del paso; si cambia una decisión, actualizar el ADR o `docs/13`.
4. Si se edita un paso en `plan/`, actualizar también su issue.

## Equipos del usuario

Desarrolla en Mac con Apple Silicon (Metal). El `.exe` se prueba en una PC con Windows y RTX 3060. Un problema que solo aparece en Windows hay que reproducirlo antes de arreglarlo.
