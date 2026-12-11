# BrandGate · Pruebas con capturas

*App de Mac 0.0.2 · 11 de diciembre de 2026 · Gemini con clave del plan gratuito · IA local Qwen2.5-7B*

## Resumen

| # | Prueba | Resultado |
|---|---|---|
| 1 | Portada y logo | Correcto |
| 2 | «Este equipo» | Correcto |
| 3 | Probar conexión | Correcto |
| 4 | Probar también una imagen | Correcto (esperado en el plan gratuito) |
| 5 | Pedido de texto con un dato personal | Correcto |
| 6 | Respuesta de Gemini | Correcto |
| 7 | Prompt en inglés por la IA local | Correcto, con una observación ya corregida (hallazgo 2) |
| 8 | Error de imagen por el plan | Correcto |
| 9 | Credencial bloqueada | Correcto |

## Entorno

- **App:** BrandGate 0.0.2 para Mac (Apple Silicon), la ventana nativa construida en la carpeta dist del proyecto, con el logo de la M de dos arcos.
- **IA local:** Qwen2.5-7B-Instruct (Q4_K_M) en llama.cpp con Metal; carga en segundo plano.
- **Gemini:** Clave guardada en el Llavero de macOS, plan gratuito de Google, modo «Gemini» y modelo «Automático».
- **Datos:** Todos ficticios: la clienta «Ana Pérez» y un token falso. El enlace de wifi con su token se tapó en las capturas.

## Pruebas

### 1. Portada y logo

![Portada y logo](assets/capturas/01-portada-con-logo.png)

Se abre la ventana nativa con la M de dos arcos en la barra lateral y en la portada, el saludo y los ejemplos.

**Resultado:** Correcto.

### 2. «Este equipo»

![«Este equipo»](assets/capturas/02-este-equipo.png)

El diálogo muestra la clave de Gemini guardada en el llavero, la IA local lista (qwen2.5-7b-instruct-q4_k_m) y el acceso por wifi activado.

**Resultado:** Correcto.

### 3. Probar conexión

![Probar conexión](assets/capturas/03-probar-conexion.png)

«Clave aceptada: 51 modelos disponibles». El texto de prueba lo respondió gemini-3.1-flash-lite-preview en 0,8 s y la lista incluye tres modelos de imagen.

**Resultado:** Correcto.

### 4. Probar también una imagen

![Probar también una imagen](assets/capturas/04-probar-imagen-sin-plan.png)

Google responde HTTP 429 (cuota) y la app agrega: «Según la documentación de Google, las imágenes de Gemini no están en el plan gratuito».

**Resultado:** Correcto (esperado en el plan gratuito).

### 5. Pedido de texto con un dato personal

![Pedido de texto con un dato personal](assets/capturas/05-texto-con-dato-protegido.png)

El pedido menciona a la clienta Ana Pérez. La tarjeta de la aduana marca el nombre («Se protege → [PERSONA_1]») y muestra el texto que saldría con el marcador.

**Resultado:** Correcto.

### 6. Respuesta de Gemini

![Respuesta de Gemini](assets/capturas/06-respuesta-de-gemini.png)

Tras pulsar Enviar llega la respuesta en menos de 6 s, generada por gemini-3.1-flash-lite-preview.

**Resultado:** Correcto.

### 7. Prompt en inglés por la IA local

![Prompt en inglés por la IA local](assets/capturas/07-prompt-en-ingles-por-ia-local.png)

Para un pedido de imagen, la IA local prepara en 6,4 s un prompt en inglés y la tarjeta muestra los dos textos: el pedido protegido y el prompt que se enviará. En esta captura el prompt agregó un rótulo con el nombre de la marca que nadie pidió.

**Resultado:** Correcto, con una observación ya corregida (hallazgo 2).

### 8. Error de imagen por el plan

![Error de imagen por el plan](assets/capturas/08-error-de-imagen-por-plan.png)

Al enviar el pedido de imagen, Google responde 429. El mensaje es corto, sin enlaces, y explica que el plan gratuito no incluye imágenes.

**Resultado:** Correcto.

### 9. Credencial bloqueada

![Credencial bloqueada](assets/capturas/09-credencial-bloqueada.png)

Un pedido con un token falso queda «Bloqueado»: el dato se reemplaza por [BLOQUEADO: API_KEY], no hay botón de enviar y solo se ofrece «Editar pedido».

**Resultado:** Correcto.

## Hallazgos

| # | Hallazgo | Estado |
|---|---|---|
| 1 | La tarjeta de nombres decía «todavía no hay IA local» aunque la IA local estaba lista. | Corregido: el texto ahora explica que los nombres se detectan con reglas simples. |
| 2 | La IA local agregaba como letrero el nombre de la marca («para un post de X») en el prompt en inglés. | Corregido: el programa rechaza un texto entre comillas que la persona no escribió y reintenta pidiendo cero texto en la imagen. Probado con el modelo real. |
| 3 | El plan de la app estaba en «De pago» con una clave gratuita: se perdía la protección reforzada del plan gratuito. | Resuelto: se dejó en «Gratuito»; lo confirma la bitácora de auditoría (plan = gratuito). El plan no se guarda entre sesiones: al abrir la app vuelve a «Gratuito». |
| 4 | En las capturas el selector de plan no se veía actualizado tras pulsarlo (la ventana estaba en segundo plano). | Se quitó la transición de color de los selectores para que el estado se vea al instante. Sin reconfirmar con la ventana en primer plano. |
| 5 | Las imágenes reales de Gemini no funcionan con un plan gratuito. | Limitación de Google, no un error de la app: la app lo explica. Se podrá probar con un plan de pago. |
| 6 | Los modelos nuevos de texto de Gemini tardaban entre 15 y más de 45 s. | Corregido: el modo automático usa primero el modelo ligero (≈ 1 s), lanza el siguiente si uno no responde en 5 s y recuerda el que ganó. |

## Windows

El instalador de Windows (BrandGate-Setup-0.0.2.exe, 442 MB) se construyó en GitHub Actions el 11 de diciembre de 2026 (ejecución 48850111338, unos 12 minutos) y salió bien al primer intento, con el autodiagnóstico del paquete sin GPU. SHA-256: f8659da6b3da1442836093c77ba0963f09a0594c5fd506cd49b77586a5707b02. Está sin firmar: SmartScreen puede avisar. Todavía no se instaló en una PC con Windows: falta esa prueba y la de «Diagnóstico».

## Pendiente

- Verificar el instalador de Windows en la PC con la placa NVIDIA (acceso directo «Diagnóstico»).
- Probar imágenes reales de Gemini con una clave de un plan de pago.
- Las apps no están firmadas ni notarizadas: en otro equipo, el sistema pedirá permiso la primera vez.
