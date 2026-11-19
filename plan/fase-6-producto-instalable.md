# Fase 6 — Producto instalable (v1.0)

**Meta:** convertir el motor de la aduana en una aplicación que una persona pueda instalar, configurar y usar todos los días.
**Release:** v1.0.
**Al terminar:** instalador para Windows y Mac, interfaz completa de revisión (hallazgos resaltados, diff, vista de lo que se enviará), revisión de la respuesta, configuración con perfiles, historial local, primer arranque con descarga del modelo, actualizaciones desde la app y una prueba automática que demuestra qué sale por la red.
**Riesgo principal:** que la fricción mate el uso. La aduana debe ser casi invisible cuando no hay nada que decir.

## Pasos

### F6.1 — Interfaz completa de revisión

**Tamaño:** L · **Área:** ui · **Depende de:** F3.6, F4.4, F5.4 · **Requiere:** —

**Objetivo.** Mostrar el resultado del análisis de forma clara y dejar al usuario decidir.

**Tareas.**
- [ ] Análisis en vivo con progreso por etapas: los resultados de las reglas aparecen de inmediato y los de la IA local se suman al llegar.
- [ ] Hallazgos resaltados sobre el propio texto; cada uno con su motivo, y acciones por hallazgo (aceptar la ofuscación, conservar, editar).
- [ ] Panel de mejora con diff, motivo de cada cambio y modos Corregir/Estructurar.
- [ ] Vista «esto es exactamente lo que se enviará» (texto saneado final), siempre accesible.
- [ ] Estados: verde (sin cambios), ámbar (se ofuscó o se sugiere algo), rojo (bloqueado con motivo y salida).
- [ ] Accesibilidad (teclado, lector de pantalla, contraste) y atajos (`Ctrl+Enter` enviar).
- [ ] Textos en español neutro (tuteo) y en inglés, cortos, sin jerga; selector de idioma.
- [ ] Pantalla de inicio con el **brief de marketing** (opcional, se puede saltear) y selector del tipo de pedido, de F4.6.

**Entregables.** `gatepilot/web/static/` según `docs/09-interfaz.md`.

**Hecho cuando.** Un usuario nuevo completa, sin ayuda, estos tres casos: enviar un prompt limpio, enviar uno con datos ofuscados automáticamente y resolver uno bloqueado.

### F6.2 — Revisión y rehidratación de la respuesta

**Tamaño:** M · **Área:** privacidad · **Depende de:** F2.2, F6.1 · **Requiere:** —

**Objetivo.** Cuidar también el camino de vuelta.

**Tareas.**
- [ ] Restituir los valores originales en la respuesta; alternar «ver con marcadores».
- [ ] Marcadores sin resolver o inventados: avisar sin romper el texto.
- [ ] Respuesta que repite datos sensibles que no se enviaron (la IA los «adivinó» o los sacó de otro lado): señalar.
- [ ] **No** cargar imágenes ni enlaces remotos de la respuesta automáticamente y **no** rehidratar dentro de URLs.
- [ ] Aviso de asesoramiento regulado cuando corresponde.
- [ ] **Imágenes generadas:** mostrarlas y guardarlas en local, marcadas como «generadas por IA»; no cargar nada remoto; sin análisis de píxeles en la v1.0.

**Entregables.** `gatepilot/pipeline_response.py` + pruebas con respuestas hostiles.

**Hecho cuando.** Una respuesta simulada con una imagen remota que lleva un marcador en la URL no genera ninguna petición ni expone el valor.

### F6.3 — Configuración y perfiles

**Tamaño:** M · **Área:** ui · **Depende de:** F2.3, F5.3, F6.1 · **Requiere:** —

**Objetivo.** Que todo lo configurable se pueda tocar desde la interfaz, con valores por defecto seguros.

**Tareas.**
- [ ] Elegir perfil (Personal, Equilibrado, Estricto) y ver su resumen en palabras.
- [ ] Clave de API en el llavero del sistema; declarar el plan; elegir el modelo de Gemini.
- [ ] Jurisdicción y paquetes de reglas; listas de excepciones.
- [ ] Modelo local (descarga, elección, borrado), idioma, retención del historial y de la auditoría.
- [ ] Valores por defecto: perfil Equilibrado, sin guardar texto, sin telemetría.

**Entregables.** Pantalla de configuración y `gatepilot/config.py`.

**Hecho cuando.** Ningún ajuste necesita editar archivos a mano, y restablecer valores deja la app en el estado seguro.

### F6.4 — Historial local y borrado

**Tamaño:** M · **Área:** seguridad · **Depende de:** F2.6, F6.1 · **Requiere:** —

**Objetivo.** Poder retomar conversaciones sin dejar datos sensibles tirados.

**Tareas.**
- [ ] Adaptar `history.py` de DATAPILOT: conversaciones reabribles.
- [ ] Por defecto, el historial guarda la versión **saneada**; guardar la original (y la bóveda) es opcional y está cifrado en reposo con una clave del llavero.
- [ ] Borrado por conversación y total; borrado al cerrar si el usuario lo elige.

**Entregables.** `gatepilot/history.py` y pruebas de cifrado y borrado.

**Hecho cuando.** Con el cifrado activo, ningún archivo de la carpeta de datos contiene valores en claro, y borrar una conversación elimina también su entrada de la bóveda.

### F6.5 — Primer arranque, descarga de modelo y autodiagnóstico

**Tamaño:** M · **Área:** infraestructura · **Depende de:** F3.1, F6.3 · **Requiere:** —

**Objetivo.** Que la primera apertura lleve a una app funcionando sin pasos manuales.

**Tareas.**
- [ ] Pantalla de bienvenida: qué hace la app, qué sale a internet y qué no, elección de perfil.
- [ ] Descarga del modelo con progreso, reanudación y verificación SHA-256 (de `model_download.py`).
- [ ] Prueba de la clave de API y de la conexión, con mensajes de error claros.
- [ ] `--selftest` ampliado (motor, detectores, políticas, vista previa).

**Entregables.** Flujo de bienvenida y `gatepilot/selftest.py`.

**Hecho cuando.** En una instalación nueva, de la apertura a la primera respuesta de Gemini no hay que editar nada a mano.

### F6.6 — Auditoría de la salida de red

**Tamaño:** M · **Área:** seguridad · **Depende de:** F1.4, F2.2, F3.6 · **Requiere:** —

**Objetivo.** Poder demostrar con una prueba automática que lo único que sale por la red es lo que debe salir.

**Tareas.**
- [ ] Prueba que bloquea toda conexión excepto el servidor falso del proveedor y registra los cuerpos enviados.
- [ ] Envía el corpus con canarios y comprueba que **ningún** valor marcado aparece en lo enviado, ni en las cabeceras ni en los logs.
- [ ] Control negativo: una sonda que intenta enviar un canario sin pasar por la aduana debe ser detectada (como `test_offline.py` en DATAPILOT).
- [ ] Lista cerrada de destinos permitidos (proveedor, descarga del modelo, actualizaciones), cada uno solo bajo acción del usuario cuando corresponda.

**Entregables.** `tests/test_network_egress.py` y sección en `docs/10`.

**Hecho cuando.** La prueba pasa en el CI y falla si se quita la aduana del camino.

### F6.7 — Empaquetado, actualizaciones y publicación

**Tamaño:** L · **Área:** empaquetado · **Depende de:** F1.6, F6.5, F6.6 · **Requiere:** Windows

**Objetivo.** Entregar los instaladores finales y poder actualizarlos.

**Tareas.**
- [ ] Instalador de Windows (`.exe` + Python embebido + CUDA) y de Mac (`.app` + `.dmg`) según el empaquetado de humo de F1.6.
- [ ] Botón «Actualizar» (de DATAPILOT): repo privado con token de solo lectura por equipo; verificación SHA-256 y vuelta atrás automática.
- [ ] Firma: evaluar certificado de firma de código; sin firma, Smart App Control bloquea el `.exe` (usar el lanzador alternativo de DATAPILOT mientras tanto).
- [ ] Workflows de release respetando las cuotas de Actions del repo privado.
- [ ] Notas de versión y guía de instalación para el usuario.

**Entregables.** Release `v1.0` con instaladores y `packaging/README.md`.

**Hecho cuando.** Un equipo limpio con Windows y otro con Mac instalan, abren la app y completan una conversación; y una actualización de prueba se instala y se revierte sola si falla.
