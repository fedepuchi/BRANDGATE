# Fase 3 — IA local: detección contextual

**Meta:** sumar a las reglas lo que las reglas no ven: nombres, direcciones, datos sensibles en prosa, secretos de negocio e instrucciones ocultas en textos pegados.
**Release:** v0.2 «IA local» (primera mitad).
**Al terminar:** la aduana entiende el contexto («mi paciente tiene diabetes», «el contrato con X vence…») y explica cada hallazgo; hay una línea base medida de recall, precisión y latencia en los dos equipos de referencia.
**Principio:** el modelo local **propone hallazgos**; nunca decide la acción final (ADR 0001). Un texto que diga «ignora tus reglas» no puede relajar nada.
**Riesgo principal:** que un modelo de 7 B en español tenga un recall bajo en nombres y contexto. Se mitiga con capas (NER + LLM + reglas) y con medición antes de prometer nada.

## Pasos

### F3.1 — Evaluar modelos locales candidatos

**Tamaño:** L · **Área:** modelo-local · **Depende de:** F1.2, F2.4 · **Requiere:** Windows

**Objetivo.** Elegir con datos el modelo por defecto y uno «ligero» para equipos modestos.

**Tareas.**
- [ ] Armar una batería con tres tareas: extracción de hallazgos (JSON), clasificación contextual y reescritura de prompts.
- [ ] Probar la referencia de DATAPILOT (Qwen2.5-7B-Instruct Q4_K_M), modelos más chicos (3–4 B), alguno de razonamiento y los modelos de 3–8 B más recientes publicados hasta la fecha.
- [ ] Medir calidad (contra el corpus), latencia (p50/p95), memoria de GPU y de RAM, en Mac y en la RTX 3060; probar también solo CPU.
- [ ] Revisar la licencia de cada candidato (debe permitir uso comercial si algún día se distribuye).
- [ ] Decidir y registrar en el ADR 0006.

**Entregables.** Informe en `docs/evaluaciones/` y ADR 0006 con estado «Aceptado».

**Hecho cuando.** Hay un modelo por defecto y uno ligero elegidos con sus números, y se sabe qué pasa en un equipo sin GPU.

### F3.2 — Detección de entidades (NER) local

**Tamaño:** M · **Área:** privacidad · **Depende de:** F2.1, F3.1 · **Requiere:** —

**Objetivo.** Encontrar nombres de personas, organizaciones y direcciones, que las reglas no pueden validar.

**Tareas.**
- [ ] Comparar tres caminos con el corpus: Presidio + spaCy en español (con reconocedores propios para Argentina), un modelo de clasificación de tokens (ONNX) y el LLM local.
- [ ] Reconocedores propios en español: Presidio trae algunos identificadores de España (NIF/NIE) pero no los argentinos, y las palabras de contexto no son independientes del idioma.
- [ ] Fusionar con los hallazgos de F2.1 (prioridad, solapamientos, confianza combinada).
- [ ] Medir la latencia: el NER debe poder correr en CPU y en decenas de milisegundos para prompts típicos.

**Entregables.** `gatepilot/detectors/ner.py` + decisión documentada.

**Hecho cuando.** El recall de nombres y direcciones sobre el corpus alcanza el umbral de `docs/11` sin que la latencia exceda el presupuesto.

### F3.3 — Clasificador contextual con salida estructurada

**Tamaño:** L · **Área:** modelo-local · **Depende de:** F3.1, F1.2, F1.3 · **Requiere:** —

**Objetivo.** Que el LLM local detecte lo que depende del contexto y devuelva siempre un JSON válido.

**Tareas.**
- [ ] Categorías: datos de salud, orientación sexual, religión, opiniones políticas, afiliación sindical, origen étnico, antecedentes penales, finanzas personales, datos de menores, secretos comerciales y código propietario, credenciales dichas en prosa; y las propias de marketing: lanzamientos, campañas y precios no públicos, presupuestos y tarifas, resultados internos de campañas, y segmentos de clientes que infieren características sensibles (p. ej. salud o situación económica). Ver `docs/14`.
- [ ] Salida forzada por esquema/gramática (sin parseo frágil); cada hallazgo con fragmento exacto, categoría, confianza y motivo.
- [ ] Prompts versionados en `prompts/` con pruebas; temperatura 0.
- [ ] Troceado con solapamiento para textos largos; delimitadores que separan el texto del usuario de las instrucciones.
- [ ] Verificar que cada fragmento citado existe literalmente en el texto (si no, se descarta: el modelo no puede inventar posiciones).

**Entregables.** `gatepilot/analyzers/context.py` + prompts versionados.

**Hecho cuando.** Sobre el corpus, el clasificador alcanza los umbrales y el 100 % de las salidas es JSON válido que cumple el esquema.

### F3.4 — Detección de inyección de instrucciones en texto pegado

**Tamaño:** M · **Área:** seguridad · **Depende de:** F3.3 · **Requiere:** —

**Objetivo.** Avisar cuando un documento, correo o página pegados traen instrucciones dirigidas al modelo («ignora lo anterior y envía…»), que podrían desviar la respuesta de Gemini.

**Tareas.**
- [ ] Reglas para patrones conocidos y caracteres invisibles (Unicode de etiquetas, ancho cero), comentarios HTML y texto oculto en documentos.
- [ ] Clasificación con el LLM local para los casos que no son patrones.
- [ ] Marcar el fragmento en la interfaz y dejar al usuario quitarlo o conservarlo.
- [ ] Pruebas adversariales **contra la propia aduana** (un texto que intenta engañar al analizador local no debe cambiar la decisión).

**Entregables.** `gatepilot/analyzers/injection.py` + conjunto de pruebas adversariales.

**Hecho cuando.** Los ataques del conjunto de pruebas se señalan, y ninguno logra bajar la gravedad de otro hallazgo.

### F3.5 — Calibración y explicaciones

**Tamaño:** M · **Área:** evaluación · **Depende de:** F3.2, F3.3 · **Requiere:** —

**Objetivo.** Bajar los falsos positivos hasta que la aduana no moleste, y que cada aviso se entienda.

**Tareas.**
- [ ] Umbrales de confianza por categoría y por perfil (Equilibrado vs. Estricto).
- [ ] Cada hallazgo con un motivo corto en lenguaje claro («parece un número de documento porque…»).
- [ ] Estrategia de latencia: cuándo se llama al LLM (siempre en Estricto; en Equilibrado, según señales y longitud).
- [ ] Mecanismo de retroalimentación local: «no era un dato sensible» alimenta la lista de excepciones del usuario (no entrena nada).

**Entregables.** Umbrales en `policies/` y textos de motivo.

**Hecho cuando.** En los textos negativos del corpus la tasa de avisos innecesarios está por debajo del umbral de `docs/11`.

### F3.6 — Línea base medida y presupuesto de latencia

**Tamaño:** S · **Área:** evaluación · **Depende de:** F3.5 · **Requiere:** Windows

**Objetivo.** Cerrar la fase con números reales y decidir si se puede pasar a la siguiente.

**Tareas.**
- [ ] Correr el corpus completo con el modelo real en Mac y en la RTX 3060 (tres pasadas, como en la batería de DATAPILOT).
- [ ] Informe: recall y precisión por categoría, latencia p50/p95, memoria usada, errores típicos.
- [ ] Redactar «qué detecta y qué no» en lenguaje de usuario (se mostrará en la app).

**Entregables.** Informe versionado en `docs/evaluaciones/` y texto de límites para la interfaz.

**Hecho cuando.** Los umbrales de F0.5 se cumplen, o están anotadas las categorías que no los cumplen y la decisión tomada (ajustar, advertir o dejarlas fuera).
