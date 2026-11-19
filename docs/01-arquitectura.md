# Arquitectura

> **Estado:** borrador · 2026-11-17 · el esquema de datos se cierra en [F1.3](../plan/fase-1-esqueleto-tecnico.md#f13--modelos-de-datos-del-análisis)

## Vista general

```
                           TODO ESTO CORRE EN LA COMPUTADORA DEL USUARIO
 ┌───────────────────────────────────────────────────────────────────────────────────────────────┐
 │                                                                                               │
 │  Persona ─► Interfaz local ─► Orquestador del pipeline ───────────────────────────────┐       │
 │             (ventana web)        │                                                    │       │
 │                                  ▼                                                    │       │
 │                          ┌─────────────── ADUANA ───────────────┐                     │       │
 │                          │ 1 Normalización y extracción         │                     │       │
 │                          │ 2 Detectores deterministas (reglas)  │                     ▼       │
 │                          │ 3 Analizadores con IA local ◄────────┼──► Motor LLM local          │
 │                          │   (contexto · calidad · legal ·      │    (llama.cpp, 127.0.0.1)   │
 │                          │    inyección)                        │                             │
 │                          │ 4 Fusión de hallazgos                │                             │
 │                          │ 5 Motor de políticas ─► DECISIÓN     │◄── Políticas y paquetes     │
 │                          │ 6 Seudonimización ◄─► Bóveda         │    (YAML, por jurisdicción) │
 │                          │ 7 Reescritura + verificación         │                             │
 │                          │ 8 Re-escaneo del texto final         │                             │
 │                          └───────────────────┬──────────────────┘                             │
 │                                              │ solo texto saneado                              │
 │   Registro de auditoría ◄────────────────────┤                                                │
 │                                              ▼                                                │
 │                                   Adaptador de proveedor ◄── Clave en el llavero del sistema  │
 └──────────────────────────────────────────────┬────────────────────────────────────────────────┘
                                                │ HTTPS (única salida de datos del usuario)
                                                ▼
                                    API del proveedor (Gemini)
                                                │
 ┌──────────────────────────────────────────────┴────────────────────────────────────────────────┐
 │ Respuesta ─► revisión de la respuesta ─► rehidratación (bóveda) ─► interfaz ─► auditoría       │
 └───────────────────────────────────────────────────────────────────────────────────────────────┘
```

**Frontera de confianza:** todo lo que está a la izquierda del adaptador es local. Solo el texto saneado cruza esa frontera ([docs/10](10-seguridad-y-amenazas.md)).

## Componentes

| Componente | Responsabilidad | Origen |
|---|---|---|
| **Interfaz** | Ventana nativa con servidor local; caja de prompt, hallazgos, diff, vista previa, respuesta, configuración | Base de DATAPILOT (`web/`) |
| **Orquestador del pipeline** | Ejecuta las etapas en orden, en paralelo cuando se puede; aplica *fail-closed* | Nuevo |
| **Normalización y extracción** | Unicode, caracteres invisibles, texto de adjuntos con mapa de posiciones | `sources.py` de DATAPILOT + nuevo |
| **Detectores deterministas** | Regex + validadores (Luhn, RUC…), secretos, entropía | Nuevo |
| **Analizadores con IA local** | NER, clasificación contextual, calidad del prompt, legal, inyección; salida JSON por esquema | Nuevo |
| **Fusión** | Combina y deduplica hallazgos de distintos orígenes | Nuevo |
| **Motor de políticas** | Hallazgos → acción, según perfil, plan del proveedor y paquete de jurisdicción | Nuevo |
| **Seudonimizador y bóveda** | Marcadores consistentes y restitución en la respuesta | Nuevo |
| **Reescritor y verificador** | Propone el prompt mejorado y comprueba que conserva el sentido | Nuevo |
| **Motor LLM local** | Servidor de inferencia (llama.cpp) con API tipo OpenAI en `127.0.0.1` | `engine*.py`, `llm_server.py` de DATAPILOT |
| **Adaptador de proveedor** | Interfaz común; Gemini primero; clave en el llavero | Nuevo |
| **Auditoría** | Registro local sin valores crudos; informes | Inspirado en `history.py` |
| **Actualizador y empaquetado** | Instaladores y botón «Actualizar» | `updater.py`, `packaging/` de DATAPILOT |

## Flujo de una petición

1. La persona escribe un prompt (y opcionalmente adjunta archivos).
2. **Normalización:** se limpia el texto y se extrae el de los adjuntos, conservando el mapa de posiciones.
3. **Reglas** (milisegundos): se muestran los primeros hallazgos de inmediato.
4. **IA local** (en paralelo): contexto, calidad, legal, inyección. Cada analizador devuelve JSON que cumple un esquema.
5. **Fusión:** se deduplican hallazgos solapados; la regla gana a la IA donde ambas coinciden.
6. **Decisión:** el motor de políticas aplica el perfil. Resultado: `permitir`, `ofuscar`, `confirmar` o `bloquear`.
7. **Saneamiento:** los datos a ofuscar se sustituyen por marcadores; la bóveda guarda la correspondencia.
8. **Mejora (opcional):** el reescritor trabaja sobre el texto **ya con marcadores**; el verificador de fidelidad comprueba el resultado.
9. **Re-escaneo:** el texto final vuelve a pasar por los detectores deterministas. Si aparece algo sensible, se bloquea.
10. **Aprobación:** según la acción y el perfil, el usuario confirma viendo *exactamente* qué se va a enviar.
11. **Envío** mediante el adaptador del proveedor.
12. **Respuesta:** se revisa, se rehidratan los marcadores y se muestra; se anota en la auditoría.

## Datos del análisis (esquema conceptual)

```jsonc
{
  "version": "1",
  "findings": [
    {
      "id": "f1",
      "category": "identificador.cedula",   // taxonomía en docs/04
      "span": {"start": 61, "end": 83},    // posiciones en el texto normalizado
      "confidence": 0.99,
      "source": "regla",                   // regla | ner | llm
      "severity": "alta",                  // baja | media | alta | critica
      "reason": "formato de cédula panameña con la palabra de contexto «cédula»"
    }
  ],
  "decision": {
    "action": "ofuscar",                   // permitir | ofuscar | confirmar | bloquear
    "reasons": ["f1"],
    "profile": "equilibrado"
  },
  "rewrite": { "proposed": "…", "changes": [], "fidelity": {"passed": true, "checks": []} }
}
```

Los valores originales **no** viajan en este objeto: solo posiciones y categorías. Los valores viven en la bóveda.

## Acciones

| Acción | Significado | ¿Interrumpe al usuario? |
|---|---|---|
| `permitir` | Nada que proteger | No |
| `ofuscar` | Se sustituye por marcadores y se envía | Aviso discreto (según perfil, pide confirmación) |
| `confirmar` | Hay algo que solo el usuario puede decidir | Sí |
| `bloquear` | No se envía hasta que el usuario edite | Sí, con motivo y salida |

## Fallos y degradación

| Si falla… | Entonces… |
|---|---|
| El motor LLM local | **Decidido en F0.1:** solo reglas + aviso visible («IA local no disponible») + confirmación explícita en cada envío, en todos los perfiles |
| Un analizador (excepción, JSON inválido) | Se registra, se descarta *esa* salida y se aplica la acción más restrictiva razonable |
| El proveedor (red, cuota, error 5xx) | Reintentos con *backoff*; el texto no se pierde; la bóveda se conserva |
| La bóveda (disco, clave) | No se envía con marcadores que no se podrían restituir |

## Estructura de paquetes prevista

```
gatepilot/
  core/          modelos de datos y esquemas (Finding, Decision, Policy…)
  pipeline.py    orquestador de las etapas
  detectors/     reglas y validadores, NER
  analyzers/     contexto, calidad del prompt, legal, inyección (IA local)
  policy/        motor de políticas, perfiles, paquetes
  vault/         seudonimización y rehidratación
  rewrite/       reescritor y verificador de fidelidad
  attachments/   extracción de texto de adjuntos
  providers/     adaptadores de proveedor (Gemini, …)
  engine/        motor LLM local (de DATAPILOT)
  audit/         registro e informes
  web/           servidor local e interfaz
packs/           paquetes de reglas por jurisdicción (YAML)
policies/        perfiles de política (YAML)
prompts/         prompts del modelo local, versionados (incluye marketing-base.md)
templates/       plantillas de prompt por tipo de pedido de marketing (templates/marketing/)
eval/            corpus y scripts de evaluación
tests/
```

## Stack previsto (provisional)

Python 3.11 · FastAPI + uvicorn · pywebview · llama-cpp-python (Metal / CUDA) · Presidio + spaCy *o* clasificación de tokens (se decide en F3.2) · httpx · keyring · pydantic · pytest · ruff.
