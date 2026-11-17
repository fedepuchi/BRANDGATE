# Fase 7 — Extensiones (después de la v1.0)

**Meta:** ampliar el alcance cuando la v1.0 esté en uso y haya datos reales de qué hace falta.
**Release:** v1.x / v2.0 (sin fechas).
**Estado:** *backlog*. Estos pasos **no** se empiezan antes de cerrar la Fase 6; están documentados para no perder las ideas y para decidir qué entra en la v1.0 con criterio.
**Riesgo principal:** que el alcance crezca antes de que lo básico sea sólido.

## Pasos

### F7.1 — Proxy local compatible con la API de Gemini y OpenAI

**Tamaño:** L · **Área:** proveedores · **Depende de:** F6.7 · **Requiere:** —

**Objetivo.** Que otras herramientas (editores, scripts, agentes) pasen por la aduana apuntando su URL base a `127.0.0.1`.

**Tareas.**
- [ ] Servidor local que imita los endpoints más usados y aplica el mismo pipeline.
- [ ] Autenticación local por token; escucha solo en `127.0.0.1`.
- [ ] Qué hacer cuando hay que pedir confirmación y no hay una persona delante (política «sin interfaz»: bloquear o ofuscar).
- [ ] Streaming y herramientas (*function calling*).

**Entregables.** `gatepilot/proxy/` y guía de uso.

**Hecho cuando.** Un cliente existente funciona cambiando solo la URL base, y sus prompts con datos sensibles salen saneados.

### F7.2 — Más proveedores

**Tamaño:** M · **Área:** proveedores · **Depende de:** F6.7 · **Requiere:** —

**Objetivo.** Usar la misma aduana con otras APIs.

**Tareas.**
- [ ] Adaptadores para otros proveedores de modelos y para Vertex AI.
- [ ] Un perfil de datos por proveedor y plan, con su fuente y su fecha (F5.3).
- [ ] Pruebas con servidores falsos por proveedor.

**Entregables.** Adaptadores nuevos y `docs/07` ampliado.

**Hecho cuando.** Cambiar de proveedor es una elección en la configuración y las pruebas de salida de red pasan para cada uno.

### F7.3 — Extensión de navegador o portapapeles

**Tamaño:** L · **Área:** ui · **Depende de:** F6.7 · **Requiere:** —

**Objetivo.** Proteger también a quien usa el chat web de una IA en lugar de la API.

**Tareas.**
- [ ] Estudiar viabilidad y política de las tiendas de extensiones; riesgos de interceptar texto de páginas.
- [ ] Alternativa liviana: «copiar → revisar → pegar» con el portapapeles.
- [ ] Decidir si vale la pena o si el proxy (F7.1) cubre la necesidad.

**Entregables.** Documento de decisión; prototipo si se aprueba.

**Hecho cuando.** Hay una decisión escrita con el costo de mantenimiento a la vista.

### F7.4 — Modo equipo

**Tamaño:** L · **Área:** producto · **Depende de:** F6.7, F5.6 · **Requiere:** abogado

**Objetivo.** Políticas compartidas y auditoría para un grupo de personas.

**Tareas.**
- [ ] Distribución de políticas y paquetes firmados.
- [ ] Informes agregados sin valores sensibles.
- [ ] Revisión de privacidad: la auditoría de personas es, en sí, tratamiento de datos.

**Entregables.** Diseño y, si se aprueba, implementación.

**Hecho cuando.** Un grupo de prueba comparte una política y el responsable ve el informe agregado sin acceder a prompts.

### F7.5 — Modelo de detección propio

**Tamaño:** L · **Área:** modelo-local · **Depende de:** F3.6 · **Requiere:** —

**Objetivo.** Entrenar o ajustar un modelo pequeño y rápido para datos sensibles en español, si la línea base de F3.6 muestra que hace falta.

**Tareas.**
- [ ] Reunir un conjunto de entrenamiento sintético con licencia clara.
- [ ] Ajustar un modelo de clasificación de tokens y compararlo con la solución de F3.2.
- [ ] Exportar a un formato liviano (ONNX) que corra en CPU.

**Entregables.** Modelo, ficha técnica y evaluación.

**Hecho cuando.** Supera a la solución de F3.2 en recall con una latencia menor.

### F7.6 — Datos sensibles en imágenes

**Tamaño:** L · **Área:** privacidad · **Depende de:** F6.7 · **Requiere:** —

**Objetivo.** Cubrir imágenes y capturas (documentos de identidad, tarjetas, pantallas con datos), que en la v1.0 se bloquean por defecto.

**Tareas.**
- [ ] OCR local y aplicación de los mismos detectores al texto reconocido.
- [ ] Detección de rostros y de tipos de documento.
- [ ] Opción de tapar zonas antes de enviar y revisión manual.

**Entregables.** `gatepilot/attachments/images.py`.

**Hecho cuando.** Una imagen de prueba con datos sensibles sale con las zonas tapadas, o se bloquea.
