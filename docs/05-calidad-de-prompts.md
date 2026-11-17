# Calidad y mejora de prompts

> **Estado:** borrador · 2026-11-17 · el catálogo se cierra en [F4.1](../plan/fase-4-mejora-de-prompts.md#f41--catálogo-de-problemas-de-prompt)

## Qué es un «error de prompt» aquí

Un problema que, con alta probabilidad, hará que la respuesta sea peor de lo necesario, o que obligue a una segunda vuelta. **No** es un asunto de estilo: los modelos actuales entienden prompts imperfectos. El valor está en lo que *falta* (contexto, formato, criterio de éxito), no en cómo suena.

## Catálogo

| Problema | Señal observable | Ejemplo | Acción |
|---|---|---|---|
| **Sin tarea clara** | No hay verbo de pedido; solo un texto pegado | «Acá va el informe: …» | Preguntar qué hacer con él |
| **Referencia sin antecedente** | «esto», «lo de antes», «el archivo» sin que exista | «Mejorá lo de antes» | Preguntar a qué se refiere |
| **Falta de contexto** | El pedido depende de un dato que no está | «¿Conviene esta oferta?» sin la oferta | Preguntar el dato |
| **Sin formato de salida** | Pide algo extenso o estructurado sin decir cómo | «Compará estas opciones» | Sugerir (tabla, lista, longitud) |
| **Tareas múltiples mezcladas** | Varios pedidos en una frase | «Resumilo, traducilo y buscá errores» | Proponer separarlos u ordenarlos |
| **Instrucciones contradictorias** | Pedidos que se excluyen | «En una línea, con todos los detalles» | Señalar y preguntar la prioridad |
| **Sin criterio de éxito** | No dice cómo saber si salió bien | «Hacelo mejor» | Sugerir un criterio |
| **Audiencia o tono sin definir** | Texto para terceros sin decir para quién | «Redactá un mail al cliente» | Preguntar destinatario y tono |
| **Idioma mezclado o ambiguo** | Mezcla sin indicar el idioma de salida | Pregunta en español, texto en inglés | Preguntar el idioma de salida |
| **Pide inventar** | Solicita datos que el modelo no puede conocer | «Dame el precio actual de X» | Avisar del riesgo de invención |
| **Datos insuficientes** | Pide un análisis sobre pocos o ningún dato | «Analizá las ventas» sin datos | Preguntar o avisar |
| **Demasiado largo o repetitivo** | Instrucciones duplicadas | Párrafos que dicen lo mismo | Ofrecer condensar |

El catálogo se completa y se valida con ejemplos en F4.1.

## Especialización en marketing

El catálogo se especializa en marketing: la falta de **objetivo o KPI, audiencia, canal y formato, tono de marca, propuesta de valor, llamado a la acción y restricciones**, y los pedidos que invitan a **inventar cifras, testimonios o estadísticas**. La tabla completa está en [14-especializacion-marketing.md](14-especializacion-marketing.md#errores-típicos-de-los-prompts-de-marketing); en la práctica sustituye a las filas genéricas de arriba (que siguen valiendo como base). El prompt base interno, el brief de arranque y las plantillas se describen en [la sección «Prompt inicial»](14-especializacion-marketing.md#prompt-inicial-de-marketing).

## Cómo se actúa

| Modo | Qué hace | Cuándo |
|---|---|---|
| **Avisar** | Señala el problema y explica por qué | Cuando el usuario puede resolverlo solo |
| **Preguntar** | Hasta 3 preguntas cortas; las respuestas del usuario se incorporan al prompt | Cuando falta información que solo el usuario tiene |
| **Corregir** | Propone cambios mínimos (claridad, orden) | Prompts casi buenos |
| **Estructurar** | Propone una versión con rol, contexto, tarea, formato y restricciones | Prompts largos o complejos |

## Reglas de la reescritura

1. **Preservar la intención.** Si hay duda sobre el sentido, se pregunta; no se adivina.
2. **No inventar.** Ni datos, ni cifras, ni nombres, ni suposiciones. Lo que falta se marca o se pregunta.
3. **Mínimo cambio necesario.** Un prompt breve y claro no se «enriquece»: se deja.
4. **Mismo idioma y tono que el usuario**, salvo que pida otra cosa.
5. **Explicar cada cambio** con una frase.
6. **Trabajar sobre el texto seudonimizado.** La propuesta conserva los marcadores.
7. **El usuario decide.** Nada se reemplaza sin su aprobación (aceptar todo, aceptar por cambio, descartar).
8. **Verificar antes de mostrar.** La propuesta pasa por el verificador de fidelidad.

## Verificador de fidelidad

Controles automáticos entre el prompt original saneado y la propuesta:

| Control | Qué comprueba |
|---|---|
| Marcadores | Todos están, ninguno inventado |
| Cifras y fechas | Se conservan |
| Nombres propios y términos técnicos | Se conservan |
| Negaciones y restricciones | «no», «sin», «solo», «máximo», «al menos» siguen presentes con el mismo alcance |
| Longitud | No supera N veces el original (salvo en Estructurar) |
| Datos nuevos | No aparecen números, nombres o URL que no estaban |
| Semántico (señal) | El modelo local responde si piden lo mismo; se usa como señal, no como veredicto |

Si falla un control, se descarta la propuesta y se muestra el original con el motivo.

## Evaluación: ¿mejora de verdad?

La reescritura no se activa por defecto hasta que [F4.7](../plan/fase-4-mejora-de-prompts.md#f47--evaluación-ab-la-mejora-mejora) la justifique:

- 50 prompts no sensibles con problemas variados.
- Respuesta de Gemini al original y a la versión mejorada, a ciegas.
- Modelo juez + revisión humana de una muestra + costo en tokens.
- Decisión por tipo de problema: activar, dejar opcional o descartar.

**Riesgos conocidos:** un modelo local pequeño puede degradar un buen prompt o cambiar su sentido; el verificador y la aprobación existen por eso. Y puede que la mejora ayude en algunos problemas (falta de formato) y no en otros (estilo): la medición lo dirá.

## Plantillas por tipo de tarea

Copy de anuncios · correo y newsletter · redes sociales y calendario editorial · SEO y contenido · brief de campaña · análisis de métricas e informes · segmentación y buyer personas · guiones · respuestas a clientes y reseñas · landing pages. Cada plantilla lista los campos que casi siempre faltan y se completa con el brief de arranque. Se inspiran en las recetas de DATAPILOT (`recipes.py`). Ver [F4.6](../plan/fase-4-mejora-de-prompts.md#f46--prompt-base-brief-y-plantillas-de-marketing).
