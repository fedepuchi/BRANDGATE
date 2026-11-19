# Glosario

| Término | Significado |
|---|---|
| **Aduana** | El conjunto de etapas locales que revisan, protegen y mejoran un prompt antes de enviarlo |
| **Proveedor** | La API en la nube a la que se envía el prompt (Gemini, primero) |
| **Hallazgo** (*finding*) | Algo que la aduana encontró en el texto: un dato sensible, un problema del prompt, un tema legal. Tiene categoría, posición, confianza, gravedad y motivo |
| **Decisión** | La acción que resulta de aplicar la política a los hallazgos: permitir, ofuscar, confirmar o bloquear |
| **Política** | Reglas que convierten hallazgos en acciones; se elige por **perfil** |
| **Perfil** | Conjunto de ajustes de la política: Personal, Equilibrado o Estricto |
| **Paquete** (*pack*) | Archivo versionado con las reglas de una jurisdicción (p. ej. la Ley 81 de 2019 de Panamá) |
| **Seudonimización** | Sustituir datos por marcadores de modo que solo quien tiene la bóveda pueda restituirlos. No es anonimización |
| **Anonimización** | Hacer imposible identificar a la persona; mucho más exigente y casi nunca alcanzable con solo ocultar campos |
| **Marcador** | Etiqueta que reemplaza a un dato (`[PERSONA_1]`) |
| **Bóveda** | Almacén local de la correspondencia marcador ↔ valor, por conversación |
| **Rehidratación** | Restituir los valores originales en la respuesta del proveedor, en local |
| **PII** | Información de identificación personal |
| **Datos sensibles / categorías especiales** | Datos cuyo uso indebido puede discriminar o dañar gravemente (salud, creencias, orientación sexual, etc.) |
| **Falso negativo** | Un dato sensible que la aduana no detectó |
| **Falso positivo** | Algo marcado como sensible que no lo era |
| **Recall (exhaustividad)** | De todos los datos sensibles que había, qué fracción se detectó |
| **Precisión** | De todo lo que se marcó, qué fracción era realmente sensible |
| **Canario** | Cadena única sembrada en las pruebas para comprobar que no se filtra a ningún lugar |
| **Inyección de instrucciones** (*prompt injection*) | Texto que intenta darle órdenes al modelo desde dentro de un documento o dato |
| **Fail-closed (cerrado ante el fallo)** | Ante un error, se hace lo más restrictivo: no se envía |
| **Gramática / esquema** | Restricción que obliga al modelo local a producir solo JSON que cumple un esquema |
| **NER** | Reconocimiento de entidades nombradas (personas, organizaciones, lugares) |
| **GGUF** | Formato de archivo de los modelos que usa llama.cpp |
| **Streaming** | Respuesta que llega por fragmentos a medida que se genera |
| **ADR** | Registro de una decisión de arquitectura, con su contexto y consecuencias |
| **Walking skeleton (esqueleto andante)** | Versión mínima que recorre todo el camino de punta a punta, antes de profundizar en cada pieza |
| **Brief** | Plantilla guiada de marketing (objetivo, audiencia, canal, tono, llamado a la acción…) con la que el usuario puede empezar un pedido |
| **Prompt base** | Instrucciones fijas de la IA local, orientadas a marketing, con las que analiza y reescribe prompts |
| **Perfil de marca** | Voz, glosario y palabras prohibidas de una marca, guardados en local para reutilizarlos (a confirmar) |
| **Base de contactos** | Tabla con correos, teléfonos o nombres de muchas personas; nunca se envía cruda |
| **Claim** | Afirmación publicitaria comprobable («el más rápido», «sin efectos secundarios») |
| **KPI** | Indicador con el que se mide si una acción de marketing funcionó |
