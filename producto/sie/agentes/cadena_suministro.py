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
    tipos_evento = frozenset({"reposicion", "recepcion", "abastecimiento", "inventario"})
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
