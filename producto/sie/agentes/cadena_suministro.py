"""Agente de cadena de suministro: reposición planta → CD, cobertura de inventario y recepción.

Eventos:
- `reposicion`: datos {"id_reposicion", "id_ot", "fin_ot", "paquetes_perdidos"} (lo propone mantenimiento).
- `recepcion`: datos {"id_reposicion"}; `fecha_negocio` = día en que el lote llega al CD.

Reglas (procesos/REGLAS_FINAL.md):
- S1 · Reprogramar la reposición: nueva fecha = fin de la OT + lead time de reposición (5 días, supuesto). Si es
  posterior a la fecha original, la reposición pasa a "Reprogramada" con la OT como causa.
- S2 · Cobertura del CD: el ATP de hoy debe cubrir la demanda hasta que llegue la reposición más la cobertura
  mínima (3 días × 45 paq/día, supuestos). Si no la cubre, alerta de riesgo de quiebre a Planeamiento CD y al
  agente comercial (la promesa al cliente debe consultar ATP antes de confirmar).
- S3 · Recepción: un lote solo entra al inventario del CD si la reposición existe, no fue recibida antes y la
  cantidad coincide con la planificada; si no coincide, se escala a Planeamiento CD.
- S4 · Tras la recepción, el agente informa qué pedidos con entrega pendiente quedan cubiertos (backorders).

Permisos: cambia fechas y estado del plan de reposición y registra la entrada al CD. No crea pedidos, no promete
fechas al cliente y no despacha. Responsable humano: Planeamiento CD (supuesto).
"""

from __future__ import annotations

from datetime import date, datetime

from sie.agentes.base import EstadoResultado, Evento, ResultadoAgente
from sie.agentes.proceso import AgenteProceso
from sie.erp import atp
from sie.supuestos import COBERTURA_MINIMA_DIAS, DEMANDA_DIARIA_PRD001, LEAD_TIME_REPOSICION


def stock_fisico(conn, id_producto: str, hasta: date, id_almacen: str = "ALM-001", incluido: bool = True) -> int:
    """Físico del CD con los movimientos hasta `hasta` (incluido por defecto: el lote que llega hoy se puede despachar)."""
    op = "<=" if incluido else "<"
    return int(conn.execute(
        f"SELECT COALESCE(SUM(COALESCE(cantidad_entrada, 0) - COALESCE(cantidad_salida, 0)), 0) "
        f"FROM movimientos_inventario WHERE id_producto = ? AND id_almacen = ? AND fecha_movimiento {op} ?",
        (id_producto, id_almacen, hasta.isoformat())).fetchone()[0])


def pendientes_de_entrega(conn, id_producto: str) -> list[dict]:
    """Pedidos confirmados con cantidad aún no entregada del producto (backorders)."""
    filas = conn.execute(
        """
        SELECT d.id_pedido, d.numero_linea, d.cantidad,
               COALESCE((SELECT SUM(ed.cantidad_entregada) FROM entregas_det ed
                         WHERE ed.id_pedido = d.id_pedido AND ed.numero_linea_pedido = d.numero_linea), 0) AS entregado
        FROM pedidos_det d JOIN pedidos_cab c ON c.id_pedido = d.id_pedido
        WHERE d.id_producto = ? AND c.estado_pedido NOT IN ('Cerrado', 'Anulado')
        ORDER BY c.fecha_confirmacion
        """, (id_producto,)).fetchall()
    return [{"id_pedido": f["id_pedido"], "pendiente": f["cantidad"] - f["entregado"]}
            for f in filas if f["cantidad"] - f["entregado"] > 0]


class AgenteCadenaSuministro(AgenteProceso):
    nombre = "cadena_suministro"
    tipos_evento = frozenset({"reposicion", "recepcion", "abastecimiento", "inventario", "revision_abastecimiento"})
    responsable = "Planeamiento CD"

    # ----------------------------------------------------------------------- reposición afectada por una OT

    def _reposicion(self, evento: Evento) -> ResultadoAgente:
        id_rep = evento.datos["id_reposicion"]
        rep = self.conn.execute("SELECT * FROM plan_reposicion WHERE id_reposicion = ?", (id_rep,)).fetchone()
        if rep is None:
            return self._cerrar(evento, EstadoResultado.ERROR, f"La reposición {id_rep} no existe.", codigo="REP-INEXISTENTE")
        id_ot = evento.datos.get("id_ot")
        producto = rep["id_producto"]
        ids = {"id_reposicion": id_rep, "id_ot": id_ot, "id_producto": producto}
        original = date.fromisoformat(rep["fecha_plan_original"])
        fin_ot = datetime.fromisoformat(evento.datos["fin_ot"]).date()
        nueva = fin_ot + LEAD_TIME_REPOSICION
        self._log(evento, "leer reposición", f"{id_rep} · {rep['cantidad']} paq de {producto} · "
                  f"{rep['id_almacen_origen']} → {rep['id_almacen_destino']} · prevista {original:%d/%m}", ids=ids)
        mueve = nueva > original
        self._regla(evento, "S1", "reprogramar reposición", mueve,
                    f"fin de {id_ot} {fin_ot:%d/%m} + {LEAD_TIME_REPOSICION.days} días de lead time = {nueva:%d/%m}"
                    + (f" > {original:%d/%m}: se reprograma" if mueve else f" ≤ {original:%d/%m}: se mantiene"),
                    ids=ids, detalle={"fecha_original": original.isoformat(), "fecha_nueva": nueva.isoformat()})
        if mueve:
            with self.conn:
                self.conn.execute("UPDATE plan_reposicion SET fecha_reprogramada = ?, estado = 'Reprogramada', "
                                  "id_ot_causa = ? WHERE id_reposicion = ?", (nueva.isoformat(), id_ot, id_rep))

        hoy = atp.calcular(self.conn, producto, evento.fecha_negocio)
        dias = max((nueva - evento.fecha_negocio).days, 0)
        necesidad = (dias + COBERTURA_MINIMA_DIAS) * DEMANDA_DIARIA_PRD001
        cubre = hoy.disponible >= necesidad
        self._regla(evento, "S2", "cobertura del CD", cubre,
                    f"ATP hoy {hoy.disponible} (físico {hoy.fisico} − reservado {hoy.reservado}) frente a "
                    f"({dias} días hasta la reposición + {COBERTURA_MINIMA_DIAS} de cobertura) × {DEMANDA_DIARIA_PRD001} "
                    f"paq/día = {necesidad}" + ("" if cubre else f" · faltarían {necesidad - hoy.disponible} paquetes"),
                    ids=ids, detalle={"atp": hoy.disponible, "necesidad": necesidad, "dias": dias})
        hechos = {"fecha_original": original.isoformat(), "fecha_nueva": nueva.isoformat(), "atp_hoy": hoy.disponible,
                  "necesidad": necesidad, "brecha": max(necesidad - hoy.disponible, 0)}
        if not cubre:
            self._log(evento, "alertar", f"riesgo de quiebre de {producto} hasta el {nueva:%d/%m}: Planeamiento CD "
                      f"revisa la asignación; el agente comercial consultará ATP antes de prometer", ids=ids,
                      escalado_a=self.responsable, motivo=f"brecha de {hechos['brecha']} paquetes", regla="S2",
                      codigo="ALERTA-COBERTURA")
        mensaje = (f"{id_rep} pasa del {original:%d/%m} al {nueva:%d/%m} por {id_ot}. "
                   + (f"Con ATP {hoy.disponible} el CD no cubre la demanda estimada de {necesidad} paquetes hasta "
                      f"esa fecha: riesgo de quiebre de {producto}; Planeamiento CD queda alertado."
                      if not cubre else "El CD cubre la demanda hasta la llegada."))
        return self._cerrar(evento, EstadoResultado.COMPLETADO, mensaje,
                            codigo="ALERTA-COBERTURA" if not cubre else "REPOSICION-REPROGRAMADA", ids=ids, hechos=hechos)

    # ----------------------------------------------------------------------- recepción del lote en el CD

    def _recepcion(self, evento: Evento) -> ResultadoAgente:
        id_rep = evento.datos["id_reposicion"]
        rep = self.conn.execute("SELECT * FROM plan_reposicion WHERE id_reposicion = ?", (id_rep,)).fetchone()
        ids = {"id_reposicion": id_rep}
        recibida = evento.datos.get("cantidad_recibida", rep["cantidad"] if rep else 0)
        valida = rep is not None and rep["estado"] != "Recibida" and int(recibida) == int(rep["cantidad"])
        if not self._regla(evento, "S3", "recepción conforme", valida,
                           f"{recibida} recibidos de {rep['cantidad']} planificados" if rep else "reposición inexistente",
                           ids=ids):
            esc = self._escalar(evento, f"ESC-{id_rep}-S3", f"Recepción de {id_rep}",
                                f"Cantidad recibida {recibida} distinta de la planificada", ["Aceptar parcial", "Rechazar lote"],
                                ids=ids, regla="S3")
            return self._cerrar(evento, EstadoResultado.ESCALADO, f"La recepción de {id_rep} no cuadra; decide Planeamiento CD.",
                                codigo="RECEPCION-OBSERVADA", ids=ids, escalamiento=esc)
        producto, destino = rep["id_producto"], rep["id_almacen_destino"]
        id_mov = f"MOV-{id_rep}"
        with self.conn:
            self.conn.execute(
                "INSERT INTO movimientos_inventario (id_movimiento_inventario, id_producto, id_almacen, fecha_movimiento, "
                "tipo_movimiento, cantidad_entrada, cantidad_salida, lote, referencia) VALUES (?, ?, ?, ?, ?, ?, 0, ?, ?)",
                (id_mov, producto, destino, evento.fecha_negocio.isoformat(), "Entrada reposición", int(recibida),
                 f"LOT-{producto[-3:]}-{evento.fecha_negocio:%m%d}", f"Recepción de {id_rep} (sintético)"))
            self.conn.execute("UPDATE plan_reposicion SET estado = 'Recibida' WHERE id_reposicion = ?", (id_rep,))
        fisico = stock_fisico(self.conn, producto, evento.fecha_negocio, destino)
        self._log(evento, "registrar entrada", f"{id_mov} · +{recibida} paq de {producto} en {destino} · físico {fisico}",
                  ids={**ids, "id_movimiento": id_mov})
        pendientes = pendientes_de_entrega(self.conn, producto)
        cubiertos = []
        disponible = fisico
        for p in pendientes:
            if p["pendiente"] <= disponible:
                cubiertos.append(p)
                disponible -= p["pendiente"]
        self._regla(evento, "S4", "backorders cubiertos", bool(cubiertos) or not pendientes,
                    ", ".join(f"{p['id_pedido']} ({p['pendiente']} paq)" for p in cubiertos) or "ninguno pendiente",
                    ids=ids)
        mensaje = (f"Llegaron {recibida} paquetes de {producto} ({id_rep}); el CD queda con {fisico}. "
                   + (f"Cubre lo pendiente de {', '.join(p['id_pedido'] for p in cubiertos)}: logística puede despachar."
                      if cubiertos else ""))
        return self._cerrar(evento, EstadoResultado.COMPLETADO, mensaje, codigo="RECEPCION-CONFORME",
                            ids={**ids, "id_movimiento": id_mov},
                            hechos={"recibido": int(recibida), "fisico": fisico,
                                    "cubiertos": [p["id_pedido"] for p in cubiertos]})

    # ----------------------------------------------------------------------- pedido del portal (O7 → O8)

    def _revision_abastecimiento(self, evento: Evento) -> ResultadoAgente:
        """¿De dónde sale cada paquete del pedido?

        S6 · Stock del CD: disponible antes del pedido = físico − lo reservado por otros pedidos ≥ cantidad pedida.
        S7 · Saldo respaldado: si falta stock, la próxima reposición del plan debe tener cupo libre para el saldo.
             Cupo libre = cantidad de la reposición − lo que otros pedidos ya esperan de ella (reservado − físico).
        """
        from sie.agentes.expediente import expediente, ids_base, siguiente_portal
        from sie.erp.promesa import proxima_reposicion

        exp = expediente(evento)
        ids = ids_base(exp)
        fecha = evento.fecha_negocio
        id_pedido = (exp.get("comercial") or {}).get("id_pedido")
        self._log(evento, "recibir consulta", f"{len(exp.get('lineas', []))} productos · diagnóstico de mantenimiento: "
                  f"{(exp.get('mantenimiento') or {}).get('codigo', 'sin dato')}", ids=ids)
        productos, faltante_total, sin_respaldo = [], 0, []
        for linea in exp.get("lineas", []):
            pid, q = linea["id_producto"], int(linea["cantidad"])
            d = atp.calcular(self.conn, pid, fecha)
            propio = int(self.conn.execute(
                "SELECT COALESCE(SUM(cantidad), 0) FROM pedidos_det WHERE id_pedido = ? AND id_producto = ?",
                (id_pedido, pid)).fetchone()[0]) if id_pedido else 0
            reservado_otros = d.reservado - propio
            disponible = d.fisico - reservado_otros
            faltante = max(0, q - max(disponible, 0))
            item = {"id_producto": pid, "cantidad": q, "fisico": d.fisico, "reservado_otros": reservado_otros,
                    "disponible": max(disponible, 0), "faltante": faltante, "reposicion": None}
            self._regla(evento, "S6", "stock del CD", faltante == 0,
                        f"{pid}: físico {d.fisico} − reservado por otros pedidos {reservado_otros} = "
                        f"{max(disponible, 0)} disponibles {'≥' if faltante == 0 else '<'} {q} pedidos", ids=ids)
            if faltante:
                faltante_total += faltante
                rep = proxima_reposicion(self.conn, pid, fecha)
                if rep is None:
                    self._regla(evento, "S7", "saldo respaldado", False,
                                f"{pid}: faltan {faltante} y no hay reposición planificada al CD", ids=ids)
                    sin_respaldo.append(pid)
                else:
                    llegada = rep["fecha_reprogramada"] or rep["fecha_plan_original"]
                    esperan = max(0, reservado_otros - d.fisico)
                    cupo = max(0, int(rep["cantidad"]) - esperan)
                    ok = faltante <= cupo
                    item["reposicion"] = {"id_reposicion": rep["id_reposicion"], "cantidad": int(rep["cantidad"]),
                                          "fecha": llegada, "cupo": cupo}
                    self._regla(evento, "S7", "saldo respaldado", ok,
                                f"{pid}: faltan {faltante}; {rep['id_reposicion']} trae {rep['cantidad']} el "
                                f"{llegada[8:10]}/{llegada[5:7]} y otros pedidos ya esperan {esperan} → cupo libre {cupo}",
                                ids={**ids, "id_reposicion": rep["id_reposicion"]})
                    if not ok:
                        sin_respaldo.append(pid)
            productos.append(item)
        codigo = "STOCK-SUFICIENTE" if not faltante_total else ("SALDO-CUBIERTO" if not sin_respaldo
                                                                  else "SALDO-SIN-RESPALDO")
        exp["abastecimiento"] = {"codigo": codigo, "productos": productos, "faltante": faltante_total,
                                 "sin_respaldo": sin_respaldo}
        if codigo == "STOCK-SUFICIENTE":
            mensaje = "El CD Lima Norte tiene stock para todo el pedido. Lo paso a logística para planificar el despacho."
        elif codigo == "SALDO-CUBIERTO":
            mensaje = "; ".join(f"de {p['id_producto']} salen {p['disponible']} del CD y los {p['faltante']} restantes "
                                f"llegan con {p['reposicion']['id_reposicion']} el {p['reposicion']['fecha'][8:10]}/"
                                f"{p['reposicion']['fecha'][5:7]}" for p in productos if p["faltante"])
            mensaje = mensaje[0].upper() + mensaje[1:] + ". El saldo está respaldado; lo paso a logística."
        else:
            mensaje = (f"Faltan {faltante_total} paquetes y la reposición planificada no alcanza para "
                       f"{', '.join(sin_respaldo)}: no puedo respaldar el saldo. Lo paso a logística y al CEO con esa "
                       f"restricción.")
        return self._cerrar(evento, EstadoResultado.COMPLETADO, mensaje, codigo=codigo, ids=ids,
                            siguientes=[siguiente_portal("plan_despacho", fecha, exp)],
                            hechos={"faltante": faltante_total, "sin_respaldo": sin_respaldo})
