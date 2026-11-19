# Visión

> **Estado:** **validado por el dueño el 2026-11-17** ([F0.1](../plan/fase-0-fundamentos.md#f01--validar-visión-alcance-y-principios)). Los cambios posteriores se anotan en «Decisiones de la validación», al final.

## El problema

Escribir a una IA en la nube es fácil, y justamente por eso se hacen tres cosas que salen caras:

1. **Se envía lo que no se debería.** Una exportación del CRM con correos y teléfonos de clientes, una lista de leads, el brief de un lanzamiento que todavía no es público, los resultados internos de una campaña o la clave de la cuenta de anuncios. Una vez enviado, ya está en servidores de un tercero, sujeto a *sus* condiciones.
2. **Se escribe mal el prompt.** Sin objetivo ni audiencia, sin canal ni tono de marca, con dos pedidos mezclados. El resultado es un copy genérico, una segunda vuelta y más tokens gastados.
3. **No se sabe qué implica legalmente.** ¿Esos contactos aceptaron recibir publicidad? ¿Esa promesa del anuncio se puede sostener? ¿El plan gratuito usa lo que se envía para mejorar sus productos? Casi nadie lo mira antes de apretar «enviar».

## La propuesta

**GatePilot es una aduana local entre la persona y la API, especializada en marketing.** Un modelo de IA que corre en la computadora del usuario (sin enviar nada afuera) revisa cada prompt **antes** de que salga, y hace tres trabajos:

| Función | Qué hace | Cómo lo hace |
|---|---|---|
| **Proteger** | Detecta datos personales, financieros, credenciales y secretos de negocio; los ofusca con marcadores reversibles o bloquea el envío | Reglas con validadores + IA local; política configurable |
| **Mejorar** | Detecta errores del prompt (falta de objetivo, audiencia, canal o tono de marca…), pregunta lo esencial y propone una versión mejor con un diff | IA local con verificación de fidelidad y aprobación del usuario |
| **Cumplir** | Avisa de temas legalmente delicados según la jurisdicción y endurece la política según el plan del proveedor | Paquetes de reglas por jurisdicción + clasificador local |

Y el camino de vuelta: la respuesta de la API se revisa y los valores originales se **restituyen en local**, de modo que el proveedor nunca los ve y el usuario recibe una respuesta completa.

## Especialización: marketing

**Decidido el 2026-11-17: GatePilot es solo para marketing** y no promete cobertura de otros rubros. El núcleo (detección, políticas, bóveda) es el mismo; cambian los contenidos: el prompt base interno, el brief de arranque, las plantillas, los errores típicos de prompt, los datos críticos y los temas legales. Detalle en [14-especializacion-marketing.md](14-especializacion-marketing.md).

## Para quién

- **Usuario inicial:** el propio dueño del proyecto (en Panamá), que usa la API de Gemini, desarrolla en Mac y usa una PC con Windows y RTX 3060. Hoy usa el **plan gratuito** de la API (ver «Decisiones de la validación»).
- **Usuarios siguientes (decidido en F0.1: «yo primero, luego equipos»; rubro precisado después):** **equipos de marketing de una empresa** y **freelancers o community managers**, que manejan listas de clientes, métricas y lanzamientos no públicos y quieren usar IA en la nube sin mandarle esos datos. Quedan fuera, por ahora, las agencias que atienden a varias marcas y los e-commerce. La v1.0 se diseña para que ese paso sea posible, pero no incluye todavía modo equipo, soporte ni distribución a terceros.

## Principios

1. **Local primero.** El análisis nunca sale de la máquina. Lo único que cruza hacia afuera es el texto ya saneado que el usuario envía a su proveedor.
2. **Las reglas deciden; la IA aconseja.** El modelo local propone hallazgos; la decisión final la toma un motor de políticas determinista. Un texto no puede convencer a la aduana de relajarse ([ADR 0001](adr/0001-reglas-deciden-ia-aconseja.md)).
3. **Cerrado ante el fallo.** Si algo falla (el modelo no carga, el análisis da error), no se envía nada o se aplica la acción más restrictiva.
4. **Transparencia.** El usuario siempre puede ver *exactamente* qué se va a enviar y por qué.
5. **El usuario manda.** La aduana informa y propone; las decisiones que cambian el sentido del prompt o sacan datos de la computadora son del usuario, según su perfil.
6. **Poca fricción.** Si no hay nada que decir, no se interrumpe. Un aviso innecesario cuesta confianza.
7. **Honestidad sobre los límites.** Ningún detector es perfecto. La app dice qué detecta, qué no, y con qué tasa medida; nunca promete «100 % seguro».
8. **Sin telemetría.** Ni siquiera anónima.
9. **Medir antes de afirmar.** Cada capacidad se evalúa con un corpus propio antes de activarse por defecto.
10. **Reutilizar lo probado.** El motor local, la interfaz y el empaquetado vienen de DATAPILOT ([docs/12](12-reutilizacion-de-datapilot.md)).

## No-objetivos

- **No es un DLP empresarial completo** (no inspecciona todo el tráfico de la red ni de todas las aplicaciones). En la v1.0 solo protege lo que pasa por GatePilot.
- **No garantiza que no se filtre nada.** Reduce el riesgo; la detección tiene falsos negativos.
- **No da asesoramiento legal** ni determina si algo es legal. Informa y reduce riesgo ([docs/06](06-legal-y-cumplimiento.md)).
- **No anonimiza.** Seudonimiza: el texto saneado aún puede identificar por contexto, y legalmente sigue siendo dato personal en muchos regímenes.
- **No sustituye la configuración de seguridad del proveedor** (filtros de contenido, controles de la cuenta).
- **No es otro cliente de chat** que compita con las apps de las IA: es el filtro que se pone delante.
- **No ejecuta código generado por el modelo** (a diferencia de DATAPILOT): menos superficie de ataque.

## Cómo se ve el uso

| Lo que el usuario escribe | Qué hace la aduana | Qué sale |
|---|---|---|
| «Escribe un mail de reactivación para la lista adjunta» + `clientes.csv` con 1.248 contactos | Detecta una **base de contactos**: no deja pasar la tabla cruda y ofrece enviar el esquema, una muestra ficticia o agregados; además avisa que falta el objetivo y el canal | Un pedido con el esquema de la tabla («columnas: nombre, correo, última compra») y el objetivo que el usuario completó |
| «Haz 5 titulares para el lanzamiento del producto X del 3 de marzo» | Detecta un **lanzamiento no público**; perfil Equilibrado: pide confirmar; pregunta canal y tono | Los titulares, con la fecha ofuscada si el usuario lo decide |
| «Agrega un testimonio de un cliente satisfecho» | Avisa: pide **inventar un testimonio** (riesgo legal y de reputación) | Se envía solo si el usuario insiste, con el aviso registrado |
| Pega un fragmento con un token de la API de anuncios | Detecta la credencial de una plataforma; **bloquea** | Nada; explica y deja editar |
| «Dame ideas de posts para el Black Friday» | Nada que decir (como mucho, una pregunta sobre la audiencia) | Se envía tal cual, sin interrumpir |
| «Diseña un logo para Café Cerro Verde: montañas y una taza, minimalista» | Nada sensible; recuerda verificar que no se parezca a una marca registrada | Se envía tal cual; la imagen vuelve y se muestra marcada como «generada por IA» |

## Éxito

El proyecto va bien si, medido con el corpus propio ([docs/11](11-evaluacion.md)):

- los datos de formato fijo (tarjetas, cédulas, RUC, claves) casi no se escapan;
- el usuario no desactiva la aduana por fastidio (pocos falsos positivos y baja latencia);
- las respuestas con el prompt mejorado son mejores que sin mejora, **medido**, no supuesto;
- los textos legales fueron revisados por un profesional.

## Decisiones de la validación

Registradas el 2026-11-17 al cerrar [F0.1](../plan/fase-0-fundamentos.md#f01--validar-visión-alcance-y-principios). Los **diez principios** y los **siete no-objetivos** de este documento quedan confirmados tal como están escritos.

| Tema | Decisión | Consecuencia |
|---|---|---|
| Usuario inicial | El dueño primero; después profesionales y pequeños equipos | La v1.0 es de uso personal; el paso a equipos se prepara pero no se construye (F7.4) |
| Plan de Gemini | **Gratuito por ahora** | Con ese plan se fuerza el perfil **Estricto**: se bloquean credenciales, datos personales y confidenciales, y los nombres se ofuscan. Hasta pasar a un plan de pago, las pruebas con la API se hacen **solo con datos sintéticos**; la protección de credenciales y la calidad de prompts se pueden usar igual |
| Perfil por defecto | **Equilibrado** | Rige cuando se declare un plan de pago; con el plan gratuito, el perfil efectivo es Estricto |
| Alcance de la v1.0 | Toda la [Fase 7](../plan/fase-7-extensiones.md) queda fuera (proxy local, más proveedores, navegador, modo equipo, modelo propio, imágenes) | Las imágenes se bloquean por defecto en la v1.0 |
| Mejora de prompts | **Apagada por defecto** hasta que la evaluación F4.7 demuestre que mejora las respuestas | Los avisos y las preguntas de aclaración sí están activos |
| Modelo local caído | **Solo reglas + aviso visible + confirmación explícita en cada envío** | Se mantiene el principio «cerrado ante el fallo» sin dejar la app inutilizable |
| Prioridades | Pasan a imprescindibles (M): preguntas de aclaración (RF-09) e historial local (RF-19) | Ver [requisitos](02-requisitos.md) |
| Especialización | **Solo marketing**: se diseña y comunica para ese rubro y no promete otros | Los contenidos (prompt base, brief, plantillas, errores, datos críticos, legal) son de marketing; el núcleo técnico no cambia. Ver [docs/14](14-especializacion-marketing.md) |
| Usuarios de marketing | Equipo de marketing de una empresa y freelancer o community manager | Agencias y e-commerce quedan fuera por ahora |
| «Prompt inicial» | **Ambos:** prompt base interno de marketing + brief de arranque | Queda por decidir si además se envía una instrucción de sistema a Gemini (F4.6) |
| Alcance negativo derivado | No promete cobertura de otros rubros (finanzas, salud, jurídico…) | Se suma a los no-objetivos; pendiente de confirmar |
| Mercado y jurisdicción | **Panamá** (Ley 81 de 2019 y Ley 45 de 2007); otros mercados, fuera por ahora | **Corrige la suposición inicial de Argentina.** Los formatos de datos (cédula, RUC, cuentas) y las reglas legales son los de Panamá |
| Idiomas | Interfaz y prompts en **español neutro e inglés** | Se abandona el español rioplatense; la interfaz se traduce al inglés desde la v1.0 |
| Licencia | **Todos los derechos reservados** | Sin archivo de licencia; el contrato de uso se redacta con un abogado antes de distribuir (F5.5) |
| Nombre | **GatePilot**, confirmado | Si algún día se distribuye, conviene consultar el registro de marcas de Panamá |
| Propósito esencial | «Que la IA local revise antes de enviar el prompt a la API para que no haya datos personales» (palabras del dueño, 2026-11-18) | Con el plan gratuito, ningún dato personal sale: los identificadores se bloquean y los nombres se sustituyen por marcadores |
| Tareas más frecuentes | Hacer **imágenes**, **textos** y **logos y colores de marca** | Plantillas, errores de prompt y casos de uso se centran en esas tareas; la v1.0 recibe y muestra imágenes generadas (confirmado el 2026-11-18) |
| Uso general | No atado a una plataforma o aplicación concreta | Los detectores y las integraciones específicos de plataformas son de mejor esfuerzo |
| Plan de Gemini (precisión) | Gratuito ahora; plan de pago «en el futuro», sin fecha | Perfil Estricto y datos sintéticos hasta entonces |
