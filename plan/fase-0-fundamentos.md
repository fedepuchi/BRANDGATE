# Fase 0 — Fundamentos y decisiones

**Meta:** cerrar qué se va a construir, para quién y con qué límites, antes de escribir código.
**Release:** ninguna (solo documentación).
**Al terminar:** la visión, el alcance, la jurisdicción de partida y las métricas de éxito están acordados y escritos; se sabe qué dice el proveedor sobre los datos y qué puede afirmar la app en materia legal.
**Riesgo principal:** saltarse esta fase y descubrir en la Fase 5 que el módulo legal prometía más de lo que se puede sostener.

> Los documentos de `docs/` ya existen como **borrador**. Esta fase es la que los valida, los corrige y los vuelve definitivos.

## Pasos

### F0.1 — Validar visión, alcance y principios

**Tamaño:** S · **Área:** producto · **Depende de:** — · **Requiere:** —

**Objetivo.** Que el dueño del proyecto lea la visión y los no-objetivos, y los corrija hasta que reflejen lo que realmente quiere construir.

**Tareas.**
- [x] Leer `docs/00-vision.md` y `docs/02-requisitos.md` completos.
- [x] Decidir quién es el usuario inicial: el dueño primero, luego equipos.
- [x] Confirmar o corregir los principios y los no-objetivos: confirmados sin cambios.
- [x] Priorizar los requisitos (Must / Should / Could) y mover los que sobren a la Fase 7: RF-09 y RF-19 pasan a Must; toda la Fase 7 queda fuera de la v1.0.

**Entregables.** `docs/00-vision.md` y `docs/02-requisitos.md` con el estado «Validado» y la fecha.

**Hecho cuando.** No quedan frases con «¿?» ni requisitos sin prioridad, y la lista de no-objetivos está firmada por el dueño.

**Resultado (2026-11-17): hecho.** Validado por el dueño. Decisiones: usuario inicial = el dueño y luego equipos; plan gratuito de Gemini por ahora → perfil Estricto forzado y pruebas solo con datos sintéticos; perfil por defecto Equilibrado (rige con plan de pago); Fase 7 fuera de la v1.0; mejora de prompts apagada hasta el A/B de F4.7; con el modelo local caído, solo reglas + aviso + confirmación en cada envío; RF-09 y RF-19 pasan a imprescindibles. Detalle en `docs/00-vision.md` (sección «Decisiones de la validación»).

### F0.2 — Cerrar nombre, licencia y jurisdicción de partida

**Tamaño:** S · **Área:** producto · **Depende de:** F0.1 · **Requiere:** —

**Objetivo.** Dejar fijadas tres decisiones que condicionan todo lo demás: cómo se llama, bajo qué licencia vive y qué marco legal se implementa primero.

**Tareas.**
- [ ] Confirmar el nombre (hoy: **GatePilot**, provisional) y renombrar el repo si cambia.
- [ ] Decidir la licencia del código (hoy: ninguna → todos los derechos reservados, repo privado) y revisar que las dependencias previstas sean compatibles (ver `THIRD_PARTY_LICENSES.md` de DATAPILOT).
- [ ] Confirmar la jurisdicción de partida (propuesta: **Argentina — Ley 25.326** y **UE — RGPD**) y el orden de las demás.
- [ ] Decidir el idioma de la interfaz (propuesta: español rioplatense primero, inglés después).

**Entregables.** Sección «Decisiones tomadas» en `docs/13-riesgos-y-decisiones-abiertas.md` actualizada.

**Hecho cuando.** Las cuatro decisiones están escritas con su fecha y no aparecen más como «abiertas».

### F0.3 — Decidir cómo se reutiliza DATAPILOT

**Tamaño:** S · **Área:** arquitectura · **Depende de:** F0.1 · **Requiere:** —

**Objetivo.** Elegir entre copiar módulos de DATAPILOT al repo nuevo o extraer una librería compartida, y fijar la lista de lo que se trae.

**Tareas.**
- [ ] Revisar `docs/12-reutilizacion-de-datapilot.md` contra el código actual de DATAPILOT (el repo sigue cambiando).
- [ ] Confirmar la decisión del ADR 0003 (propuesta: copiar ahora, extraer una librería cuando haya dos consumidores estables).
- [ ] Marcar los módulos que **no** se traen (agente, intérprete, filtro de código).

**Entregables.** ADR 0003 con estado «Aceptado» y la tabla de reutilización cerrada.

**Hecho cuando.** Para cada módulo de DATAPILOT hay una decisión escrita: copiar, adaptar, inspirarse o descartar.

### F0.4 — Verificar las condiciones del proveedor (Gemini)

**Tamaño:** M · **Área:** proveedores · **Depende de:** — · **Requiere:** —

**Objetivo.** Saber, con la fuente oficial a la vista y con fecha, qué hace Google con los datos que recibe por la API, según el plan (gratuito o de pago) y la región.

**Tareas.**
- [ ] Leer los *Gemini API Additional Terms of Service* vigentes y la página de precios; guardar la fecha de consulta y el enlace.
- [ ] Completar la tabla de `docs/07-proveedores-api.md`: uso de los datos para mejorar productos, revisión humana, retención, región, diferencia gratuito/pago.
- [ ] Decidir si se parte de la API de Gemini (clave de AI Studio) o de Vertex AI (Google Cloud), y qué se recomienda al usuario.
- [ ] Decidir cómo sabe la app en qué plan está el usuario (la API no lo informa de forma fiable → declaración del usuario en la configuración).
- [ ] Decidir **cuándo pasar a un plan de pago**: hoy el dueño usa el gratuito (F0.1), así que hasta entonces el perfil es Estricto y las pruebas con la API real usan solo datos sintéticos.

**Entregables.** `docs/07-proveedores-api.md` con la tabla verificada y firmada con fecha; recomendación de plan.

**Hecho cuando.** Cada afirmación sobre datos del proveedor tiene fuente y fecha, y queda claro qué perfil de política se fuerza con el plan gratuito.

### F0.5 — Definir las métricas de éxito y el presupuesto de latencia

**Tamaño:** S · **Área:** evaluación · **Depende de:** F0.1 · **Requiere:** —

**Objetivo.** Convertir «que detecte bien» y «que no moleste» en números que se puedan medir y que decidan si una fase está terminada.

**Tareas.**
- [ ] Fijar umbrales de recall y precisión por categoría (los de `docs/11-evaluacion.md` son provisionales).
- [ ] Fijar el presupuesto de latencia en los dos equipos de referencia (Mac Apple Silicon y PC con RTX 3060).
- [ ] Fijar el criterio para activar la mejora de prompts por defecto (resultado del A/B de F4.7).

**Entregables.** Tabla de umbrales definitiva en `docs/11-evaluacion.md`.

**Hecho cuando.** Cada paso de las Fases 2 a 4 que tiene un criterio numérico lo toma de esa tabla.

### F0.6 — Consultar a un abogado sobre el alcance legal de la app

**Tamaño:** M · **Área:** legal · **Depende de:** F0.2 · **Requiere:** abogado

**Objetivo.** Saber qué puede afirmar y qué no puede afirmar la aplicación en materia legal, antes de construir el módulo de la Fase 5.

**Tareas.**
- [ ] Preparar la consulta con las preguntas de `docs/06-legal-y-cumplimiento.md` (sección «Preguntas para el abogado»).
- [ ] Consultar con un profesional de protección de datos de la jurisdicción de partida.
- [ ] Registrar las respuestas y los límites (qué textos de aviso se pueden mostrar, qué no).

**Entregables.** Resumen de la consulta en `docs/06-legal-y-cumplimiento.md` (sin datos confidenciales) y lista de afirmaciones prohibidas para la app.

**Hecho cuando.** Existe una lista escrita de lo que la app puede decir, validada por un profesional.

### F0.7 — Definir los casos de uso de marketing

**Tamaño:** S · **Área:** producto · **Depende de:** F0.1 · **Requiere:** —

**Objetivo.** Convertir «GatePilot se especializa en marketing» en una lista concreta de tareas, datos y errores típicos que sirva de base para el corpus, las plantillas y las reglas legales.

**Tareas.**
- [ ] Listar 15–20 pedidos reales de marketing que el dueño hace a una IA (como equipo de marketing de una empresa y como freelancer o community manager), reescritos con datos ficticios.
- [ ] Clasificarlos por tarea (copy de anuncios, correo, redes, SEO, métricas, briefs, informes…) y por canal (Meta, Google, correo, web, WhatsApp…).
- [ ] Anotar qué datos manejan (listas de contactos, CRM, métricas, lanzamientos no públicos, datos de clientes) y qué errores de prompt se repiten.
- [ ] Decidir idiomas y variantes (¿solo español rioplatense?) y mercados (¿solo Argentina?).
- [ ] Confirmar o corregir el borrador de `docs/14-especializacion-marketing.md` (tareas, datos críticos, errores de prompt, temas legales).

**Entregables.** `docs/14-especializacion-marketing.md` validado y `docs/casos-de-uso-marketing.md` con los casos ficticios.

**Hecho cuando.** Hay al menos 15 casos de uso ficticios etiquetados, y las listas de tareas, datos críticos y temas legales de `docs/14` fueron confirmadas por el dueño.
