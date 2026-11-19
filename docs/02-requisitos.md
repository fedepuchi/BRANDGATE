# Requisitos

> **Estado:** **priorizado y validado por el dueño el 2026-11-17** ([F0.1](../plan/fase-0-fundamentos.md#f01--validar-visión-alcance-y-principios)); los umbrales numéricos quedaron fijados el 2026-11-18 (F0.5)
> Prioridad: **M** = debe (v1.0) · **S** = debería · **C** = podría (Fase 7)

## Funcionales

| ID | Requisito | Prio. | Paso |
|---|---|---|---|
| RF-01 | Todo prompt pasa por la aduana antes de salir; no existe un camino de envío que la evite | M | F1.5 |
| RF-02 | Detectar con reglas validadas: tarjetas, cuentas bancarias, cédula, RUC, correo, teléfono, IP, claves de API, tokens, claves privadas, contraseñas | M | F2.1 |
| RF-03 | Detectar con IA local datos sensibles contextuales (salud, creencias, finanzas personales, menores, secretos de negocio) | M | F3.3 |
| RF-04 | Detectar nombres y direcciones (NER) | M | F3.2 |
| RF-05 | Ofuscar con marcadores consistentes y restituir los valores en la respuesta | M | F2.2, F6.2 |
| RF-06 | Motor de políticas configurable con perfiles (Personal, Equilibrado, Estricto) y excepciones del usuario | M | F2.3 |
| RF-07 | Mostrar siempre el texto exacto que se enviará y el motivo de cada cambio | M | F1.5, F6.1 |
| RF-08 | Detectar y explicar problemas de calidad del prompt | M | F4.2 |
| RF-09 | Preguntar lo esencial cuando falta, sin inventarlo | M | F4.3 |
| RF-10 | Proponer un prompt mejorado con diff, verificando que conserva el sentido y no agrega datos | M | F4.4, F4.5 |
| RF-11 | Detectar temas legales y aplicar paquetes de reglas de la jurisdicción elegida | M | F5.1, F5.2 |
| RF-12 | Endurecer la política según el plan del proveedor declarado por el usuario | M | F5.3 |
| RF-13 | Escanear adjuntos (Word, PowerPoint, Excel, CSV, PDF), incluidos metadatos y texto oculto | M | F2.5 |
| RF-14 | Detectar instrucciones ocultas o de inyección en textos pegados | S | F3.4 |
| RF-15 | Revisar la respuesta del proveedor (marcadores sin resolver, eco de datos, avisos) | M | F6.2 |
| RF-16 | Registro de auditoría local sin valores crudos, exportable | M | F2.6, F5.6 |
| RF-17 | Adaptador de proveedor intercambiable; Gemini primero | M | F1.4 |
| RF-18 | Clave de API en el llavero del sistema | M | F1.4 |
| RF-19 | Historial local de conversaciones, con borrado y cifrado opcional | M | F6.4 |
| RF-20 | Primer arranque guiado con descarga verificada del modelo | M | F6.5 |
| RF-21 | Actualizaciones desde la app, con vuelta atrás | S | F6.7 |
| RF-22 | Proxy local compatible con la API de Gemini/OpenAI | C | F7.1 |
| RF-23 | Más proveedores | C | F7.2 |
| RF-24 | Detección en imágenes (OCR, rostros, documentos) | C | F7.6 |
| RF-25 | Modo equipo con políticas compartidas | C | F7.4 |
| RF-26 | **Prompt base interno de marketing** para el analizador y el reescritor (versionado y con pruebas) | M | F4.6 |
| RF-27 | **Brief de arranque de marketing** (opcional) y selector del tipo de pedido | M | F4.6, F6.1 |
| RF-28 | Plantillas por tipo de pedido de marketing (anuncios, correo, redes, SEO, brief, métricas, informes…) | M | F4.6 |
| RF-29 | Detectar **bases de contactos** y datos de CRM; no enviar tablas crudas | M | F2.5 |
| RF-30 | Detectar credenciales de plataformas de marketing e identificadores publicitarios | M | F2.1 |
| RF-31 | Avisar de riesgos legales propios de marketing (consentimiento, publicidad engañosa, testimonios, menores, rubros regulados) | M | F5.2 |
| RF-32 | Perfil de marca local (voz, glosario, palabras prohibidas) | C | F4.6 |
| RF-33 | Instrucción de sistema de marketing hacia el proveedor (opcional y visible); **pendiente de decidir** | C | F4.6 |
| RF-34 | Recibir y mostrar **imágenes generadas** por el proveedor (marcadas como «generadas por IA»), sin análisis de píxeles; **confirmado por el dueño el 2026-11-18** | M | F1.4, F6.2 |
| RF-35 | Imágenes **de entrada** bloqueadas por defecto en la v1.0 | M | F2.5 |
| RF-36 | Prompts de imagen e identidad de marca (logo, paleta de colores): detección de problemas y plantillas propias | M | F4.1, F4.6 |
| RF-37 | Avisos legales sobre marcas y logos, imagen de personas reales y titularidad del contenido generado | M | F5.2 |

## No funcionales

| ID | Requisito | Objetivo (fijado en F0.5, 2026-11-18) |
|---|---|---|
| RNF-01 | **Privacidad:** el análisis es 100 % local; solo sale el texto saneado hacia el proveedor elegido; sin telemetría | Verificado por prueba automática de salida de red (F6.6) |
| RNF-02 | **Cerrado ante el fallo:** un error interno nunca resulta en un envío sin análisis | 0 caminos de envío sin aduana |
| RNF-03 | **Recall** en datos de formato fijo con validador (tarjeta, RUC, claves) | ≥ 99 % sobre el corpus |
| RNF-04 | **Recall** en nombres, direcciones y datos contextuales | ≥ 90 % (nombres/direcciones), ≥ 85 % (contextuales) |
| RNF-05 | **Precisión** global (poco ruido) | ≥ 90 %; avisos innecesarios en textos limpios ≤ 5 % |
| RNF-06 | **Latencia de reglas** | p95 < 0,5 s para prompts de hasta 5 000 caracteres |
| RNF-07 | **Latencia del análisis completo con IA local** | p50 < 8 s en PC con RTX 3060; < 15 s en Mac con Apple Silicon y 16 GB |
| RNF-08 | **Fidelidad de la reescritura** | 100 % de las reescrituras «trampa» rechazadas; 0 datos nuevos |
| RNF-09 | **Explicabilidad:** cada hallazgo y cada cambio tiene un motivo legible | 100 % |
| RNF-10 | **Plataformas:** Windows 10/11 de 64 bits con NVIDIA de 6 GB o más; macOS con Apple Silicon | Como DATAPILOT |
| RNF-11 | **Idiomas:** interfaz y prompts en español neutro e inglés | Corpus en ambos |
| RNF-12 | **Pruebas sin GPU ni red** (modelo y proveedor falsos); evaluaciones con modelo real, manuales | CI < 3 minutos |
| RNF-13 | **Licencias** de dependencias y modelos permisivas | Inventario `THIRD_PARTY_LICENSES.md` |
| RNF-14 | **Accesibilidad** de la interfaz (teclado, contraste, lector de pantalla) | Revisión en F6.1 |
| RNF-15 | **Sin ejecución de código del modelo** | Por diseño |

## Fuera de alcance de la v1.0

Ver los no-objetivos en [00-vision.md](00-vision.md#no-objetivos) y la [Fase 7](../plan/fase-7-extensiones.md). **Decidido en F0.1:** toda la Fase 7 queda fuera de la v1.0. Quedan como «deberían» (S) y se pueden recortar si hace falta tiempo: detección de inyección de instrucciones (RF-14) y actualizaciones desde la app (RF-21).
