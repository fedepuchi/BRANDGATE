# Plan de trabajo

> **Estado:** borrador · 2026-11-17 · **51 pasos en 8 fases.**
> Este índice se arma a partir de los archivos `fase-N-*.md`. **Esos archivos son la fuente de verdad;** los [issues](https://github.com/fedepuchi/GATEPILOT/issues) y [milestones](https://github.com/fedepuchi/GATEPILOT/milestones) de GitHub son su seguimiento.

## Cómo se usa

1. Se trabaja **un paso por vez**, en el orden de las fases, salvo donde se indica que pueden ir en paralelo.
2. Cada paso tiene su *issue*. Se empieza cuando sus dependencias están cerradas.
3. Un paso está **hecho** cuando se cumple su «Hecho cuando», no antes. Cada paso se entrega en un PR que cierra su issue.
4. Si el trabajo revela que un paso estaba mal planteado, se corrige el archivo de la fase **y** su issue.
5. Hasta cerrar la [Fase 0](fase-0-fundamentos.md) no se escribe código.

**Tamaños** (orientativos, esfuerzo de trabajo concentrado sin ayuda; sirven para comparar pasos entre sí, no como calendario): **S** ≈ 1 día · **M** ≈ 3 días · **L** ≈ 1 semana.

## Mapa de fases

```mermaid
flowchart LR
  F0[F0 Fundamentos] --> F1[F1 Esqueleto técnico]
  F1 --> F2[F2 Barrera de datos]
  F2 --> F3[F3 IA local]
  F3 --> F4[F4 Mejora de prompts]
  F3 --> F5[F5 Legal]
  F4 --> F6[F6 Producto v1.0]
  F5 --> F6
  F6 --> F7[F7 Extensiones]
  F0 -. F0.6 consulta legal .-> F5
```

| Fase | Versión | Pasos | Esfuerzo orientativo | Meta |
|---|---|---|---|---|
| [F0 — Fundamentos y decisiones](fase-0-fundamentos.md) | — | 7 | ≈ 11 días | cerrar qué se va a construir, para quién y con qué límites, antes de escribir código. |
| [F1 — Esqueleto técnico](fase-1-esqueleto-tecnico.md) | v0.1 «Barrera» | 6 | ≈ 16 días | que un prompt recorra el camino completo (interfaz → aduana simulada → Gemini → respuesta) con todas las piezas de infraestructura en su lugar, aunque la aduana todavía no detecte nada. |
| [F2 — Barrera de datos sensibles (sin IA)](fase-2-barrera-de-datos.md) | v0.1 «Barrera» | 6 | ≈ 24 días | que lo más grave deje de salir de la computadora usando solo reglas, validadores y una política, sin depender de ningún modelo. |
| [F3 — IA local: detección contextual](fase-3-ia-local.md) | v0.2 «IA local» | 6 | ≈ 24 días | sumar a las reglas lo que las reglas no ven: nombres, direcciones, datos sensibles en prosa, secretos de negocio e instrucciones ocultas en textos pegados. |
| [F4 — Calidad y mejora de prompts](fase-4-mejora-de-prompts.md) | v0.2 «IA local» | 7 | ≈ 35 días | detectar los errores de un prompt, explicarlos y proponer una versión mejor **sin cambiar lo que el usuario quiso decir**. |
| [F5 — Legal y cumplimiento](fase-5-legal-y-cumplimiento.md) | v0.3 «Legal» | 6 | ≈ 26 días | que la aduana avise de los riesgos legales más comunes al usar una IA en la nube y aplique las reglas de la jurisdicción elegida, sin prometer lo que no puede prometer. |
| [F6 — Producto instalable (v1.0)](fase-6-producto-instalable.md) | v1.0 «Producto» | 7 | ≈ 29 días | convertir el motor de la aduana en una aplicación que una persona pueda instalar, configurar y usar todos los días. |
| [F7 — Extensiones (después de la v1.0)](fase-7-extensiones.md) | v1.x (backlog) | 6 | ≈ 38 días | ampliar el alcance cuando la v1.0 esté en uso y haya datos reales de qué hace falta. |
| **Total** | | **51** | **≈ 203 días** | |

> El esfuerzo total sirve para dimensionar el proyecto, no para prometer una fecha. Con asistencia de IA y trabajo en paralelo (por ejemplo F5 con F4) puede ser bastante menor; las esperas externas (consulta con un abogado, builds en Windows) no se miden en días de trabajo.

## F0 — Fundamentos y decisiones

cerrar qué se va a construir, para quién y con qué límites, antes de escribir código. · **Versión:** — · [Detalle](fase-0-fundamentos.md)

| Paso | Título | Tam. | Área | Depende de | Requiere | Issue |
|---|---|---|---|---|---|---|
| **F0.1** | [Validar visión, alcance y principios](fase-0-fundamentos.md#f01--validar-visión-alcance-y-principios) | S | producto | — | — | [#1](https://github.com/fedepuchi/GATEPILOT/issues/1) |
| **F0.2** | [Cerrar nombre, licencia y jurisdicción de partida](fase-0-fundamentos.md#f02--cerrar-nombre-licencia-y-jurisdicción-de-partida) | S | producto | F0.1 | — | [#2](https://github.com/fedepuchi/GATEPILOT/issues/2) |
| **F0.3** | [Decidir cómo se reutiliza DATAPILOT](fase-0-fundamentos.md#f03--decidir-cómo-se-reutiliza-datapilot) | S | arquitectura | F0.1 | — | [#3](https://github.com/fedepuchi/GATEPILOT/issues/3) |
| **F0.4** | [Verificar las condiciones del proveedor (Gemini)](fase-0-fundamentos.md#f04--verificar-las-condiciones-del-proveedor-gemini) | M | proveedores | — | — | [#4](https://github.com/fedepuchi/GATEPILOT/issues/4) |
| **F0.5** | [Definir las métricas de éxito y el presupuesto de latencia](fase-0-fundamentos.md#f05--definir-las-métricas-de-éxito-y-el-presupuesto-de-latencia) | S | evaluación | F0.1 | — | [#5](https://github.com/fedepuchi/GATEPILOT/issues/5) |
| **F0.6** | [Consultar a un abogado sobre el alcance legal de la app](fase-0-fundamentos.md#f06--consultar-a-un-abogado-sobre-el-alcance-legal-de-la-app) | M | legal | F0.2 | abogado | [#6](https://github.com/fedepuchi/GATEPILOT/issues/6) |
| **F0.7** | [Definir los casos de uso de marketing](fase-0-fundamentos.md#f07--definir-los-casos-de-uso-de-marketing) | S | producto | F0.1 | — | [#51](https://github.com/fedepuchi/GATEPILOT/issues/51) |

## F1 — Esqueleto técnico

que un prompt recorra el camino completo (interfaz → aduana simulada → Gemini → respuesta) con todas las piezas de infraestructura en su lugar, aunque la aduana todavía no detecte nada. · **Versión:** v0.1 «Barrera» · [Detalle](fase-1-esqueleto-tecnico.md)

| Paso | Título | Tam. | Área | Depende de | Requiere | Issue |
|---|---|---|---|---|---|---|
| **F1.1** | [Estructura del proyecto, herramientas y CI](fase-1-esqueleto-tecnico.md#f11--estructura-del-proyecto-herramientas-y-ci) | S | infraestructura | F0.2 | — | [#7](https://github.com/fedepuchi/GATEPILOT/issues/7) |
| **F1.2** | [Motor LLM local traído de DATAPILOT](fase-1-esqueleto-tecnico.md#f12--motor-llm-local-traído-de-datapilot) | M | modelo-local | F1.1, F0.3 | Windows | [#8](https://github.com/fedepuchi/GATEPILOT/issues/8) |
| **F1.3** | [Modelos de datos del análisis](fase-1-esqueleto-tecnico.md#f13--modelos-de-datos-del-análisis) | M | arquitectura | F0.1, F1.1 | — | [#9](https://github.com/fedepuchi/GATEPILOT/issues/9) |
| **F1.4** | [Adaptador de Gemini y servidor Gemini falso](fase-1-esqueleto-tecnico.md#f14--adaptador-de-gemini-y-servidor-gemini-falso) | M | proveedores | F1.1, F0.4 | — | [#10](https://github.com/fedepuchi/GATEPILOT/issues/10) |
| **F1.5** | [Pipeline extremo a extremo con análisis simulado y UI mínima](fase-1-esqueleto-tecnico.md#f15--pipeline-extremo-a-extremo-con-análisis-simulado-y-ui-mínima) | M | ui | F1.2, F1.3, F1.4 | — | [#11](https://github.com/fedepuchi/GATEPILOT/issues/11) |
| **F1.6** | [Empaquetado de humo (Windows y Mac)](fase-1-esqueleto-tecnico.md#f16--empaquetado-de-humo-windows-y-mac) | M | empaquetado | F1.5 | Windows | [#12](https://github.com/fedepuchi/GATEPILOT/issues/12) |

## F2 — Barrera de datos sensibles (sin IA)

que lo más grave deje de salir de la computadora usando solo reglas, validadores y una política, sin depender de ningún modelo. · **Versión:** v0.1 «Barrera» · [Detalle](fase-2-barrera-de-datos.md)

| Paso | Título | Tam. | Área | Depende de | Requiere | Issue |
|---|---|---|---|---|---|---|
| **F2.1** | [Detectores por reglas con validadores](fase-2-barrera-de-datos.md#f21--detectores-por-reglas-con-validadores) | L | privacidad | F1.3 | — | [#13](https://github.com/fedepuchi/GATEPILOT/issues/13) |
| **F2.2** | [Seudonimización reversible y rehidratación](fase-2-barrera-de-datos.md#f22--seudonimización-reversible-y-rehidratación) | L | privacidad | F1.3, F2.1 | — | [#14](https://github.com/fedepuchi/GATEPILOT/issues/14) |
| **F2.3** | [Motor de políticas y decisiones](fase-2-barrera-de-datos.md#f23--motor-de-políticas-y-decisiones) | M | privacidad | F1.3 | — | [#15](https://github.com/fedepuchi/GATEPILOT/issues/15) |
| **F2.4** | [Corpus de evaluación de datos sensibles](fase-2-barrera-de-datos.md#f24--corpus-de-evaluación-de-datos-sensibles) | M | evaluación | F0.5, F1.3 | — | [#16](https://github.com/fedepuchi/GATEPILOT/issues/16) |
| **F2.5** | [Escaneo de adjuntos](fase-2-barrera-de-datos.md#f25--escaneo-de-adjuntos) | M | privacidad | F2.1, F2.2 | — | [#17](https://github.com/fedepuchi/GATEPILOT/issues/17) |
| **F2.6** | [Registro de auditoría local](fase-2-barrera-de-datos.md#f26--registro-de-auditoría-local) | S | seguridad | F1.3, F2.3 | — | [#18](https://github.com/fedepuchi/GATEPILOT/issues/18) |

## F3 — IA local: detección contextual

sumar a las reglas lo que las reglas no ven: nombres, direcciones, datos sensibles en prosa, secretos de negocio e instrucciones ocultas en textos pegados. · **Versión:** v0.2 «IA local» · [Detalle](fase-3-ia-local.md)

| Paso | Título | Tam. | Área | Depende de | Requiere | Issue |
|---|---|---|---|---|---|---|
| **F3.1** | [Evaluar modelos locales candidatos](fase-3-ia-local.md#f31--evaluar-modelos-locales-candidatos) | L | modelo-local | F1.2, F2.4 | Windows | [#19](https://github.com/fedepuchi/GATEPILOT/issues/19) |
| **F3.2** | [Detección de entidades (NER) local](fase-3-ia-local.md#f32--detección-de-entidades-ner-local) | M | privacidad | F2.1, F3.1 | — | [#20](https://github.com/fedepuchi/GATEPILOT/issues/20) |
| **F3.3** | [Clasificador contextual con salida estructurada](fase-3-ia-local.md#f33--clasificador-contextual-con-salida-estructurada) | L | modelo-local | F3.1, F1.2, F1.3 | — | [#21](https://github.com/fedepuchi/GATEPILOT/issues/21) |
| **F3.4** | [Detección de inyección de instrucciones en texto pegado](fase-3-ia-local.md#f34--detección-de-inyección-de-instrucciones-en-texto-pegado) | M | seguridad | F3.3 | — | [#22](https://github.com/fedepuchi/GATEPILOT/issues/22) |
| **F3.5** | [Calibración y explicaciones](fase-3-ia-local.md#f35--calibración-y-explicaciones) | M | evaluación | F3.2, F3.3 | — | [#23](https://github.com/fedepuchi/GATEPILOT/issues/23) |
| **F3.6** | [Línea base medida y presupuesto de latencia](fase-3-ia-local.md#f36--línea-base-medida-y-presupuesto-de-latencia) | S | evaluación | F3.5 | Windows | [#24](https://github.com/fedepuchi/GATEPILOT/issues/24) |

## F4 — Calidad y mejora de prompts

detectar los errores de un prompt, explicarlos y proponer una versión mejor **sin cambiar lo que el usuario quiso decir**. · **Versión:** v0.2 «IA local» · [Detalle](fase-4-mejora-de-prompts.md)

| Paso | Título | Tam. | Área | Depende de | Requiere | Issue |
|---|---|---|---|---|---|---|
| **F4.1** | [Catálogo de problemas de prompt](fase-4-mejora-de-prompts.md#f41--catálogo-de-problemas-de-prompt) | M | calidad-prompts | F0.1 | — | [#25](https://github.com/fedepuchi/GATEPILOT/issues/25) |
| **F4.2** | [Detector de problemas de prompt](fase-4-mejora-de-prompts.md#f42--detector-de-problemas-de-prompt) | L | calidad-prompts | F4.1, F3.3 | — | [#26](https://github.com/fedepuchi/GATEPILOT/issues/26) |
| **F4.3** | [Preguntas de aclaración](fase-4-mejora-de-prompts.md#f43--preguntas-de-aclaración) | S | calidad-prompts | F4.2 | — | [#27](https://github.com/fedepuchi/GATEPILOT/issues/27) |
| **F4.4** | [Reescritor con preservación de intención](fase-4-mejora-de-prompts.md#f44--reescritor-con-preservación-de-intención) | L | calidad-prompts | F4.2, F2.2 | — | [#28](https://github.com/fedepuchi/GATEPILOT/issues/28) |
| **F4.5** | [Verificador de fidelidad](fase-4-mejora-de-prompts.md#f45--verificador-de-fidelidad) | M | calidad-prompts | F4.4 | — | [#29](https://github.com/fedepuchi/GATEPILOT/issues/29) |
| **F4.6** | [Prompt base, brief y plantillas de marketing](fase-4-mejora-de-prompts.md#f46--prompt-base-brief-y-plantillas-de-marketing) | L | calidad-prompts | F4.1, F4.4, F0.7 | — | [#30](https://github.com/fedepuchi/GATEPILOT/issues/30) |
| **F4.7** | [Evaluación A/B: ¿la mejora mejora?](fase-4-mejora-de-prompts.md#f47--evaluación-ab-la-mejora-mejora) | L | evaluación | F4.4, F4.5, F4.6, F1.4 | — | [#31](https://github.com/fedepuchi/GATEPILOT/issues/31) |

## F5 — Legal y cumplimiento

que la aduana avise de los riesgos legales más comunes al usar una IA en la nube y aplique las reglas de la jurisdicción elegida, sin prometer lo que no puede prometer. · **Versión:** v0.3 «Legal» · [Detalle](fase-5-legal-y-cumplimiento.md)

| Paso | Título | Tam. | Área | Depende de | Requiere | Issue |
|---|---|---|---|---|---|---|
| **F5.1** | [Marco normativo por jurisdicción y paquetes de reglas](fase-5-legal-y-cumplimiento.md#f51--marco-normativo-por-jurisdicción-y-paquetes-de-reglas) | L | legal | F0.6, F2.3 | abogado | [#32](https://github.com/fedepuchi/GATEPILOT/issues/32) |
| **F5.2** | [Detector de temas legales](fase-5-legal-y-cumplimiento.md#f52--detector-de-temas-legales) | L | legal | F3.3, F5.1 | — | [#33](https://github.com/fedepuchi/GATEPILOT/issues/33) |
| **F5.3** | [Reglas por proveedor y por plan](fase-5-legal-y-cumplimiento.md#f53--reglas-por-proveedor-y-por-plan) | M | proveedores | F0.4, F2.3 | — | [#34](https://github.com/fedepuchi/GATEPILOT/issues/34) |
| **F5.4** | [Avisos y minimización de datos](fase-5-legal-y-cumplimiento.md#f54--avisos-y-minimización-de-datos) | M | legal | F5.2, F4.4 | — | [#35](https://github.com/fedepuchi/GATEPILOT/issues/35) |
| **F5.5** | [Revisión legal externa de textos y límites](fase-5-legal-y-cumplimiento.md#f55--revisión-legal-externa-de-textos-y-límites) | M | legal | F0.6, F5.1, F5.4 | abogado | [#36](https://github.com/fedepuchi/GATEPILOT/issues/36) |
| **F5.6** | [Informe de cumplimiento exportable](fase-5-legal-y-cumplimiento.md#f56--informe-de-cumplimiento-exportable) | M | seguridad | F2.6, F5.2 | — | [#37](https://github.com/fedepuchi/GATEPILOT/issues/37) |

## F6 — Producto instalable (v1.0)

convertir el motor de la aduana en una aplicación que una persona pueda instalar, configurar y usar todos los días. · **Versión:** v1.0 «Producto» · [Detalle](fase-6-producto-instalable.md)

| Paso | Título | Tam. | Área | Depende de | Requiere | Issue |
|---|---|---|---|---|---|---|
| **F6.1** | [Interfaz completa de revisión](fase-6-producto-instalable.md#f61--interfaz-completa-de-revisión) | L | ui | F3.6, F4.4, F5.4 | — | [#38](https://github.com/fedepuchi/GATEPILOT/issues/38) |
| **F6.2** | [Revisión y rehidratación de la respuesta](fase-6-producto-instalable.md#f62--revisión-y-rehidratación-de-la-respuesta) | M | privacidad | F2.2, F6.1 | — | [#39](https://github.com/fedepuchi/GATEPILOT/issues/39) |
| **F6.3** | [Configuración y perfiles](fase-6-producto-instalable.md#f63--configuración-y-perfiles) | M | ui | F2.3, F5.3, F6.1 | — | [#40](https://github.com/fedepuchi/GATEPILOT/issues/40) |
| **F6.4** | [Historial local y borrado](fase-6-producto-instalable.md#f64--historial-local-y-borrado) | M | seguridad | F2.6, F6.1 | — | [#41](https://github.com/fedepuchi/GATEPILOT/issues/41) |
| **F6.5** | [Primer arranque, descarga de modelo y autodiagnóstico](fase-6-producto-instalable.md#f65--primer-arranque-descarga-de-modelo-y-autodiagnóstico) | M | infraestructura | F3.1, F6.3 | — | [#42](https://github.com/fedepuchi/GATEPILOT/issues/42) |
| **F6.6** | [Auditoría de la salida de red](fase-6-producto-instalable.md#f66--auditoría-de-la-salida-de-red) | M | seguridad | F1.4, F2.2, F3.6 | — | [#43](https://github.com/fedepuchi/GATEPILOT/issues/43) |
| **F6.7** | [Empaquetado, actualizaciones y publicación](fase-6-producto-instalable.md#f67--empaquetado-actualizaciones-y-publicación) | L | empaquetado | F1.6, F6.5, F6.6 | Windows | [#44](https://github.com/fedepuchi/GATEPILOT/issues/44) |

## F7 — Extensiones (después de la v1.0)

ampliar el alcance cuando la v1.0 esté en uso y haya datos reales de qué hace falta. · **Versión:** v1.x (backlog) · [Detalle](fase-7-extensiones.md)

| Paso | Título | Tam. | Área | Depende de | Requiere | Issue |
|---|---|---|---|---|---|---|
| **F7.1** | [Proxy local compatible con la API de Gemini y OpenAI](fase-7-extensiones.md#f71--proxy-local-compatible-con-la-api-de-gemini-y-openai) | L | proveedores | F6.7 | — | [#45](https://github.com/fedepuchi/GATEPILOT/issues/45) |
| **F7.2** | [Más proveedores](fase-7-extensiones.md#f72--más-proveedores) | M | proveedores | F6.7 | — | [#46](https://github.com/fedepuchi/GATEPILOT/issues/46) |
| **F7.3** | [Extensión de navegador o portapapeles](fase-7-extensiones.md#f73--extensión-de-navegador-o-portapapeles) | L | ui | F6.7 | — | [#47](https://github.com/fedepuchi/GATEPILOT/issues/47) |
| **F7.4** | [Modo equipo](fase-7-extensiones.md#f74--modo-equipo) | L | producto | F6.7, F5.6 | abogado | [#48](https://github.com/fedepuchi/GATEPILOT/issues/48) |
| **F7.5** | [Modelo de detección propio](fase-7-extensiones.md#f75--modelo-de-detección-propio) | L | modelo-local | F3.6 | — | [#49](https://github.com/fedepuchi/GATEPILOT/issues/49) |
| **F7.6** | [Datos sensibles en imágenes](fase-7-extensiones.md#f76--datos-sensibles-en-imágenes) | L | privacidad | F6.7 | — | [#50](https://github.com/fedepuchi/GATEPILOT/issues/50) |

## Esperas externas

Algunos pasos dependen de algo que no es código; conviene planificarlos con tiempo:

| Qué | Pasos | Por qué |
|---|---|---|
| **Un abogado** (protección de datos) | F0.6, F5.1, F5.5, F7.4 | Validar el alcance legal y los textos que muestra la app |
| **La PC con Windows y RTX 3060** | F1.2, F1.6, F3.1, F3.6, F6.7 | El `.exe`, CUDA y las mediciones de latencia solo se verifican ahí |
| **Una clave real de Gemini (plan de pago recomendado)** | F0.4, F1.4, F4.7 | Pruebas de humo y evaluación A/B |

