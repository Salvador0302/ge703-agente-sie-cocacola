# Declaración de uso de IA · PC3 y examen final

## Herramienta usada en el desarrollo

| Campo | Registro |
|---|---|
| Herramienta | Claude Code (Anthropic), modelo Claude Opus 5.5 |
| Quién la usó | Salvador Barrionuevo Gutierrez (líder y arquitecto), en su computadora y con su cuenta de git |
| Periodo | Desde el 07/11/2026 |
| Propósito | Lectura y síntesis de los antecedentes (EP, PC2, PC3, PC4), propuesta del plan y de la arquitectura, implementación del código del Agente SIE (bloques A, B, C y D), pruebas automáticas, diagramas y documentación del repositorio |
| Datos entregados a la IA | Solo material del curso, trabajo previo del grupo y datos sintéticos. Ningún dato real de ACL, de clientes ni de personas |
| Evidencia | Cada commit hecho con asistencia de IA lleva la línea `Co-Authored-By: Claude Opus 5.5` en el historial de git |

## Apoyo de IA en el informe y la presentación de la PC3

| Campo | Registro |
|---|---|
| Herramienta | Claude (Anthropic), modelo Claude Opus 5.5 |
| Fecha | 13/11/2026 |
| Propósito | Redacción del informe y de la presentación a partir de los datos, la evidencia y las salidas de la demo del repositorio; búsqueda de fuentes públicas sobre ACL (plantas y centros de distribución), citadas con fecha de acceso |
| Validación humana | Salvador Barrionuevo revisa las cifras contra la salida de la demo y los CSV antes de entregar |

## Apoyo de IA en el examen final (v5.0, desde el 12/12/2026)

| Campo | Registro |
|---|---|
| Herramienta | Claude (Anthropic), modelo Claude Opus 5.5, con acceso al repositorio y a la carpeta del curso |
| Propósito | Lectura de las guías S12–S16 y de la rúbrica del examen final; implementación de los agentes de mantenimiento, cadena de suministro, logística, finanzas operativas y CEO, del orquestador con continuidad y del caso integrado; pruebas; informe visual; borrador del informe final con la plantilla del curso; guion y video base; guía de estudio |
| Datos entregados a la IA | Material del curso, trabajo previo del grupo y datos sintéticos. Ningún dato real de ACL ni de personas |
| Validación humana | El grupo revisa las reglas, los supuestos (`producto/sie/supuestos.py`) y las cifras contra la salida de `python -m sie caso` antes de entregar; completa los códigos y las contribuciones del informe y graba la narración del video |
| Evidencia | Commits de la rama `examen-final` con la línea `Co-Authored-By: Claude Opus 5.5` |

## IA generativa dentro del producto (app web, v5.1)

| Uso | Qué hace | Control |
|---|---|---|
| Intérprete del agente comercial | Lee el texto del pedido y lo traduce a cliente, cotización y cantidad con herramientas de solo lectura del CRM | El ERP valida C1–C5; si la IA falla, intérprete de reglas |
| Redacción de los agentes y narración de la demo | Explica en lenguaje claro lo que ya decidieron las reglas | Toda cifra se compara con los hechos; si no está, se usa la plantilla (ADR-001) |
| Asistente de compras de la tienda | Conversa con el cliente sobre precios, stock, lo más vendido, su pedido y su carrito; puede proponer productos que el cliente agrega con un clic | Solo recibe los datos de ese cliente; no confirma pedidos, fechas ni descuentos; respuesta con cifras no verificables o códigos internos → asistente de reglas |
| Imágenes de los productos | Ilustraciones propias generadas por código (SVG), sin logotipos ni fotos de marca | Etiqueta «imagen referencial»; el equipo puede reemplazarlas por fotos propias |

## Validación humana

| Integrante | Validación |
|---|---|
| Barrionuevo Gutierrez, Salvador Jhou | Decidió el plan y las ocho decisiones de diseño, revisó y aprobó cada pull request y ejecutó la demo |
| Leandro Ochoa, Gianmarco | Calcula a mano los resultados esperados de los casos (`pruebas/CASOS.csv`) y revisa el PR del bloque B (datos y ERP simulado) |
| Cornejo Palomino, José Julián | Autor del recorrido O2C y de los casos EP-N y EP-X del EP que el agente reproduce |
| Urbano Lara, David Alexis | Ver `arquitectura/ROLES_EQUIPO.md` |

Además de la revisión humana, el código se valida con pruebas independientes de la IA que la produjo:

- **Contra el EP:** los 12 intentos del EP se reproducen con los mismos códigos y pedidos al céntimo.
- **Contra el contrato:** las respuestas coinciden con los mensajes de ejemplo del contrato.
- **Recorrido completo:** la demo cierra con una tabla de resultado esperado frente a observado.

## IA dentro del producto (modo `llm`)

En modo `llm`, el agente usa Gemini (Google AI Studio, nivel gratuito, `gemini-2.5-flash`) o la Claude API (`claude-opus-5-5`), según `LLM_PROVEEDOR`, solo para interpretar el texto del pedido y redactar la explicación. Las decisiones (códigos, cantidades, importes, promesas) las toma un motor de reglas determinista. Una redacción con cifras que no estén en los hechos se descarta (ADR-001). El modo por defecto y de la demo es `reglas`, sin IA. A la fecha, el modo `llm` está probado con una simulación de la API, no contra la API real.

## Límites

La salida de la IA no es fuente primaria. Las afirmaciones sobre ACL se sostienen en las fuentes de `fuentes/BIBLIOGRAFIA.md`; lo que no tiene fuente se marca como SUPUESTO o PENDIENTE.
