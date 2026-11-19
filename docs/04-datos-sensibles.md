# Datos sensibles y personales

> **Estado:** borrador · 2026-11-17 · se implementa en las Fases 2 y 3

## Taxonomía

La taxonomía es un árbol de categorías (`familia.tipo`) que usan los hallazgos, las políticas y los paquetes legales.

| Familia | Ejemplos | Cómo se detecta | Gravedad típica |
|---|---|---|---|
| `identificador` | Cédula de identidad personal, RUC, pasaporte, correo, teléfono, dirección postal, nombre completo, fecha de nacimiento | Reglas con validador donde existe; contexto; NER para nombres y direcciones | media–alta |
| `financiero` | Tarjeta (Luhn), CVV, número de cuenta bancaria, IBAN, pagos móviles, saldos y sueldos | Reglas con checksum donde existe; contexto | alta |
| `credencial` | Claves de API, tokens, contraseñas, claves privadas, cadenas de conexión, URL con usuario y clave | Reglas, patrones conocidos, entropía | crítica |
| `especial` | Salud, vida sexual, origen étnico o racial, opiniones políticas, convicciones religiosas o filosóficas, afiliación sindical, datos biométricos y genéticos, antecedentes penales | IA local (contexto) | alta–crítica |
| `tercero` | Datos de empleados, clientes, pacientes, menores | IA local (contexto) | media–alta |
| `confidencial` | Contratos, precios, planes, código propietario, información bajo acuerdo de confidencialidad | IA local + etiquetas del usuario | media–alta |
| `tecnico` | IP internas, nombres de equipos, rutas con el usuario, metadatos de archivos (autor, empresa) | Reglas | baja–media |
| `inyeccion` | Instrucciones dirigidas al modelo dentro de un texto pegado | Reglas + IA local | media–alta |

> **Datos «sensibles» en la normativa de Panamá:** la Ley 81 de 2019 distingue una categoría de datos sensibles: los que se refieren a la esfera íntima de la persona o cuyo uso indebido puede generar discriminación o un riesgo grave (por ejemplo, origen racial o étnico, creencias religiosas, filosóficas o morales, afiliación sindical, opiniones políticas, salud, vida u orientación sexual, datos genéticos y biométricos). **Esta enumeración es de conocimiento general y no está verificada contra el texto oficial.** Se valida en [F5.1](../plan/fase-5-legal-y-cumplimiento.md#f51--marco-normativo-por-jurisdicción-y-paquetes-de-reglas).

## Datos propios de marketing

El rubro agrega una familia de categorías (`marketing.*`) a la taxonomía: **bases de contactos y exportaciones de CRM**, identificadores publicitarios (`gclid`, `fbclid`, IDFA/GAID), credenciales de plataformas (Meta, Google Ads, Mailchimp, HubSpot, SendGrid…), lanzamientos y precios no públicos, presupuestos, métricas internas, segmentos que infieren datos sensibles, público menor de edad y testimonios con nombre. El detalle, la forma de detección y la acción por defecto de cada una están en [14-especializacion-marketing.md](14-especializacion-marketing.md#datos-críticos-propios-de-marketing).

La regla más importante: **una tabla con muchos contactos no se envía cruda.** Se ofrece enviar el esquema, una muestra sintética o resultados agregados.

## Detectores deterministas (Fase 2)

| Detector | Validación | Palabras de contexto (español) |
|---|---|---|
| Tarjeta | Luhn + prefijos de red + longitud | «tarjeta», «visa», «vencimiento», «cvv» |
| Cuenta bancaria | Longitud y formato según el banco; **sin dígito verificador público**, por lo que exige contexto; formatos a confirmar en F2.1 | «cuenta», «transferir a», «ACH», «depositar» |
| Pagos móviles | Número de teléfono asociado + contexto (p. ej. Yappy; a confirmar) | «yappy», «pago móvil» |
| Cédula de identidad personal | Formato provincia-tomo-asiento (`8-123-4567`) y variantes (`PE`, `E`, `N` y otras); **sin dígito verificador público**, por lo que se exige contexto; formatos a confirmar en F2.1 | «cédula», «identidad personal», «documento» |
| RUC | Número de cédula o de persona jurídica + **dígito verificador (DV)** de dos cifras; algoritmo del DV a confirmar | «ruc», «dv», «contribuyente» |
| Correo | RFC simplificado | «mail», «correo» |
| Teléfono | Formatos de Panamá (+507) e internacionales; formatos exactos a confirmar en F2.1 | «tel», «cel», «whatsapp» |
| IP / MAC | Formato y rangos | — |
| Claves de API | Prefijos conocidos (p. ej. `AIza…` de Google, `AKIA…` de AWS, `ghp_…` de GitHub, `xox…` de Slack), JWT, PEM | «api key», «token», «secret» |
| Contraseña en texto | Patrones «clave/contraseña/password: valor» | «contraseña», «clave», «password» |
| Entropía | Cadenas largas de alta entropía no reconocidas, como última capa | — |

Los prefijos concretos de claves se mantienen en un archivo de datos, no en el código, y se revisan en cada release.

**Falsos positivos conocidos:** números de pedido que parecen cédula o RUC, códigos de producto, fechas, hashes de commits. Se reducen con validadores, contexto y la lista de excepciones del usuario.

## Técnica de ofuscación

| Técnica | Qué es | A favor | En contra |
|---|---|---|---|
| **Marcadores** (`[PERSONA_1]`) | Sustituir por una etiqueta consistente | Simple, reversible, el modelo entiende que es un dato oculto | El formato se pierde; el modelo puede alterar la etiqueta |
| **Valores sintéticos** | Sustituir por un valor falso con el mismo formato | Conserva el formato (útil para validar o transformar) | Puede confundirse con un dato real; la restitución es más delicada |
| **Generalización** | «Persona de 30–40 años de Rosario» | Útil para análisis | Pierde precisión; no es reversible |
| **Eliminación** | Quitar el dato | Máxima protección | Puede romper la tarea |

**Propuesta ([ADR 0002](adr/0002-seudonimizacion-con-marcadores.md)):** marcadores por defecto; valores sintéticos solo como opción para los pedidos en que el formato importa.

### Bóveda

- Guarda la correspondencia `marcador ↔ valor` **por conversación**, en memoria. Persistirla es opcional y va cifrada con una clave del llavero del sistema.
- El mismo valor recibe siempre el mismo marcador dentro de una conversación, así el modelo puede razonar sobre «la misma persona».
- Marcadores con tipo y número (`[CUENTA_2]`) para que la respuesta sea legible y verificable.

### Rehidratación

- Se restituye el valor original en la respuesta, también cuando el texto llega en *streaming* (un marcador puede venir partido entre dos fragmentos).
- Tolerancia a variaciones (mayúsculas, plural, comillas). Un marcador desconocido se deja como está y se avisa.
- **No se restituye dentro de URLs ni de imágenes:** una respuesta hostil podría armar un enlace con el valor para filtrarlo ([docs/10](10-seguridad-y-amenazas.md)).

## Límites que deben decirse en voz alta

- **Seudonimizar no es anonimizar.** La combinación de datos que quedan (cargo + empresa + ciudad + fecha) puede identificar a una persona. En muchos regímenes, el dato seudonimizado sigue siendo dato personal.
- **Ningún detector es perfecto.** Hay falsos negativos. La vista de «esto es lo que se enviará» existe por eso.
- **El proveedor ve el texto saneado.** El resto (la intención, el tema, los datos no detectados) llega igual.

## Excepciones y retroalimentación

- Lista de «siempre seguro» (por ejemplo, el correo propio) y de «siempre proteger» (por ejemplo, el nombre de un cliente).
- «Esto no era un dato sensible» agrega una excepción local; no entrena ningún modelo.
