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
- [x] Confirmar el nombre: **GatePilot** (una búsqueda rápida no encontró ningún producto con ese nombre; no es una búsqueda de marcas registradas).
- [x] Decidir la licencia del código: **todos los derechos reservados** (sin archivo de licencia); el contrato de uso se redacta antes de distribuir (F5.5). La compatibilidad de las licencias de las dependencias se revisa al incorporarlas (ver `THIRD_PARTY_LICENSES.md` de DATAPILOT).
- [x] Confirmar la jurisdicción de partida: **Panamá** (Ley 81 de 2019); otros mercados, fuera por ahora.
- [x] Decidir el idioma: interfaz y prompts en **español neutro e inglés**.

**Entregables.** Sección «Decisiones tomadas» en `docs/13-riesgos-y-decisiones-abiertas.md` actualizada.

**Hecho cuando.** Las cuatro decisiones están escritas con su fecha y no aparecen más como «abiertas».

**Resultado (2026-11-18): hecho.** Nombre: GatePilot. Licencia: todos los derechos reservados. Jurisdicción de partida: **Panamá** (corrige la suposición inicial de Argentina). Idiomas: interfaz y prompts en español neutro e inglés. Registrado en `docs/13`.

### F0.3 — Decidir cómo se reutiliza DATAPILOT

**Tamaño:** S · **Área:** arquitectura · **Depende de:** F0.1 · **Requiere:** —

**Objetivo.** Elegir entre copiar módulos de DATAPILOT al repo nuevo o extraer una librería compartida, y fijar la lista de lo que se trae.

**Tareas.**
- [x] Revisado `docs/12-reutilizacion-de-datapilot.md` contra DATAPILOT en el commit `527fb06` (2026-10-31, v0.3.0): todos los módulos listados existen.
- [x] ADR 0003 aceptado: copiar ahora y extraer una librería cuando haya dos consumidores estables.
- [x] Módulos que no se traen: agente, intérprete y filtro de código.

**Entregables.** ADR 0003 con estado «Aceptado» y la tabla de reutilización cerrada.

**Hecho cuando.** Para cada módulo de DATAPILOT hay una decisión escrita: copiar, adaptar, inspirarse o descartar.

**Resultado (2026-11-18): hecho.** ADR 0003 aceptado y tabla de `docs/12` cerrada, con el inventario de módulos y su tamaño.

### F0.4 — Verificar las condiciones del proveedor (Gemini)

**Tamaño:** M · **Área:** proveedores · **Depende de:** — · **Requiere:** —

**Objetivo.** Saber, con la fuente oficial a la vista y con fecha, qué hace Google con los datos que recibe por la API, según el plan (gratuito o de pago) y la región.

**Tareas.**
- [x] Leídos los *Gemini API Additional Terms of Service* (versión efectiva 23-mar-2026), la política de registros, los precios (leídos solo en parte) y la gobernanza de datos de Vertex AI, el 2026-11-18.
- [x] Tabla de `docs/07-proveedores-api.md` completada: uso de los datos, revisión humana, retención, registros, diferencia gratuito/pago.
- [x] Se parte de la **API de Gemini** (clave de AI Studio); Vertex AI queda para la Fase 7 (F7.2).
- [x] La app sabe el plan porque **lo declara el usuario** en la configuración (la API no lo informa de forma fiable).
- [x] **Plan de pago:** «en el futuro», sin fecha. Hasta entonces: plan gratuito, perfil Estricto y datos sintéticos.

**Entregables.** `docs/07-proveedores-api.md` con la tabla verificada y firmada con fecha; recomendación de plan.

**Hecho cuando.** Cada afirmación sobre datos del proveedor tiene fuente y fecha, y queda claro qué perfil de política se fuerza con el plan gratuito.

**Resultado (2026-11-18): hecho.** Tabla verificada en `docs/07`. Plan gratuito ahora (perfil Estricto: ningún dato personal sale); plan de pago en el futuro. Con un plan de pago hay que configurar la retención mínima de registros y no compartir datasets.

### F0.5 — Definir las métricas de éxito y el presupuesto de latencia

**Tamaño:** S · **Área:** evaluación · **Depende de:** F0.1 · **Requiere:** —

**Objetivo.** Convertir «que detecte bien» y «que no moleste» en números que se puedan medir y que decidan si una fase está terminada.

**Tareas.**
- [x] Umbrales de recall y precisión fijados el 2026-11-18, sin cambios respecto de los provisionales (`docs/11-evaluacion.md`).
- [x] Presupuesto de latencia fijado: reglas < 0,5 s; análisis completo < 8 s (RTX 3060) y < 15 s (Mac de 16 GB).
- [x] Criterio para activar la mejora de prompts por defecto: en el A/B ciego, gana en al menos el 60 % de los casos, pierde en no más del 15 % y no aumenta los tokens en más del 25 %.

**Entregables.** Tabla de umbrales definitiva en `docs/11-evaluacion.md`.

**Hecho cuando.** Cada paso de las Fases 2 a 4 que tiene un criterio numérico lo toma de esa tabla.

**Resultado (2026-11-18): hecho.** Tabla fijada en `docs/11`. Tres umbrales (acuerdo del detector de prompts, precisión y recall legales) los propuse yo y están marcados «propuesto»: se confirman al llegar a F4.2 y F5.2.

### F0.6 — Consultar a un abogado sobre el alcance legal de la app

**Tamaño:** M · **Área:** legal · **Depende de:** F0.2 · **Requiere:** abogado

**Objetivo.** Saber qué puede afirmar y qué no puede afirmar la aplicación en materia legal, antes de construir el módulo de la Fase 5.

**Tareas.**
- [x] Consulta preparada: [`docs/consulta-legal-panama.md`](../docs/consulta-legal-panama.md), con el contexto del proyecto, los términos de Google, las normas identificadas y 15 preguntas.
- [ ] Consultar con un profesional de protección de datos de la jurisdicción de partida.
- [ ] Registrar las respuestas y los límites (qué textos de aviso se pueden mostrar, qué no).

**Entregables.** Resumen de la consulta en `docs/06-legal-y-cumplimiento.md` (sin datos confidenciales) y lista de afirmaciones prohibidas para la app.

**Hecho cuando.** Existe una lista escrita de lo que la app puede decir, validada por un profesional.

**Estado (2026-11-18): preparada, esperando a un profesional.** El documento está listo para enviar; la respuesta solo la puede dar un abogado panameño de protección de datos y publicidad. No bloquea las Fases 1 a 4; sí bloquea F5.1 y F5.5.

### F0.7 — Definir los casos de uso de marketing

**Tamaño:** S · **Área:** producto · **Depende de:** F0.1 · **Requiere:** —

**Objetivo.** Convertir «GatePilot se especializa en marketing» en una lista concreta de tareas, datos y errores típicos que sirva de base para el corpus, las plantillas y las reglas legales.

**Tareas.**
- [x] 20 casos de uso ficticios redactados (`docs/casos-de-uso-marketing.md`) a partir de las tareas que indicó el dueño: **imágenes, textos y logos y colores de marca**.
- [x] Clasificados por tarea (imágenes, textos, identidad de marca). Canal: el uso es **general, no atado a una plataforma** (decisión del dueño).
- [x] Datos y errores de prompt anotados en cada caso y en `docs/14`.
- [x] Idiomas y mercados: decididos en F0.2 (español neutro e inglés; solo Panamá).
- [x] Los 20 casos, que cubren las tareas, los datos críticos, los errores de prompt y los temas legales de `docs/14-especializacion-marketing.md`, fueron confirmados por el dueño el 2026-11-18.

**Entregables.** `docs/14-especializacion-marketing.md` validado y `docs/casos-de-uso-marketing.md` con los casos ficticios.

**Hecho cuando.** Hay al menos 15 casos de uso ficticios etiquetados, y las listas de tareas, datos críticos y temas legales de `docs/14` fueron confirmadas por el dueño.

**Resultado (2026-11-18): hecho.** El dueño confirmó los 20 casos. Lo que `docs/14` lista y los casos no cubren (segmentación, guiones, SEO) se revisa al construir F4 y F5. Quedaron sin responder dos preguntas (imágenes de entrada y herramienta de imágenes): rigen los valores por defecto (imágenes de entrada bloqueadas; solo Gemini). Confirmado aparte el 2026-11-18: la v1.0 recibe y muestra imágenes generadas (RF-34).
