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
    tipos_evento = frozenset({"indicadores", "decision_gerencial", "respuesta_cliente"})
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

    # ----------------------------------------------------------------------- pedido del portal (O10 / O11)

    _MOTIVOS = {
        "CRED-BLOQ": "tu cuenta necesita una revisión de crédito",
        "CLI-NO-VALIDO": "aún estamos validando los datos de tu negocio",
        "PRECIO-NO-VIG": "uno de los precios necesita actualizarse",
        "DESC-SIN-APROB": "el descuento necesita una autorización",
        "DUPLICADO": "este pedido ya estaba registrado",
    }

    def _respuesta_cliente(self, evento: Evento) -> ResultadoAgente:
        """Consolida lo que dijeron las cinco áreas y responde al cliente.

        K6 · Solo el ERP crea pedidos (ADR-003): si hay pedido, se confirma con sus fechas.
        K7 · Para ofrecer una propuesta en tramos, las áreas deben estar conformes: saldo respaldado (S7), despacho
             cumplible (L2/L3) y crédito conforme (F8). Si no, no se ofrece y se explica por qué.
        K8 · La propuesta cubre todo lo pedido (Σ tramos = cantidad); no se promete lo que no tiene respaldo.
        El cliente nunca ve IDs internos ni códigos: el mensaje es simple y verificable contra el expediente.
        """
        from sie.agentes.expediente import OK_PEDIDO, expediente, fecha_larga, ids_base, tramos

        exp = expediente(evento)
        ids = ids_base(exp)
        com = exp.get("comercial") or {}
        codigo_com = com.get("codigo") or ""
        cli = self.conn.execute("SELECT * FROM clientes WHERE id_cliente = ?", (exp.get("id_cliente"),)).fetchone()
        nombre = cli["nombre_comercial"] if cli else "cliente"
        asesor = (cli["ejecutivo_cuenta"] if cli else None) or "tu asesor de ventas"
        cred = exp.get("credito") or {}
        abas = exp.get("abastecimiento") or {}
        desp = exp.get("despacho") or {}
        mant = exp.get("mantenimiento") or {}
        total = Decimal(str(exp.get("importe_total") or 0))
        dias = int(cred.get("condicion_dias") or 0)
        pago = "pago al contado contra entrega" if dias == 0 else f"crédito a {dias} días"
        lista = tramos(exp)
        entregas = [{"cantidad": int(t["cantidad"]), "fecha": t["fecha"], "fecha_larga": fecha_larga(t["fecha"]),
                     "llegada": t.get("llegada"), "desde_cd": t.get("desde_cd", True)} for t in lista]
        self._log(evento, "consolidar", f"comercial {codigo_com} · mantenimiento {mant.get('codigo', '—')} · cadena "
                  f"{abas.get('codigo', '—')} · logística {desp.get('codigo', '—')} · finanzas {cred.get('codigo', '—')}"
                  + (f" · decisión del cliente: {exp['decision_cliente']}" if exp.get("decision_cliente") else ""),
                  ids=ids)
        hay_pedido = codigo_com in OK_PEDIDO and bool(com.get("id_pedido"))
        self._regla(evento, "K6", "pedido creado por el ERP", hay_pedido,
                    f"{com.get('id_pedido')} creado por el ERP ({codigo_com})" if hay_pedido
                    else f"sin pedido: el ERP respondió {codigo_com}", ids=ids)
        entre = lambda e: " y ".join(f"{x['cantidad']} paquetes el {x['fecha_larga']}" for x in e)  # noqa: E731

        if hay_pedido:
            resultado = "ACEPTADO"
            if len(entregas) == 1:
                e = entregas[0]
                texto = (f"¡Listo, {nombre}! Tu pedido de {e['cantidad']} paquetes fue confirmado. Te llegará el "
                         f"{e['fecha_larga']}" + (f", a partir de las {e['llegada']}" if e.get("llegada") else "")
                         + f". Total: S/ {total:,.2f}, {pago}.")
            else:
                texto = (f"¡Listo, {nombre}! Tu pedido fue confirmado. Recibirás {entre(entregas)}. "
                         f"Total: S/ {total:,.2f}, {pago} (una factura por cada entrega).")
            titulo = "Pedido confirmado"
        elif exp.get("decision_cliente") == "rechaza":
            resultado, titulo = "RECHAZADO_CLIENTE", "Pedido no registrado"
            texto = ("Entendido. No registramos tu pedido y no reservamos inventario. "
                     "Puedes armar otro pedido cuando quieras.")
        elif codigo_com == "ATP-PARCIAL":
            cubre = sum(e["cantidad"] for e in entregas) == int(exp.get("cantidad_total") or 0)
            conformes = (abas.get("codigo") == "SALDO-CUBIERTO" and desp.get("codigo") == "DESPACHO-PLANIFICADO"
                         and bool(cred.get("ok")))
            self._regla(evento, "K7", "áreas conformes para ofrecer tramos", conformes,
                        f"saldo {abas.get('codigo')} · despacho {desp.get('codigo')} · crédito {cred.get('codigo')}",
                        ids=ids)
            self._regla(evento, "K8", "la propuesta cubre todo lo pedido", cubre,
                        f"Σ tramos {sum(e['cantidad'] for e in entregas)} de {exp.get('cantidad_total')} paquetes",
                        ids=ids)
            cortos = [p for p in abas.get("productos", []) if p.get("faltante")]
            nombres = {l["id_producto"]: l["descripcion"].split(" · ")[0] for l in exp.get("lineas", [])}
            afectados = {p.get("id_producto") for p in mant.get("paradas", [])}
            causa = (" por una parada de mantenimiento en la línea de producción"
                     if any(p["id_producto"] in afectados for p in cortos) else "")
            if conformes and cubre:
                resultado = "PROPUESTA"
                if len(entregas) > 1:
                    titulo = f"Te proponemos {len(entregas)} entregas"
                    texto = (f"No podemos entregarte todo en una sola fecha{causa}. Te proponemos: {entre(entregas)}. "
                             f"Total: S/ {total:,.2f}, {pago}. ¿Aceptas estas fechas?")
                else:
                    titulo = "Te proponemos una nueva fecha"
                    texto = (f"No tenemos stock para la fecha más cercana{causa}. Te proponemos recibir tus "
                             f"{entregas[0]['cantidad']} paquetes el {entregas[0]['fecha_larga']}. Total: S/ {total:,.2f}, "
                             f"{pago}. ¿Aceptas esta fecha?")
            else:
                resultado, titulo = "NO_ACEPTADO", "No pudimos confirmar tu pedido"
                disponible = sum(p.get("disponible", 0) for p in abas.get("productos", []))
                if abas.get("codigo") == "SALDO-SIN-RESPALDO":
                    sin = [p for p in cortos if p["id_producto"] in abas.get("sin_respaldo", [])]
                    lista_n = ", ".join(nombres.get(p["id_producto"], p["id_producto"]) for p in sin)
                    cupo = sum((p.get("reposicion") or {}).get("cupo", 0) for p in sin)
                    if disponible:
                        motivo = (f"solo podemos asegurarte {disponible} de los {exp.get('cantidad_total')} paquetes "
                                  f"que pediste; el resto de {lista_n} no tiene una reposición confirmada")
                    else:
                        motivo = (f"no tenemos stock de {lista_n}{causa} y la próxima reposición solo tiene {cupo} "
                                  f"paquetes libres")
                else:
                    motivo = "no podemos cumplir las entregas o el crédito que necesita tu pedido"
                texto = f"Por ahora {motivo}. Puedes reducir la cantidad o consultarlo con {asesor}."
                if com.get("id_escalamiento"):
                    self._resolver_escalamiento(evento, com["id_escalamiento"],
                                                "No se ofrece al cliente: la propuesta no tiene respaldo (K7/K8)",
                                                "Agente CEO · respuesta al cliente")
        else:
            resultado, titulo = "NO_ACEPTADO", "No pudimos confirmar tu pedido"
            excedido = codigo_com == "CRED-BLOQ" and cred.get("codigo") == "CREDITO-EXCEDIDO"
            motivo = ("el monto del pedido supera tu línea de crédito disponible (puedes reducirlo)" if excedido
                      else None) or self._MOTIVOS.get(codigo_com) or (
                "tu cuenta necesita una revisión de crédito" if cred.get("codigo") == "CREDITO-BLOQUEADO" else
                "aún estamos validando los datos de tu negocio" if cred.get("codigo") == "CLIENTE-PENDIENTE" else
                "falta verificar un dato de tu pedido")
            texto = f"Por ahora no podemos confirmar tu pedido porque {motivo}. Comunícate con {asesor}."
        self._regla(evento, "K9", "respuesta al cliente", resultado in ("ACEPTADO", "PROPUESTA"),
                    f"{resultado}: {texto}", ids=ids)
        otif = hay_pedido and len(entregas) == 1
        diferida = sum(Decimal(f["importe"]) for f in cred.get("facturas", [])[1:]) if len(entregas) > 1 else Decimal(0)
        respuesta = {"resultado": resultado, "titulo": titulo, "mensaje": texto, "entregas": entregas,
                     "total": str(total), "pago": pago, "asesor": asesor,
                     "puede_decidir": resultado == "PROPUESTA", "id_escalamiento": com.get("id_escalamiento")}
        interno = (f"Respuesta a {exp.get('id_cliente')} ({nombre}): {resultado}"
                   + (f" · {com.get('id_pedido')}" if hay_pedido else "")
                   + (f" · entregas {entre(entregas)}" if entregas and resultado != "NO_ACEPTADO" else "")
                   + (f" · OTIF esperado {'sí' if otif else 'no'}" if hay_pedido else "")
                   + (f" · venta diferida {soles(diferida)}" if diferida else "")
                   + f". Mensaje enviado al cliente: «{texto}»")
        return self._cerrar(evento, EstadoResultado.COMPLETADO, interno, codigo=f"RESPUESTA-{resultado.replace('_', '-')}",
                            ids=ids, hechos={"respuesta": respuesta, "otif_esperado": otif,
                                             "venta_diferida": str(diferida)})
