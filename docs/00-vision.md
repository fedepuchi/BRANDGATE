# Visión

> **Estado:** **validado por el dueño el 2026-11-17** ([F0.1](../plan/fase-0-fundamentos.md#f01--validar-visión-alcance-y-principios)). Los cambios posteriores se anotan en «Decisiones de la validación», al final.

## El problema

Escribir a una IA en la nube es fácil, y justamente por eso se hacen tres cosas que salen caras:

1. **Se envía lo que no se debería.** Un contrato con nombres y CBU, un log con una clave de API, la ficha de un paciente, el código de la empresa. Una vez enviado, ya está en servidores de un tercero, sujeto a *sus* condiciones.
2. **Se escribe mal el prompt.** Sin contexto, con dos pedidos mezclados, sin decir en qué formato se quiere la respuesta. El resultado es una respuesta mediocre, una segunda vuelta y más tokens gastados.
3. **No se sabe qué implica legalmente.** ¿Esos datos son de terceros? ¿Hay un acuerdo de confidencialidad? ¿El plan gratuito usa lo que se envía para mejorar sus productos? Casi nadie lo mira antes de apretar «enviar».

## La propuesta

**GatePilot es una aduana local entre la persona y la API.** Un modelo de IA que corre en la computadora del usuario (sin enviar nada afuera) revisa cada prompt **antes** de que salga, y hace tres trabajos:

| Función | Qué hace | Cómo lo hace |
|---|---|---|
| **Proteger** | Detecta datos personales, financieros, credenciales y secretos de negocio; los ofusca con marcadores reversibles o bloquea el envío | Reglas con validadores + IA local; política configurable |
| **Mejorar** | Detecta errores del prompt (ambigüedad, falta de contexto, de formato…), pregunta lo esencial y propone una versión mejor con un diff | IA local con verificación de fidelidad y aprobación del usuario |
| **Cumplir** | Avisa de temas legalmente delicados según la jurisdicción y endurece la política según el plan del proveedor | Paquetes de reglas por jurisdicción + clasificador local |

Y el camino de vuelta: la respuesta de la API se revisa y los valores originales se **restituyen en local**, de modo que el proveedor nunca los ve y el usuario recibe una respuesta completa.

## Para quién

- **Usuario inicial:** el propio dueño del proyecto, que usa la API de Gemini, desarrolla en Mac y usa una PC con Windows y RTX 3060. Hoy usa el **plan gratuito** de la API (ver «Decisiones de la validación»).
- **Usuarios siguientes (decidido en F0.1: «yo primero, luego equipos»):** profesionales y pequeños equipos que manejan datos de terceros (estudios contables y jurídicos, salud, RR. HH., consultoras) y quieren usar IA en la nube sin mandarle esos datos. La v1.0 se diseña para que ese paso sea posible, pero no incluye todavía modo equipo, soporte ni distribución a terceros.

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
| «Resumí este contrato entre Juan Pérez (DNI 30.123.456) y ACME, CBU 0170…» | Detecta nombre, DNI y CBU; ofusca; marca el contrato como posible información confidencial | «Resumí este contrato entre [PERSONA_1] (DNI [DNI_1]) y ACME, CBU [CBU_1]» → la respuesta vuelve con los valores restituidos |
| «Arreglame esto» + un texto pegado | Detecta que falta la tarea concreta y el formato; pregunta | Un prompt con la tarea y el formato que el usuario eligió |
| Pega un log con `AIzaSy…` | Detecta una clave de API; perfil Equilibrado: **bloquea** | Nada; explica y deja editar |
| «Redactá el telegrama de despido de María López» | Datos de un tercero + tema laboral; ofusca el nombre y agrega el aviso de que no reemplaza a un abogado | Texto sin el nombre real |
| «Explicame qué es un índice en SQL» | Nada que decir | Se envía tal cual, sin interrumpir |

## Éxito

El proyecto va bien si, medido con el corpus propio ([docs/11](11-evaluacion.md)):

- los datos de formato fijo (tarjetas, CBU, CUIT, claves) casi no se escapan;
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
