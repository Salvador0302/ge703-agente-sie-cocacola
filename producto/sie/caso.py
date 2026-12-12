"""Caso integrado del examen final: «De la parada de la llenadora al cobro» (PED-002, Comercial Los Olivos).

Un solo caso, de punta a punta, con los seis agentes coordinados por el orquestador:

    03/10  OT-2026-0107 empieza (96 h en la llenadora ACT-LLN-01)      → mantenimiento
           la parada afecta a la reposición REP-2026-041               → cadena de suministro (O1)
    07/10  Comercial Los Olivos pide 600 paquetes por teléfono          → comercial → ERP: ATP-PARCIAL (380)
    08/10  Preventista 2 confirma que el cliente acepta 380 + 220       → comercial (O5) → ERP: PED-002
           el ERP creó el pedido: un despacho por tramo                 → logística (O2)
    09/10  ENT-002: 380 paquetes con POD                                → logística → finanzas (O3): FAC-002
    12/10  llega REP-2026-041 (240 paquetes)                            → cadena de suministro
           ENT-002-2: 220 paquetes con POD                              → logística → finanzas (O3): FAC-002-2
    24/10  abono de FAC-002                                             → finanzas: conciliación
    27/10  abono de FAC-002-2                                           → finanzas: pedido cobrado (O4)
           indicadores y decisión gerencial                             → CEO: espera a la Gerencia (O5)

Variantes (excepciones del mismo caso, para la demo de la S15 y las preguntas del examen):
- `sin-pod`: el segundo tramo llega sin prueba de entrega → logística lo escala (L4) y finanzas bloquea la factura (F1).
- `abono-sin-referencia`: el segundo abono llega sin referencia → finanzas no lo aplica (F6) y lo escala a Tesorería.
- `rechaza`: el cliente rechaza la promesa alternativa → no hay pedido ni entregas ni facturas.

Todos los datos son sintéticos (datos/seed). Lo que llega «de fuera» (la llamada, la firma del POD, el lote de planta,
los abonos del banco y la decisión del preventista) lo aporta este guion: está simulado y así se declara.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Any

from sie.agentes.base import Evento, ResultadoAgente, nuevo_run_id
from sie.orquestador import ResultadoCaso

ID_PEDIDO = "PED-002"
CORTE = date(2026, 10, 3)
VARIANTES = ("normal", "sin-pod", "abono-sin-referencia", "rechaza")
TITULO = "De la parada de la llenadora al cobro · PED-002 · Comercial Los Olivos"


@dataclass
class GuionCaso:
    variante: str = "normal"
    externos: list[Evento] = field(default_factory=list)
    complementos: dict[str, dict[str, Any]] = field(default_factory=dict)
    decisiones: dict[str, Evento] = field(default_factory=dict)


def guion(variante: str = "normal", run_id: str | None = None, decision_ceo: str | None = None) -> GuionCaso:
    if variante not in VARIANTES:
        raise ValueError(f"Variante {variante!r} no válida. Use una de: {', '.join(VARIANTES)}")
    run_id = run_id or nuevo_run_id()

    def ev(tipo: str, fecha: date, prioridad: int = 30, **datos: Any) -> Evento:
        return Evento(tipo=tipo, fecha_negocio=fecha, datos={**datos, "_prioridad": prioridad}, origen="guion",
                      run_id=run_id)

    externos = [
        ev("orden_trabajo", date(2026, 10, 3), id_ot="OT-2026-0107"),
        ev("pedido", date(2026, 10, 7), canal="Teléfono",
           texto="Llamada de Comercial Los Olivos: pide 600 paquetes de Inca Kola 500 ml de la promoción Fin de Año."),
        ev("recepcion", date(2026, 10, 12), prioridad=10, id_reposicion="REP-2026-041"),
    ]
    if variante != "rechaza":
        externos.append(ev("cobro", date(2026, 10, 24), id_pago="PAG-002-1", importe="8415.57", referencia="SIM-F001-000002",
           medio="Transferencia bancaria", referencia_bancaria="SIM-BCO-241026-01"))
    if variante not in ("rechaza", "sin-pod"):
        externos.append(ev("cobro", date(2026, 10, 27), id_pago="PAG-002-2", importe="4872.17",
                           referencia="" if variante == "abono-sin-referencia" else "SIM-F001-000009",
                           medio="Transferencia bancaria", referencia_bancaria="SIM-BCO-271026-04"))
    complementos = {
        f"{ID_PEDIDO}#1": {"pod": "POD-002", "receptor": "Encargado de recepción (ficticio)"},
        f"{ID_PEDIDO}#2": ({} if variante == "sin-pod" else
                           {"pod": "POD-002-2", "receptor": "Encargado de recepción (ficticio)"}),
    }
    decisiones = {
        "ESC-SOL-002-1": Evento(tipo="decision_humana", fecha_negocio=date(2026, 10, 8), origen="persona", run_id=run_id,
                                datos={"id_escalamiento": "ESC-SOL-002-1", "acepta": variante != "rechaza",
                                       "registrada_por": "Preventista 2", "medio": "Llamada telefónica",
                                       "evidencia": "ACEP-SOL-002-2" if variante != "rechaza" else "RECH-SOL-002-2"}),
    }
    if decision_ceo:
        decisiones[f"ESC-{ID_PEDIDO}-K5"] = Evento(
            tipo="decision_gerencial", fecha_negocio=date(2026, 10, 28), origen="persona", run_id=run_id,
            datos={"id_escalamiento": f"ESC-{ID_PEDIDO}-K5", "opcion": decision_ceo,
                   "registrada_por": "Gerente de Operaciones (simulado)", "evidencia": "Acta S&OP simulada SIM-SOP-2026-10"})
    return GuionCaso(variante=variante, externos=externos, complementos=complementos, decisiones=decisiones)


def preparar_estado_inicial(conn) -> None:
    """Estado del mundo el 03/10, antes de la parada: la OT está planificada y la reposición aún no se movió.

    El seed del EP (11/10) ya muestra la reposición reprogramada; aquí se vuelve a su estado original para que sea el
    agente de cadena de suministro quien la reprograme y quede en la bitácora.
    """
    with conn:
        conn.execute("UPDATE ordenes_trabajo SET estado = 'Planificada' WHERE id_ot = 'OT-2026-0107'")
        conn.execute("UPDATE plan_reposicion SET fecha_reprogramada = NULL, estado = 'Programada' "
                     "WHERE id_reposicion = 'REP-2026-041'")


def ejecutar(sistema, variante: str = "normal", decision_ceo: str | None = None, run_id: str | None = None) -> ResultadoCaso:
    """Corre el caso completo sobre `sistema` (base ya creada al corte 03/10)."""
    from sie.db import seed

    g = guion(variante, run_id=run_id, decision_ceo=decision_ceo)
    preparar_estado_inicial(sistema.conn)

    def decisor(r: ResultadoAgente) -> Evento | None:
        return g.decisiones.get(r.escalamiento.id_escalamiento) if r.escalamiento else None

    def antes_de(fecha: date) -> None:
        seed.avanzar(sistema.conn, fecha, excluir_pedido=ID_PEDIDO)

    return sistema.orquestador.recorrer(g.externos, decisor=decisor, antes_de=antes_de, complementos=g.complementos)


# --------------------------------------------------------------------------- verificación

@dataclass(frozen=True)
class Verificacion:
    paso: str
    agente: str
    nombre: str
    esperado: str
    observado: str
    fuente: str = ""

    @property
    def conforme(self) -> bool:
        return self.esperado == self.observado


def _valor(conn, sql: str, *params) -> str:
    fila = conn.execute(sql, params).fetchone()
    if fila is None or fila[0] is None:
        return "ninguno"
    v = fila[0]
    if isinstance(v, float):
        return f"{Decimal(str(v)):.2f}"
    return str(v)


def _ep(tabla: str, clave: str, valor: str, columna: str) -> str:
    """Valor del mismo documento en el modelo del EP (datos/seed), para contrastar con lo que crearon los agentes."""
    from sie.db.seed import _leer_csv

    _, filas = _leer_csv(tabla)
    for f in filas:
        if f.get(clave) == valor:
            v = f.get(columna, "")
            try:
                return f"{Decimal(v):.2f}" if "." in v else v
            except Exception:  # noqa: BLE001
                return v
    return "ninguno"


def verificar(sistema, caso: ResultadoCaso, variante: str = "normal") -> list[Verificacion]:
    """Esperado (calculado a mano y en el EP) frente a observado (base y bitácora después del recorrido)."""
    c = sistema.conn
    codigos = [(p.resultado.agente, p.resultado.codigo) for p in caso.pasos]

    def cod(agente: str, n: int = 0) -> str:
        lista = [cd for a, cd in codigos if a == agente and cd]
        return lista[n] if len(lista) > n else "ninguno"

    filas = [
        Verificacion("1", "mantenimiento", "Impacto de OT-2026-0107", "IMPACTO-CAPACIDAD · 240 paq", f"{cod('mantenimiento')} · "
                     f"{_valor(c, 'SELECT 60 * horas_parada / 24 FROM ordenes_trabajo WHERE id_ot = ?', 'OT-2026-0107')} paq",
                     "60 paq/día × 96 h / 24"),
        Verificacion("2", "cadena_suministro", "REP-2026-041 reprogramada", "2026-10-12",
                     _valor(c, "SELECT fecha_reprogramada FROM plan_reposicion WHERE id_reposicion = 'REP-2026-041'"),
                     "EP: plan_reposicion.csv"),
        Verificacion("2", "cadena_suministro", "Alerta de cobertura", "ALERTA-COBERTURA", cod("cadena_suministro"),
                     "ATP 462 < 540"),
        Verificacion("3", "comercial", "SOL-002 intento 1", "ATP-PARCIAL", cod("comercial"), "EP: EPX_SOL-002_intento1"),
    ]
    if variante == "rechaza":
        filas += [Verificacion("4", "comercial", "Pedido creado", "ninguno",
                               _valor(c, f"SELECT id_pedido FROM pedidos_cab WHERE id_pedido = '{ID_PEDIDO}'"))]
        return filas
    filas += [
        Verificacion("4", "comercial", "SOL-002 intento 2 (EV-05)", "OK-PROMESA-ALT", cod("comercial", 1), "EP: EPX_SOL-002_intento2"),
        Verificacion("4", "comercial", "Total del pedido PED-002", _ep("pedidos_cab", "id_pedido", ID_PEDIDO, "importe_total"),
                     _valor(c, f"SELECT importe_total FROM pedidos_cab WHERE id_pedido = '{ID_PEDIDO}'"), "EP: pedidos_cab.csv"),
        Verificacion("5", "logistica", "ENT-002 entregados", _ep("entregas_det", "id_entrega", "ENT-002", "cantidad_entregada"),
                     _valor(c, "SELECT cantidad_entregada FROM entregas_det WHERE id_entrega = 'ENT-002'"), "EP: entregas_det.csv"),
        Verificacion("6", "finanzas_operativas", "FAC-002 total", _ep("facturas_cab", "id_factura", "FAC-002", "importe_total"),
                     _valor(c, "SELECT importe_total FROM facturas_cab WHERE id_factura = 'FAC-002'"), "EP: facturas_cab.csv"),
        Verificacion("6", "finanzas_operativas", "FAC-002 vencimiento", _ep("facturas_cab", "id_factura", "FAC-002", "fecha_vencimiento"),
                     _valor(c, "SELECT fecha_vencimiento FROM facturas_cab WHERE id_factura = 'FAC-002'"), "EP: facturas_cab.csv"),
        Verificacion("7", "cadena_suministro", "Recepción de REP-2026-041", "RECEPCION-CONFORME", cod("cadena_suministro", 1)),
    ]
    if variante == "sin-pod":
        filas += [
            Verificacion("8", "logistica", "ENT-002-2 sin POD", "SIN-POD", cod("logistica", 1), "regla L4"),
            Verificacion("8", "finanzas_operativas", "Factura del tramo 2", "FACTURA-BLOQUEADA", cod("finanzas_operativas", 1),
                         "regla F1"),
            Verificacion("8", "finanzas_operativas", "FAC-002-2 emitida", "ninguno",
                         _valor(c, "SELECT id_factura FROM facturas_cab WHERE id_factura = 'FAC-002-2'"), "regla F1"),
        ]
        return filas
    filas += [
        Verificacion("8", "logistica", "ENT-002-2 entregados", "220",
                     _valor(c, "SELECT cantidad_entregada FROM entregas_det WHERE id_entrega = 'ENT-002-2'"), "600 − 380"),
        Verificacion("9", "finanzas_operativas", "FAC-002-2 total", "4872.17",
                     _valor(c, "SELECT importe_total FROM facturas_cab WHERE id_factura = 'FAC-002-2'"), "13 287,74 − 8 415,57"),
        Verificacion("10", "finanzas_operativas", "Abono PAG-002-1", "ABONO-CONCILIADO", cod("finanzas_operativas", 2)),
    ]
    if variante == "abono-sin-referencia":
        filas += [Verificacion("11", "finanzas_operativas", "Abono PAG-002-2 sin referencia", "ABONO-NO-CONCILIADO",
                               cod("finanzas_operativas", 3), "regla F6")]
        return filas
    filas += [
        Verificacion("11", "finanzas_operativas", "Abono PAG-002-2", "ABONO-CONCILIADO", cod("finanzas_operativas", 3)),
        Verificacion("12", "ceo", "Recomendación al Comité S&OP", "DECISION-GERENCIAL", cod("ceo")),
        Verificacion("12", "ceo", "Entregado a tiempo", "380 de 600",
                     f"{_valor(c, 'SELECT SUM(cantidad_entregada) FROM entregas_det WHERE id_entrega = ?', 'ENT-002')} de "
                     f"{_valor(c, f'SELECT SUM(cantidad) FROM pedidos_det WHERE id_pedido = ?', ID_PEDIDO)}"),
    ]
    return filas


def resumen(sistema, caso: ResultadoCaso) -> dict[str, Any]:
    """Datos para el informe HTML y la consola: indicadores del CEO, pasos y pendientes."""
    ceo = (sistema.agentes or {}).get("ceo")
    kpis = None
    if ceo is not None and sistema.conn.execute(
            "SELECT 1 FROM facturas_cab WHERE id_pedido = ?", (ID_PEDIDO,)).fetchone():
        kpis = ceo.calcular(ID_PEDIDO)
    return {"kpis": kpis, "pendientes": [p.escalamiento.id_escalamiento for p in caso.pendientes if p.escalamiento]}
