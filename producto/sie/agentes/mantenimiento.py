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

from datetime import date, datetime

from sie.agentes.base import EstadoResultado, Evento, ResultadoAgente
from sie.agentes.proceso import AgenteProceso, siguiente
from sie.supuestos import LEAD_TIME_REPOSICION


class AgenteMantenimiento(AgenteProceso):
    nombre = "mantenimiento"
    tipos_evento = frozenset({"orden_trabajo"})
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
