# Riesgos y decisiones abiertas

> **Estado:** borrador · 2026-11-17 · se revisa al cerrar cada fase

## Riesgos del proyecto

| # | Riesgo | Prob. | Impacto | Mitigación | Paso |
|---|---|---|---|---|---|
| R1 | El modelo local no alcanza el recall necesario en español (nombres, contexto) | Media | Alto | Enfoque híbrido (reglas + NER + LLM); medir antes de prometer; ajuste fino si hace falta | F3.1, F3.6, F7.5 |
| R2 | La latencia hace molesta la aduana y el usuario la apaga | Media | Alto | Reglas inmediatas, IA en paralelo, perfiles, modelo ligero; presupuesto medido | F0.5, F3.5 |
| R3 | Demasiados falsos positivos | Media | Medio | Calibración, excepciones del usuario, perfil Equilibrado | F3.5 |
| R4 | La reescritura degrada el prompt o cambia su sentido | Media | Medio | Verificador de fidelidad, aprobación, A/B antes de activarla por defecto | F4.5, F4.7 |
| R5 | Falsa sensación de seguridad («ya lo revisó la aduana») | Alta | Alto | Mensajes honestos, vista de lo enviado, tasas medidas a la vista | F6.1 |
| R6 | Cambian los términos, modelos o precios del proveedor | Alta | Medio | Adaptador, perfil de datos con fecha, revisión trimestral | F0.4, F5.3 |
| R7 | La app afirma algo incorrecto en materia legal | Media | Alto | Revisión profesional, lista única de textos, lenguaje prudente | F0.6, F5.5 |
| R8 | Problemas de empaquetado en Windows (Smart App Control, DLL de CUDA, SmartScreen) | Alta | Medio | Empaquetado de humo en la Fase 1; lanzador alternativo; firma | F1.6, F6.7 |
| R9 | Equipos sin GPU | Media | Medio | Modo ligero (reglas + NER + modelo chico en CPU) | F3.1 |
| R10 | El alcance crece antes de que lo básico sea sólido | Alta | Medio | Fases; no-objetivos; backlog en la Fase 7 | F0.1 |
| R11 | Cuotas de GitHub Actions en repo privado | Media | Bajo | CI en Linux; builds pesados manuales o por etiqueta | F1.1 |
| R12 | Las normas de Panamá (Ley 81 de 2019, Ley 45 de 2007) o su reglamentación cambian | Media | Medio | Paquetes versionados y fechados | F5.1 |
| R13 | El modelo local es manipulado por el propio texto | Media | Alto | Reglas deciden; verificación de citas; pruebas adversariales | F3.4 |
| R14 | Fuga por logs o historial | Baja | Alto | Redacción de logs; prueba con canarios | F2.6, F6.6 |
| R15 | Las reglas de publicidad y de datos de contacto varían por país y cambian | Media | Medio | Paquetes versionados; revisión con abogado; mercados acotados | F5.1 |
| R16 | Un copy generado afirma algo falso o ilegal y la app lo da por bueno | Media | Medio | La aduana avisa de promesas comprobables y de testimonios inventados; no valida el contenido de la respuesta y lo dice | F5.2, F6.2 |
| R17 | El usuario manda una lista de contactos «de a poco» (por partes) y evita la detección de tabla | Media | Alto | Detección por conteo acumulado en la conversación; perfil Estricto; vista de «lo que se enviará» | F2.5 |
| R18 | Los modelos de imagen de Gemini no están disponibles (o tienen una cuota mínima) en el plan gratuito | Media | Medio | **Según la documentación (2026-12-07) no hay modelos de imagen en el plan gratuito.** El soporte queda listo (dos APIs) y la app explica el error de cuota; la generación real espera al plan de pago. Falta confirmarlo con una clave real (`--check-gemini --image`) | F1.4 |
| R19 | El modelo local reescribe un pedido de imagen y cambia el sentido (color mal descrito, detalle inventado) o deja pasar un dato | Media | Medio | La IA solo ve texto ya protegido; verificación por reglas (marcadores, hex, comillas, valores crudos, re-escaneo) con retorno al texto protegido; el usuario ve el prompt en inglés antes de enviar y puede apagar la función | F3.1, F3.4 |

## Decisiones abiertas

| Tema | Propuesta actual | Alternativas | Se decide en |
|---|---|---|---|
| Modelo local por defecto | Qwen2.5-7B-Instruct como referencia | Modelos de 3–4 B u otros de 2026 | F3.1 ([ADR 0006](adr/0006-modelo-local-llama-cpp.md)) |
| NER | A comparar: Presidio+spaCy / clasificación de tokens / LLM | — | F3.2 |
| Técnica de ofuscación | Marcadores | Valores sintéticos | F2.2 ([ADR 0002](adr/0002-seudonimizacion-con-marcadores.md)) |
| Cifrado del historial y la bóveda | Opcional, con clave del llavero | Siempre; nunca guardar | F6.4 |
| Activar la mejora de prompts por defecto | Apagada hasta el resultado del A/B | Encendida si el A/B es claramente favorable | F4.7 |
| Instrucción de sistema de marketing hacia Gemini | Sí: opcional, estática y visible | No enviarla | F4.6 |
| Perfil de marca local | «Podría» (no imprescindible en la v1.0) | Imprescindible; descartarlo | F4.6 |
| Imágenes **de entrada** (adjuntar logos o fotos de referencia) | Bloqueadas en la v1.0 | Permitir las que no tengan personas ni documentos | F2.5, F7.6 |
| Fecha de paso al plan de pago de Gemini | «En el futuro», sin fecha | Antes de usar datos reales | Cuando el dueño decida |
| Consulta con un abogado panameño | Documento listo; falta un profesional | — | F0.6 (bloquea F5) |

## Decisiones tomadas

| Fecha | Decisión | Motivo |
|---|---|---|
| 2026-11-17 | Repositorio **separado** de DATAPILOT | Producto distinto, ciclo distinto, licencias y superficie de ataque distintas |
| 2026-11-17 | Primero documentación y plan; sin código hasta cerrar la Fase 0 | Pedido del dueño |
| 2026-11-17 | Repositorio privado | Pedido del dueño |
| 2026-11-17 | **F0.1:** usuario inicial = el dueño, luego profesionales y equipos | Se construye primero para un usuario conocido; el paso a equipos se prepara sin construirlo |
| 2026-11-17 | **F0.1:** el dueño usa hoy el plan gratuito de Gemini → perfil efectivo Estricto; pruebas con la API solo con datos sintéticos | Los términos del plan gratuito piden no enviar información sensible o personal y permiten usarla y revisarla |
| 2026-11-17 | **F0.1:** perfil por defecto Equilibrado (rige con plan de pago) | Balance entre protección y fricción |
| 2026-11-17 | **F0.1:** toda la Fase 7 fuera de la v1.0; imágenes bloqueadas | Acotar la v1.0 |
| 2026-11-17 | **F0.1:** mejora de prompts apagada por defecto hasta el A/B de F4.7 | Medir antes de afirmar |
| 2026-11-17 | **F0.1:** modelo local caído → solo reglas + aviso + confirmación en cada envío | Mantiene «cerrado ante el fallo» sin dejar la app inutilizable |
| 2026-11-17 | **F0.1:** RF-09 (preguntas de aclaración) y RF-19 (historial local) son imprescindibles | Prioridad del dueño |
| 2026-11-17 | **F0.1:** diez principios y siete no-objetivos confirmados sin cambios | Validación del dueño |
| 2026-11-17 | ADR 0001 y ADR 0005 pasan a **Aceptados** | Confirmados en F0.1 |
| 2026-11-18 | **F0.2:** licencia = todos los derechos reservados | Repo privado y de uso propio; el contrato de uso se redacta antes de distribuir (F5.5) |
| 2026-11-18 | **F0.2:** mercado y jurisdicción de partida = **Panamá** (corrige la suposición inicial de Argentina) | Decisión del dueño: «siempre Panamá» |
| 2026-11-18 | **F0.2:** interfaz y prompts en **español neutro e inglés** | Decisión del dueño; se descarta el español rioplatense |
| 2026-11-18 | **F0.2:** nombre **GatePilot** confirmado | Decisión del dueño |
| 2026-11-18 | **F0.3:** reutilizar DATAPILOT **por copia** (ADR 0003 aceptado) | Decisión del dueño; inventario verificado en el commit `527fb06` |
| 2026-11-18 | **F0.4:** plan **gratuito** de Gemini ahora y de pago «en el futuro», sin fecha; API de Gemini (no Vertex) | Decisión del dueño; términos verificados el 2026-11-18 |
| 2026-11-18 | **F0.5:** umbrales de métricas y latencia fijados; criterio A/B: gana ≥ 60 %, pierde ≤ 15 %, tokens ≤ +25 % | Decisión del dueño |
| 2026-11-18 | **Propósito esencial:** «que la IA local revise antes de enviar el prompt a la API para que no haya datos personales» | Palabras del dueño |
| 2026-11-18 | **Tareas más frecuentes:** imágenes, textos y logos y colores de marca; uso **general**, no atado a una plataforma | Palabras del dueño |
| 2026-11-18 | **Imágenes generadas en la v1.0:** el adaptador y la interfaz reciben y muestran imágenes de Gemini (RF-34) | Decisión del dueño; la disponibilidad en el plan gratuito se verifica en F1.4 |
| 2026-11-18 | **F0.7:** los 20 casos de uso de marketing confirmados | Decisión del dueño; rigen los valores por defecto para lo que quedó sin responder (imágenes de entrada bloqueadas; solo Gemini) |
| 2026-11-17 | **Especialización:** GatePilot es **solo para marketing**; no promete otros rubros | Decisión del dueño; ver [docs/14](14-especializacion-marketing.md) |
| 2026-11-17 | **Usuarios:** equipo de marketing de una empresa y freelancer o community manager; agencias y e-commerce, fuera por ahora | Decisión del dueño |
| 2026-11-17 | **«Prompt inicial» de marketing = prompt base interno + brief de arranque** | Decisión del dueño; la instrucción de sistema hacia Gemini queda por decidir (F4.6) |
