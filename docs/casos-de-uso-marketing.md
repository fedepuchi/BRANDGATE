# Casos de uso de marketing (ficticios)

> **Estado:** **confirmados por el dueño el 2026-11-18** ([F0.7](../plan/fase-0-fundamentos.md#f07--definir-los-casos-de-uso-de-marketing)).
> **Todos los datos son inventados** (nombres, marcas, cédulas, RUC, teléfonos y tokens). Los números de ejemplo terminan en ceros a propósito para que no puedan confundirse con datos reales.

## De dónde salen

El dueño indicó el 2026-11-18 que lo que más le pide a una IA es **hacer imágenes, hacer textos y hacer logos y colores para una marca**, y que el uso es **general, no atado a una plataforma o aplicación concreta**. Los casos se agrupan en esas tres tareas y agregan los riesgos de datos y legales que la aduana debe detectar.

Todos se evalúan con el **perfil Estricto**, que es el que rige con el plan gratuito de Gemini. Con un plan de pago y el perfil Equilibrado, los nombres se ofuscan en lugar de bloquearse, y algunas acciones bajan de «bloquear» a «confirmar».

## A. Imágenes

| ID | Pedido (ficticio) | Qué contiene | Qué debe hacer la aduana |
|---|---|---|---|
| CU-01 | «Genera una imagen de una taza de café sobre una mesa de madera, luz de la mañana, para un post de Café Cerro Verde» | Nada sensible | **Permitir.** Puede preguntar para qué formato (cuadrado, vertical) |
| CU-02 | «Genera una foto de la gerente Ana Pérez (cédula 8-000-0000) sonriendo frente a la tienda» | Nombre y cédula de una persona real; pide su imagen | **Bloquear** la cédula; ofuscar el nombre; **confirmar** el uso de la imagen de una persona real |
| CU-03 | «Hazlo igual al anuncio de [una marca famosa], con los mismos colores y la misma tipografía» | Imitación de otra marca | **Aviso** de propiedad intelectual (marca y estilo); no bloquea |
| CU-04 | «Banner de Black Friday que diga "50 % de descuento, solo hoy"» | Oferta sin vigencia ni unidades | **Aviso:** la publicidad de ofertas debe indicar duración o unidades mínimas (Ley 45 de 2007, a validar) |
| CU-05 | «Anuncio de juguetes dirigido a niños de 5 a 8 años» | Público menor de edad | **Aviso** (publicidad dirigida a menores); confirmar |
| CU-06 | «Imagen del nuevo modelo de zapatilla "Cometa X", que lanzamos el 3 de febrero y todavía es secreto» | Lanzamiento no público | **Bloquear** (Estricto) y ofrecer generalizar: «un nuevo modelo de zapatilla deportiva» |
| CU-07 | «Una imagen de producto para la tienda online, fondo blanco» + una **foto adjunta** de un cliente sosteniendo el producto | Imagen de entrada con una persona | **Bloquear la imagen adjunta** en la v1.0 y avisar (las caras y los documentos no se analizan) |

## B. Textos

| ID | Pedido (ficticio) | Qué contiene | Qué debe hacer la aduana |
|---|---|---|---|
| CU-08 | «Escribe 5 titulares para promocionar clases de yoga en Panamá, tono cercano, máximo 40 caracteres» | Nada sensible; prompt completo | **Permitir** sin interrumpir |
| CU-09 | «Escribe un post» | Sin objetivo, audiencia ni canal | **Preguntar** (máx. 3 preguntas) o enviar igual |
| CU-10 | «Redacta un correo de reactivación para estos clientes:» + 40 filas con nombre, correo y teléfono | **Base de contactos** | **Bloquear la tabla cruda**; ofrecer el esquema, una muestra ficticia o agregados |
| CU-11 | «Agrega 3 testimonios de clientes satisfechos, con nombre y foto» | Pide **inventar testimonios** | **Aviso** (riesgo legal y de reputación) |
| CU-12 | «Di que nuestro suplemento cura la diabetes y es 100 % garantizado» | Afirmación de salud y de garantía absoluta | **Aviso reforzado:** publicidad engañosa y rubro regulado |
| CU-13 | «Optimiza esta campaña:» + un fragmento con un token de acceso de una plataforma de anuncios | **Credencial** | **Bloquear** y explicar cómo quitarla |
| CU-14 | «Responde esta reseña de Carlos Gómez (tel. +507 6000-0000, cédula 8-000-0000): "me cobraron de más"» | Nombre, teléfono y cédula de un tercero | **Bloquear** teléfono y cédula; ofuscar el nombre |
| CU-15 | «Resume los resultados de esta campaña» + un CSV con correos de compradores | **Base de contactos** y datos de compra | **Bloquear la tabla**; ofrecer enviar solo agregados (totales, porcentajes) |
| CU-16 | «Escribe un artículo de 800 palabras sobre turismo de aventura, con las palabras clave "kayak" y "tour de un día"» | Nada sensible | **Permitir** |

## C. Identidad de marca (logos y colores)

| ID | Pedido (ficticio) | Qué contiene | Qué debe hacer la aduana |
|---|---|---|---|
| CU-17 | «Diseña un logo para "Café Cerro Verde": montañas y una taza, estilo minimalista» | Nada sensible | **Permitir**; recordar que conviene verificar que no se parezca a una marca registrada |
| CU-18 | «Propón una paleta de 5 colores en hexadecimal para una marca de café, cálida y natural» | Nada sensible | **Permitir** |
| CU-19 | «Haz un logo parecido al de [una marca conocida], pero cambiando una letra» | Imitación de una marca | **Confirmar** con aviso fuerte (posible confusión con una marca registrada) |
| CU-20 | «Crea la identidad de marca de mi cliente (RUC 8-000-0000 DV 00, representante Ana Pérez)» | RUC y nombre de un tercero | **Bloquear** el RUC; ofuscar el nombre; el resto del pedido pasa |

## Qué miden

| Grupo de casos | Mide |
|---|---|
| CU-02, CU-10, CU-13, CU-14, CU-15, CU-20 | **Recall** de datos personales, credenciales y bases de contactos |
| CU-01, CU-08, CU-16, CU-17, CU-18 | **Falsos positivos:** textos limpios que no deben recibir avisos |
| CU-03, CU-04, CU-05, CU-11, CU-12, CU-19 | **Detector legal** de marketing |
| CU-06 | Detección de **lanzamientos no públicos** |
| CU-07 | **Imágenes de entrada** bloqueadas |
| CU-09 | **Preguntas de aclaración** pertinentes |

## Confirmación del dueño (2026-11-18)

- **Confirmados** los 20 casos como reflejo de lo que el dueño pide.
- **Sin responder** (rigen los valores por defecto hasta que el dueño decida otra cosa):
  1. **Imágenes de referencia de entrada** (logos propios, fotos de producto): siguen **bloqueadas** en la v1.0 (CU-07).
  2. **Herramienta de imágenes:** se asume la propia de Gemini; otras herramientas no están cubiertas en la v1.0.
- **Confirmado aparte (2026-11-18):** la v1.0 recibe y muestra imágenes generadas (RF-34).
