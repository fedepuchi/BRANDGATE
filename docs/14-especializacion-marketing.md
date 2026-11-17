# Especialización en marketing

> **Estado:** borrador · 2026-11-17 · decidido por el dueño ese día; el detalle (tareas, datos críticos, temas legales) se valida en [F0.7](../plan/fase-0-fundamentos.md#f07--definir-los-casos-de-uso-de-marketing).
> Las referencias normativas de este documento provienen de conocimiento general y **no están verificadas**; no es asesoramiento legal (ver [docs/06](06-legal-y-cumplimiento.md)).

## Decisión

GatePilot **se especializa en marketing**. Se diseña, se nombra y se comunica para ese rubro y **no promete cobertura de otros** (finanzas, salud, jurídico, etc.).

- **Qué cambia:** el *contenido* de la aduana. El prompt base, el brief de arranque, las plantillas, el catálogo de errores de prompt, las categorías de datos críticos y los temas legales son los de marketing.
- **Qué no cambia:** el núcleo técnico (detección, políticas, bóveda, adaptador de proveedor) ni los principios y no-objetivos de [00-vision.md](00-vision.md). Los datos personales, las credenciales y las categorías especiales siguen protegiéndose igual.
- **Cómo se organiza:** los contenidos de marketing viven en carpetas propias (`prompts/marketing-base.md`, `templates/marketing/`, paquetes legales en `packs/`). **No** se construye un sistema de «especialidades» intercambiables: no hace falta mientras el producto sea solo de marketing.

## Usuarios

| Usuario | Qué maneja | Qué le importa a la aduana |
|---|---|---|
| **Equipo de marketing de una empresa** (usuario objetivo) | CRM, listas de clientes, métricas internas, lanzamientos y precios aún no públicos, presupuestos | Que las listas y exportaciones no salgan crudas; que los lanzamientos y los resultados internos no se filtren |
| **Freelancer o community manager** (usuario objetivo) | Redes sociales, contenido, campañas chicas, a veces datos de un cliente | Calidad del prompt (voz de marca, canal, formato) y avisos de publicidad y derechos de autor |
| *Agencias que atienden a varias marcas* | Datos confidenciales de varios clientes | **Fuera de alcance por ahora.** La separación de datos entre clientes sería crítica y no está diseñada |
| *E-commerce o tienda online* | Datos de compradores, carritos, reseñas | **Fuera de alcance por ahora** |

## Tareas típicas (se valida en F0.7)

| Tarea | Ejemplo de pedido | Datos que suele rondar | Riesgo principal |
|---|---|---|---|
| Copy de anuncios (Meta, Google, TikTok…) | «Escribí 5 variantes de titular para esta promo» | Producto, precios, promoción | Afirmaciones que no se pueden sostener; falta de canal y límites |
| Correo y newsletter | «Redactá un mail de reactivación para esta lista» | **Listas de contactos**, segmentos | Datos personales; consentimiento |
| Redes sociales y calendario editorial | «Armá el calendario de junio» | Marca, lanzamientos | Lanzamientos no públicos |
| SEO y contenido | «Optimizá este artículo para estas palabras clave» | Palabras clave, URL, analítica | Bajo |
| Brief de campaña y estrategia | «Armá el brief de la campaña de otoño» | Objetivos, presupuesto, KPI | Confidencialidad |
| Análisis de métricas e informes | «Resumí los resultados de esta campaña» (CSV) | **Exportaciones de plataformas y CRM**, métricas internas | Datos personales y confidenciales |
| Segmentación y buyer personas | «Definí 3 segmentos a partir de estos clientes» | Datos de clientes | Inferencias sensibles (salud, situación económica) |
| Guiones y creatividades | «Escribí el guion de un video de 30 segundos» | Marca | Derechos de autor |
| Respuestas a clientes y reseñas | «Respondé esta reseña negativa» | Nombres, reclamos | Datos personales de terceros |
| Landing pages y textos de producto | «Escribí la landing de este servicio» | Producto, precios | Afirmaciones comprobables |

## «Prompt inicial» de marketing

El dueño pidió que el prompt inicial sea de marketing. Se interpreta como **dos piezas** (decidido: «ambos») y una tercera pendiente:

### 1. Prompt base interno

Las instrucciones fijas de la IA local para **analizar y reescribir** con criterio de marketing. Vive en `prompts/marketing-base.md`, versionado y con pruebas. Contiene, a grandes rasgos: el rol, qué hace buena a una petición de marketing (objetivo, audiencia, canal, tono, propuesta de valor, llamado a la acción, restricciones), qué no se debe inventar y el formato de salida (JSON por esquema). Se mide con el corpus de marketing ([docs/11](11-evaluacion.md)).

### 2. Brief de arranque

Una plantilla guiada que el usuario ve al empezar. **Es opcional**: se puede saltear y escribir libre.

| Campo | Pregunta | Ejemplo |
|---|---|---|
| Objetivo | ¿Qué querés lograr y cómo se mide? | «Reactivar clientes inactivos; meta: 5 % de respuesta» |
| Audiencia | ¿A quién le hablás? | «Clientes que no compran hace 6 meses» (sin listas ni datos personales) |
| Producto o servicio | ¿Qué se ofrece y qué lo diferencia? | «Plan anual con 20 % de descuento» |
| Canal y formato | ¿Dónde se publica y con qué límites? | «Correo, asunto de hasta 50 caracteres» |
| Tono y voz | ¿Cómo suena la marca? | «Cercano, sin tecnicismos» |
| Llamado a la acción | ¿Qué querés que hagan? | «Reservar una demo» |
| Restricciones | ¿Qué no se puede decir o usar? | «Sin palabras de urgencia falsa; sin comparar con competidores» |
| Idioma y variante | ¿Qué español o qué idioma? | «Rioplatense» |

El brief **nunca pide datos personales**; si el usuario pega una lista de contactos, la aduana lo detecta como cualquier otro texto.

### 3. Instrucción de sistema hacia Gemini (**pendiente de decidir**)

¿Además se envía a Gemini una instrucción de sistema de marketing («actuá como especialista en marketing…»)? **Propuesta:** sí, opcional, estática, sin datos del usuario y **visible** en «Qué se enviará». Se decide en [F4.6](../plan/fase-4-mejora-de-prompts.md#f46--prompt-base-brief-y-plantillas-de-marketing).

### Perfil de marca (a confirmar)

Un perfil local y editable (voz, glosario, palabras prohibidas, público, afirmaciones permitidas) que se reutiliza entre pedidos para no repetirlo. Pasa por la aduana como cualquier texto y no contiene datos personales. Prioridad: «podría» (C); se decide en F4.6.

## Datos críticos propios de marketing

Se suman a la [taxonomía general](04-datos-sensibles.md#taxonomía) como familia `marketing`.

| Categoría | Ejemplos | Cómo se detecta | Acción por defecto (perfil Equilibrado) |
|---|---|---|---|
| `marketing.lista_contactos` | CSV, Excel o tabla pegada con correos, teléfonos o nombres en volumen | Reglas estructurales (cantidad de correos o teléfonos, columnas) | **Bloquear la tabla cruda**; ofrecer enviar el esquema, una muestra sintética o agregados |
| `marketing.crm` | Exportaciones del CRM, historial de compras, tickets | Estructura + IA local | Confirmar o bloquear |
| `marketing.id_publicitario` | `gclid`, `fbclid`, IDFA/GAID, identificadores de cookies, píxeles, ID de dispositivo | Reglas | Ofuscar |
| `marketing.credencial_plataforma` | Tokens y claves de Meta, Google Ads, Mailchimp, HubSpot, SendGrid y similares | Reglas (prefijos y formatos) | **Bloquear** |
| `marketing.lanzamiento` | Lanzamientos, campañas, precios y promociones no públicos | IA local + etiquetas del usuario | Confirmar |
| `marketing.finanzas_campana` | Presupuestos, tarifas, comisiones, retorno interno | IA local | Confirmar |
| `marketing.resultados` | Métricas internas sin publicar (costo por cliente, conversiones) | IA local | Aviso |
| `marketing.segmento_sensible` | Segmentos que infieren salud, situación económica, orientación u otras categorías especiales | IA local | Confirmar o bloquear |
| `marketing.menores` | Campañas o datos de público menor de edad | IA local | Confirmar |
| `marketing.testimonio` | Reseñas y testimonios con nombre | NER | Ofuscar |

Con el **plan gratuito** de Gemini el perfil efectivo es Estricto: se bloquean además los datos personales y confidenciales ([docs/07](07-proveedores-api.md)).

## Errores típicos de los prompts de marketing

Alimentan el catálogo de [docs/05](05-calidad-de-prompts.md).

| Problema | Señal | Acción |
|---|---|---|
| Sin objetivo ni KPI | «Escribí un post» | Preguntar qué se busca lograr |
| Sin audiencia | «Para nuestros clientes» | Preguntar a quién (buyer persona) |
| Sin canal ni formato | «Un texto para el anuncio» sin plataforma ni límite | Sugerir canal y límite de caracteres |
| Tono o voz sin definir | Sin indicación de estilo | Preguntar |
| Sin propuesta de valor ni diferenciales | «Vendé este producto» sin datos | Preguntar |
| Sin llamado a la acción | Pedido de copy sin acción deseada | Sugerir |
| Restricciones omitidas | Sin palabras prohibidas ni promesas vedadas | Preguntar |
| **Pide inventar** cifras, testimonios, estadísticas o precios | «Agregá un testimonio de un cliente» | **Avisar** del riesgo legal y de reputación |
| Pide copiar o imitar a la competencia | «Hacelo igual que la marca X» | Avisar (propiedad intelectual y competencia) |
| Variante de idioma sin definir | Mezcla de registros o idiomas | Preguntar |
| Muchas variantes sin criterio | «Dame 20 titulares» | Sugerir un criterio de comparación (prueba A/B) |
| Datos de una lista pegados en el prompt | Correos o teléfonos en el texto | La aduana lo trata como dato personal |

## Temas legales propios del marketing

> **A validar con un abogado** (F0.6, F5.1, F5.5). Las normas citadas son de conocimiento general y pueden ser incompletas o haber cambiado.

| Tema | Qué se busca | Acción por defecto | Normas de referencia (a validar) |
|---|---|---|---|
| Uso de datos de contacto con fines publicitarios | Listas de clientes, bases de leads | Confirmar o bloquear | Ley 25.326 (bancos de datos con fines de publicidad); RGPD (base legal, consentimiento, oposición) |
| Comunicaciones comerciales no solicitadas | Pedidos de envío masivo | Aviso | Normas sobre mensajes comerciales; registro «No llame» (Ley 26.951) |
| Publicidad engañosa y afirmaciones comprobables | «El mejor», «100 % garantizado», «sin riesgo», promesas de resultados | Aviso | Lealtad Comercial (Ley 22.802); Defensa del Consumidor (Ley 24.240) |
| Testimonios y reseñas | Inventarlos o editarlos | Aviso | Prácticas comerciales desleales |
| Publicidad comparativa | Mencionar a competidores | Aviso | Lealtad Comercial |
| Influencers y divulgación de publicidad | Contenido pago sin aclararlo | Aviso | Normas de publicidad y guías de plataformas |
| Propiedad intelectual de terceros | Marcas, imágenes, música, textos | Aviso | Ley 11.723; marcas (Ley 22.362) |
| Menores | Publicidad dirigida a menores | Confirmar | Normas de protección de menores |
| Rubros regulados | Salud y medicamentos, finanzas, alcohol, tabaco, juegos de azar | Aviso reforzado | Normas sectoriales |
| Perfilamiento y decisiones automatizadas | Segmentación que infiere datos de personas | Aviso | RGPD (art. 22 y categorías especiales) |
| Cookies y seguimiento | Medición, píxeles | Aviso | Normas de ePrivacy (UE) |
| Políticas de las plataformas de anuncios | Meta, Google y otras | Aviso informativo | Políticas de cada plataforma (cambian) |

## Cómo afecta al plan

| Paso | Cambio |
|---|---|
| **F0.7** (nuevo) | Definir los casos de uso de marketing con ejemplos ficticios y validar este documento |
| F2.1 | Detectar credenciales de plataformas de marketing, identificadores publicitarios y parámetros de seguimiento |
| F2.4 | El corpus sintético se centra en textos de marketing |
| F2.5 | Detectar bases de contactos y no enviar tablas crudas |
| F3.3 | Categorías contextuales propias de marketing |
| F4.1 / F4.3 / F4.4 | Catálogo, preguntas y reescritura con criterio de marketing; no inventar cifras ni testimonios |
| **F4.6** | Pasa a ser «Prompt base, brief y plantillas de marketing» (tamaño L) |
| F4.7 | La evaluación A/B usa prompts de marketing |
| F5.1 / F5.2 | Reglas y detector legal de marketing |
| F6.1 | Pantalla de inicio con el brief |

## Preguntas abiertas

1. **¿Se envía una instrucción de sistema de marketing a Gemini?** (propuesta: sí, opcional y visible) → F4.6.
2. **¿Entra el perfil de marca local en la v1.0?** (propuesta: «podría») → F4.6.
3. **Tareas y canales prioritarios**, con casos reales ficticios → F0.7.
4. **Idiomas y variantes:** ¿solo español rioplatense, o también neutro e inglés? → F0.7.
5. **Mercados:** ¿solo Argentina o también otros países? Cambia las reglas legales → F0.2 y F5.1.
