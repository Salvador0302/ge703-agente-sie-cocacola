# Ficha · Orquestador · Agente SIE v5.0 (examen final)

| Campo | Descripción |
|---|---|
| **Propósito** | Coordinar a los seis agentes: recibir cada evento, enviarlo al agente de su proceso, despachar los eventos que proponen los agentes solo si una regla de continuidad lo permite y pausar el caso cuando una persona debe decidir |
| **Qué lo activa** | Eventos externos (inicio de una OT, llamada del cliente, llegada de un lote, abono bancario) y las decisiones de las personas |
| **Cómo decide a quién llamar** | Tabla `RUTAS`: el tipo de evento define el agente. No interpreta el negocio ni decide montos o fechas |
| **Qué conserva** | El `run_id` del caso, la cola de eventos ordenada por fecha de negocio y prioridad, y cada paso en la bitácora (`enrutar`, `continuidad`) |
| **Cómo enlaza resultados** | Reglas O1–O5 (`CONTINUIDAD`): O1 mantenimiento → cadena · O2 pedido → logística por tramo · O3 entrega → finanzas · O4 cobro completo → CEO · O5 pausa hasta la decisión humana |
| **Qué no hace** | No decide por las personas, no crea documentos y rechaza (y registra) cualquier evento propuesto fuera de la tabla de continuidad |
| **Decisiones humanas que coordina** | ESC-SOL-002-1 (Preventista 2 con el cliente) y ESC-PED-002-K5 (Gerencia de Operaciones); en las variantes, Supervisor de distribución, Facturación y Tesorería |
| **Código** | `producto/sie/orquestador.py` (`Orquestador.recorrer`) y guion del caso `producto/sie/caso.py` |

Cómo verlo actuar: `cd producto` · `python -m sie caso` (el orquestador aparece en cada paso) · reglas en [`procesos/REGLAS_FINAL.md`](../../procesos/REGLAS_FINAL.md).
