# Ficha · Agente de mantenimiento · Agente SIE v5.0 (examen final)

| Campo | Descripción |
|---|---|
| **Propósito** | Traducir una orden de trabajo (OT) en impacto sobre la capacidad de producción y avisar a la cadena de suministro qué reposiciones quedan afectadas |
| **Proceso** | Gestión de activos y mantenimiento (plan de mantenimiento preventivo de la planta) y su vínculo con la disponibilidad |
| **Entradas** | Evento `orden_trabajo` con `id_ot` y la fecha en que la OT entra en ejecución. Lee `ordenes_trabajo`, `activos` y `plan_reposicion` |
| **Salidas** | Código `IMPACTO-CAPACIDAD` (o `OT-CORRECTIVA`, `OT-INEXISTENTE`), paquetes perdidos, reposiciones afectadas y el evento `reposicion` que propone al orquestador (regla O1) |
| **Reglas** | M1 OT planificada · M2 capacidad perdida = capacidad × horas / 24 · M3 reposiciones afectadas en la ventana inicio–fin + lead time · M4 criticidad A = aviso prioritario (`procesos/REGLAS_FINAL.md`) |
| **Permisos** | Lee activos, OT y plan de reposición; solo cambia el estado de la OT a «En ejecución». **No** mueve fechas de producción ni de reposición y no cambia el plan de mantenimiento |
| **Responsable humano** | Jefe de mantenimiento de planta (supuesto): decide duración y recuperación de una OT correctiva |
| **Escalamiento** | OT correctiva en activo crítico → `ESC-<OT>-M1` con opciones «Confirmar duración» y «Pedir capacidad a otra línea» |
| **En el caso PED-002** | 03/10 · OT-2026-0107, 96 h en ACT-LLN-01 → 240 paquetes de PRD-001 sin producir → afecta REP-2026-041 |
| **Código** | `producto/sie/agentes/mantenimiento.py` |
| **Bitácora** | Cada regla evaluada (V/F), IDs, cifras, escalamientos y resultado en la tabla `bitacora` y `logs/bitacora.jsonl`, con fecha de negocio y run |
| **IA generativa** | Opcional (modo `llm`): reescribe la explicación final; si una cifra no está en los hechos, se descarta y queda la plantilla (`producto/sie/llm/redaccion_proceso.py`) |
| **Límites** | Datos sintéticos y supuestos (`producto/sie/supuestos.py`); ERP simulado en SQLite; un CD y un producto con faltante en el caso |

Cómo verlo actuar: `cd producto` · `python -m sie caso --agente mantenimiento` · reglas en [`procesos/REGLAS_FINAL.md`](../../procesos/REGLAS_FINAL.md).
