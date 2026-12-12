"""Agente de finanzas operativas: factura por entrega, cuentas por cobrar y conciliación de abonos.

Eventos:
- `factura`: datos {"id_entrega"}. Lo propone logística cuando la entrega queda confirmada.
- `cobro`: datos {"id_pago", "importe", "referencia", "medio", "banco"}; `fecha_negocio` = fecha del abono.

Reglas (procesos/REGLAS_FINAL.md):
- F1 · Facturar solo una entrega "Confirmada" con POD (condición de facturación "Por entrega"). Una entrega sin POD
  bloquea la factura y se escala a Facturación.
- F2 · Importe = cantidad entregada × precio y descuento del pedido, IGV 18 %, redondeo del EP (mitad hacia arriba).
- F3 · Lo facturado acumulado nunca supera el total del pedido (control de completitud y de doble facturación).
- F4 · Vencimiento = emisión + días de crédito del cliente.
- F5 · Exposición de crédito = saldo por cobrar del cliente / límite. Sobre 80 % (supuesto) se alerta a Créditos.
- F6 · Un abono solo se aplica si su referencia identifica una factura emitida y el importe coincide con su saldo
  (tolerancia S/ 0,01). Si no, queda como partida no conciliada y se escala a Tesorería con las facturas candidatas.
- F7 · Cuando el pedido queda facturado y cobrado completo, se avisa al agente CEO (evento `indicadores`).

Permisos: emite facturas simuladas (serie SIM, sin validez tributaria) y aplica abonos conciliados. No anula facturas,
no aplica abonos dudosos ni cambia condiciones de crédito. Responsables humanos: Facturación y Tesorería (supuestos).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from sie.agentes.base import EstadoResultado, Evento, ResultadoAgente
from sie.agentes.proceso import AgenteProceso, siguiente
from sie.erp import importes
from sie.supuestos import TOLERANCIA_CONCILIACION, UMBRAL_EXPOSICION_CREDITO


def id_factura_para(id_entrega: str) -> str:
    """FAC-002 para ENT-002 (igual que el EP); FAC-002-2 para ENT-002-2."""
    return "FAC-" + id_entrega.split("-", 1)[1]


def soles(valor) -> str:
    return f"S/ {Decimal(str(valor)):,.2f}"


class AgenteFinanzasOperativas(AgenteProceso):
    nombre = "finanzas_operativas"
    tipos_evento = frozenset({"factura", "cobro", "conciliacion", "pago_proveedor", "revision_credito"})
    responsable = "Facturación"

    # ----------------------------------------------------------------------- consultas

    def _cliente_de(self, id_pedido: str):
        return self.conn.execute(
            "SELECT cl.* FROM pedidos_cab p JOIN direcciones d ON d.id_direccion = p.id_direccion_entrega "
            "JOIN clientes cl ON cl.id_cliente = d.id_cliente WHERE p.id_pedido = ?", (id_pedido,)).fetchone()

    def saldo_cliente(self, id_cliente: str) -> Decimal:
        fila = self.conn.execute(
            """
            SELECT COALESCE(SUM(f.importe_total), 0) - COALESCE(SUM((SELECT COALESCE(SUM(importe_aplicado), 0)
                   FROM pagos pg WHERE pg.id_factura = f.id_factura AND pg.estado_pago = 'Aplicado')), 0)
            FROM facturas_cab f JOIN pedidos_cab p ON p.id_pedido = f.id_pedido
            JOIN direcciones d ON d.id_direccion = p.id_direccion_entrega
            WHERE d.id_cliente = ? AND f.estado_factura <> 'Anulada'
            """, (id_cliente,)).fetchone()[0]
        return importes.redondear(Decimal(str(fila)))

    def _siguiente_numero(self) -> str:
        n = self.conn.execute("SELECT COALESCE(MAX(CAST(substr(numero_documento, 10) AS INTEGER)), 0) "
                              "FROM facturas_cab WHERE numero_documento LIKE 'SIM-F001-%'").fetchone()[0]
        return f"SIM-F001-{max(int(n), 8) + 1:06d}"

    # ----------------------------------------------------------------------- factura por entrega

    def _factura(self, evento: Evento) -> ResultadoAgente:
        id_entrega = evento.datos["id_entrega"]
        ent = self.conn.execute("SELECT * FROM entregas_cab WHERE id_entrega = ?", (id_entrega,)).fetchone()
        id_factura = id_factura_para(id_entrega)
        ids = {"id_entrega": id_entrega, "id_pedido": ent["id_pedido"] if ent else None, "id_factura": id_factura}
        confirmada = ent is not None and ent["estado_entrega"] == "Confirmada" and bool(ent["prueba_entrega"])
        if not self._regla(evento, "F1", "entrega facturable", confirmada,
                           f"{id_entrega} {ent['estado_entrega']} con {ent['prueba_entrega']}" if confirmada else
                           f"{id_entrega} {ent['estado_entrega'] if ent else 'inexistente'} sin POD: factura bloqueada",
                           ids=ids):
            esc = self._escalar(evento, f"ESC-{id_factura}-F1", f"Factura de {id_entrega}",
                                "Entrega sin prueba de entrega: no se emite la factura", ["Esperar POD", "Emitir con aprobación de Créditos"],
                                ids=ids, regla="F1")
            return self._cerrar(evento, EstadoResultado.ESCALADO,
                                f"No se emite {id_factura}: {id_entrega} no tiene prueba de entrega. Decide Facturación.",
                                codigo="FACTURA-BLOQUEADA", ids=ids, escalamiento=esc)
        id_pedido = ent["id_pedido"]
        det = self.conn.execute(
            "SELECT ed.*, pd.precio_unitario, pd.descuento_pct FROM entregas_det ed JOIN pedidos_det pd "
            "ON pd.id_pedido = ed.id_pedido AND pd.numero_linea = ed.numero_linea_pedido WHERE ed.id_entrega = ?",
            (id_entrega,)).fetchall()
        total = importes.CERO
        lineas = []
        for i, l in enumerate(det, 1):
            imp = importes.de_linea(l["cantidad_entregada"], l["precio_unitario"], l["descuento_pct"])
            total = total + imp
            lineas.append((l, imp, i))
        self._regla(evento, "F2", "importe por entrega", True,
                    " + ".join(f"{l['cantidad_entregada']} × S/ {l['precio_unitario']} − {l['descuento_pct']:.0%}"
                               for l, _, _ in lineas)
                    + f" = base {soles(total.base)} + IGV {soles(total.igv)} = {soles(total.total)}", ids=ids,
                    detalle={"base": str(total.base), "igv": str(total.igv), "total": str(total.total)})
        pedido = self.conn.execute("SELECT * FROM pedidos_cab WHERE id_pedido = ?", (id_pedido,)).fetchone()
        facturado = Decimal(str(self.conn.execute(
            "SELECT COALESCE(SUM(importe_total), 0) FROM facturas_cab WHERE id_pedido = ? AND estado_factura <> 'Anulada'",
            (id_pedido,)).fetchone()[0]))
        acumulado = importes.redondear(facturado + total.total)
        tope = importes.redondear(Decimal(str(pedido["importe_total"])))
        duplicada = self.conn.execute("SELECT 1 FROM facturas_cab WHERE id_factura = ?", (id_factura,)).fetchone()
        if not self._regla(evento, "F3", "completitud del pedido", acumulado <= tope and not duplicada,
                           f"facturado {soles(facturado)} + {soles(total.total)} = {soles(acumulado)} de {soles(tope)} "
                           f"({acumulado / tope:.1%})" + (" · la factura ya existe" if duplicada else ""), ids=ids):
            esc = self._escalar(evento, f"ESC-{id_factura}-F3", f"Factura de {id_entrega}",
                                "La factura superaría el total del pedido o ya existe", ["Revisar entregas", "Anular duplicado"],
                                ids=ids, regla="F3")
            return self._cerrar(evento, EstadoResultado.ESCALADO, "Control de completitud: factura no emitida.",
                                codigo="FACTURA-DUPLICADA", ids=ids, escalamiento=esc)
        cliente = self._cliente_de(id_pedido)
        dias = int(cliente["condicion_pago_dias"] or 0)
        vence = evento.fecha_negocio + timedelta(days=dias)
        self._regla(evento, "F4", "vencimiento", True,
                    f"emisión {evento.fecha_negocio:%d/%m} + {dias} días de crédito de {cliente['id_cliente']} = {vence:%d/%m}",
                    ids=ids)
        numero = "SIM-F001-" + id_pedido.split("-")[1].zfill(6) if id_factura.count("-") == 1 else self._siguiente_numero()
        with self.conn:
            self.conn.execute(
                "INSERT INTO facturas_cab (id_factura, numero_documento, id_pedido, fecha_emision, fecha_vencimiento, "
                "moneda, estado_factura, base_imponible, importe_igv, importe_total) VALUES (?, ?, ?, ?, ?, 'PEN', 'Emitida', ?, ?, ?)",
                (id_factura, numero, id_pedido, evento.fecha_negocio.isoformat(), vence.isoformat(),
                 float(total.base), float(total.igv), float(total.total)))
            self.conn.executemany(
                "INSERT INTO facturas_det (id_factura, numero_linea, id_entrega, numero_linea_entrega, id_producto, cantidad, "
                "precio_unitario, descuento_pct, tasa_igv, importe_bruto, importe_descuento, base_imponible, importe_igv, "
                "importe_total) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0.18, ?, ?, ?, ?, ?)",
                [(id_factura, i, id_entrega, l["numero_linea"], l["id_producto"], l["cantidad_entregada"],
                  l["precio_unitario"], l["descuento_pct"], *(float(x) for x in imp.tupla)) for l, imp, i in lineas])
        self._log(evento, "emitir factura", f"{id_factura} ({numero}) · {soles(total.total)} · vence {vence:%d/%m}",
                  ids={**ids, "numero_documento": numero})
        saldo = self.saldo_cliente(cliente["id_cliente"])
        pendiente_facturar = tope - acumulado
        limite = Decimal(str(cliente["limite_credito"] or 0))
        exposicion = (saldo + pendiente_facturar) / limite if limite else Decimal(0)
        alerta = exposicion > Decimal(str(UMBRAL_EXPOSICION_CREDITO))
        self._regla(evento, "F5", "exposición de crédito", not alerta,
                    f"por cobrar {soles(saldo)} + por facturar {soles(pendiente_facturar)} = "
                    f"{soles(saldo + pendiente_facturar)} de {soles(limite)} ({exposicion:.0%}; umbral "
                    f"{UMBRAL_EXPOSICION_CREDITO:.0%})", ids=ids)
        hechos = {"numero": numero, "total": str(total.total), "vence": vence.isoformat(),
                  "facturado_acumulado": str(acumulado), "total_pedido": str(tope),
                  "por_facturar": str(pendiente_facturar), "saldo_cliente": str(saldo), "exposicion": f"{exposicion:.4f}"}
        mensaje = (f"{id_factura} ({numero}) por {soles(total.total)} vence el {vence:%d/%m}. Del pedido {id_pedido} van "
                   f"facturados {soles(acumulado)} de {soles(tope)}"
                   + (f"; quedan {soles(pendiente_facturar)} por facturar hasta la siguiente entrega." if pendiente_facturar > 0
                      else "; el pedido queda facturado completo.")
                   + f" Exposición de crédito de {cliente['id_cliente']}: {exposicion:.0%}.")
        return self._cerrar(evento, EstadoResultado.COMPLETADO, mensaje, codigo="FACTURA-EMITIDA",
                            ids={**ids, "numero_documento": numero}, hechos=hechos)

    # ----------------------------------------------------------------------- abono bancario y conciliación

    def _cobro(self, evento: Evento) -> ResultadoAgente:
        d = evento.datos
        importe = importes.redondear(Decimal(str(d["importe"])))
        referencia = (d.get("referencia") or "").strip()
        id_pago = d["id_pago"]
        ids = {"id_pago": id_pago}
        self._log(evento, "recibir abono", f"{id_pago} · {soles(importe)} · {d.get('medio', 'Transferencia')} · "
                  f"referencia «{referencia or 'sin referencia'}»", ids=ids)
        factura = None
        if referencia:
            factura = self.conn.execute(
                "SELECT * FROM facturas_cab WHERE (numero_documento = ? OR id_factura = ?) AND estado_factura <> 'Anulada'",
                (referencia, referencia)).fetchone()
        saldo_factura = None
        if factura is not None:
            pagado = Decimal(str(self.conn.execute(
                "SELECT COALESCE(SUM(importe_aplicado), 0) FROM pagos WHERE id_factura = ? AND estado_pago = 'Aplicado'",
                (factura["id_factura"],)).fetchone()[0]))
            saldo_factura = importes.redondear(Decimal(str(factura["importe_total"])) - pagado)
        conciliable = factura is not None and abs(saldo_factura - importe) <= Decimal(str(TOLERANCIA_CONCILIACION))
        if factura is None:
            texto = (f"la referencia «{referencia}» no identifica una factura emitida" if referencia
                     else "abono sin referencia: no se puede asociar a una factura")
        else:
            texto = (f"{referencia} → {factura['id_factura']} · saldo {soles(saldo_factura)} "
                     f"{'=' if conciliable else '≠'} abono {soles(importe)}")
        if not self._regla(evento, "F6", "conciliación del abono", conciliable, texto, ids=ids):
            candidatas = self.conn.execute(
                "SELECT id_factura, numero_documento, importe_total FROM facturas_cab f WHERE estado_factura = 'Emitida' "
                "AND ABS(importe_total - ?) <= ?", (float(importe), TOLERANCIA_CONCILIACION)).fetchall()
            opciones = [f"Aplicar a {c['id_factura']} ({c['numero_documento']})" for c in candidatas] + ["Devolver o pedir sustento al cliente"]
            esc = self._escalar(evento, f"ESC-{id_pago}-F6", f"Abono {id_pago} de {soles(importe)}",
                                texto, opciones, responsable="Tesorería", ids=ids, regla="F6",
                                datos={"candidatas": [c["id_factura"] for c in candidatas]})
            return self._cerrar(evento, EstadoResultado.ESCALADO,
                                f"El abono {id_pago} de {soles(importe)} queda como partida no conciliada: {texto}. "
                                f"Tesorería decide" + (f"; candidata por importe: {candidatas[0]['id_factura']}."
                                                       if candidatas else "."),
                                codigo="ABONO-NO-CONCILIADO", ids=ids, escalamiento=esc,
                                hechos={"importe": str(importe), "candidatas": [c["id_factura"] for c in candidatas]})
        id_factura = factura["id_factura"]
        ids.update({"id_factura": id_factura, "id_pedido": factura["id_pedido"]})
        vence = date.fromisoformat(factura["fecha_vencimiento"])
        atraso = (evento.fecha_negocio - vence).days
        with self.conn:
            self.conn.execute(
                "INSERT INTO pagos (id_pago, id_factura, fecha_pago, fecha_aplicacion, medio_pago, moneda, importe_aplicado, "
                "referencia_bancaria, estado_pago, responsable_aplicacion) VALUES (?, ?, ?, ?, ?, 'PEN', ?, ?, 'Aplicado', ?)",
                (id_pago, id_factura, evento.fecha_negocio.isoformat(), evento.fecha_negocio.isoformat(),
                 d.get("medio", "Transferencia bancaria"), float(importe), d.get("referencia_bancaria", f"SIM-BCO-{id_pago}"),
                 "Agente de finanzas operativas (regla F6)"))
            self.conn.execute("UPDATE facturas_cab SET estado_factura = 'Pagada' WHERE id_factura = ?", (id_factura,))
        self._log(evento, "aplicar abono", f"{id_pago} → {id_factura} · {soles(importe)} · "
                  + (f"{atraso} días de atraso" if atraso > 0 else "a tiempo"), ids=ids)
        pedido = self.conn.execute("SELECT * FROM pedidos_cab WHERE id_pedido = ?", (factura["id_pedido"],)).fetchone()
        facturado = Decimal(str(self.conn.execute(
            "SELECT COALESCE(SUM(importe_total), 0) FROM facturas_cab WHERE id_pedido = ? AND estado_factura <> 'Anulada'",
            (pedido["id_pedido"],)).fetchone()[0]))
        cobrado = Decimal(str(self.conn.execute(
            "SELECT COALESCE(SUM(pg.importe_aplicado), 0) FROM pagos pg JOIN facturas_cab f ON f.id_factura = pg.id_factura "
            "WHERE f.id_pedido = ? AND pg.estado_pago = 'Aplicado'", (pedido["id_pedido"],)).fetchone()[0]))
        total = importes.redondear(Decimal(str(pedido["importe_total"])))
        cerrado = importes.redondear(facturado) == total and importes.redondear(cobrado) == total
        self._regla(evento, "F7", "pedido cobrado completo", cerrado,
                    f"{pedido['id_pedido']}: cobrado {soles(cobrado)} de {soles(total)}", ids=ids)
        siguientes = []
        if cerrado:
            with self.conn:
                self.conn.execute("UPDATE pedidos_cab SET estado_pedido = 'Cerrado' WHERE id_pedido = ?", (pedido["id_pedido"],))
            siguientes.append(siguiente("indicadores", evento.fecha_negocio, prioridad=90, id_pedido=pedido["id_pedido"]))
        mensaje = (f"Abono {id_pago} de {soles(importe)} conciliado con {id_factura} "
                   + (f"({atraso} días después del vencimiento). " if atraso > 0 else "dentro del plazo. ")
                   + (f"{pedido['id_pedido']} queda cobrado completo y cerrado: se informa al agente CEO."
                      if cerrado else f"Del pedido van cobrados {soles(cobrado)} de {soles(total)}."))
        return self._cerrar(evento, EstadoResultado.COMPLETADO, mensaje, codigo="ABONO-CONCILIADO", ids=ids,
                            siguientes=siguientes,
                            hechos={"importe": str(importe), "atraso_dias": atraso, "cobrado_pedido": str(cobrado)})

    # ----------------------------------------------------------------------- pedido del portal (O9 → O10)

    def pedidos_abiertos(self, id_cliente: str, excluir: str | None = None) -> Decimal:
        """Importe de pedidos del cliente confirmados y aún no facturados (compromete su crédito)."""
        fila = self.conn.execute(
            """
            SELECT COALESCE(SUM(p.importe_total - COALESCE((SELECT SUM(f.importe_total) FROM facturas_cab f
                   WHERE f.id_pedido = p.id_pedido AND f.estado_factura <> 'Anulada'), 0)), 0)
            FROM pedidos_cab p JOIN direcciones d ON d.id_direccion = p.id_direccion_entrega
            WHERE d.id_cliente = ? AND COALESCE(p.estado_pedido, '') NOT IN ('Cerrado', 'Anulado') AND p.id_pedido <> ?
            """, (id_cliente, excluir or "")).fetchone()[0]
        return importes.redondear(Decimal(str(fila)))

    def _revision_credito(self, evento: Evento) -> ResultadoAgente:
        """Crédito del cliente y facturas que generará cada entrega.

        F8 · Condición de pago: contado (se cobra contra entrega) o crédito con exposición (por cobrar + pedidos abiertos
             + este pedido) ≤ límite; desde el 80 % del límite se avisa a Créditos y Cobranzas. Crédito Bloqueado o
             cliente pendiente de alta: no se puede vender.
        F9 · Una factura por entrega con POD (F1): importe proporcional a los paquetes del tramo; vence en la fecha de
             entrega + días de crédito.
        """
        from sie.agentes.expediente import a_fecha, expediente, ids_base, siguiente_portal, tramos

        exp = expediente(evento)
        ids = ids_base(exp)
        cli = self.conn.execute("SELECT * FROM clientes WHERE id_cliente = ?", (exp.get("id_cliente"),)).fetchone()
        total = importes.redondear(Decimal(str(exp.get("importe_total") or 0)))
        id_pedido = (exp.get("comercial") or {}).get("id_pedido")
        self._log(evento, "recibir consulta", f"pedido por {soles(total)} · cliente {exp.get('id_cliente')} · "
                  f"{len(tramos(exp))} entrega(s) planificadas", ids=ids)
        dias = int(cli["condicion_pago_dias"] or 0) if cli else 0
        estado_credito = cli["estado_credito"] if cli else "Sin cliente"
        alerta = False
        if cli is None or cli["estado_sincronizacion"] != "Sincronizado" or estado_credito == "Pendiente":
            ok, codigo = False, "CLIENTE-PENDIENTE"
            texto = "el alta del cliente está pendiente de validación: no se le puede facturar todavía"
        elif estado_credito == "Bloqueado":
            ok, codigo = False, "CREDITO-BLOQUEADO"
            texto = f"crédito Bloqueado (límite {soles(cli['limite_credito'])}): Créditos y Cobranzas debe revisarlo"
        elif dias == 0:
            ok, codigo = True, "CONTADO"
            texto = "venta al contado: se cobra contra entrega, sin exposición de crédito"
        else:
            limite = importes.redondear(Decimal(str(cli["limite_credito"] or 0)))
            por_cobrar = self.saldo_cliente(cli["id_cliente"])
            abiertos = self.pedidos_abiertos(cli["id_cliente"], excluir=id_pedido)
            exposicion = por_cobrar + abiertos + total
            uso = float(exposicion / limite) if limite else 1.0
            ok = exposicion <= limite
            alerta = ok and uso >= UMBRAL_EXPOSICION_CREDITO
            codigo = "CREDITO-ALERTA" if alerta else ("CREDITO-CONFORME" if ok else "CREDITO-EXCEDIDO")
            texto = (f"por cobrar {soles(por_cobrar)} + pedidos abiertos {soles(abiertos)} + este pedido {soles(total)} "
                     f"= {soles(exposicion)} de {soles(limite)} ({uso:.0%}); crédito a {dias} días")
        self._regla(evento, "F8", "condición de pago y crédito", ok, texto, ids=ids)
        if alerta:
            self._log(evento, "F8 alerta de exposición", f"uso ≥ {UMBRAL_EXPOSICION_CREDITO:.0%}: aviso a Créditos y "
                      "Cobranzas (no bloquea)", regla="F8", ids=ids, escalado_a="Créditos y Cobranzas")
        facturas = []
        lista = tramos(exp)
        cantidad = sum(int(t["cantidad"]) for t in lista) or 1
        acumulado = Decimal("0")
        for n, t in enumerate(lista, 1):
            importe = total - acumulado if n == len(lista) else importes.redondear(total * int(t["cantidad"]) / cantidad)
            acumulado += importe
            entrega = a_fecha(t["fecha"])
            vence = entrega + timedelta(days=dias)
            facturas.append({"tramo": n, "cantidad": int(t["cantidad"]), "importe": str(importe),
                             "emision": entrega.isoformat(), "vencimiento": vence.isoformat()})
            self._log(evento, "F9 factura por entrega",
                      f"tramo {n}: {t['cantidad']} paq → factura de {soles(importe)} al entregar con POD el "
                      f"{entrega:%d/%m}; " + ("se cobra contra entrega" if dias == 0 else f"vence el {vence:%d/%m}"),
                      regla="F9", ids=ids)
        exp["credito"] = {"codigo": codigo, "ok": ok, "condicion_dias": dias, "estado_credito": estado_credito,
                          "facturas": facturas, "detalle": texto}
        if ok:
            mensaje = (("Venta al contado" if dias == 0 else f"Crédito conforme a {dias} días")
                       + (f"; {len(facturas)} factura(s) por entrega por {soles(total)} en total" if facturas else "")
                       + (". Aviso a Créditos por exposición alta" if alerta else "") + ". Lo paso al CEO.")
        else:
            mensaje = f"No se puede vender a crédito: {texto}. Lo paso al CEO."
        return self._cerrar(evento, EstadoResultado.COMPLETADO, mensaje, codigo=codigo, ids=ids,
                            siguientes=[siguiente_portal("respuesta_cliente", evento.fecha_negocio, exp)],
                            hechos={"total": str(total), "condicion_dias": dias})
