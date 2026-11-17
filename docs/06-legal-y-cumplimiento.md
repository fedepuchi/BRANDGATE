# Legal y cumplimiento

> **Estado:** borrador de investigación · 2026-11-17 · **no es asesoramiento legal.**
> Las referencias normativas de este documento provienen de conocimiento general y **no han sido verificadas una por una**; se validan con un profesional en [F0.6](../plan/fase-0-fundamentos.md#f06--consultar-a-un-abogado-sobre-el-alcance-legal-de-la-app) y [F5.1](../plan/fase-5-legal-y-cumplimiento.md#f51--marco-normativo-por-jurisdicción-y-paquetes-de-reglas). Hasta entonces, no se debe mostrar ningún texto de este documento al usuario final como si fuera cierto.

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
| Argentina | Ley 25.326 de Protección de los Datos Personales y su decreto reglamentario; autoridad: AAIP | Datos personales, datos sensibles, consentimiento, transferencia internacional |
| Argentina | Propiedad intelectual (Ley 11.723) | Pegar obras protegidas o pedir su reproducción |
| Argentina | Confidencialidad sobre información y productos (Ley 24.766) | Secretos comerciales |
| Unión Europea / EEE | RGPD | Categorías especiales (art. 9), transferencias a terceros países, la seudonimización sigue siendo dato personal, decisiones automatizadas |
| Estados Unidos | Normas sectoriales (HIPAA, GLBA) y estatales (p. ej. California) | Fuera del alcance inicial |
| Cualquiera | Acuerdos de confidencialidad, secreto profesional, normas internas de la empresa | Muchas veces pesan más que la ley |

**Estado de la reforma argentina (verificado por búsqueda el 2026-11-17):** hay al menos tres proyectos en la Cámara de Diputados que reforman o reemplazan la Ley 25.326 (entre ellos el 3397-D-2026, presentado en julio de 2026); no se pudo confirmar su estado de tratamiento. Los paquetes de reglas llevan **versión y fecha** por este motivo.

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

GatePilot se especializa en marketing ([docs/14](14-especializacion-marketing.md)), por lo que el módulo legal pone el foco en: uso de datos de contacto con fines publicitarios, comunicaciones comerciales no solicitadas, publicidad engañosa y afirmaciones comprobables, testimonios y reseñas, publicidad comparativa, influencers, propiedad intelectual de terceros, menores, rubros regulados, perfilamiento y cookies. La tabla con las normas de referencia (todas **a validar**) está en [14-especializacion-marketing.md](14-especializacion-marketing.md#temas-legales-propios-del-marketing).

## Paquetes de reglas por jurisdicción

Un paquete es un archivo YAML versionado, con fuente y fecha de cada regla, que el motor de políticas combina con el perfil del usuario. Esbozo:

```yaml
pack: ar-25326
version: 0.1.0-borrador
revisado: null            # fecha de la revisión legal; null = sin revisar
jurisdiccion: AR
reglas:
  - id: ar-sensibles
    categorias: [especial.salud, especial.religion, especial.politica]
    efecto: {accion_minima: confirmar}
    aviso: aviso.datos_sensibles      # clave de la lista de textos aprobados
    fuente: "Ley 25.326, art. 2 y 7"  # a verificar
  - id: ar-transferencia
    condicion: {proveedor_fuera_de_jurisdiccion: true, hay_datos_personales: true}
    efecto: {accion_minima: confirmar}
    aviso: aviso.transferencia_internacional
    fuente: "Ley 25.326, art. 12"     # a verificar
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
8. ¿Cómo afecta la reforma de la Ley 25.326 en trámite al diseño de los paquetes?
9. En marketing: ¿qué se necesita para usar una base de clientes con fines publicitarios (consentimiento, baja, registros como «No llame») y qué debería advertir la app antes de enviar una lista de contactos a un proveedor en el extranjero?
10. ¿Qué afirmaciones publicitarias («el mejor», «garantizado», promesas de resultados) deberían disparar un aviso y cuáles pueden ser engañosas?
11. ¿Qué cuidados requieren los testimonios, las reseñas y los contenidos con influencers?
12. ¿Qué cambia si las campañas se hacen en otros países además de la Argentina?

## Resultado de la consulta

*(Se completa en F0.6: fecha, profesional, resumen, lista de afirmaciones permitidas y prohibidas. Sin datos confidenciales.)*
