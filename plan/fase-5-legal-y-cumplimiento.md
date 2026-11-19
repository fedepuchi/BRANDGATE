# Fase 5 — Legal y cumplimiento

**Meta:** que la aduana avise de los riesgos legales más comunes al usar una IA en la nube y aplique las reglas de la jurisdicción elegida, sin prometer lo que no puede prometer.
**Release:** v0.3 «Legal».
**Al terminar:** hay «paquetes de reglas» por jurisdicción, un detector de temas legales, perfiles que dependen del plan del proveedor, avisos claros y un informe exportable. Los textos fueron revisados por un profesional.
**Principio:** la app **informa y reduce el riesgo**; no determina si algo es legal ni reemplaza a un abogado. Toda frase de la interfaz sobre temas legales sale de la lista aprobada en F0.6/F5.5.
**Riesgo principal:** afirmar de más. Mitigación: revisión profesional, lenguaje prudente y registro de qué se detectó y qué se decidió.
**Nota:** esta fase puede avanzar en paralelo con la 4 salvo F5.5, que espera a la consulta legal.

## Pasos

### F5.1 — Marco normativo por jurisdicción y paquetes de reglas

**Tamaño:** L · **Área:** legal · **Depende de:** F0.6, F2.3 · **Requiere:** abogado

**Objetivo.** Traducir las normas de la jurisdicción de partida a reglas que el motor de políticas pueda aplicar.

**Tareas.**
- [ ] **Panamá:** Ley 81 de 2019 y Decreto Ejecutivo 285 de 2021 (autoridad: ANTAI): consentimiento previo, datos sensibles, derechos de las personas y transferencias transfronterizas; Ley 45 de 2007 (publicidad, arts. 58 a 64) y su reglamentación (ACODECO). Las normas pueden cambiar (hay un anteproyecto de reforma sobre comercio electrónico): los paquetes llevan versión y fecha.
- [ ] Otros mercados (UE, otros países): **fuera de la v1.0**; solo se deja el formato de paquete listo para sumarlos después.
- [ ] **Marketing:** datos con fines publicitarios (consentimiento, baja, registros de exclusión publicitaria, si existen), comunicaciones comerciales, publicidad engañosa, testimonios, publicidad comparativa y propiedad intelectual (ver `docs/14`).
- [ ] Definir el formato de un «paquete» (YAML): categorías afectadas, cuándo exige aviso o consentimiento, qué acción sugiere, fuente y fecha.
- [ ] Mecanismo para elegir y combinar paquetes, y para actualizarlos sin cambiar el código.
- [ ] Dejar documentado qué **no** cubre cada paquete.

**Entregables.** `packs/ar-25326.yaml`, `packs/eu-rgpd.yaml` y `docs/06` actualizado.

**Hecho cuando.** Cada regla de cada paquete cita su fuente, y un abogado confirmó que la interpretación es razonable para el uso previsto.

### F5.2 — Detector de temas legales

**Tamaño:** L · **Área:** legal · **Depende de:** F3.3, F5.1 · **Requiere:** —

**Objetivo.** Detectar en el prompt los temas legalmente delicados de `docs/06` y emitir hallazgos de categoría «legal».

**Tareas.**
- [ ] Datos personales de terceros (empleados, clientes, pacientes, menores).
- [ ] **Marketing y publicidad:** uso de datos de contacto con fines publicitarios, mensajes comerciales no solicitados, afirmaciones que pueden ser publicidad engañosa («garantizado», «el mejor», promesas de resultados), testimonios o reseñas inventados, publicidad comparativa, influencers, marcas y obras de terceros, publicidad dirigida a menores y rubros regulados (salud, finanzas, alcohol, juegos de azar).
- [ ] Confidencialidad: secreto profesional, acuerdos de confidencialidad, información privilegiada, secretos comerciales.
- [ ] Propiedad intelectual: obras protegidas pegadas completas o pedidos de reproducción íntegra.
- [ ] Asesoramiento regulado (legal, médico, financiero) y decisiones automatizadas sobre personas.
- [ ] Contenido ilícito o usos que el proveedor prohíbe.
- [ ] **Imágenes y marcas:** logos parecidos a marcas registradas, imitación de marcas o estilos ajenos, imagen y nombre de personas reales o menores, y titularidad del contenido generado con IA.
- [ ] Reglas + clasificador local, con evaluación sobre un conjunto de prueba propio.

**Entregables.** `gatepilot/analyzers/legal.py` + conjunto de prueba.

**Hecho cuando.** Cada tema tiene ejemplos positivos y negativos en el conjunto de prueba, y los umbrales de `docs/11` se cumplen.

### F5.3 — Reglas por proveedor y por plan

**Tamaño:** M · **Área:** proveedores · **Depende de:** F0.4, F2.3 · **Requiere:** —

**Objetivo.** Que la política se endurezca sola cuando el proveedor ofrece menos garantías sobre los datos.

**Tareas.**
- [ ] «Perfil de datos» por proveedor y plan (usa los datos para mejorar productos: sí/no; revisión humana: sí/no; retención; región), cargado de `docs/07`.
- [ ] El usuario declara su plan al configurar la clave.
- [ ] Con un plan que usa los datos para mejorar productos: perfil **Estricto** forzado (sin datos personales ni confidenciales) y aviso visible.
- [ ] Aviso cuando cambia la fecha de revisión de los términos del proveedor (recordatorio trimestral).

**Entregables.** `gatepilot/providers/data_profile.py` + pruebas por plan.

**Hecho cuando.** Cambiar el plan declarado cambia la decisión para el mismo prompt, y hay una prueba por cada combinación.

### F5.4 — Avisos y minimización de datos

**Tamaño:** M · **Área:** legal · **Depende de:** F5.2, F4.4 · **Requiere:** —

**Objetivo.** Ayudar al usuario a enviar el mínimo necesario y a entender el riesgo que corre.

**Tareas.**
- [ ] Sugerir quitar los datos que la tarea no necesita («para resumir el contrato no hace falta la cédula»).
- [ ] Redactar los avisos (corto + «saber más») con lenguaje claro; nunca dictaminan legalidad. Cada aviso se redacta en español neutro y en inglés.
- [ ] Aviso en la respuesta cuando toca asesoramiento regulado («esto no reemplaza a un profesional»).
- [ ] Confirmación explícita cuando hay datos de terceros que van a salir del país.

**Entregables.** Textos en `gatepilot/web/static/` y en `docs/09`.

**Hecho cuando.** Cada aviso del producto figura en una lista única de textos, listos para la revisión de F5.5.

### F5.5 — Revisión legal externa de textos y límites

**Tamaño:** M · **Área:** legal · **Depende de:** F0.6, F5.1, F5.4 · **Requiere:** abogado

**Objetivo.** Que un profesional revise lo que la app dice y lo que promete, antes de que alguien más que el dueño la use.

**Tareas.**
- [ ] Revisión de los avisos, de los términos de uso y de la política de privacidad de la propia app.
- [ ] Revisión de la sección de límites («qué no hace»).
- [ ] Si se piensa distribuir: revisión de responsabilidad por falsos negativos y de la licencia.

**Entregables.** Textos aprobados y fecha de la revisión en `docs/06`.

**Hecho cuando.** La lista de textos de F5.4 vuelve aprobada o corregida.

### F5.6 — Informe de cumplimiento exportable

**Tamaño:** M · **Área:** seguridad · **Depende de:** F2.6, F5.2 · **Requiere:** —

**Objetivo.** Poder demostrar, para una auditoría interna o una consulta, qué se envió, qué se protegió y bajo qué reglas.

**Tareas.**
- [ ] Exportar desde el registro de auditoría: período, proveedor/modelo, categorías detectadas, acciones, paquetes de reglas y versiones usadas.
- [ ] Formatos CSV y PDF; sin valores sensibles en claro.
- [ ] Resumen legible (totales, bloqueos, avisos ignorados por el usuario).

**Entregables.** `gatepilot/audit/report.py`.

**Hecho cuando.** Un informe de ejemplo se genera con un clic y no contiene ningún canario.
