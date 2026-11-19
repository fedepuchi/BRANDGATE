# Interfaz

> **Estado:** borrador · 2026-11-17 · se construye de forma mínima en F1.5 y completa en [F6.1](../plan/fase-6-producto-instalable.md#f61--interfaz-completa-de-revisión)

## Principios

1. **Transparencia:** el texto exacto que se enviará siempre está a un clic.
2. **Poca fricción:** si no hay nada que decir, no se interrumpe. Un aviso innecesario enseña a ignorar los avisos.
3. **Control:** cada hallazgo y cada cambio se puede aceptar, editar o descartar (según el perfil).
4. **Claridad:** sin jerga. Cada aviso dice *qué* se encontró, *por qué* importa y *qué se hizo*.
5. **Accesible:** teclado completo, contraste, lector de pantalla.

La interfaz usa la misma base que DATAPILOT: servidor local (solo `127.0.0.1`, token por sesión, validación de `Host` y `Origin`, CSP estricta) y ventana nativa con `pywebview`; con `--browser` abre en el navegador. Los textos de la app van en español neutro (tuteo) y en inglés («Revisa», «Confirma»).

## Pantalla principal

```
+--------------------------------------------------------------------------------+
| GatePilot        Perfil: Estricto (plan gratuito)   Gemini            (cfg)    |
+-----------------------------------------------+--------------------------------+
|  Conversacion                                 |  Aduana                        |
|                                               |                                |
|  Yo:   Escribe un mail de reactivacion para   |  [ROJO] Base de contactos      |
|        la lista adjunta (clientes.csv)        |   - clientes.csv: 1.248 correos|
|                                               |   - No se envia la tabla cruda |
|  +-----------------------------------------+  |   - Opciones: enviar solo el   |
|  | Escribi tu pedido...                    |  |     esquema / una muestra      |
|  |                                         |  |     ficticia / agregados       |
|  +-----------------------------------------+  |                                |
|  [adjuntar]  [Brief]                          |  [!] Falta el objetivo y el    |
|  [Ver lo que se enviara]   [Enviar Ctrl+Enter]|      canal del mail            |
|                                               |      [Completar brief]         |
+-----------------------------------------------+--------------------------------+
```

## Estados de la aduana

| Estado | Cuándo | Qué se ve |
|---|---|---|
| 🟢 Limpio | Sin hallazgos | Un indicador discreto; se envía sin interrumpir |
| 🟡 Protegido | Se ofuscó algo (o se sugiere algo) | Lista de cambios; según el perfil, pide confirmar |
| 🟠 Confirmar | Hay una decisión que solo el usuario puede tomar | Explica y ofrece: ofuscar, conservar, editar |
| 🔴 Bloqueado | Credenciales o reglas del perfil | Motivo, fragmento resaltado y salida («quitar el dato») |
| ⚪ Analizando | Etapas en curso | Progreso por etapa; los resultados de las reglas aparecen primero |
| ⚫ Sin IA local | El motor local no arrancó | Se aplican solo reglas, se avisa y cada envío pide confirmación explícita |

## Vistas

| Vista | Contenido |
|---|---|
| **Redacción** | Caja de prompt, hallazgos resaltados sobre el propio texto, adjuntos |
| **Qué se enviará** | Texto final exacto con marcadores; copiar; comparar con el original |
| **Mejora** | Diff, motivo de cada cambio, modos Corregir/Estructurar, aceptar por cambio |
| **Preguntas** | Hasta 3 preguntas de aclaración con respuesta rápida; «enviar igual» |
| **Respuesta** | Texto con valores restituidos; alternar «ver con marcadores»; avisos |
| **Historial** | Conversaciones locales; borrado |
| **Auditoría** | Qué salió, cuándo, categorías, decisión; exportar |
| **Configuración** | Perfil, clave y plan, modelo de Gemini, modelo local, jurisdicción, excepciones, retención |
| **Primer arranque** | Qué hace la app, qué sale a internet, descarga del modelo, prueba de la clave |

## Flujos clave

1. **Prompt limpio** → 🟢 → se envía (sin diálogos).
2. **Datos ofuscados automáticamente (Equilibrado)** → 🟡 aviso con la lista → se envía; la respuesta vuelve restituida.
3. **Credencial detectada** → 🔴 → editar/quitar → re-análisis automático.
4. **Falta información** → 💡 hasta 3 preguntas → se incorporan → nuevo análisis.
5. **Mejora propuesta** → diff → el usuario acepta, edita o descarta → pasa por el re-escaneo final.
6. **Plan gratuito declarado** → perfil Estricto forzado, con el motivo siempre visible.

## Textos y tono

- Español neutro (tuteo) e inglés, cortos, en segunda persona; sin amenazas ni tecnicismos («detectamos…» → «Encontré…»).
- Todo aviso legal sale de la lista aprobada (F5.4 → F5.5); nunca promete cumplimiento.
- Siempre visible, en un lugar discreto: *«GatePilot reduce riesgos pero no es infalible ni asesoramiento legal.»*

## Atajos

`Ctrl/⌘+Enter` enviar · `Ctrl/⌘+Shift+V` ver lo que se enviará · `Esc` cerrar panel · `Ctrl/⌘+Z` deshacer cambio de mejora.

## Otros modos de uso (Fase 7)

Proxy local para herramientas externas (F7.1) y extensión o portapapeles para chats web (F7.3). Sin interfaz, las decisiones que piden confirmación se resuelven con una política fija (bloquear u ofuscar).
