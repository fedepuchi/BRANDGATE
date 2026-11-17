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
| R12 | La reforma de la Ley 25.326 cambia las reglas | Media | Medio | Paquetes versionados y fechados | F5.1 |
| R13 | El modelo local es manipulado por el propio texto | Media | Alto | Reglas deciden; verificación de citas; pruebas adversariales | F3.4 |
| R14 | Fuga por logs o historial | Baja | Alto | Redacción de logs; prueba con canarios | F2.6, F6.6 |

## Decisiones abiertas

| Tema | Propuesta actual | Alternativas | Se decide en |
|---|---|---|---|
| Usuario objetivo | El dueño; luego profesionales y pequeños equipos | Solo uso personal | F0.1 |
| Nombre | **GatePilot** (provisional) | PromptGate, Aduana, otros | F0.2 |
| Licencia | Ninguna (todos los derechos reservados, repo privado) | Propietaria con términos; permisiva | F0.2 |
| Jurisdicción de partida | Argentina (Ley 25.326) + UE (RGPD) | Solo Argentina | F0.2 |
| Reutilización de DATAPILOT | Copiar y luego extraer una librería | Librería compartida desde el inicio; *monorepo* | F0.3 ([ADR 0003](adr/0003-reutilizar-datapilot-por-copia.md)) |
| API de Gemini vs. Vertex AI | API de Gemini con clave de AI Studio, plan de pago recomendado | Vertex AI | F0.4 ([ADR 0004](adr/0004-proveedor-gemini-con-adaptador.md)) |
| Modelo local por defecto | Qwen2.5-7B-Instruct como referencia | Modelos de 3–4 B u otros de 2026 | F3.1 ([ADR 0006](adr/0006-modelo-local-llama-cpp.md)) |
| NER | A comparar: Presidio+spaCy / clasificación de tokens / LLM | — | F3.2 |
| Técnica de ofuscación | Marcadores | Valores sintéticos | F2.2 ([ADR 0002](adr/0002-seudonimizacion-con-marcadores.md)) |
| Cifrado del historial y la bóveda | Opcional, con clave del llavero | Siempre; nunca guardar | F6.4 |
| Mejora de prompts por defecto | Apagada hasta que el A/B la justifique | Encendida | F4.7 |
| Perfil por defecto | Equilibrado | Estricto | F2.3 |
| Imágenes | Bloqueadas en v1.0 | OCR local desde la v1.0 | F7.6 |
| Proxy local | Fase 7 | Antes de la v1.0 | F7.1 |

## Decisiones tomadas

| Fecha | Decisión | Motivo |
|---|---|---|
| 2026-11-17 | Repositorio **separado** de DATAPILOT | Producto distinto, ciclo distinto, licencias y superficie de ataque distintas |
| 2026-11-17 | Primero documentación y plan; sin código hasta cerrar la Fase 0 | Pedido del dueño |
| 2026-11-17 | Repositorio privado | Pedido del dueño |
