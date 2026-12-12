# Ficha · Agente CEO · Agente SIE v5.0 (examen final)

| Campo | Descripción |
|---|---|
| **Propósito** | Consolidar el caso en indicadores operativos y financieros, explicar la causa raíz con la bitácora y proponer a la gerencia una decisión con alternativas comparadas |
| **Proceso** | Gestión integrada (S&OP): conecta mantenimiento, cadena, ventas, logística y finanzas |
| **Entradas** | Evento `indicadores` (desde finanzas, O4) con el pedido; lee toda la base. Evento `decision_gerencial` con la opción que eligió la persona |
| **Salidas** | `DECISION-GERENCIAL` (espera a la persona) con K1–K5 y el resumen ejecutivo; `DECISION-REGISTRADA` cuando la persona decide |
| **Reglas** | K1 nivel de servicio (fill rate a tiempo, OTIF) · K2 venta diferida y su costo financiero · K3 cobranza · K4 causa raíz · K5 alternativas A/B/C con costo |
| **Permisos** | Solo lectura. **No** cambia documentos operativos ni decide: recomienda |
| **Responsable humano** | Gerencia de Operaciones en el Comité S&OP (supuesto) |
| **Escalamiento** | Siempre: `ESC-PED-002-K5` con las opciones A, B y C y la recomendada |
| **En el caso PED-002** | 27/10 · 380 de 600 a tiempo (63 %), OTIF no, S/ 4 872,17 diferidos 3 días, todo cobrado · recomienda A: pre-producir 240 paquetes (≈ S/ 16,69 por parada) |
| **Código** | `producto/sie/agentes/ceo.py` |
| **Bitácora** | Cada regla evaluada (V/F), IDs, cifras, escalamientos y resultado en la tabla `bitacora` y `logs/bitacora.jsonl`, con fecha de negocio y run |
| **IA generativa** | Opcional (modo `llm`): reescribe la explicación final; si una cifra no está en los hechos, se descarta y queda la plantilla (`producto/sie/llm/redaccion_proceso.py`) |
| **Límites** | Datos sintéticos y supuestos (`producto/sie/supuestos.py`); ERP simulado en SQLite; un CD y un producto con faltante en el caso |

Cómo verlo actuar: `cd producto` · `python -m sie caso --agente ceo` · reglas en [`procesos/REGLAS_FINAL.md`](../../procesos/REGLAS_FINAL.md).
