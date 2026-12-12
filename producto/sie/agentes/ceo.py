"""Agente CEO: consolida el caso en indicadores operativos y financieros y plantea la decisión gerencial.

Eventos:
- `indicadores`: datos {"id_pedido"}. Lo propone finanzas operativas cuando el pedido queda cobrado completo.
- `decision_gerencial`: datos {"id_escalamiento", "opcion", "registrada_por", "evidencia"}: registra lo que decidió la
  persona responsable (el agente CEO nunca decide por la gerencia).

Reglas (procesos/REGLAS_FINAL.md):
- K1 · Nivel de servicio del pedido: cantidad entregada a tiempo / pedida (fill rate a tiempo) y OTIF (sí/no).
- K2 · Efecto en ingresos: venta facturada a tiempo y venta diferida (facturada después de la fecha prometida) con sus
  días de diferimiento y su costo financiero (costo de capital 12 % anual, supuesto).
- K3 · Cobranza: días entre entrega y cobro de cada factura; abonos fuera de plazo.
- K4 · Causa raíz trazable: OT → capacidad perdida → reposición reprogramada → ATP parcial (bitácora del caso).
- K5 · Comparación de alternativas para la próxima parada planificada de un activo crítico, con su costo estimado.
  La recomendación es una propuesta: la decide la Gerencia de Operaciones en el Comité S&OP (supuesto).

Permisos: solo lectura de toda la base y de la bitácora. No cambia ningún documento operativo.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from sie.agentes.base import EstadoResultado, Evento, ResultadoAgente
from sie.agentes.finanzas_operativas import soles
from sie.agentes.proceso import AgenteProceso
from sie.bitacora import EntradaBitacora
from sie.erp import importes
from sie.supuestos import COSTO_CAPITAL_ANUAL, COSTO_MANTENER_INVENTARIO_ANUAL, LEAD_TIME_REPOSICION


def _d(v) -> Decimal:
    return Decimal(str(v or 0))


class AgenteCEO(AgenteProceso):
    nombre = "ceo"
    tipos_evento = frozenset({"indicadores", "decision_gerencial"})
    responsable = "Gerencia de Operaciones (Comité S&OP)"

    def calcular(self, id_pedido: str) -> dict:
        """Indicadores del caso (también los usa el informe HTML)."""
        c = self.conn
        ped = c.execute("SELECT * FROM pedidos_cab WHERE id_pedido = ?", (id_pedido,)).fetchone()
        det = c.execute("SELECT * FROM pedidos_det WHERE id_pedido = ? ORDER BY numero_linea LIMIT 1", (id_pedido,)).fetchone()
        prometida = date.fromisoformat(ped["fecha_prometida"])
        entregas = c.execute("SELECT ec.*, ed.cantidad_entregada FROM entregas_cab ec JOIN entregas_det ed "
                             "ON ed.id_entrega = ec.id_entrega WHERE ec.id_pedido = ? ORDER BY ec.fecha_entrega",
                             (id_pedido,)).fetchall()
        pedida = int(c.execute("SELECT SUM(cantidad) FROM pedidos_det WHERE id_pedido = ?", (id_pedido,)).fetchone()[0])
        a_tiempo = sum(e["cantidad_entregada"] for e in entregas if date.fromisoformat(e["fecha_entrega"]) <= prometida)
        entregada = sum(e["cantidad_entregada"] for e in entregas)
        ultima = max((date.fromisoformat(e["fecha_entrega"]) for e in entregas), default=prometida)
        facturas = c.execute("SELECT * FROM facturas_cab WHERE id_pedido = ? ORDER BY fecha_emision", (id_pedido,)).fetchall()
        total = _d(ped["importe_total"])
        facturado_a_tiempo = sum((_d(f["importe_total"]) for f in facturas
                                  if date.fromisoformat(f["fecha_emision"]) <= prometida), Decimal(0))
        diferidas = [f for f in facturas if date.fromisoformat(f["fecha_emision"]) > prometida]
        venta_diferida = sum((_d(f["importe_total"]) for f in diferidas), Decimal(0))
        dias_diferimiento = max(((date.fromisoformat(f["fecha_emision"]) - prometida).days for f in diferidas), default=0)
        costo_diferimiento = importes.redondear(venta_diferida * _d(COSTO_CAPITAL_ANUAL) * dias_diferimiento / 365)
        cobros = []
        for f in facturas:
            pago = c.execute("SELECT * FROM pagos WHERE id_factura = ? AND estado_pago = 'Aplicado' ORDER BY fecha_pago",
                             (f["id_factura"],)).fetchone()
            entrega = date.fromisoformat(f["fecha_emision"])
            cobros.append({"id_factura": f["id_factura"], "total": str(f["importe_total"]), "emision": f["fecha_emision"],
                           "vence": f["fecha_vencimiento"], "cobro": pago["fecha_pago"] if pago else None,
                           "dias_cobro": (date.fromisoformat(pago["fecha_pago"]) - entrega).days if pago else None,
                           "atraso": max((date.fromisoformat(pago["fecha_pago"]) -
                                          date.fromisoformat(f["fecha_vencimiento"])).days, 0) if pago else None})
        cobrado = sum((_d(x["total"]) for x in cobros if x["cobro"]), Decimal(0))
        # Causa raíz y capacidad (K4)
        causa = c.execute("SELECT r.*, o.horas_parada, o.id_activo, a.capacidad_paq_dia, o.inicio, o.fin FROM plan_reposicion r "
                          "JOIN ordenes_trabajo o ON o.id_ot = r.id_ot_causa JOIN activos a ON a.id_activo = o.id_activo "
                          "WHERE r.id_producto = ? AND r.estado IN ('Reprogramada', 'Recibida') AND r.fecha_reprogramada "
                          "IS NOT NULL ORDER BY r.fecha_plan_original LIMIT 1", (det["id_producto"],)).fetchone()
        precio_neto = _d(det["base_imponible"]) / _d(det["cantidad"])
        costo = _d(c.execute("SELECT costo_unitario_referencia FROM productos WHERE id_producto = ?",
                             (det["id_producto"],)).fetchone()[0])
        perdidos = int(causa["capacidad_paq_dia"]) * int(causa["horas_parada"]) // 24 if causa else 0
        margen_unit = precio_neto - costo
        # Alternativas (K5)
        dias_stock = (int(causa["horas_parada"]) // 24 + LEAD_TIME_REPOSICION.days) if causa else 0
        costo_prebuild = importes.redondear(perdidos * costo * _d(COSTO_MANTENER_INVENTARIO_ANUAL) * dias_stock / 365)
        return {
            "id_pedido": id_pedido, "cliente": self._cliente(id_pedido), "producto": det["id_producto"],
            "pedida": pedida, "entregada": entregada, "a_tiempo": a_tiempo, "fill_rate_a_tiempo": a_tiempo / pedida,
            "otif": entregada == pedida and a_tiempo == pedida, "fecha_prometida": prometida.isoformat(),
            "ultima_entrega": ultima.isoformat(), "dias_retraso": max((ultima - prometida).days, 0),
            "total_pedido": str(total), "facturado_a_tiempo": str(facturado_a_tiempo), "venta_diferida": str(venta_diferida),
            "dias_diferimiento": dias_diferimiento, "costo_diferimiento": str(costo_diferimiento),
            "cobrado": str(cobrado), "cobros": cobros,
            "id_ot": causa["id_ot_causa"] if causa else None, "id_activo": causa["id_activo"] if causa else None,
            "horas_parada": int(causa["horas_parada"]) if causa else 0, "paquetes_perdidos": perdidos,
            "id_reposicion": causa["id_reposicion"] if causa else None,
            "reposicion_original": causa["fecha_plan_original"] if causa else None,
            "reposicion_nueva": causa["fecha_reprogramada"] if causa else None,
            "precio_neto": str(importes.redondear(precio_neto)), "costo_unitario": str(costo),
            "margen_unitario": str(importes.redondear(margen_unit)),
            "margen_en_riesgo": str(importes.redondear(margen_unit * perdidos)),
            "venta_en_riesgo": str(importes.redondear(precio_neto * perdidos * _d("1.18"))),
            "costo_prebuild": str(costo_prebuild), "dias_stock_prebuild": dias_stock,
        }

    def _cliente(self, id_pedido: str) -> str:
        fila = self.conn.execute(
            "SELECT cl.id_cliente, cl.nombre_comercial FROM pedidos_cab p JOIN direcciones d ON d.id_direccion = "
            "p.id_direccion_entrega JOIN clientes cl ON cl.id_cliente = d.id_cliente WHERE p.id_pedido = ?", (id_pedido,)).fetchone()
        return f"{fila['id_cliente']} {fila['nombre_comercial']}" if fila else "—"

    def _indicadores(self, evento: Evento) -> ResultadoAgente:
        id_pedido = evento.datos["id_pedido"]
        k = self.calcular(id_pedido)
        ids = {"id_pedido": id_pedido, "id_ot": k["id_ot"]}
        self._regla(evento, "K1", "nivel de servicio", k["otif"],
                    f"{k['a_tiempo']} de {k['pedida']} a tiempo ({k['fill_rate_a_tiempo']:.1%}); "
                    f"OTIF {'sí' if k['otif'] else 'no'}; saldo entregado {k['dias_retraso']} días después", ids=ids)
        self._regla(evento, "K2", "efecto en ingresos", _d(k["venta_diferida"]) == 0,
                    f"a tiempo {soles(k['facturado_a_tiempo'])} · diferida {soles(k['venta_diferida'])} por "
                    f"{k['dias_diferimiento']} días · costo financiero {soles(k['costo_diferimiento'])}", ids=ids)
        atrasos = [x for x in k["cobros"] if x["atraso"]]
        self._regla(evento, "K3", "cobranza", not atrasos,
                    "; ".join(f"{x['id_factura']} cobrada a {x['dias_cobro']} días" + (f" ({x['atraso']} de atraso)" if x["atraso"] else "")
                              for x in k["cobros"]), ids=ids)
        if k["id_ot"] and k["reposicion_nueva"]:
            causa = (f"{k['id_ot']} ({k['horas_parada']} h en {k['id_activo']}) → −{k['paquetes_perdidos']} paq → "
                     f"{k['id_reposicion']} del {date.fromisoformat(k['reposicion_original']):%d/%m} al "
                     f"{date.fromisoformat(k['reposicion_nueva']):%d/%m}")
        else:
            causa = "sin parada de mantenimiento que afecte al producto en este caso"
        self._regla(evento, "K4", "causa raíz trazable", bool(k["id_ot"] and k["reposicion_nueva"]), causa, ids=ids)
        opciones = [
            f"A · Producir antes {k['paquetes_perdidos']} paquetes (stock de seguridad) en cada parada planificada de un "
            f"activo A (requiere holgura de la línea las semanas previas): costo de mantener ≈ {soles(k['costo_prebuild'])} por parada",
            f"B · Mantener la política actual y aceptar entregas parciales: {soles(k['venta_diferida'])} de venta diferida "
            f"y OTIF perdido en este caso",
            "C · Mover las paradas a semanas de menor demanda (requiere validar con mantenimiento el riesgo técnico)",
        ]
        self._regla(evento, "K5", "alternativas comparadas", True,
                    f"pre-producir cuesta {soles(k['costo_prebuild'])} frente a {soles(k['margen_en_riesgo'])} de margen y "
                    f"{soles(k['venta_en_riesgo'])} de venta en riesgo por parada", ids=ids)
        esc = self._escalar(evento, f"ESC-{id_pedido}-K5", "Política para paradas planificadas de activos críticos",
                            "Decisión gerencial: el agente recomienda, la Gerencia de Operaciones decide", opciones,
                            ids=ids, regla="K5", datos={"recomendada": "A"})
        mensaje = (f"Resumen ejecutivo del caso {id_pedido} ({k['cliente']}): la parada {k['id_ot']} quitó "
                   f"{k['paquetes_perdidos']} paquetes de capacidad y llevó a entregar a tiempo {k['a_tiempo']} de "
                   f"{k['pedida']} ({k['fill_rate_a_tiempo']:.0%}); el saldo llegó {k['dias_retraso']} días tarde y "
                   f"{soles(k['venta_diferida'])} se facturaron después. Todo se cobró ({soles(k['cobrado'])}). "
                   f"Recomendación A: pre-producir {k['paquetes_perdidos']} paquetes antes de cada parada planificada "
                   f"(≈ {soles(k['costo_prebuild'])} por parada) frente a {soles(k['margen_en_riesgo'])} de margen en riesgo. "
                   f"Decide la {self.responsable}.")
        if not k["paquetes_perdidos"]:
            mensaje = (f"Resumen ejecutivo del caso {id_pedido} ({k['cliente']}): se entregaron a tiempo {k['a_tiempo']} de "
                       f"{k['pedida']} ({k['fill_rate_a_tiempo']:.0%}), con {soles(k['venta_diferida'])} facturados después de "
                       f"la promesa y {soles(k['cobrado'])} cobrados. No hubo parada que explique un faltante. "
                       f"Decide la {self.responsable} si cambia la política de inventario.")
        return self._cerrar(evento, EstadoResultado.ESPERA_HUMANO, mensaje, codigo="DECISION-GERENCIAL", ids=ids,
                            escalamiento=esc, hechos=k)

    def _decision_gerencial(self, evento: Evento) -> ResultadoAgente:
        d = evento.datos
        self._resolver_escalamiento(evento, d["id_escalamiento"], d["opcion"], d.get("evidencia", ""))
        self.bitacora.registrar(EntradaBitacora(
            agente="humano", paso="decisión gerencial", resultado=f"{d.get('registrada_por')} elige {d['opcion']}",
            fecha_negocio=evento.fecha_negocio, run_id=evento.run_id, respuesta_humana=d["opcion"],
            ids={"id_escalamiento": d["id_escalamiento"], "evidencia": d.get("evidencia")}))
        return self._cerrar(evento, EstadoResultado.COMPLETADO,
                            f"La {self.responsable} eligió la opción {d['opcion']} ({d.get('evidencia', 'sin evidencia')}).",
                            codigo="DECISION-REGISTRADA", ids={"id_escalamiento": d["id_escalamiento"]})
