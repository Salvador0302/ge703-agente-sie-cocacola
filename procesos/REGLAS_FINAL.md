# Reglas del examen final: seis agentes y el orquestador

Caso integrado: **«De la parada de la llenadora al cobro»** (PED-002, Comercial Los Olivos). Las reglas del agente comercial y del ERP (R1–R9, P1–P3, C1–C5) siguen en [`REGLAS.md`](REGLAS.md). Este documento agrega las reglas de mantenimiento (M), cadena de suministro (S), logística (L), finanzas operativas (F), CEO (K) y orquestador (O). Los valores numéricos son **supuestos del equipo** sobre datos sintéticos (`producto/sie/supuestos.py`).

**Principio común:** las reglas deciden; la IA generativa (opcional) solo interpreta texto y redacta explicaciones, y toda cifra que escribe se verifica contra los hechos. Ningún agente crea un documento que le corresponda a otro proceso, y toda excepción se escala a una persona con causa, opciones y fecha límite.

## Orquestador (O)

| ID | Regla | Qué hace en el caso |
|---|---|---|
| Ruta | El tipo de evento decide el agente (`RUTAS`): `orden_trabajo` → mantenimiento, `reposicion`/`recepcion` → cadena, `pedido`/`decision_humana` → comercial, `entrega` → logística, `factura`/`cobro` → finanzas, `indicadores`/`decision_gerencial` → CEO | Registra `enrutar` en la bitácora antes de cada paso |
| O1 | Una parada que quita capacidad pasa a cadena de suministro | Mantenimiento → cadena el 03/10 |
| O2 | El pedido creado por el ERP se programa en logística: un despacho por tramo de la promesa | PED-002 → ENT tramo 1 (09/10, 380) y tramo 2 (12/10, 220) |
| O3 | Toda entrega registrada pasa a finanzas, que factura solo si tiene POD | ENT-002 → FAC-002; ENT-002-2 → FAC-002-2 |
| O4 | El pedido cobrado completo cierra el caso y pasa al CEO | PAG-002-2 → indicadores el 27/10 |
| O5 | Si un agente queda esperando a una persona, el caso se pausa hasta que decide | ESC-SOL-002-1 (Preventista 2) y ESC-PED-002-K5 (Gerencia) |
| — | Un agente no puede activar a otro fuera de esta tabla: la propuesta se registra como rechazada | Control contra agentes que se salten el flujo |
| — | Orden: fecha de negocio; en el mismo día, la decisión humana primero, luego recepción, despacho y factura | El lote del 12/10 entra antes del despacho del 12/10 |

## Mantenimiento (M) · responsable: Jefe de mantenimiento de planta

| ID | Regla | Valor en el caso |
|---|---|---|
| M1 | La OT debe existir y estar planificada; una OT correctiva en un activo crítico se escala | OT-2026-0107 preventiva planificada ✔ |
| M2 | Capacidad perdida = capacidad del activo × horas de parada / 24 | 60 paq/día × 96 h / 24 = **240 paquetes** de PRD-001 |
| M3 | Toda reposición del producto con fecha original entre el inicio de la OT y su fin + lead time queda afectada | REP-2026-041 (240 paq, prevista 06/10) |
| M4 | Activo de criticidad A: aviso prioritario a Planeamiento CD | ACT-LLN-01 criticidad A |

## Cadena de suministro (S) · responsable: Planeamiento CD

| ID | Regla | Valor en el caso |
|---|---|---|
| S1 | Nueva fecha de reposición = fin de la OT + lead time (5 días: producción, liberación y traslado) | 07/10 + 5 = **12/10** (antes 06/10) |
| S2 | El ATP de hoy debe cubrir la demanda hasta la reposición más 3 días de cobertura (45 paq/día) | ATP 462 < (9 + 3) × 45 = 540 → **alerta de quiebre**, faltan 78 |
| S3 | Un lote entra al CD solo si la reposición existe, no se recibió antes y la cantidad coincide | 240 de 240 ✔ el 12/10 |
| S4 | Tras la recepción se informan los pedidos pendientes que quedan cubiertos | PED-002 (220 pendientes) |

## Comercial y ERP (C, R) · responsable: ejecutivo de la cuenta (Preventista 2)

Sin cambios desde la PC3: C1–C5 en el ERP; el 07/10 C5 falla (ATP 380 de 600) → `ATP-PARCIAL` con la causa OT-2026-0107 y la propuesta 380 el 09/10 + 220 el 12/10. El 08/10 el Preventista 2 registra que el cliente acepta (evidencia ACEP-SOL-002-2), el agente envía EV-05 y **solo el ERP** crea PED-002 por S/ 13 287,74.

## Logística (L) · responsable: Supervisor de distribución del CD Lima Norte

| ID | Regla | Tramo 1 (09/10) | Tramo 2 (12/10) |
|---|---|---|---|
| L1 | Stock físico del CD (incluye lo recibido hoy) ≥ cantidad del tramo | 380 ≥ 380 ✔ | 240 ≥ 220 ✔ |
| L2 | La descarga termina dentro de la ventana de la dirección (salida 06:30, 50 min de tránsito, 40 de descarga) | vie 07:20–08:00 en Lun-Vie 07:00-12:00 ✔ | lun 07:20–08:00 ✔ |
| L3 | Cantidad ≤ capacidad del camión de la ruta R-03 (400 paquetes) | ✔ | ✔ |
| L4 | Entrega "Confirmada" solo con POD y receptor; sin POD queda "Pendiente de POD" y se escala | POD-002 ✔ | POD-002-2 ✔ (variante `sin-pod`: ✖) |
| L5 | Registra entrega, salida de inventario y estado del pedido | ENT-002 · pedido en "Entrega parcial" | ENT-002-2 · pedido "Entregado" |

## Finanzas operativas (F) · responsables: Facturación y Tesorería

| ID | Regla | Valor en el caso |
|---|---|---|
| F1 | Facturar solo una entrega "Confirmada" con POD (condición "Por entrega"); sin POD la factura se bloquea y se escala | ENT-002 con POD-002 ✔ |
| F2 | Importe = cantidad entregada × precio × (1 − descuento) + IGV 18 %, redondeo del EP | 380 × 20,40 × 0,92 = 7 131,84 + 1 283,73 = **S/ 8 415,57** |
| F3 | Lo facturado acumulado nunca supera el total del pedido; no se duplica una factura | 8 415,57 + 4 872,17 = 13 287,74 = 100 % |
| F4 | Vencimiento = emisión + días de crédito del cliente (CLI-002: 15) | FAC-002 vence 24/10 · FAC-002-2 vence 27/10 |
| F5 | Exposición = (por cobrar + por facturar) / límite de crédito; alerta sobre 80 % | 13 287,74 / 20 000 = 66 % ✔ |
| F6 | Un abono se aplica solo si su referencia identifica una factura emitida y el importe coincide con su saldo (± S/ 0,01); si no, partida no conciliada → Tesorería | PAG-002-1 → FAC-002 ✔ · PAG-002-2 → FAC-002-2 ✔ (variante `abono-sin-referencia`: ✖) |
| F7 | Pedido facturado y cobrado completo → se cierra y pasa al CEO | 27/10 ✔ |

## CEO (K) · decide: Gerencia de Operaciones en el Comité S&OP

| ID | Regla | Valor en el caso |
|---|---|---|
| K1 | Nivel de servicio: entregado a tiempo / pedido y OTIF | 380 / 600 = 63 %; OTIF no; saldo 3 días tarde |
| K2 | Efecto en ingresos: venta facturada después de la fecha prometida y su costo financiero (12 % anual) | S/ 4 872,17 diferidos 3 días ≈ S/ 4,81 |
| K3 | Cobranza: días entre factura y cobro, atrasos | 15 y 15 días, sin atraso |
| K4 | Causa raíz trazable en la bitácora | OT-2026-0107 → −240 paq → REP-2026-041 al 12/10 → ATP-PARCIAL |
| K5 | Comparar alternativas para la próxima parada y **recomendar**; la persona decide | A pre-producir 240 paq ≈ S/ 16,69 (240 × 14,10 × 20 % × 9/365) frente a S/ 1 120,32 de margen y S/ 5 315,10 de venta en riesgo |

## Variantes de excepción del mismo caso

| Variante | Qué cambia | Qué hace el sistema | Quién decide |
|---|---|---|---|
| `sin-pod` | El tramo 2 llega sin POD firmado | L4 escala; F1 bloquea FAC-002-2 (S/ 4 872,17 sin facturar) | Supervisor de distribución (POD) y Facturación |
| `abono-sin-referencia` | El abono del 27/10 llega sin referencia | F6 no lo aplica; propone FAC-002-2 como candidata por importe | Tesorería |
| `rechaza` | El cliente rechaza 380 + 220 | No hay pedido, entregas ni facturas; los abonos no se esperan | Preventista 2 con el cliente |
