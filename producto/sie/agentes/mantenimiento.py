"""Agente de mantenimiento: traduce una orden de trabajo (OT) en impacto sobre la capacidad y la cadena.

Evento `orden_trabajo`: datos {"id_ot": str}. `fecha_negocio` = día en que la OT entra en ejecución.

Reglas (procesos/REGLAS_FINAL.md):
- M1 · La OT existe y está planificada. Una OT correctiva (no planificada) en un activo crítico se escala al
  Jefe de mantenimiento de planta: el agente no reprograma producción por su cuenta.
- M2 · Capacidad perdida = capacidad del activo (paquetes/día) × horas de parada / 24, solo si el activo tiene
  producto principal (línea de llenado).
- M3 · Toda reposición planta → CD del producto principal cuya fecha original cae entre el inicio de la OT y su fin
  más el lead time de reposición queda afectada y se avisa a cadena de suministro (evento `reposicion`).
- M4 · Activo de criticidad A: el aviso es prioritario y lo ve Planeamiento CD.

Permisos: lee activos, OT y plan de reposición; cambia solo el estado de la OT a "En ejecución". No mueve fechas de
producción ni de reposición (eso lo hace cadena de suministro) ni cambia el plan de mantenimiento.
Responsable humano: Jefe de mantenimiento de planta (supuesto).
"""

from __future__ import annotations

from datetime import date, datetime, timedelta

from sie.agentes.base import EstadoResultado, Evento, ResultadoAgente
from sie.agentes.proceso import AgenteProceso, siguiente
from sie.supuestos import LEAD_TIME_REPOSICION


class AgenteMantenimiento(AgenteProceso):
    nombre = "mantenimiento"
    tipos_evento = frozenset({"orden_trabajo", "revision_capacidad"})
    responsable = "Jefe de mantenimiento de planta"

    def _orden_trabajo(self, evento: Evento) -> ResultadoAgente:
        id_ot = evento.datos.get("id_ot", "")
        ot = self.conn.execute(
            "SELECT o.*, a.nombre AS activo, a.criticidad, a.capacidad_paq_dia, a.id_producto_principal "
            "FROM ordenes_trabajo o JOIN activos a ON a.id_activo = o.id_activo WHERE o.id_ot = ?",
            (id_ot,)).fetchone()
        if ot is None:
            self._log(evento, "M1 orden de trabajo", f"F · {id_ot or '(sin id)'} no existe en el plan de mantenimiento",
                      regla="M1", codigo="OT-INEXISTENTE")
            return self._cerrar(evento, EstadoResultado.ERROR, f"La OT {id_ot} no existe.", codigo="OT-INEXISTENTE")
        ids = {"id_ot": id_ot, "id_activo": ot["id_activo"]}
        inicio = datetime.fromisoformat(ot["inicio"])
        fin = datetime.fromisoformat(ot["fin"])
        self._log(evento, "leer OT", f"{id_ot} · {ot['tipo']} · {ot['id_activo']} ({ot['activo']}) · "
                  f"{inicio:%d/%m %H:%M} → {fin:%d/%m %H:%M} · {ot['horas_parada']} h", ids=ids)

        planificada = (ot["planificada"] or "").lower().startswith("s")
        if not self._regla(evento, "M1", "OT planificada", planificada,
                           "preventivo planificado" if planificada else "correctiva no planificada", ids=ids):
            esc = self._escalar(evento, f"ESC-{id_ot}-M1", f"OT correctiva {id_ot} en {ot['id_activo']}",
                                "Parada no planificada en un activo crítico: definir duración y plan de recuperación",
                                ["Confirmar duración", "Pedir capacidad a otra línea"], ids=ids, regla="M1")
            return self._cerrar(evento, EstadoResultado.ESCALADO,
                                f"La OT {id_ot} no está planificada; decide el {self.responsable}.",
                                codigo="OT-CORRECTIVA", ids=ids, escalamiento=esc)

        producto = ot["id_producto_principal"]
        capacidad = int(ot["capacidad_paq_dia"] or 0)
        horas = int(ot["horas_parada"])
        perdida = capacidad * horas // 24 if producto and capacidad else 0
        self._regla(evento, "M2", "capacidad perdida", perdida > 0,
                    f"{capacidad} paq/día × {horas} h / 24 = {perdida} paquetes de {producto} sin producir"
                    if perdida else "el activo no tiene producto principal: sin impacto directo en la producción",
                    ids={**ids, "id_producto": producto}, detalle={"capacidad_paq_dia": capacidad, "horas": horas,
                                                                     "paquetes_perdidos": perdida})
        critico = ot["criticidad"] == "A"
        self._regla(evento, "M4", "criticidad del activo", critico,
                    f"criticidad {ot['criticidad']}: " + ("aviso prioritario a Planeamiento CD" if critico else
                                                          "aviso normal"), ids=ids)
        with self.conn:
            self.conn.execute("UPDATE ordenes_trabajo SET estado = 'En ejecución' WHERE id_ot = ?", (id_ot,))

        limite = (fin + LEAD_TIME_REPOSICION).date()
        afectadas = self.conn.execute(
            "SELECT * FROM plan_reposicion WHERE id_producto = ? AND fecha_plan_original >= ? AND fecha_plan_original <= ? "
            "AND COALESCE(estado, '') NOT IN ('Recibida', 'Cancelada') ORDER BY fecha_plan_original",
            (producto, inicio.date().isoformat(), limite.isoformat())).fetchall() if perdida else []
        self._regla(evento, "M3", "reposiciones afectadas", bool(afectadas),
                    (", ".join(f"{r['id_reposicion']} ({r['cantidad']} paq, prevista {date.fromisoformat(r['fecha_plan_original']):%d/%m})"
                               for r in afectadas) or "ninguna")
                    + f" · ventana {inicio:%d/%m} a {limite:%d/%m} (fin de OT + {LEAD_TIME_REPOSICION.days} días)", ids=ids)

        siguientes = [siguiente("reposicion", evento.fecha_negocio, prioridad=20, id_ot=id_ot,
                                id_reposicion=r["id_reposicion"], paquetes_perdidos=perdida,
                                fin_ot=fin.isoformat(), prioritario=critico) for r in afectadas]
        hechos = {"activo": ot["id_activo"], "horas": horas, "paquetes_perdidos": perdida, "producto": producto,
                  "reposiciones_afectadas": [r["id_reposicion"] for r in afectadas]}
        mensaje = (f"La OT {id_ot} detiene {ot['id_activo']} {horas} h ({inicio:%d/%m} a {fin:%d/%m}): se dejan de producir "
                   f"{perdida} paquetes de {producto}. "
                   + (f"Afecta a {', '.join(hechos['reposiciones_afectadas'])}; se avisa a cadena de suministro."
                      if afectadas else "No afecta reposiciones planificadas."))
        return self._cerrar(evento, EstadoResultado.COMPLETADO, mensaje, codigo="IMPACTO-CAPACIDAD",
                            ids={**ids, "id_producto": producto}, siguientes=siguientes, hechos=hechos)

    # ----------------------------------------------------------------------- pedido del portal (O6 → O7)

    def _revision_capacidad(self, evento: Evento) -> ResultadoAgente:
        """¿Alguna parada de mantenimiento afecta la producción o el abastecimiento de los productos del pedido?

        M5 · Una OT afecta al pedido si el activo produce uno de sus productos y su efecto (fin de la parada + lead
        time de reposición) llega a la fecha del pedido, o si empieza antes de la última entrega prometida.
        M2 y M4 se reportan para cada parada que afecta (capacidad perdida y criticidad del activo).
        """
        from sie.agentes.expediente import a_fecha, expediente, ids_base, siguiente_portal, tramos

        exp = expediente(evento)
        ids = ids_base(exp)
        productos = [l["id_producto"] for l in exp.get("lineas", [])]
        fecha = evento.fecha_negocio
        ultima = max((a_fecha(t["fecha"]) for t in tramos(exp)), default=fecha + timedelta(days=7))
        self._log(evento, "recibir consulta",
                  f"pedido de {exp.get('cliente', exp.get('id_cliente'))}: {', '.join(productos)} · revisar paradas "
                  f"entre {fecha:%d/%m} y {ultima:%d/%m}", ids=ids)
        marcas = ", ".join("?" for _ in productos) or "''"
        ots = self.conn.execute(
            f"SELECT o.*, a.nombre AS activo, a.criticidad, a.capacidad_paq_dia, a.id_producto_principal "
            f"FROM ordenes_trabajo o JOIN activos a ON a.id_activo = o.id_activo "
            f"WHERE a.id_producto_principal IN ({marcas}) ORDER BY o.inicio", productos).fetchall()
        paradas = []
        for ot in ots:
            inicio, fin = datetime.fromisoformat(ot["inicio"]), datetime.fromisoformat(ot["fin"])
            efecto_hasta = (fin + LEAD_TIME_REPOSICION).date()
            if efecto_hasta < fecha or inicio.date() > ultima:
                continue
            capacidad, horas = int(ot["capacidad_paq_dia"] or 0), int(ot["horas_parada"] or 0)
            reps = self.conn.execute(
                "SELECT id_reposicion, cantidad, fecha_plan_original, fecha_reprogramada FROM plan_reposicion "
                "WHERE id_ot_causa = ?", (ot["id_ot"],)).fetchall()
            paradas.append({"id_ot": ot["id_ot"], "id_activo": ot["id_activo"], "activo": ot["activo"],
                            "tipo": ot["tipo"], "inicio": ot["inicio"], "fin": ot["fin"], "horas": horas,
                            "criticidad": ot["criticidad"], "id_producto": ot["id_producto_principal"],
                            "paquetes_perdidos": capacidad * horas // 24, "efecto_hasta": efecto_hasta.isoformat(),
                            "reposiciones": [dict(r) for r in reps]})
        afecta = bool(paradas)
        self._regla(evento, "M5", "paradas que afectan el pedido", not afecta,
                    "; ".join(f"{p['id_ot']} en {p['id_activo']} ({p['horas']} h, {p['inicio'][8:10]}/{p['inicio'][5:7]} a "
                              f"{p['fin'][8:10]}/{p['fin'][5:7]}) afecta a {p['id_producto']} hasta el "
                              f"{p['efecto_hasta'][8:10]}/{p['efecto_hasta'][5:7]}" for p in paradas)
                    or f"ninguna OT afecta a {', '.join(productos)} en el horizonte del pedido", ids=ids)
        for p in paradas:
            self._log(evento, "M2 capacidad perdida", f"{p['paquetes_perdidos']} paquetes de {p['id_producto']} sin producir por {p['id_ot']}",
                      regla="M2", ids={**ids, "id_ot": p["id_ot"]})
            for r in p["reposiciones"]:
                movida = bool(r["fecha_reprogramada"]) and r["fecha_reprogramada"] != r["fecha_plan_original"]
                self._log(evento, "M3 reposición afectada", f"{r['id_reposicion']} ({r['cantidad']} paq) prevista el {r['fecha_plan_original'][8:10]}/"
                            f"{r['fecha_plan_original'][5:7]}" + (f", llega el {r['fecha_reprogramada'][8:10]}/"
                                                                  f"{r['fecha_reprogramada'][5:7]}" if movida else ""),
                          regla="M3", ids={**ids, "id_reposicion": r["id_reposicion"]})
            self._log(evento, "M4 criticidad del activo", f"{p['id_activo']} criticidad {p['criticidad']}"
                      + (": Planeamiento CD ya tiene el aviso prioritario" if p["criticidad"] == "A" else ""),
                      regla="M4", ids=ids)
        exp["mantenimiento"] = {"codigo": "PARADA-AFECTA" if afecta else "SIN-PARADAS", "paradas": paradas}
        if afecta:
            p = paradas[0]
            mensaje = (f"La OT {p['id_ot']} ({p['tipo'].split(':')[0].lower()}) detuvo {p['id_activo']} {p['horas']} h "
                       f"y dejó {p['paquetes_perdidos']} paquetes de {p['id_producto']} sin producir; su efecto en el "
                       f"abastecimiento dura hasta el {a_fecha(p['efecto_hasta']):%d/%m}. Pido a cadena de suministro que "
                       f"confirme si el stock del CD alcanza para este pedido.")
        else:
            mensaje = ("Ninguna parada de mantenimiento afecta a los productos de este pedido. "
                       "Lo paso a cadena de suministro.")
        return self._cerrar(evento, EstadoResultado.COMPLETADO, mensaje,
                            codigo=exp["mantenimiento"]["codigo"], ids=ids,
                            siguientes=[siguiente_portal("revision_abastecimiento", fecha, exp)],
                            hechos={"paradas": [p["id_ot"] for p in paradas],
                                    "paquetes_perdidos": sum(p["paquetes_perdidos"] for p in paradas)})
