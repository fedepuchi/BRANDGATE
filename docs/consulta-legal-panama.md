# Consulta legal: uso de una IA en la nube con datos personales (Panamá)

> **Documento listo para enviar a un abogado** (paso [F0.6](../plan/fase-0-fundamentos.md#f06--consultar-a-un-abogado-sobre-el-alcance-legal-de-la-app)). Preparado el 2026-11-18. **No contiene datos personales ni confidenciales** de nadie.
> Estado: **preparada, esperando respuesta de un profesional.** Un abogado panameño de protección de datos y publicidad debe validarla; ninguna parte de este documento es asesoramiento legal.

## 1. Qué es el proyecto

**GatePilot** es una aplicación de escritorio, en desarrollo, para personas y equipos de **marketing**. Funciona como una «aduana» local entre la persona y una API de inteligencia artificial en la nube (Gemini, de Google):

1. La persona escribe un pedido (por ejemplo, «escribe un correo de reactivación» o «crea un logo»).
2. Un modelo de IA que corre **en la propia computadora** revisa el texto **antes de enviarlo**. Su objetivo esencial es que **no salgan datos personales** hacia la API.
3. Si encuentra datos personales o secretos, los bloquea o los sustituye por marcadores (por ejemplo `[PERSONA_1]`), y recién entonces envía el texto a Google.
4. La respuesta vuelve y los marcadores se restituyen **en la computadora** de la persona.

Además, la aplicación sugiere mejoras al pedido y muestra avisos sobre temas legalmente delicados de la publicidad (por ejemplo, promesas que podrían ser engañosas o el uso de datos de contacto).

**Qué no hace:** no determina si algo es legal, no reemplaza el consentimiento ni a un abogado, y no garantiza detectar todos los datos personales.

## 2. Mercado, usuarios y datos

- **Mercado:** Panamá. Otros países, por ahora, no.
- **Usuarios previstos:** el desarrollador (uso propio) y, más adelante, equipos de marketing de empresas y freelancers.
- **Datos que podrían aparecer en los pedidos:** nombres, cédulas, RUC, teléfonos, correos, cuentas bancarias, listas de clientes o de contactos, reseñas de clientes, lanzamientos y precios no públicos, imágenes generadas con IA.
- **Dónde se procesan:** el análisis se hace en la computadora del usuario. Solo el texto ya depurado se envía a Google.
- **Registros locales:** la aplicación guarda en la computadora del usuario un registro de lo que se envió (sin los datos personales en claro) y, de forma opcional, el historial de conversaciones.

## 3. Lo que dicen los términos del proveedor (verificado el 2026-11-18)

Fuente: *Gemini API Additional Terms of Service*, versión «Effective March 23, 2026», y páginas relacionadas de Google. Lectura de las páginas oficiales; **conviene que el abogado las lea directamente.**

| Tema | Plan gratuito | Plan de pago |
|---|---|---|
| Uso del contenido para mejorar productos de Google | **Sí** | **No** (se rige por el anexo de procesamiento de datos) |
| Revisión humana | **Sí**, según los términos | No indicada |
| Advertencia de los términos | «No enviar información sensible, confidencial o personal» | — |
| Registro y retención | — | Google guarda prompts y respuestas por un tiempo limitado para detectar usos prohibidos y por obligaciones legales; **no indica un plazo fijo**; pueden almacenarse o cachearse **en cualquier país** donde Google o sus agentes tengan instalaciones |
| Excepciones | — | Algunas funciones (búsqueda y mapas de Google como fuente) guardan datos 30 días |

**Decisión actual del proyecto:** se usa el **plan gratuito**; por eso la aplicación se configura para que **ningún dato personal salga** (los identificadores se bloquean y los nombres se sustituyen por marcadores). Se pasará a un plan de pago en el futuro, sin fecha.

## 4. Marco normativo identificado (sin validar)

Resultado de una búsqueda en fuentes secundarias (guías de ANTAI, estudios jurídicos y prensa). **No se leyó el texto oficial de la Gaceta Oficial.** Se pide al abogado que confirme o corrija:

| Norma | Qué se entiende | Qué falta confirmar |
|---|---|---|
| **Ley 81 de 2019** (26 de marzo) de Protección de Datos Personales y **Decreto Ejecutivo 285 de 2021** (28 de mayo); autoridad: **ANTAI** | Consentimiento previo, expreso e informado; derechos de acceso, rectificación, cancelación, oposición y portabilidad; regula las transferencias transfronterizas | Régimen de datos sensibles; condiciones exactas de transferencia a un proveedor en el extranjero; si la seudonimización cambia el análisis |
| **Ley 45 de 2007**, arts. 58 a 64 (publicidad) y **Decreto Ejecutivo 46 de 2009**, art. 33; autoridad: **ACODECO** | Los anuncios deben ajustarse a la verdad; las ofertas deben indicar duración o unidades mínimas; el anuncio debe retirarse al agotarse el stock | Alcance exacto para contenido en redes sociales y por correo |
| **Comercio electrónico** | Existe un anteproyecto para reformar la Ley 45 | Estado actual |
| **Mensajes comerciales no solicitados** | No se encontró información | Si hay normas y si existe un registro de exclusión publicitaria |
| **Derecho de autor, propiedad industrial (marcas) y secretos empresariales** | No se identificaron las normas | Normas aplicables y alcance |

## 5. Preguntas para el abogado

**Datos personales**

1. ¿Alcanza la **seudonimización** (sustituir datos por marcadores reversibles que solo conserva el usuario) para enviar texto a un proveedor en el extranjero, o sigue siendo una **transferencia transfronteriza** de datos personales? ¿Qué exige el Decreto Ejecutivo 285 de 2021?
2. ¿Qué datos de la Ley 81 son «sensibles» y qué obligaciones adicionales hay?
3. Si la aplicación **bloquea** el envío de datos personales, ¿queda fuera de las obligaciones de transferencia? ¿Y el registro local de auditoría (sin datos en claro) es en sí un tratamiento de datos?
4. Para usar una **base de clientes con fines publicitarios**: ¿qué se necesita (consentimiento, oposición, baja)? ¿Qué debería advertir la aplicación antes de enviar una lista de contactos?
5. ¿Existe en Panamá un **registro de exclusión publicitaria** o normas sobre mensajes comerciales no solicitados (correo, SMS, WhatsApp)?

**Publicidad**

6. ¿Qué exigen la **Ley 45 de 2007** y su reglamentación para **ofertas, promociones y catálogos**? ¿Qué avisos conviene mostrar?
7. ¿Qué afirmaciones publicitarias («el mejor», «garantizado», promesas de resultados, afirmaciones de salud) deberían disparar un aviso?
8. ¿Qué cuidados requieren los **testimonios, reseñas e influencers**?
9. ¿Qué normas aplican a publicidad **dirigida a menores** y a **rubros regulados** (salud, finanzas, alcohol, juegos de azar)?

**Propiedad intelectual e imágenes**

10. ¿Qué riesgos hay al generar **logos e imágenes con IA** (parecido con marcas registradas, imitación del estilo de otra marca, imagen de personas reales)?
11. ¿Quién tiene los **derechos** sobre un logo o una imagen creados con IA, según la ley panameña y los términos del proveedor?

**Responsabilidad y distribución de la aplicación**

12. ¿Qué **frases** puede mostrar la aplicación sin que parezcan asesoramiento legal o garantía de cumplimiento?
13. ¿Qué responsabilidad hay por un **falso negativo** (un dato personal que no se detectó y se envió)? ¿Qué debería decir la documentación?
14. Si algún día se **distribuye a terceros** (equipos o clientes): ¿qué necesita (términos de uso, política de privacidad, licencia, responsabilidad)?
15. ¿Qué cambia si las campañas se dirigen a personas **fuera de Panamá**?

## 6. Qué se espera de la respuesta

- Una lista de lo que la aplicación **puede afirmar** y **no puede afirmar** (afirmaciones prohibidas).
- Las normas aplicables, con su **artículo exacto**, para citarlas en los paquetes de reglas.
- Si conviene tener un **abogado de referencia** durante el desarrollo y en el lanzamiento.

## 7. Qué no incluir en esta consulta

Datos reales de clientes, de personas o de empresas; credenciales; ni capturas de la aplicación con datos reales.

## Resultado de la consulta

*(Se completa cuando responda el profesional: fecha, nombre o estudio, resumen de las respuestas y lista de afirmaciones permitidas y prohibidas. Sin datos confidenciales.)*
