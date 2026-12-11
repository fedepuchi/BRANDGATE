# Roadmap de GatePilot

Estado al 17-nov-2026: **planificación. Sin código.** Producto **especializado en marketing** ([docs/14](docs/14-especializacion-marketing.md)). El detalle paso a paso está en [`plan/`](plan/00-indice.md); el seguimiento, en los [milestones](https://github.com/fedepuchi/BRANDGATE/milestones) de GitHub.

## Versiones

| Versión | Nombre | Fases | Qué trae | Se puede usar para… |
|---|---|---|---|---|
| — | Fundamentos | [F0](plan/fase-0-fundamentos.md) | Visión validada, decisiones cerradas, términos del proveedor verificados, consulta legal | Nada (documentación) |
| **v0.1** | **Barrera** | [F1](plan/fase-1-esqueleto-tecnico.md) + [F2](plan/fase-2-barrera-de-datos.md) | Camino completo prompt → aduana → Gemini → respuesta; detectores con validadores; ofuscación reversible; políticas; adjuntos; auditoría | Uso propio con datos de formato fijo protegidos (sin IA local aún) |
| **v0.2** | **IA local** | [F3](plan/fase-3-ia-local.md) + [F4](plan/fase-4-mejora-de-prompts.md) | Detección contextual (nombres, datos de clientes, lanzamientos, secretos), inyección, calidad del prompt de marketing, prompt base, brief de arranque y plantillas, preguntas y reescritura verificada | Uso propio diario |
| **v0.3** | **Legal** | [F5](plan/fase-5-legal-y-cumplimiento.md) | Paquetes por jurisdicción, temas legales, perfil por plan del proveedor, avisos revisados, informe | Uso con datos de terceros, con las reservas del caso |
| **v1.0** | **Producto** | [F6](plan/fase-6-producto-instalable.md) | Interfaz completa, revisión de respuestas, configuración, historial, primer arranque, auditoría de red, instaladores y actualizador | Instalar y usar en Windows y Mac |
| v1.x | Extensiones | [F7](plan/fase-7-extensiones.md) | Proxy local, más proveedores, navegador, equipos, modelo propio, imágenes | Backlog |

## Camino crítico

```
F0 ─► F1 ─► F2 ─► F3 ─► F4 ─► F6
                    └──► F5 ─┘          (F5 puede ir en paralelo con F4, salvo F5.5 que espera al abogado)
```

- **F1 antes que todo lo demás:** sin el esqueleto no hay dónde probar nada, y el empaquetado de humo (F1.6) destapa los problemas de Windows cuando todavía es barato arreglarlos.
- **F2 antes que F3:** las reglas cubren lo más grave, son medibles y fijan la vara (corpus de evaluación) con la que se juzgará a la IA local.
- **F0.6 → F5.5:** la consulta legal es una dependencia externa; conviene agendarla temprano.

## Criterios para pasar de una versión a la siguiente

| Paso | Criterio |
|---|---|
| F0 → F1 | Visión validada (F0.1), nombre/jurisdicción/licencia cerrados (F0.2), reutilización de DATAPILOT decidida (F0.3), métricas fijadas (F0.5) |
| v0.1 → v0.2 | Umbrales de F2.1 cumplidos sobre el corpus y la prueba de que los canarios no salen (auditoría F2.6) |
| v0.2 → v0.3 | Línea base de F3.6 medida y cumplida (o excepciones decididas); A/B de F4.7 hecho |
| v0.3 → v1.0 | Textos legales aprobados (F5.5) y auditoría de salida de red en verde (F6.6) |

## Fuera de la v1.0 (a propósito)

Proxy local, otros proveedores, extensión de navegador, modo equipo, modelo propio y detección en imágenes: [Fase 7](plan/fase-7-extensiones.md). Se evalúan con datos de uso real, no antes.
