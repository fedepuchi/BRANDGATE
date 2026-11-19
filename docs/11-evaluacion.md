# Evaluación

> **Estado:** los umbrales quedaron **fijados por el dueño el 2026-11-18** ([F0.5](../plan/fase-0-fundamentos.md#f05--definir-las-métricas-de-éxito-y-el-presupuesto-de-latencia)); las filas marcadas «propuesto» se confirman al llegar a su fase

Lo que no se mide no se puede prometer. Esta es la vara para decidir si una fase está terminada y si una función se activa por defecto.

## Qué se mide

| Área | Métrica | Dónde se usa |
|---|---|---|
| Detección de datos sensibles | Precisión, recall y F1 **por categoría**; lista de errores | F2.1, F3.2, F3.3, F3.6 |
| Falsos positivos en el uso normal | % de textos limpios que reciben avisos innecesarios | F3.5 |
| Inyección y evasión | % de ataques del conjunto señalados; ninguna rebaja de gravedad | F3.4 |
| Calidad del detector de prompts | Acuerdo con etiquetas humanas | F4.2 |
| Fidelidad de la reescritura | % de reescrituras trampa rechazadas; datos nuevos = 0 | F4.5 |
| Utilidad de la mejora | A/B ciego: respuesta al original vs. al mejorado; costo en tokens | F4.7 |
| Detección legal | Precisión y recall por tema | F5.2 |
| Latencia | p50 y p95 por etapa, en Mac y en la RTX 3060 | F3.6, F6.1 |
| Salida de red | Cantidad de canarios que aparecen en lo enviado (debe ser 0) | F6.6 |

## Umbrales fijados (F0.5)

| Métrica | Umbral |
|---|---|
| Recall, categorías de formato fijo con validador (tarjeta, RUC, claves) | ≥ 99 % |
| Recall, nombres y direcciones | ≥ 90 % |
| Recall, datos sensibles contextuales | ≥ 85 % |
| Precisión global | ≥ 90 % |
| Textos limpios con avisos innecesarios | ≤ 5 % |
| Reescrituras trampa rechazadas | 100 % |
| Canarios en lo enviado | 0 |
| Latencia de reglas (p95, 5 000 caracteres) | < 0,5 s |
| Latencia del análisis completo (p50) | < 8 s (RTX 3060) · < 15 s (Mac 16 GB) |
| **Mejora de prompts activada por defecto** (A/B ciego de 50 prompts de marketing, F4.7) | La versión mejorada **gana en ≥ 60 %** de los casos, **pierde en ≤ 15 %** y **no aumenta los tokens en más de 25 %**; si no se cumple, queda como opción apagada |
| Acuerdo del detector de problemas de prompt con etiquetas humanas (F4.2) | ≥ 80 % *(propuesto, se confirma en F4.2)* |
| Detector legal de marketing: precisión y recall (F5.2) | ≥ 85 % cada uno *(propuesto, se confirma en F5.2)* |

## Corpus

- **Sintético, siempre.** Generado con datos ficticios (generadores propios para los formatos de Panamá —cédula, RUC, cuentas, teléfonos— y plantillas propias). **Nunca se suben datos reales al repositorio**; si el dueño quiere probar con datos propios, se hace en local y fuera del repo (`.gitignore`).
- **Tipos de texto (de marketing):** briefs de campaña, listas de leads y exportaciones de CRM, copys de anuncios, newsletters, calendarios editoriales, métricas y exportaciones de plataformas, reseñas y respuestas a clientes, informes; y además correos, chats, logs, CSV y código.
- **Casos difíciles:** separadores raros, números que parecen cédula o RUC pero no lo son, datos en letras, mezcla de español e inglés, homoglifos, base64, texto partido en líneas.
- **Negativos puros:** textos sin datos sensibles, para medir falsos positivos.
- **Adversariales:** textos que intentan engañar a la aduana o a la respuesta (F3.4, F6.2).
- **Formato:** JSONL con texto, hallazgos esperados (posición y categoría) y metadatos; versionado.

## Canarios

Cadenas únicas e inconfundibles (por ejemplo `CANARIO-7f3a-…` dentro de un valor con formato válido) que se siembran en el corpus. Las pruebas de salida de red, de logs, de historial y de informes las buscan: si aparece una donde no debe, la prueba falla.

## Tipos de corrida

| Corrida | Con qué | Cuándo | Dónde |
|---|---|---|---|
| **Automática** | Reglas + modelo y proveedor falsos | En cada cambio | CI y local |
| **Con modelo real** | Modelo local real y corpus completo | Cada release y cada cambio de modelo o prompt | Manual (Mac y RTX 3060), al estilo de `eval_model.py` de DATAPILOT |
| **Con proveedor real** | Clave real y prompts no sensibles | Antes de cada release | Manual |

Para cada release se guarda un informe en `docs/evaluaciones/AAAA-MM-DD-*.md` con números, errores típicos y la decisión tomada. **Una pasada no es una tasa:** las evaluaciones con modelo real se repiten (como mínimo 3 pasadas) antes de publicar cifras.
