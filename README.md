<p align="center"><img src="docs/assets/logo/brandgate-logo.svg" alt="BrandGate" width="380"></p>

# BrandGate

*(El repositorio se llamó GatePilot hasta el 2026-12-07; el paquete de Python y las variables `GATEPILOT_*` conservan ese nombre interno.)*

**Aduana local entre las personas y las IA en la nube, especializada en marketing.** Un modelo de IA que corre en tu propia computadora revisa, protege y mejora cada prompt **antes** de que llegue a una API como la de Gemini.

> **Estado: piloto visual** (rama `piloto-visual`, 2026-11-25). Hay una aplicación local que se puede abrir y probar con datos ficticios; **no es la v0.1** y la IA local por ahora solo reescribe en inglés los pedidos de imagen (la detección de datos sigue siendo por reglas). Cómo ejecutarlo, qué hace y sus límites: [docs/piloto.md](docs/piloto.md). La Fase 0 está cerrada salvo F0.6 (abogado).
> Repositorio privado. Nombre del producto: **BrandGate** (2026-12-02; antes GatePilot). Sin validar como marca registrable.

```bash
.venv/bin/python -m gatepilot     # abre la aduana en el navegador (solo 127.0.0.1; con --lan, también por wifi)
```

**Apps instalables:** `.dmg` para Mac (Apple Silicon) y `Setup.exe` para Windows. Cómo se construyen: [packaging/README.md](packaging/README.md).

```
Persona ─► Interfaz local ─► ┌──────────── ADUANA LOCAL ────────────┐ ─► API (Gemini)
                             │ reglas + validadores   (datos)       │        │
                             │ IA local               (contexto)    │        │
                             │ política               (decide)      │        │
                             │ mejora del prompt      (con permiso) │        │
                             └──────────────────────────────────────┘        │
          Respuesta restituida en local ◄── revisión de la respuesta ◄───────┘
```

## Qué hace

| Función | Descripción |
|---|---|
| 🛡️ **Proteger** | Detecta datos personales, financieros, credenciales y secretos de negocio. Los ofusca con marcadores reversibles o bloquea el envío; la respuesta vuelve con los valores restituidos **en tu equipo** |
| ✨ **Mejorar** | Detecta errores del prompt de marketing (falta de objetivo, audiencia, canal o tono de marca…), pregunta lo esencial y propone una versión mejor con un diff, **sin cambiar lo que quisiste decir** |
| ⚖️ **Cumplir** | Avisa de temas legalmente delicados según la jurisdicción (Panamá primero) y endurece la política según el plan del proveedor |

## Relación con DATAPILOT

Misma filosofía, problema distinto. **DATAPILOT** usa una IA local para *hacer el trabajo* con tus datos. **GatePilot** usa la IA local para *vigilar lo que sale* hacia una IA en la nube. Comparten el motor local, la base de la interfaz y el empaquetado ([docs/12](docs/12-reutilizacion-de-datapilot.md)); GatePilot **no ejecuta código del modelo**.

## Principios

1. **Local primero:** el análisis nunca sale de tu equipo.
2. **Las reglas deciden, la IA aconseja** ([ADR 0001](docs/adr/0001-reglas-deciden-ia-aconseja.md)).
3. **Cerrado ante el fallo:** si algo falla, no se envía.
4. **Transparencia:** siempre se ve el texto exacto que sale.
5. **Honestidad:** ningún detector es perfecto; la app dice qué detecta y con qué tasa medida. No es asesoramiento legal.

## Cómo está organizado el proyecto

| Dónde | Qué |
|---|---|
| [`plan/`](plan/00-indice.md) | **El plan por pasos:** 8 fases, 51 pasos, cada uno con objetivo, tareas, entregables y criterio de «hecho» |
| [`docs/`](docs/) | Documentación de diseño (visión, arquitectura, requisitos, pipeline, datos sensibles, calidad de prompts, legal, proveedores, modelo local, interfaz, seguridad, evaluación) |
| [`docs/adr/`](docs/adr/README.md) | Decisiones de arquitectura registradas |
| [`ROADMAP.md`](ROADMAP.md) | Versiones y qué trae cada una |
| [Issues](https://github.com/fedepuchi/BRANDGATE/issues) y [Milestones](https://github.com/fedepuchi/BRANDGATE/milestones) | Un *issue* por paso y un *milestone* por fase: el seguimiento diario |

## Por dónde empezar a leer

1. [Visión](docs/00-vision.md): el problema, la propuesta, los no-objetivos.
2. [Arquitectura](docs/01-arquitectura.md): cómo encaja todo.
3. [Plan por pasos](plan/00-indice.md): qué se hace y en qué orden.
4. [Riesgos y decisiones abiertas](docs/13-riesgos-y-decisiones-abiertas.md): lo que falta decidir.

## Documentos de diseño

| # | Documento |
|---|---|
| 00 | [Visión](docs/00-vision.md) |
| 01 | [Arquitectura](docs/01-arquitectura.md) |
| 02 | [Requisitos](docs/02-requisitos.md) |
| 03 | [Pipeline de análisis](docs/03-pipeline-de-analisis.md) |
| 04 | [Datos sensibles y personales](docs/04-datos-sensibles.md) |
| 05 | [Calidad y mejora de prompts](docs/05-calidad-de-prompts.md) |
| 06 | [Legal y cumplimiento](docs/06-legal-y-cumplimiento.md) |
| 07 | [Proveedores de API](docs/07-proveedores-api.md) |
| 08 | [Modelo local](docs/08-modelo-local.md) |
| 09 | [Interfaz](docs/09-interfaz.md) |
| 10 | [Seguridad y amenazas](docs/10-seguridad-y-amenazas.md) |
| 11 | [Evaluación](docs/11-evaluacion.md) |
| 12 | [Reutilización de DATAPILOT](docs/12-reutilizacion-de-datapilot.md) |
| 13 | [Riesgos y decisiones abiertas](docs/13-riesgos-y-decisiones-abiertas.md) |
| 14 | [Especialización en marketing](docs/14-especializacion-marketing.md) |
| — | [Casos de uso de marketing](docs/casos-de-uso-marketing.md) |
| — | [Consulta legal para un abogado de Panamá](docs/consulta-legal-panama.md) |
| — | [Piloto visual: qué hace y sus límites](docs/piloto.md) |
| — | [Glosario](docs/glosario.md) |

## Aviso

Todos los documentos están en estado **borrador**. En particular, [docs/06](docs/06-legal-y-cumplimiento.md) **no es asesoramiento legal** y sus referencias normativas no han sido validadas por un profesional; el plan lo hace en F0.6 y F5.5.
