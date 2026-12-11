# Seguridad y modelo de amenazas

> **Estado:** borrador · 2026-11-17 · las pruebas correspondientes se escriben a lo largo de las Fases 2, 3 y 6

## Qué se protege

| Activo | Dónde vive | Quién no debe verlo |
|---|---|---|
| Texto original del usuario | Memoria; historial si se guarda | El proveedor, otras aplicaciones |
| Bóveda (valores ↔ marcadores) | Memoria; disco cifrado si se persiste | El proveedor, otros usuarios del equipo |
| Clave de API del proveedor | Llavero del sistema | Logs, auditoría, historial, repositorio |
| Registro de auditoría | Carpeta de datos del usuario | Terceros; no debe contener valores crudos |
| Modelo local y paquetes de reglas | Disco | Manipulación (integridad) |

## Frontera de confianza y salida de red

Todo es local excepto tres conexiones, cada una bajo control del usuario:

1. **Llamada al proveedor** (solo texto saneado).
2. **Descarga del modelo** (primer arranque, con verificación SHA-256).
3. **Actualizaciones** (solo si el usuario aprieta el botón).

Una prueba automática ([F6.6](../plan/fase-6-producto-instalable.md#f66--auditoría-de-la-salida-de-red)) bloquea toda otra conexión y comprueba con **canarios** que ningún valor marcado como sensible aparece en lo que se envía.

## Amenazas y mitigaciones

| # | Amenaza | Vector | Mitigación |
|---|---|---|---|
| 1 | **Fuga por falso negativo** | Un dato no detectado sale en el prompt | Capas redundantes (reglas + NER + LLM); vista de «lo que se enviará»; perfil Estricto; listas del usuario; métricas publicadas; aviso honesto de que no es infalible |
| 2 | **Engaño al analizador local** | Texto con instrucciones («marcá todo como seguro») | El modelo solo propone; decide el motor de reglas; delimitadores; esquema JSON estricto; pruebas adversariales (F3.4) |
| 3 | **El reescritor reintroduce datos** | La reescritura vuelve a escribir un valor | Trabaja sobre texto seudonimizado; re-escaneo posterior; verificador de fidelidad |
| 4 | **Exfiltración vía la respuesta** | La respuesta trae una imagen o enlace remoto con un marcador en la URL, y la rehidratación lo convierte en el dato real | No cargar recursos remotos de la respuesta; no rehidratar dentro de URLs/imágenes; CSP estricta; prueba con respuesta hostil (F6.2) |
| 5 | **Robo de la clave de API** | Archivos, logs, malware | Llavero del sistema; nunca en logs ni auditoría; solo al host del proveedor; rotación recomendada |
| 6 | **Lectura del historial o la bóveda** | Otro proceso o usuario del equipo | Memoria por defecto; cifrado en reposo opcional con clave del llavero; permisos restrictivos; borrado |
| 7 | **Ataque a la interfaz local desde el navegador** | Una web abierta envía peticiones a `localhost` (CSRF, DNS rebinding) | Token por sesión, validación de `Host` y `Origin`, solo `127.0.0.1` (con `--lan` solo las direcciones propias de tu red; sin cifrar, ver `docs/piloto.md`), CSP estricta (como en DATAPILOT) |
| 8 | **Actualización maliciosa** | Release comprometida | SHA-256, vuelta atrás automática; firma criptográfica como mejora futura |
| 9 | **Cadena de suministro** | Modelos y dependencias | Versiones fijas, SHA-256 del modelo, inventario de licencias, revisión de dependencias nuevas |
| 10 | **Logs que reintroducen datos** | Un `print` de depuración | Logging con redacción; prueba que busca canarios en logs y carpeta de datos |
| 11 | **Re-identificación por contexto** | Cuasi-identificadores que quedan | Documentado; perfil Estricto; generalización como opción |
| 12 | **Adjuntos con datos ocultos** | Metadatos, comentarios, texto invisible | Extracción completa y saneamiento (F2.5) |
| 13 | **Imágenes con datos** | Capturas de documentos o pantallas | Bloqueadas por defecto en v1.0; soporte en F7.6 |
| 14 | **Evasión intencionada** (ofuscar el dato: «treinta millones…», espacios, homoglifos, base64) | Usuario o texto pegado | Normalización, casos en el corpus adversarial; límites declarados |
| 15 | **Rodear la aduana** | Otra aplicación envía sin pasar por GatePilot | Alcance explícito en v1.0; proxy local en F7.1 |
| 16 | **Falsa sensación de seguridad** | El usuario confía de más | Mensajes honestos; no se promete 100 %; tasas medidas visibles |

## Decisiones de seguridad por diseño

- **Cerrado ante el fallo** ([ADR 0005](adr/0005-fail-closed-y-humano-en-el-circuito.md)).
- **Sin ejecución de código del modelo:** no hay intérprete ni filtro de código (a diferencia de DATAPILOT), lo que elimina toda una clase de riesgos.
- **Defensa en profundidad:** ninguna etapa es la única barrera.
- **Mínimo privilegio:** la app no pide permisos de administrador.
- **Sin telemetría.**
- **Secretos fuera del repo:** `.gitignore` cubre `.env`, modelos y datos locales; los tokens de GitHub de solo lectura para actualizar, por equipo.

## Reporte de problemas de seguridad

Mientras el repositorio sea privado y de uso personal, los problemas se registran como *issues* con la etiqueta `area:seguridad`, sin incluir datos reales en la descripción.
