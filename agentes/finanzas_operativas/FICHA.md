# Ficha · Agente de finanzas operativas · Agente SIE v5.0 (examen final)

| Campo | Descripción |
|---|---|
| **Propósito** | Convertir cada entrega en una factura correcta, controlar la exposición de crédito y conciliar los abonos del banco con las facturas |
| **Proceso** | Finanzas operativas del O2C: facturación por entrega, cuentas por cobrar y conciliación bancaria |
| **Entradas** | Eventos `factura` (desde logística, O3) y `cobro` (abono bancario: importe, referencia, medio). Lee entregas, pedido, cliente, facturas y pagos |
| **Salidas** | `FACTURA-EMITIDA` o `FACTURA-BLOQUEADA`/`FACTURA-DUPLICADA`; `ABONO-CONCILIADO` o `ABONO-NO-CONCILIADO`; importes, vencimiento, exposición de crédito y el evento `indicadores` para el CEO (O4) |
| **Reglas** | F1 solo con POD · F2 importe con IGV y redondeo del EP · F3 acumulado ≤ pedido, sin duplicados · F4 vencimiento = emisión + crédito · F5 exposición ≤ 80 % · F6 referencia + importe exacto · F7 pedido cobrado → CEO |
| **Permisos** | Emite facturas simuladas (serie SIM, sin validez tributaria) y aplica abonos conciliados. **No** anula facturas, no aplica abonos dudosos ni cambia condiciones de crédito |
| **Responsable humano** | Facturación (factura bloqueada o duplicada), Tesorería (abono no conciliado), Créditos y cobranzas (exposición) |
| **Escalamiento** | `ESC-<FAC>-F1/F3` y `ESC-<PAG>-F6`, con las facturas candidatas por importe |
| **En el caso PED-002** | 09/10 · FAC-002 S/ 8 415,57 vence 24/10 · 12/10 · FAC-002-2 S/ 4 872,17 vence 27/10 · 24/10 y 27/10 · abonos conciliados → pedido cerrado |
| **Código** | `producto/sie/agentes/finanzas_operativas.py` |
| **Bitácora** | Cada regla evaluada (V/F), IDs, cifras, escalamientos y resultado en la tabla `bitacora` y `logs/bitacora.jsonl`, con fecha de negocio y run |
| **IA generativa** | Opcional (modo `llm`): reescribe la explicación final; si una cifra no está en los hechos, se descarta y queda la plantilla (`producto/sie/llm/redaccion_proceso.py`) |
| **Límites** | Datos sintéticos y supuestos (`producto/sie/supuestos.py`); ERP simulado en SQLite; un CD y un producto con faltante en el caso |

Cómo verlo actuar: `cd producto` · `python -m sie caso --agente finanzas_operativas` · reglas en [`procesos/REGLAS_FINAL.md`](../../procesos/REGLAS_FINAL.md).
