# Ficha · Agente de cadena de suministro · Agente SIE v5.0 (examen final)

| Campo | Descripción |
|---|---|
| **Propósito** | Mantener el abastecimiento del CD: reprogramar la reposición planta → CD cuando una parada la retrasa, vigilar la cobertura de inventario y registrar la recepción de lotes |
| **Proceso** | Cadena de suministro: reposición, inventario del CD Lima Norte (ALM-001) y backorders |
| **Entradas** | Eventos `reposicion` (desde mantenimiento: OT, fin de OT, reposición) y `recepcion` (lote que llega al CD). Lee plan de reposición, movimientos de inventario y pedidos |
| **Salidas** | `REPOSICION-REPROGRAMADA` o `ALERTA-COBERTURA`, `RECEPCION-CONFORME` o `RECEPCION-OBSERVADA`; nueva fecha, ATP, brecha, movimiento de entrada y pedidos cubiertos |
| **Reglas** | S1 reprogramar = fin de OT + 5 días · S2 cobertura = (días hasta la reposición + 3) × 45 paq/día · S3 recepción conforme · S4 backorders cubiertos |
| **Permisos** | Cambia fecha y estado del plan de reposición y registra la entrada al CD. **No** crea pedidos, no promete fechas al cliente y no despacha |
| **Responsable humano** | Planeamiento CD (supuesto): reasigna stock, pide transferencias o acepta una recepción distinta |
| **Escalamiento** | Alerta S2 a Planeamiento CD (no detiene el caso) · recepción que no cuadra → `ESC-<REP>-S3` |
| **En el caso PED-002** | 03/10 · REP-2026-041 del 06/10 al 12/10; ATP 462 < 540 → alerta · 12/10 · entran 240 paquetes, cubren los 220 pendientes de PED-002 |
| **Código** | `producto/sie/agentes/cadena_suministro.py` |
| **Bitácora** | Cada regla evaluada (V/F), IDs, cifras, escalamientos y resultado en la tabla `bitacora` y `logs/bitacora.jsonl`, con fecha de negocio y run |
| **IA generativa** | Opcional (modo `llm`): reescribe la explicación final; si una cifra no está en los hechos, se descarta y queda la plantilla (`producto/sie/llm/redaccion_proceso.py`) |
| **Límites** | Datos sintéticos y supuestos (`producto/sie/supuestos.py`); ERP simulado en SQLite; un CD y un producto con faltante en el caso |

Cómo verlo actuar: `cd producto` · `python -m sie caso --agente cadena_suministro` · reglas en [`procesos/REGLAS_FINAL.md`](../../procesos/REGLAS_FINAL.md).
