# Legal y cumplimiento

> **Estado:** borrador de investigación · 2026-11-17 · **no es asesoramiento legal.**
> Las referencias normativas de este documento provienen de conocimiento general y **no han sido verificadas una por una**; se validan con un profesional en [F0.6](../plan/fase-0-fundamentos.md#f06--consultar-a-un-abogado-sobre-el-alcance-legal-de-la-app) y [F5.1](../plan/fase-5-legal-y-cumplimiento.md#f51--marco-normativo-por-jurisdicción-y-paquetes-de-reglas). Hasta entonces, no se debe mostrar ningún texto de este documento al usuario final como si fuera cierto.

**Jurisdicción de partida: Panamá** (decidido el 2026-11-18). La UE, otros países de Latinoamérica y Estados Unidos quedan fuera por ahora.

## Qué puede y qué no puede hacer GatePilot en lo legal

| Puede | No puede |
|---|---|
| Avisar cuando un prompt contiene datos personales, sensibles o de terceros | Determinar si el tratamiento es legal |
| Sugerir enviar el mínimo necesario (minimización) | Sustituir el consentimiento ni la base legal |
| Aplicar reglas de una jurisdicción (bloquear, ofuscar, pedir confirmación) | Garantizar el cumplimiento de una norma |
| Registrar qué se envió, cuándo y bajo qué reglas | Dar asesoramiento legal ni redactar contratos |
| Endurecer la política según el plan del proveedor | Sustituir la revisión de un profesional |

Toda frase de la interfaz sobre temas legales sale de una **lista única de textos aprobados** (F5.4 → F5.5).

## Marcos de referencia (a validar)

| Jurisdicción | Norma | Por qué importa |
|---|---|---|
| **Panamá** | Ley 81 de 2019 (26 de marzo) de Protección de Datos Personales y Decreto Ejecutivo 285 de 2021 (28 de mayo); autoridad: ANTAI | Consentimiento previo, expreso e informado; derechos de acceso, rectificación, cancelación, oposición y portabilidad; datos sensibles; transferencias transfronterizas |
| **Panamá** | Ley 45 de 2007 (consumidores y competencia), artículos 58 a 64 sobre publicidad, y Decreto Ejecutivo 46 de 2009; autoridad: ACODECO | Veracidad de la publicidad; ofertas y promociones |
| **Panamá** | Derecho de autor, propiedad industrial y secretos empresariales (normas por identificar con el abogado) | Pegar obras protegidas o pedir su reproducción; marcas; confidencialidad |
| Cualquiera | Acuerdos de confidencialidad, secreto profesional, normas internas de la empresa | Muchas veces pesan más que la ley |
| *Otros mercados* | Unión Europea (RGPD), otros países de Latinoamérica, Estados Unidos | **Fuera de alcance por ahora** (decisión del dueño, 2026-11-18) |

**Qué se verificó por búsqueda el 2026-11-18** (fuentes secundarias: guías de ANTAI, estudios jurídicos y prensa; **no se leyó el texto oficial** de la Gaceta Oficial):

- La Ley 81 es del 26 de marzo de 2019 y el Decreto Ejecutivo 285 del 28 de mayo de 2021 la reglamentó; la autoridad de control es ANTAI.
- El consentimiento es una de las bases de legitimación; para el marketing directo se lo interpreta como previo, expreso e informado. Los titulares tienen derechos de acceso, rectificación, cancelación, oposición y portabilidad.
- El decreto regula las transferencias transfronterizas de datos desde Panamá; **las condiciones exactas no se confirmaron.**
- Sobre publicidad: la Ley 45 de 2007 exige que los anuncios se ajusten a la verdad (art. 58); la publicidad de ofertas y promociones debe indicar su duración o el número mínimo de unidades (art. 64 y Decreto Ejecutivo 46 de 2009); ACODECO supervisa y sanciona la publicidad engañosa.
- Hay un anteproyecto de reforma de la Ley 45 para regular el comercio electrónico; **no se pudo confirmar su estado.**

**Sin confirmar:** el régimen exacto de datos sensibles, las condiciones de las transferencias transfronterizas, las normas sobre mensajes comerciales no solicitados y la existencia de un registro de exclusión publicitaria. Los paquetes de reglas llevan **versión y fecha** porque las normas cambian.

## Temas que detecta el módulo legal

| Tema | Qué se busca | Acción por defecto |
|---|---|---|
| **Datos de terceros** | Nombres y datos de empleados, clientes, pacientes, menores | Ofuscar + aviso |
| **Categorías especiales** | Salud, religión, política, sindicato, vida sexual, origen étnico, biométricos, genéticos | Confirmar (Estricto: bloquear) |
| **Transferencia internacional** | Cualquier dato personal que va a un proveedor fuera de la jurisdicción | Aviso según el paquete; confirmar si es de terceros |
| **Confidencialidad** | Marcas de NDA, secreto profesional, información privilegiada o reservada | Confirmar |
| **Propiedad intelectual** | Obra protegida pegada completa o pedido de reproducción íntegra | Aviso |
| **Asesoramiento regulado** | Consulta legal, médica o financiera | Aviso en la respuesta («no reemplaza a un profesional») |
| **Decisiones automatizadas sobre personas** | Selección de personal, crédito, despidos | Aviso |
| **Contenido ilícito o prohibido por el proveedor** | Usos que la política del proveedor veda | Bloquear o avisar |
| **Menores** | Datos de menores de edad | Confirmar (Estricto: bloquear) |

## Temas propios del marketing

GatePilot se especializa en marketing ([docs/14](14-especializacion-marketing.md)), por lo que el módulo legal pone el foco en: uso de datos de contacto con fines publicitarios, comunicaciones comerciales no solicitadas, publicidad engañosa y afirmaciones comprobables, testimonios y reseñas, publicidad comparativa, influencers, propiedad intelectual de terceros, menores, rubros regulados, perfilamiento y cookies, y —por las tareas más frecuentes del dueño— marcas y logos, imagen de personas reales y titularidad del contenido generado con IA. La tabla con las normas de referencia (todas **a validar**) está en [14-especializacion-marketing.md](14-especializacion-marketing.md#temas-legales-propios-del-marketing).

## Paquetes de reglas por jurisdicción

Un paquete es un archivo YAML versionado, con fuente y fecha de cada regla, que el motor de políticas combina con el perfil del usuario. Esbozo:

```yaml
pack: pa-ley81
version: 0.1.0-borrador
revisado: null            # fecha de la revisión legal; null = sin revisar
jurisdiccion: PA
reglas:
  - id: pa-sensibles
    categorias: [especial.salud, especial.religion, especial.politica]
    efecto: {accion_minima: confirmar}
    aviso: aviso.datos_sensibles      # clave de la lista de textos aprobados
    fuente: "Ley 81 de 2019"          # a verificar el artículo
  - id: pa-transferencia
    condicion: {proveedor_fuera_de_jurisdiccion: true, hay_datos_personales: true}
    efecto: {accion_minima: confirmar}
    aviso: aviso.transferencia_transfronteriza
    fuente: "Ley 81 de 2019 y Decreto Ejecutivo 285 de 2021"   # a verificar
  - id: pa-ofertas
    condicion: {categoria: marketing.oferta_sin_vigencia}
    efecto: {solo_aviso: true}
    aviso: aviso.oferta_sin_duracion
    fuente: "Ley 45 de 2007, art. 64"                           # a verificar
```

El paquete **no** puede relajar una decisión de las reglas generales: solo endurecer o agregar avisos.

## Proveedor y plan

Lo que el proveedor hace con los datos cambia según el plan. Un plan que usa el contenido para mejorar sus productos o que permite revisión humana **endurece** la política automáticamente. Detalle en [07-proveedores-api.md](07-proveedores-api.md).

## Responsabilidad y avisos de la propia app

- La app **muestra** un aviso permanente de que no da asesoramiento legal y de que la detección no es perfecta.
- Términos de uso y política de privacidad propios, revisados en F5.5 (aunque sea de uso personal, si algún día se distribuye hacen falta).
- Documentar qué datos trata la propia app (el texto en memoria, el registro de auditoría, la bóveda) y que no hay telemetría.

## Preguntas para el abogado (insumo de F0.6)

1. ¿Alcanza la seudonimización (marcadores reversibles) para enviar datos de terceros a un proveedor en el extranjero, o sigue siendo transferencia internacional de datos personales?
2. ¿Qué frases puede mostrar la app sin que parezcan asesoramiento o garantía de cumplimiento?
3. ¿Qué responsabilidad hay por un falso negativo (un dato que no se detectó y se envió)? ¿Qué debería decir la documentación?
4. Para profesionales con secreto profesional (abogados, médicos, contadores): ¿qué exigencias adicionales hay antes de usar una IA en la nube?
5. ¿La auditoría local de lo enviado es, en sí, un tratamiento de datos personales? ¿Qué retención conviene?
6. Si la app se distribuye a terceros: licencia, términos de uso, política de privacidad y responsabilidad.
7. ¿Qué cambia si el proveedor es Vertex AI con contrato empresarial en lugar de la API con clave personal?
8. ¿Cómo afectan a los paquetes los cambios normativos en trámite en Panamá (por ejemplo, el anteproyecto de reforma de la Ley 45 sobre comercio electrónico)?
9. En marketing: ¿qué se necesita para usar una base de clientes con fines publicitarios (consentimiento, oposición, baja) y qué debería advertir la app antes de enviar una lista de contactos a un proveedor en el extranjero (transferencia transfronteriza)?
10. ¿Qué afirmaciones publicitarias («el mejor», «garantizado», promesas de resultados) deberían disparar un aviso y cuáles pueden ser engañosas?
11. ¿Qué cuidados requieren los testimonios, las reseñas y los contenidos con influencers?
12. ¿Qué cambia si algún día las campañas se dirigen a personas fuera de Panamá?
13. ¿Existe en Panamá un registro de exclusión publicitaria o normas sobre mensajes comerciales no solicitados (correo, SMS, WhatsApp)?
14. ¿Qué exigen la Ley 45 de 2007 y su reglamentación para ofertas, promociones y catálogos, y qué avisos conviene mostrar?
15. ¿Qué condiciones fija el Decreto Ejecutivo 285 de 2021 para transferir datos personales a proveedores en el extranjero, y cuándo se cumplen con una seudonimización?

## Consulta preparada

El documento listo para enviar a un abogado panameño está en [consulta-legal-panama.md](consulta-legal-panama.md). Estado: **preparada, esperando a un profesional.**

## Resultado de la consulta

*(Se completa en F0.6: fecha, profesional, resumen, lista de afirmaciones permitidas y prohibidas. Sin datos confidenciales.)*
