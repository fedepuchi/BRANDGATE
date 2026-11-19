# Especialización en marketing

> **Estado:** borrador · 2026-11-17 · decidido por el dueño ese día. Los 20 [casos de uso](casos-de-uso-marketing.md) que cubren sus tareas, datos críticos, errores de prompt y temas legales fueron **confirmados el 2026-11-18** ([F0.7](../plan/fase-0-fundamentos.md#f07--definir-los-casos-de-uso-de-marketing)); lo que esta página lista y los casos no cubren (segmentación, guiones, SEO) se revisa al construir F4 y F5.
> Las referencias normativas de este documento provienen de conocimiento general y **no están verificadas**; no es asesoramiento legal (ver [docs/06](06-legal-y-cumplimiento.md)).

## Decisión

GatePilot **se especializa en marketing**. Se diseña, se nombra y se comunica para ese rubro y **no promete cobertura de otros** (finanzas, salud, jurídico, etc.).

- **Qué cambia:** el *contenido* de la aduana. El prompt base, el brief de arranque, las plantillas, el catálogo de errores de prompt, las categorías de datos críticos y los temas legales son los de marketing.
- **Qué no cambia:** el núcleo técnico (detección, políticas, bóveda, adaptador de proveedor) ni los principios y no-objetivos de [00-vision.md](00-vision.md). Los datos personales, las credenciales y las categorías especiales siguen protegiéndose igual.
- **Mercado e idiomas (decididos el 2026-11-18):** Panamá; interfaz y prompts en español neutro e inglés.
- **Uso general (decidido el 2026-11-18):** GatePilot no se ata a una plataforma ni a una aplicación concreta; los detectores específicos de plataformas son de mejor esfuerzo.
- **Tareas más frecuentes (2026-11-18):** imágenes, textos, y logos y colores de marca.
- **Cómo se organiza:** los contenidos de marketing viven en carpetas propias (`prompts/marketing-base.md`, `templates/marketing/`, paquetes legales en `packs/`). **No** se construye un sistema de «especialidades» intercambiables: no hace falta mientras el producto sea solo de marketing.

## Usuarios

| Usuario | Qué maneja | Qué le importa a la aduana |
|---|---|---|
| **Equipo de marketing de una empresa** (usuario objetivo) | CRM, listas de clientes, métricas internas, lanzamientos y precios aún no públicos, presupuestos | Que las listas y exportaciones no salgan crudas; que los lanzamientos y los resultados internos no se filtren |
| **Freelancer o community manager** (usuario objetivo) | Redes sociales, contenido, campañas chicas, a veces datos de un cliente | Calidad del prompt (voz de marca, canal, formato) y avisos de publicidad y derechos de autor |
| *Agencias que atienden a varias marcas* | Datos confidenciales de varios clientes | **Fuera de alcance por ahora.** La separación de datos entre clientes sería crítica y no está diseñada |
| *E-commerce o tienda online* | Datos de compradores, carritos, reseñas | **Fuera de alcance por ahora** |

## Tareas típicas (se valida en F0.7)

El dueño indicó el 2026-11-18 que lo que más pide a una IA es **hacer imágenes, hacer textos y hacer logos y colores para una marca**, y que el uso es **general, no atado a una plataforma**. Los 20 casos de ejemplo están en [casos-de-uso-marketing.md](casos-de-uso-marketing.md).

| Tarea | Ejemplo de pedido | Datos que suele rondar | Riesgo principal |
|---|---|---|---|
| **Imágenes** (posts, anuncios, producto) | «Genera una imagen de una taza de café sobre una mesa de madera, para un post» | Descripciones de producto, a veces personas o lanzamientos no públicos | Imagen de personas reales; imitar otra marca; ofertas sin vigencia en la imagen |
| **Identidad de marca** (logo, paleta, tipografías) | «Diseña un logo minimalista con montañas y una taza; propón 5 colores en hexadecimal» | Nombre de la marca; a veces datos de un cliente | Logos parecidos a marcas registradas; titularidad del diseño |
| Copy de anuncios (Meta, Google, TikTok…) | «Escribe 5 variantes de titular para esta promo» | Producto, precios, promoción | Afirmaciones que no se pueden sostener; falta de canal y límites |
| Correo y newsletter | «Redacta un mail de reactivación para esta lista» | **Listas de contactos**, segmentos | Datos personales; consentimiento |
| Redes sociales y calendario editorial | «Arma el calendario de junio» | Marca, lanzamientos | Lanzamientos no públicos |
| SEO y contenido | «Optimiza este artículo para estas palabras clave» | Palabras clave, URL, analítica | Bajo |
| Brief de campaña y estrategia | «Arma el brief de la campaña de otoño» | Objetivos, presupuesto, KPI | Confidencialidad |
| Análisis de métricas e informes | «Resume los resultados de esta campaña» (CSV) | **Exportaciones de plataformas y CRM**, métricas internas | Datos personales y confidenciales |
| Segmentación y buyer personas | «Define 3 segmentos a partir de estos clientes» | Datos de clientes | Inferencias sensibles (salud, situación económica) |
| Guiones y creatividades | «Escribe el guion de un video de 30 segundos» | Marca | Derechos de autor |
| Respuestas a clientes y reseñas | «Responde esta reseña negativa» | Nombres, reclamos | Datos personales de terceros |
| Landing pages y textos de producto | «Escribe la landing de este servicio» | Producto, precios | Afirmaciones comprobables |

## «Prompt inicial» de marketing

El dueño pidió que el prompt inicial sea de marketing. Se interpreta como **dos piezas** (decidido: «ambos») y una tercera pendiente:

### 1. Prompt base interno

Las instrucciones fijas de la IA local para **analizar y reescribir** con criterio de marketing. Vive en `prompts/marketing-base.md`, versionado y con pruebas. Contiene, a grandes rasgos: el rol, qué hace buena a una petición de marketing (objetivo, audiencia, canal, tono, propuesta de valor, llamado a la acción, restricciones), qué no se debe inventar y el formato de salida (JSON por esquema). Se mide con el corpus de marketing ([docs/11](11-evaluacion.md)).

### 2. Brief de arranque

Una plantilla guiada que el usuario ve al empezar. **Es opcional**: se puede saltear y escribir libre.

| Campo | Pregunta | Ejemplo |
|---|---|---|
| Objetivo | ¿Qué se quiere lograr y cómo se mide? | «Reactivar clientes inactivos; meta: 5 % de respuesta» |
| Audiencia | ¿A quién se dirige el mensaje? | «Clientes que no compran hace 6 meses» (sin listas ni datos personales) |
| Producto o servicio | ¿Qué se ofrece y qué lo diferencia? | «Plan anual con 20 % de descuento» |
| Canal y formato | ¿Dónde se publica y con qué límites? | «Correo, asunto de hasta 50 caracteres» |
| Tono y voz | ¿Cómo suena la marca? | «Cercano, sin tecnicismos» |
| Llamado a la acción | ¿Qué se quiere que hagan? | «Reservar una demo» |
| Restricciones | ¿Qué no se puede decir o usar? | «Sin palabras de urgencia falsa; sin comparar con competidores» |
| Idioma y variante | ¿En qué idioma se escribe? | «Español neutro» o «inglés» |

El brief **nunca pide datos personales**; si el usuario pega una lista de contactos, la aduana lo detecta como cualquier otro texto.

**Brief de imagen y de identidad de marca.** Para las tareas más frecuentes del dueño, el brief tiene campos propios: sujeto, estilo, composición, relación de aspecto, **texto exacto** que debe aparecer dentro de la imagen, **colores en hexadecimal**, uso previsto y restricciones (sin personas reales, sin marcas de terceros). Para un logo: nombre de la marca, concepto, sector, estilo y colores.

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
| `marketing.persona_real_en_imagen` | Pedidos de imágenes con el nombre o los rasgos de una persona real, o fotos de personas | IA local | Confirmar (Estricto: bloquear) |
| `marketing.marca_ajena` | Pedidos de copiar o imitar logos, estilos o campañas de otra marca | IA local | Aviso (confirmar si pide imitar un logo) |

Con el **plan gratuito** de Gemini el perfil efectivo es Estricto: se bloquean además los datos personales y confidenciales ([docs/07](07-proveedores-api.md)).

## Errores típicos de los prompts de marketing

Alimentan el catálogo de [docs/05](05-calidad-de-prompts.md).

| Problema | Señal | Acción |
|---|---|---|
| Sin objetivo ni KPI | «Escribe un post» | Preguntar qué se busca lograr |
| Sin audiencia | «Para nuestros clientes» | Preguntar a quién (buyer persona) |
| Sin canal ni formato | «Un texto para el anuncio» sin plataforma ni límite | Sugerir canal y límite de caracteres |
| Tono o voz sin definir | Sin indicación de estilo | Preguntar |
| Sin propuesta de valor ni diferenciales | «Vendé este producto» sin datos | Preguntar |
| Sin llamado a la acción | Pedido de copy sin acción deseada | Sugerir |
| Restricciones omitidas | Sin palabras prohibidas ni promesas vedadas | Preguntar |
| **Pide inventar** cifras, testimonios, estadísticas o precios | «Agrega un testimonio de un cliente» | **Avisar** del riesgo legal y de reputación |
| Pide copiar o imitar a la competencia | «Hacelo igual que la marca X» | Avisar (propiedad intelectual y competencia) |
| Variante de idioma sin definir | Mezcla de registros o idiomas | Preguntar |
| Muchas variantes sin criterio | «Dame 20 titulares» | Sugerir un criterio de comparación (prueba A/B) |
| Datos de una lista pegados en el prompt | Correos o teléfonos en el texto | La aduana lo trata como dato personal |
| **Imagen sin sujeto, estilo o formato** | «Hazme una imagen para el post» | Preguntar sujeto, estilo y relación de aspecto |
| **Texto dentro de la imagen sin darlo exacto** | «Que diga algo sobre la oferta» | Pedir el texto literal (los modelos de imagen fallan con textos largos) |
| **Colores sin códigos** | «Con los colores de la marca» | Pedir los códigos hexadecimales |
| **Logo sin concepto ni sector** | «Hazme un logo» | Preguntar nombre, concepto, sector y estilo |

## Temas legales propios del marketing

> **A validar con un abogado** (F0.6, F5.1, F5.5). Las normas citadas son de conocimiento general y pueden ser incompletas o haber cambiado.

| Tema | Qué se busca | Acción por defecto | Normas de referencia (a validar) |
|---|---|---|---|
| Uso de datos de contacto con fines publicitarios | Listas de clientes, bases de leads | Confirmar o bloquear | Ley 81 de 2019 y Decreto Ejecutivo 285 de 2021 (consentimiento previo, expreso e informado; oposición) |
| Comunicaciones comerciales no solicitadas | Pedidos de envío masivo | Aviso | Normas sobre mensajes comerciales y posible registro de exclusión publicitaria: **por identificar con el abogado** |
| Publicidad engañosa y afirmaciones comprobables | «El mejor», «100 % garantizado», «sin riesgo», promesas de resultados | Aviso | Ley 45 de 2007, arts. 58 a 64 (veracidad de la publicidad); ACODECO |
| Ofertas y promociones | Ofertas sin duración o sin unidades mínimas; anuncios que siguen publicados con el stock agotado; condiciones que no coinciden con la oferta | Aviso | Ley 45 de 2007, art. 64 y Decreto Ejecutivo 46 de 2009, art. 33 (a validar) |
| Testimonios y reseñas | Inventarlos o editarlos | Aviso | Prácticas comerciales desleales |
| Publicidad comparativa | Mencionar a competidores | Aviso | Ley 45 de 2007 (a validar) |
| Influencers y divulgación de publicidad | Contenido pago sin aclararlo | Aviso | Normas de publicidad y guías de plataformas |
| Propiedad intelectual de terceros | Marcas, imágenes, música, textos | Aviso | Derecho de autor y propiedad industrial de Panamá (normas por identificar) |
| Marcas y logos | Logos parecidos a marcas registradas; uso de marcas ajenas en el prompt o en la imagen | Aviso (confirmar si pide imitar un logo) | Propiedad industrial de Panamá, registro de marcas (normas por identificar) |
| Imagen y nombre de personas reales | Imágenes de personas identificables, famosos o menores | Confirmar (Estricto: bloquear) | Ley 81 de 2019 (imagen y datos biométricos) y normas sobre el derecho a la propia imagen (por identificar) |
| Titularidad del contenido generado | Quién tiene los derechos de un logo o una imagen creados con IA | Aviso informativo | Derecho de autor de Panamá y términos del proveedor (por identificar) |
| Menores | Publicidad dirigida a menores | Confirmar | Normas de protección de menores |
| Rubros regulados | Salud y medicamentos, finanzas, alcohol, tabaco, juegos de azar | Aviso reforzado | Normas sectoriales |
| Perfilamiento y decisiones automatizadas | Segmentación que infiere datos de personas | Aviso | Ley 81 de 2019 (a validar); el RGPD solo como referencia |
| Cookies y seguimiento | Medición, píxeles | Aviso | Ley 81 de 2019 (consentimiento para el seguimiento; a validar) |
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
| F1.4 / F6.2 | El adaptador y la interfaz reciben y muestran **imágenes generadas** |
| F2.5 | Las imágenes **de entrada** siguen bloqueadas por defecto en la v1.0 |
| F4.1 / F4.6 | Catálogo y plantillas para prompts de **imagen** e **identidad de marca** |
| F5.2 | Avisos de marcas, logos, imagen de personas y titularidad del contenido generado |

## Preguntas abiertas

1. **¿Se envía una instrucción de sistema de marketing a Gemini?** (propuesta: sí, opcional y visible) → F4.6.
2. **¿Entra el perfil de marca local en la v1.0?** (propuesta: «podría») → F4.6.
3. **Tareas y canales prioritarios**, con casos reales ficticios → F0.7.
4. **Idiomas y variantes:** *decidido el 2026-11-18:* **español neutro e inglés**; no se asume el español rioplatense.
5. **Mercados:** *decidido el 2026-11-18:* **solo Panamá**. La UE y otros países quedan fuera por ahora.
6. **Imágenes de entrada:** ¿se necesita adjuntar imágenes de referencia (logos propios, fotos de producto)? Hoy se bloquean en la v1.0 (riesgo de caras, documentos y datos dentro de la imagen) → F2.5 / F7.6.
7. **Imágenes de salida:** *decidido el 2026-11-18:* la v1.0 recibe y muestra imágenes generadas por Gemini, sin analizar los píxeles → F1.4, F6.2.
