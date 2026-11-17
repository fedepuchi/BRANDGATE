# Fase 4 — Calidad y mejora de prompts

**Meta:** detectar los errores de un prompt, explicarlos y proponer una versión mejor **sin cambiar lo que el usuario quiso decir**.
**Release:** v0.2 «IA local» (cierre).
**Al terminar:** la aduana señala qué le falta o le sobra a un prompt, pregunta lo esencial en vez de inventarlo, propone una reescritura con diff y comprueba automáticamente que no perdió ni agregó nada importante. Hay una medición que dice si la reescritura mejora de verdad las respuestas de Gemini.
**Principio:** mejorar un prompt no es hacerlo más largo. El valor está en lo que falta (contexto, formato, criterio de éxito), no en el estilo.
**Riesgo principal:** que un modelo local pequeño «mejore» un prompt cambiándole el sentido. Por eso la reescritura **siempre** pasa por verificación de fidelidad y por aprobación del usuario, y no se activa por defecto hasta que F4.7 lo justifique.

## Pasos

### F4.1 — Catálogo de problemas de prompt

**Tamaño:** M · **Área:** calidad-prompts · **Depende de:** F0.1 · **Requiere:** —

**Objetivo.** Definir con ejemplos qué se considera un «error de prompt» y qué acción corresponde a cada uno.

**Tareas.**
- [ ] Completar y validar el catálogo de `docs/05-calidad-de-prompts.md` (ambigüedad, falta de contexto, falta de formato de salida, tareas múltiples, instrucciones contradictorias, sin criterio de éxito, audiencia o tono sin definir, idioma mezclado, pedido imposible o que invita a inventar, datos insuficientes).
- [ ] Para cada problema: señal observable, ejemplo malo, ejemplo corregido, acción (avisar, preguntar o reescribir).
- [ ] Escribir 60 prompts de ejemplo etiquetados (30 con problemas, 30 buenos) para evaluar el detector.

**Entregables.** Catálogo cerrado y `eval/prompts/*.jsonl`.

**Hecho cuando.** Cada problema del catálogo tiene al menos 3 ejemplos etiquetados y una acción asignada.

### F4.2 — Detector de problemas de prompt

**Tamaño:** L · **Área:** calidad-prompts · **Depende de:** F4.1, F3.3 · **Requiere:** —

**Objetivo.** Señalar los problemas del catálogo con una explicación breve, sin avisar por avisar.

**Tareas.**
- [ ] Heurísticas rápidas (longitud, ausencia de verbo de tarea, referencias sin antecedente como «esto», «lo de antes»).
- [ ] Análisis con el LLM local con salida estructurada (problema, fragmento, explicación, gravedad).
- [ ] Solo se muestran las señales con valor: umbral de gravedad configurable y máximo de avisos por prompt.
- [ ] Evaluación contra los 60 prompts de F4.1 (acuerdo con las etiquetas humanas).

**Entregables.** `gatepilot/analyzers/prompt_quality.py`.

**Hecho cuando.** El acuerdo con las etiquetas supera el umbral de `docs/11` y un prompt bueno no genera avisos.

### F4.3 — Preguntas de aclaración

**Tamaño:** S · **Área:** calidad-prompts · **Depende de:** F4.2 · **Requiere:** —

**Objetivo.** Cuando falta algo esencial, preguntar al usuario en lugar de que la aduana (o Gemini) lo invente.

**Tareas.**
- [ ] Generar como máximo 3 preguntas cortas y concretas, con opciones cuando se pueda.
- [ ] Incorporar las respuestas al prompt como texto del usuario (no como suposición de la IA).
- [ ] Permitir «enviar igual» sin responder.

**Entregables.** Flujo de aclaración en el pipeline y en la interfaz.

**Hecho cuando.** Para un prompt ambiguo de prueba, las preguntas son pertinentes y la respuesta del usuario queda reflejada en el prompt final.

### F4.4 — Reescritor con preservación de intención

**Tamaño:** L · **Área:** calidad-prompts · **Depende de:** F4.2, F2.2 · **Requiere:** —

**Objetivo.** Proponer una versión mejorada del prompt con una lista explícita de cambios.

**Tareas.**
- [ ] Tres modos: **Corregir** (cambios mínimos), **Estructurar** (rol, contexto, tarea, formato, restricciones) y **Solo preguntar**.
- [ ] El reescritor trabaja sobre el texto **ya seudonimizado** (con marcadores), de modo que su salida nunca contiene valores sensibles.
- [ ] Mantener el idioma y el tono del usuario; no agregar hechos, cifras, nombres ni suposiciones.
- [ ] Devolver la propuesta con diff y con la razón de cada cambio.
- [ ] Re-escaneo de la propuesta con los detectores deterministas antes de mostrarla.

**Entregables.** `gatepilot/rewrite/` + prompts versionados.

**Hecho cuando.** En el conjunto de prueba, ninguna propuesta contiene un valor sensible ni un hecho que no estuviera en el original.

### F4.5 — Verificador de fidelidad

**Tamaño:** M · **Área:** calidad-prompts · **Depende de:** F4.4 · **Requiere:** —

**Objetivo.** Comprobar de forma automática que la reescritura dice lo mismo que el original.

**Tareas.**
- [ ] Controles deterministas: se conservan los marcadores, los números, las fechas, los nombres propios, las negaciones y las restricciones («no», «solo», «máximo»).
- [ ] Control de longitud (no más de N veces el original salvo en modo Estructurar).
- [ ] Control semántico opcional con el LLM local («¿piden exactamente lo mismo?»), tratado como señal, no como veredicto.
- [ ] Si falla un control, se descarta la propuesta y se muestra el original con el motivo.

**Entregables.** `gatepilot/rewrite/fidelity.py` + pruebas con reescrituras «trampa».

**Hecho cuando.** Las reescrituras trampa (que cambian una negación, borran un número o agregan un dato) son rechazadas el 100 % de las veces.

### F4.6 — Biblioteca de plantillas por tipo de tarea

**Tamaño:** M · **Área:** calidad-prompts · **Depende de:** F4.4 · **Requiere:** —

**Objetivo.** Dar a la reescritura estructuras probadas según lo que el usuario quiere hacer.

**Tareas.**
- [ ] Clasificar el pedido: resumir, traducir, redactar, analizar datos, programar, extraer información, explicar, decidir entre opciones.
- [ ] Una plantilla por tipo (inspirada en `recipes.py` de DATAPILOT) con los campos que casi siempre faltan.
- [ ] Permitir plantillas propias del usuario.

**Entregables.** `templates/*.md` y selector de plantilla.

**Hecho cuando.** Cada tipo de tarea tiene su plantilla y la selección automática acierta en el conjunto de prueba.

### F4.7 — Evaluación A/B: ¿la mejora mejora?

**Tamaño:** L · **Área:** evaluación · **Depende de:** F4.4, F4.5, F1.4 · **Requiere:** —

**Objetivo.** Comprobar con datos si responder al prompt mejorado da mejores respuestas que responder al original, y decidir si la mejora se activa por defecto.

**Tareas.**
- [ ] 50 prompts **no sensibles** (sintéticos o públicos) con problemas variados.
- [ ] Para cada uno, la respuesta de Gemini al original y a la versión mejorada, sin que el evaluador sepa cuál es cuál.
- [ ] Evaluación con un modelo juez y con revisión humana de una muestra.
- [ ] Registrar costo en tokens (la mejora no debe encarecer sin beneficio).
- [ ] Decisión documentada: activar por defecto, dejar como opción o descartar por tipo de problema.

**Entregables.** Informe en `docs/evaluaciones/` y decisión en `docs/05`.

**Hecho cuando.** Existe un resultado medido (a favor o en contra) y la configuración por defecto sigue ese resultado, no la intuición.
