# Fase 2 — Barrera de datos sensibles (sin IA)

**Meta:** que lo más grave deje de salir de la computadora usando solo reglas, validadores y una política, sin depender de ningún modelo.
**Release:** v0.1 «Barrera» (cierre).
**Al terminar:** un prompt con una tarjeta, una cédula, un RUC, un número de cuenta o una clave de API se ofusca o se bloquea según el perfil; la respuesta de Gemini vuelve con los valores originales restituidos en local; todo queda anotado en un registro de auditoría sin datos crudos.
**Por qué primero las reglas:** son rápidas (milisegundos), explicables, no alucinan y se pueden probar con exactitud. La IA local de la Fase 3 **suma** cobertura; no reemplaza esta capa.
**Riesgo principal:** confiar en que las reglas «alcanzan». No alcanzan para nombres, direcciones ni contexto; eso es la Fase 3 y hay que decirlo en la interfaz.

## Pasos

### F2.1 — Detectores por reglas con validadores

**Tamaño:** L · **Área:** privacidad · **Depende de:** F1.3 · **Requiere:** —

**Objetivo.** Detectar los datos de formato conocido con tasas de acierto medibles, usando validación y no solo expresiones regulares.

**Tareas.**
- [ ] Interfaz común `Detector` (entrada: texto normalizado; salida: lista de `Finding` con posición, categoría y confianza).
- [ ] Financieros: tarjetas (Luhn + prefijos), CVV, **números de cuenta bancaria** (formatos de los bancos de Panamá, por contexto: no tienen dígito verificador público), IBAN de clientes del exterior y pagos móviles locales (p. ej. Yappy; a confirmar).
- [ ] Identificadores: **cédula de identidad personal** (formato provincia-tomo-asiento y variantes `PE`, `E`, `N`…; sin dígito verificador, por lo que se exige contexto), **RUC con dígito verificador (DV)**, pasaporte, correo, teléfonos de Panamá (+507) e internacionales, direcciones IP, MAC. Los formatos exactos se confirman en este paso.
- [ ] Secretos: claves de API conocidas (Google `AIza…`, AWS, GitHub, Slack…), JWT, claves privadas PEM, cadenas de conexión, URL con usuario y clave, contraseñas en texto («clave: …»), detección por entropía como última capa.
- [ ] **Marketing:** credenciales de plataformas (Meta, Google Ads, Mailchimp, HubSpot, SendGrid…), identificadores publicitarios (`gclid`, `fbclid`, IDFA/GAID) y parámetros de seguimiento (UTM) que lleven correos u otros datos personales.
- [ ] Normalización previa: Unicode NFKC, quitar caracteres invisibles, tolerar separadores (espacios, puntos, guiones) conservando el mapa de posiciones.
- [ ] Palabras de contexto en español para subir/bajar la confianza («cédula», «ruc», «cuenta», «transferir a»).

**Entregables.** `gatepilot/detectors/` con una prueba por detector y por caso límite.

**Hecho cuando.** Sobre el corpus de F2.4 los detectores de formato fijo alcanzan los umbrales de recall y precisión de `docs/11`.

### F2.2 — Seudonimización reversible y rehidratación

**Tamaño:** L · **Área:** privacidad · **Depende de:** F1.3, F2.1 · **Requiere:** —

**Objetivo.** Sustituir cada dato por un marcador consistente antes de enviar y restituirlo en local al recibir la respuesta (ADR 0002).

**Tareas.**
- [ ] Marcadores estables por conversación (`[PERSONA_1]`, `[CUENTA_1]`): el mismo valor siempre recibe el mismo marcador.
- [ ] Bóveda en memoria por conversación (valor ↔ marcador); persistencia cifrada solo si el usuario la activa.
- [ ] Rehidratación de la respuesta, incluso en *streaming* (un marcador puede llegar partido en dos fragmentos).
- [ ] Tolerancia a que el modelo altere el marcador (mayúsculas, plural, traducción) y manejo del marcador desconocido.
- [ ] **No rehidratar dentro de URLs ni imágenes** de la respuesta (vía de exfiltración; ver `docs/10`).
- [ ] Opción de valores sintéticos con el mismo formato, para pedidos donde el formato importa (documentada, no obligatoria).

**Entregables.** `gatepilot/vault/` + pruebas de ida y vuelta con respuestas simuladas «difíciles».

**Hecho cuando.** Un prompt con 5 datos sensibles sale con 5 marcadores, y la respuesta simulada vuelve con los 5 valores correctos, incluido el caso del marcador partido en *streaming*.

### F2.3 — Motor de políticas y decisiones

**Tamaño:** M · **Área:** privacidad · **Depende de:** F1.3 · **Requiere:** —

**Objetivo.** Convertir hallazgos en una acción (`permitir`, `ofuscar`, `confirmar`, `bloquear`) con reglas legibles y configurables.

**Tareas.**
- [ ] Formato de política en YAML: por categoría y gravedad → acción; perfiles **Personal**, **Equilibrado** y **Estricto**.
- [ ] Precedencia fija: `bloquear` > `confirmar` > `ofuscar` > `permitir`; ante duda o error interno, la acción más restrictiva (*fail-closed*).
- [ ] Listas de excepciones del usuario (su propio correo, su empresa) y de siempre-bloquear.
- [ ] Cada decisión lleva su motivo en lenguaje claro.
- [ ] Pruebas de tabla de decisiones (entrada → acción esperada) y de que **ninguna entrada de la IA puede relajar** una decisión de las reglas.

**Entregables.** `gatepilot/policy/` + `policies/*.yaml` de ejemplo.

**Hecho cuando.** La tabla de decisiones de `docs/03` está cubierta por pruebas y un cambio de perfil cambia el resultado como se espera.

### F2.4 — Corpus de evaluación de datos sensibles

**Tamaño:** M · **Área:** evaluación · **Depende de:** F0.5, F1.3 · **Requiere:** —

**Objetivo.** Tener una vara de medir antes de afinar nada: textos etiquetados que permitan calcular precisión y recall por categoría.

**Tareas.**
- [ ] Generar textos **sintéticos** (nunca datos reales) en español neutro y en inglés, **con foco en marketing**: briefs de campaña, listas de leads y exportaciones de CRM, copys de anuncios, newsletters, métricas de campañas, reseñas y respuestas a clientes; y también correos, chats, logs, CSV y código. Parten de los casos de F0.7.
- [ ] Incluir casos difíciles (separadores raros, números que parecen cédula o RUC pero no lo son, datos en letras, homoglifos, base64) y **negativos puros** (para medir falsos positivos).
- [ ] Formato JSONL con posiciones y categoría; versionado.
- [ ] Script de métricas (precisión, recall y F1 por categoría; lista de errores).
- [ ] Datos de prueba con **canarios** únicos para las pruebas de fuga.

**Entregables.** `eval/corpus/` + `eval/metrics` documentados en `docs/11-evaluacion.md`.

**Hecho cuando.** El informe de métricas se genera con un comando y se guarda versionado; sirve de línea base para F2.1.

### F2.5 — Escaneo de adjuntos

**Tamaño:** M · **Área:** privacidad · **Depende de:** F2.1, F2.2 · **Requiere:** —

**Objetivo.** Que un archivo adjunto pase por la misma aduana que el texto, antes de que su contenido llegue a ningún lado.

**Tareas.**
- [ ] Reutilizar `sources.py` de DATAPILOT para Word, PowerPoint, Excel y CSV; sumar PDF.
- [ ] Extraer también lo oculto: comentarios, notas del orador, hojas ocultas, metadatos (autor, empresa, ruta) y texto invisible.
- [ ] Decidir y documentar el alcance de v1: se envía **solo el texto extraído y saneado**, no el archivo original.
- [ ] Imágenes **de entrada**: bloquear por defecto con un aviso claro (las caras, los documentos y los datos dentro de la imagen no se analizan hasta F7.6). La **salida** (imágenes generadas por el proveedor) sí se admite: ver F6.2.
- [ ] **Bases de contactos:** detectar CSV, Excel y tablas pegadas con columnas de correo, teléfono o nombre y muchas filas (también acumulando lo enviado en la conversación, por si se manda «de a partes»). Por defecto **no se envía la tabla cruda**: se ofrece enviar solo el esquema, una muestra ficticia o agregados (conteos, segmentos).
- [ ] Límite de tamaño y de páginas; troceado de textos largos.

**Entregables.** `gatepilot/attachments/` + pruebas con archivos de ejemplo que contengan canarios en lugares ocultos.

**Hecho cuando.** Un `.docx` con datos sensibles en el cuerpo, en un comentario y en los metadatos sale saneado en los tres lugares, y un CSV con 1.000 contactos ficticios no sale como tabla ni siquiera enviado en partes.

### F2.6 — Registro de auditoría local

**Tamaño:** S · **Área:** seguridad · **Depende de:** F1.3, F2.3 · **Requiere:** —

**Objetivo.** Poder responder «¿qué salió de mi computadora, cuándo y por qué se permitió?» sin guardar los datos sensibles en claro.

**Tareas.**
- [ ] Un registro por envío: fecha, proveedor y modelo, categorías detectadas, decisión, motivo, huella (hash) del texto enviado; el texto saneado solo si el usuario lo activa.
- [ ] Formato JSONL en la carpeta de datos del usuario; retención configurable; borrado por conversación y total.
- [ ] Prueba de que ningún valor crudo (canario) llega al registro ni a los logs de la app.

**Entregables.** `gatepilot/audit/`.

**Hecho cuando.** Tras una conversación de prueba con canarios, una búsqueda de esos canarios en toda la carpeta de datos no encuentra ninguno, salvo en la bóveda si se activó su persistencia.
