# Ficha · Agente de logística · Agente SIE v5.0 (examen final)

| Campo | Descripción |
|---|---|
| **Propósito** | Despachar cada tramo del pedido desde el CD respetando stock, ventana de entrega y capacidad del camión, y registrar la entrega con su prueba (POD) |
| **Proceso** | Logística de distribución: almacén del CD, transporte de la ruta R-03 y entrega al cliente |
| **Entradas** | Evento `entrega` que programa el orquestador (O2) por cada tramo de la promesa: pedido, tramo, cantidad y fecha; POD y receptor llegan de la ruta (simulados en el guion) |
| **Salidas** | `ENTREGA-CONFIRMADA`, `SIN-POD`, `SIN-STOCK`, `FUERA-VENTANA` o `SOBRECARGA`; entrega ENT-xxx, salida de inventario, estado del pedido y el evento `factura` para finanzas (O3) |
| **Reglas** | L1 stock físico ≥ tramo · L2 ventana de la dirección (salida 06:30, 50 + 40 min) · L3 ≤ 400 paquetes por camión · L4 POD y receptor · L5 registro |
| **Permisos** | Registra entregas y salidas de inventario. **No** cambia cantidades ni precios del pedido y **no** decide si se factura |
| **Responsable humano** | Supervisor de distribución del CD Lima Norte (supuesto); Planeamiento CD si falta stock |
| **Escalamiento** | `ESC-<ENT>-L1/L2/L3/L4` con opciones (reprogramar, transferir, otra hora, obtener POD) |
| **En el caso PED-002** | 09/10 · ENT-002, 380 paquetes, llega 07:20, POD-002 · 12/10 · ENT-002-2, 220 paquetes, POD-002-2 (variante `sin-pod`: queda pendiente y se escala) |
| **Código** | `producto/sie/agentes/logistica.py` |
| **Bitácora** | Cada regla evaluada (V/F), IDs, cifras, escalamientos y resultado en la tabla `bitacora` y `logs/bitacora.jsonl`, con fecha de negocio y run |
| **IA generativa** | Opcional (modo `llm`): reescribe la explicación final; si una cifra no está en los hechos, se descarta y queda la plantilla (`producto/sie/llm/redaccion_proceso.py`) |
| **Límites** | Datos sintéticos y supuestos (`producto/sie/supuestos.py`); ERP simulado en SQLite; un CD y un producto con faltante en el caso |

Cómo verlo actuar: `cd producto` · `python -m sie caso --agente logistica` · reglas en [`procesos/REGLAS_FINAL.md`](../../procesos/REGLAS_FINAL.md).
