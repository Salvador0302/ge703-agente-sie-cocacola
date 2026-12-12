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


# =========================================================================== caso libre

@dataclass
class ParametrosLibres:
    """Lo que el usuario elige en la app para probar cualquier caso con los mismos agentes."""
    texto: str = ""
    canal: str = "Teléfono"
    fecha_pedido: date = date(2026, 10, 7)
    con_parada: bool = True
    cliente_acepta: bool = True
    con_pod: bool = True
    banco_con_referencia: bool = True
    dias_atraso_pago: int = 0


def guion_libre(p: ParametrosLibres, run_id: str | None = None) -> GuionCaso:
    """Eventos externos del caso libre. Los cobros no se escriben aquí: los genera el banco simulado al emitirse
    cada factura (ver `ejecutar_libre`)."""
    run_id = run_id or nuevo_run_id()

    def ev(tipo: str, fecha: date, prioridad: int = 30, **datos: Any) -> Evento:
        return Evento(tipo=tipo, fecha_negocio=fecha, datos={**datos, "_prioridad": prioridad}, origen="guion",
                      run_id=run_id)

    externos = []
    if p.con_parada:
        externos.append(ev("orden_trabajo", date(2026, 10, 3), id_ot="OT-2026-0107"))
    externos.append(ev("pedido", p.fecha_pedido, canal=p.canal, texto=p.texto))
    llegada = date(2026, 10, 12) if p.con_parada else date(2026, 10, 6)
    externos.append(ev("recepcion", llegada, prioridad=10, id_reposicion="REP-2026-041"))
    pod = {"pod": "POD-SIM", "receptor": "Encargado de recepción (ficticio)"} if p.con_pod else {}
    return GuionCaso(variante="libre", externos=externos, complementos={"*#1": dict(pod, pod="POD-SIM-1") if pod else {},
                                                                      "*#2": dict(pod, pod="POD-SIM-2") if pod else {},
                                                                      "*": pod})


def catalogo(conn) -> list[dict[str, Any]]:
    """Cotizaciones aceptadas del CRM (las que pueden convertirse en pedido) para armar un caso libre."""
    filas = conn.execute(
        "SELECT c.id_cotizacion, c.numero_cotizacion, c.fecha_emision, c.vigente_hasta, c.acepta_entrega_parcial, "
        "c.importe_total, cl.id_cliente, cl.nombre_comercial FROM cotizaciones_cab c JOIN direcciones d ON "
        "d.id_direccion = c.id_direccion_entrega JOIN clientes cl ON cl.id_cliente = d.id_cliente "
        "WHERE c.estado_cotizacion = 'Aceptada' ORDER BY c.numero_cotizacion").fetchall()
    out = []
    for f in filas:
        det = conn.execute("SELECT d.id_producto, p.descripcion AS producto, d.cantidad FROM cotizaciones_det d JOIN productos p "
                           "ON p.id_producto = d.id_producto WHERE d.id_cotizacion = ?", (f["id_cotizacion"],)).fetchall()
        out.append({**dict(f), "lineas": [dict(x) for x in det]})
    return out


def cotizacion_objetivo(conn, texto: str) -> str | None:
    """Cotización a la que apunta el texto (por número o por nombre del cliente). Solo sirve para que el seed no cargue
    el pedido histórico del mismo número; la interpretación real la hacen el agente comercial y el ERP."""
    import re

    m = re.search(r"COT-(\d{3})", texto or "", re.I)
    if m:
        return f"COT-{m.group(1)}"
    t = (texto or "").lower()
    for f in catalogo(conn):
        if f["nombre_comercial"].lower() in t:
            return f["numero_cotizacion"]
    return None


def ejecutar_libre(sistema, p: ParametrosLibres, run_id: str | None = None) -> ResultadoCaso:
    from datetime import timedelta

    from sie.db import seed

    g = guion_libre(p, run_id)
    if p.con_parada:
        preparar_estado_inicial(sistema.conn)
    else:
        with sistema.conn:
            sistema.conn.execute("UPDATE plan_reposicion SET fecha_reprogramada = NULL, estado = 'Programada' "
                                 "WHERE id_reposicion = 'REP-2026-041'")
    excluir: dict[str, str | None] = {"pedido": cotizacion_objetivo(sistema.conn, p.texto)}
    if excluir["pedido"]:
        excluir["pedido"] = "PED-" + excluir["pedido"].split("-")[1]

    def antes_de(fecha: date) -> None:
        seed.avanzar(sistema.conn, fecha, excluir_pedido=excluir["pedido"])

    def decisor(r: ResultadoAgente) -> Evento | None:
        esc = r.escalamiento
        if esc is None or r.agente != "comercial" or r.codigo != "ATP-PARCIAL":
            return None
        return Evento(tipo="decision_humana", fecha_negocio=r.ids.get("_fecha") or p.fecha_pedido + timedelta(days=1),
                      origen="persona", datos={"id_escalamiento": esc.id_escalamiento, "acepta": p.cliente_acepta,
                                               "registrada_por": "Preventista (simulado)", "medio": "Llamada telefónica",
                                               "evidencia": "ACEP-SIM" if p.cliente_acepta else "RECH-SIM"})

    def al_resultado(r: ResultadoAgente) -> list[Evento]:
        # El pedido solicitado no debe chocar con documentos del seed del mismo número (EP).
        if r.agente == "comercial" and r.ids.get("id_solicitud"):
            excluir["pedido"] = "PED-" + str(r.ids["id_solicitud"]).split("-", 1)[1]
        if r.codigo != "FACTURA-EMITIDA":
            return []
        f = sistema.conn.execute("SELECT * FROM facturas_cab WHERE id_factura = ?", (r.ids["id_factura"],)).fetchone()
        fecha = date.fromisoformat(f["fecha_vencimiento"]) + timedelta(days=max(int(p.dias_atraso_pago), 0))
        return [Evento(tipo="cobro", fecha_negocio=fecha, origen="banco simulado",
                       datos={"id_pago": f"PAG-SIM-{f['id_factura'][4:]}", "importe": str(f["importe_total"]),
                              "referencia": f["numero_documento"] if p.banco_con_referencia else "",
                              "medio": "Transferencia bancaria", "referencia_bancaria": f"SIM-BCO-{f['id_factura']}",
                              "_prioridad": 30})]

    return sistema.orquestador.recorrer(g.externos, decisor=decisor, antes_de=antes_de, complementos=g.complementos,
                                        al_resultado=al_resultado)


def verificar_invariantes(sistema, caso: ResultadoCaso) -> list[Verificacion]:
    """Controles que deben cumplirse en CUALQUIER caso (no dependen de valores esperados fijos)."""
    from sie.erp import importes

    c = sistema.conn
    filas: list[Verificacion] = []

    def agregar(nombre: str, ok: bool, detalle: str, agente: str = "control", paso: str = "—") -> None:
        filas.append(Verificacion(paso, agente, nombre, "cumple", "cumple" if ok else "no cumple", detalle))

    pedidos = [r.ids["id_pedido"] for r in (x.resultado for x in caso.pasos)
               if r.agente == "comercial" and r.ids.get("id_pedido") and r.codigo in ("OK-ACEPTADO", "OK-PROMESA-ALT")]
    pedidos = list(dict.fromkeys(pedidos))
    agregar("Solo el ERP crea pedidos (ADR-003)", all(
        c.execute("SELECT 1 FROM solicitudes_pedido WHERE id_pedido = ?", (pid,)).fetchone() for pid in pedidos),
        f"pedidos creados: {', '.join(pedidos) or 'ninguno'}", "comercial", "3–4")
    for pid in pedidos:
        ped = c.execute("SELECT * FROM pedidos_cab WHERE id_pedido = ?", (pid,)).fetchone()
        pedida = c.execute("SELECT SUM(cantidad) FROM pedidos_det WHERE id_pedido = ?", (pid,)).fetchone()[0] or 0
        entregada = c.execute("SELECT COALESCE(SUM(cantidad_entregada), 0) FROM entregas_det WHERE id_pedido = ?",
                              (pid,)).fetchone()[0]
        agregar(f"{pid}: entregado ≤ pedido", entregada <= pedida, f"{entregada} de {pedida}", "logistica", "5–8")
        sin_pod = c.execute("SELECT f.id_factura FROM facturas_det d JOIN facturas_cab f ON f.id_factura = d.id_factura "
                            "JOIN entregas_cab e ON e.id_entrega = d.id_entrega WHERE f.id_pedido = ? AND "
                            "(e.prueba_entrega IS NULL OR e.estado_entrega <> 'Confirmada')", (pid,)).fetchall()
        agregar(f"{pid}: toda factura tiene POD (F1)", not sin_pod, ", ".join(x[0] for x in sin_pod) or "todas con POD",
                "finanzas_operativas", "6–9")
        mal = []
        for f in c.execute("SELECT * FROM facturas_cab WHERE id_pedido = ?", (pid,)).fetchall():
            total = importes.CERO
            for l in c.execute("SELECT * FROM facturas_det WHERE id_factura = ?", (f["id_factura"],)).fetchall():
                total = total + importes.de_linea(l["cantidad"], l["precio_unitario"], l["descuento_pct"])
            if f"{total.total:.2f}" != f"{Decimal(str(f['importe_total'])):.2f}":
                mal.append(f["id_factura"])
        agregar(f"{pid}: cada factura = cantidad × precio − descuento + IGV (F2)", not mal, ", ".join(mal) or "recalculadas al céntimo",
                "finanzas_operativas", "6–9")
        facturado = Decimal(str(c.execute("SELECT COALESCE(SUM(importe_total), 0) FROM facturas_cab WHERE id_pedido = ?",
                                          (pid,)).fetchone()[0]))
        total_ped = Decimal(str(ped["importe_total"]))
        agregar(f"{pid}: facturado ≤ total del pedido (F3)", facturado <= total_ped,
                f"S/ {facturado:,.2f} de S/ {total_ped:,.2f}", "finanzas_operativas", "6–9")
        con_pod = c.execute("SELECT COALESCE(SUM(d.cantidad_entregada), 0) FROM entregas_det d JOIN entregas_cab e ON "
                            "e.id_entrega = d.id_entrega WHERE e.id_pedido = ? AND e.estado_entrega = 'Confirmada'",
                            (pid,)).fetchone()[0]
        if con_pod == pedida:
            agregar(f"{pid}: entregado completo con POD ⇒ facturado = pedido", f"{facturado:.2f}" == f"{total_ped:.2f}",
                    f"S/ {facturado:,.2f} de S/ {total_ped:,.2f}", "finanzas_operativas", "9")
        cobrado = Decimal(str(c.execute(
            "SELECT COALESCE(SUM(pg.importe_aplicado), 0) FROM pagos pg JOIN facturas_cab f ON f.id_factura = pg.id_factura "
            "WHERE f.id_pedido = ? AND pg.estado_pago = 'Aplicado'", (pid,)).fetchone()[0]))
        agregar(f"{pid}: cobrado ≤ facturado (F6)", cobrado <= facturado, f"S/ {cobrado:,.2f} de S/ {facturado:,.2f}",
                "finanzas_operativas", "10–11")
    negativos = c.execute(
        "SELECT id_producto, fecha_movimiento, SUM(COALESCE(cantidad_entrada, 0) - COALESCE(cantidad_salida, 0)) "
        "OVER (PARTITION BY id_producto, id_almacen ORDER BY fecha_movimiento, COALESCE(cantidad_entrada, 0) DESC, "
        "id_movimiento_inventario) AS saldo "
        "FROM movimientos_inventario").fetchall()
    peor = [n for n in negativos if n["saldo"] < 0]
    agregar("Stock del CD nunca negativo (L1)", not peor,
            f"{peor[0]['id_producto']} el {peor[0]['fecha_movimiento']}" if peor else "saldos ≥ 0", "logistica", "5–8")
    escs = c.execute("SELECT * FROM escalamientos WHERE run_id = ?", (caso.run_id,)).fetchall()
    sin_dueno = [e["id_escalamiento"] for e in escs if not e["responsable"] or not e["fecha_limite"]]
    agregar("Toda excepción tiene responsable y fecha límite (ADR-005)", not sin_dueno,
            f"{len(escs)} escalamientos" if not sin_dueno else ", ".join(sin_dueno), "orquestador", "todos")
    rechazadas = [e for e in sistema.bitacora.leer(run_id=caso.run_id) if e.agente == "orquestador"
                  and e.paso == "continuidad" and e.resultado.startswith("rechazada")]
    agregar("El orquestador solo despachó continuidad permitida (O1–O5)", not rechazadas,
            f"{len(rechazadas)} rechazadas", "orquestador", "todos")
    return filas
