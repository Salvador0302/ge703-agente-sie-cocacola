"""Agente de logística: despacho desde el CD, ventana de entrega, capacidad del camión y prueba de entrega (POD).

Evento `entrega`: datos {"id_pedido", "tramo", "cantidad", "pod" (opcional), "receptor" (opcional)};
`fecha_negocio` = fecha prometida del tramo. Lo genera el orquestador cuando el ERP crea el pedido.

Reglas (procesos/REGLAS_FINAL.md):
- L1 · Stock físico del CD (incluye lo recibido hoy) ≥ cantidad del tramo. Si no, no se despacha y se escala a
  Planeamiento CD con la cantidad que falta.
- L2 · Ventana de atención de la dirección (p. ej., "Lun-Vie 07:00-12:00"): la descarga debe terminar dentro de la
  ventana; salida del CD 06:30, tránsito y descarga supuestos.
- L3 · Capacidad del camión de la ruta (400 paquetes, supuesto) ≥ cantidad.
- L4 · Una entrega solo queda "Confirmada" con prueba de entrega (POD) y receptor. Sin POD queda "Pendiente de POD" y
  se escala al Supervisor de distribución. Toda entrega registrada pasa a finanzas, que vuelve a verificar el POD (F1):
  logística no decide si se factura (segregación de funciones).
- L5 · Registra la entrega (entregas_cab/det), la salida de inventario y el estado del pedido.

Permisos: registra entregas y salidas de inventario. No cambia cantidades ni precios del pedido, no factura.
Responsable humano: Supervisor de distribución del CD Lima Norte (supuesto).
"""

from __future__ import annotations

import re
from datetime import date, datetime, time

from sie.agentes.base import EstadoResultado, Evento, ResultadoAgente
from sie.agentes.cadena_suministro import stock_fisico
from sie.agentes.proceso import AgenteProceso, siguiente
from sie.supuestos import CAPACIDAD_CAMION_PAQ, HORA_SALIDA_CD, SERVICIO_DESCARGA, TRANSITO_RUTA_R03

_DIAS = {"Lun": 0, "Mar": 1, "Mié": 2, "Mie": 2, "Jue": 3, "Vie": 4, "Sáb": 5, "Sab": 5, "Dom": 6}
_NOMBRE_DIA = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")


def leer_ventana(texto: str | None) -> tuple[set[int], time, time] | None:
    """'Lun-Vie 07:00-12:00' → ({0..4}, 07:00, 12:00). None si no se puede leer (no aplica)."""
    m = re.match(r"(\w+)-(\w+)\s+(\d{2}):(\d{2})-(\d{2}):(\d{2})", texto or "")
    if not m or m.group(1) not in _DIAS or m.group(2) not in _DIAS:
        return None
    a, b = _DIAS[m.group(1)], _DIAS[m.group(2)]
    return set(range(a, b + 1)), time(int(m.group(3)), int(m.group(4))), time(int(m.group(5)), int(m.group(6)))


def id_entrega_para(id_pedido: str, tramo: int) -> str:
    """ENT-002 para el primer tramo de PED-002 (igual que el EP); ENT-002-2 para el segundo."""
    base = "ENT-" + id_pedido.split("-", 1)[1]
    return base if tramo == 1 else f"{base}-{tramo}"


class AgenteLogistica(AgenteProceso):
    nombre = "logistica"
    tipos_evento = frozenset({"entrega", "transporte"})
    responsable = "Supervisor de distribución CD Lima Norte"

    def _entrega(self, evento: Evento) -> ResultadoAgente:
        d = evento.datos
        id_pedido, tramo, cantidad = d["id_pedido"], int(d.get("tramo", 1)), int(d["cantidad"])
        id_entrega = id_entrega_para(id_pedido, tramo)
        cab = self.conn.execute(
            "SELECT c.*, dir.ventana_entrega, dir.distrito, dir.restriccion_entrega FROM pedidos_cab c "
            "JOIN direcciones dir ON dir.id_direccion = c.id_direccion_entrega WHERE c.id_pedido = ?",
            (id_pedido,)).fetchone()
        lineas = self.conn.execute(
            "SELECT d.*, d.cantidad - COALESCE((SELECT SUM(e.cantidad_entregada) FROM entregas_det e WHERE e.id_pedido = "
            "d.id_pedido AND e.numero_linea_pedido = d.numero_linea), 0) AS pendiente FROM pedidos_det d "
            "WHERE d.id_pedido = ? ORDER BY d.numero_linea", (id_pedido,)).fetchall()
        # Línea principal del tramo: la que tiene faltante en el CD (la de la promesa); las demás van completas en el
        # primer tramo (pedidos de varias líneas en el caso libre).
        linea = next((l for l in lineas if l["pendiente"] > 0 and stock_fisico(
            self.conn, l["id_producto"], evento.fecha_negocio) < l["pendiente"]), None) or next(
            (l for l in lineas if l["pendiente"] > 0), lineas[0] if lineas else None)
        extras = [l for l in lineas if linea is not None and l["numero_linea"] != linea["numero_linea"]
                  and l["pendiente"] > 0] if tramo == 1 else []
        ids = {"id_pedido": id_pedido, "tramo": tramo, "id_entrega": id_entrega}
        if cab is None or linea is None:
            return self._cerrar(evento, EstadoResultado.ERROR, f"El pedido {id_pedido} no existe.", codigo="PEDIDO-INEXISTENTE",
                                ids=ids)
        producto = linea["id_producto"]
        cantidad = min(cantidad, int(linea["pendiente"])) if extras or len(lineas) > 1 else cantidad
        almacen = "ALM-001"
        self._log(evento, "planificar despacho", f"{id_pedido} tramo {tramo} · {cantidad} paq de {producto} · "
                  f"{almacen} → {cab['id_direccion_entrega']} ({cab['distrito']})", ids=ids)

        # L1 stock
        fisico = stock_fisico(self.conn, producto, evento.fecha_negocio, almacen)
        for l in extras:
            fx = stock_fisico(self.conn, l["id_producto"], evento.fecha_negocio, almacen)
            if not self._regla(evento, "L1", "stock en el CD", fx >= l["pendiente"],
                               f"{l['id_producto']}: físico {fx} {'≥' if fx >= l['pendiente'] else '<'} {l['pendiente']}",
                               ids=ids):
                esc = self._escalar(evento, f"ESC-{id_entrega}-L1", f"Despacho de {id_pedido} tramo {tramo}",
                                    f"Faltan {l['pendiente'] - fx} paquetes de {l['id_producto']} en {almacen}",
                                    ["Reprogramar el tramo", "Transferir desde otro CD"], responsable="Planeamiento CD",
                                    ids=ids, regla="L1")
                return self._cerrar(evento, EstadoResultado.ESCALADO, f"No se despacha {id_pedido}: falta {l['id_producto']}.",
                                    codigo="SIN-STOCK", ids=ids, escalamiento=esc)
        if not self._regla(evento, "L1", "stock en el CD", fisico >= cantidad,
                           f"físico {fisico} {'≥' if fisico >= cantidad else '<'} {cantidad} del tramo", ids=ids,
                           detalle={"fisico": fisico}):
            esc = self._escalar(evento, f"ESC-{id_entrega}-L1", f"Despacho de {id_pedido} tramo {tramo}",
                                f"Faltan {cantidad - fisico} paquetes de {producto} en {almacen}",
                                ["Reprogramar el tramo", "Transferir desde otro CD"], responsable="Planeamiento CD",
                                ids=ids, regla="L1")
            return self._cerrar(evento, EstadoResultado.ESCALADO,
                                f"No se despacha el tramo {tramo} de {id_pedido}: faltan {cantidad - fisico} paquetes.",
                                codigo="SIN-STOCK", ids=ids, escalamiento=esc)

        # L2 ventana
        ventana = leer_ventana(cab["ventana_entrega"])
        llegada = datetime.combine(evento.fecha_negocio, HORA_SALIDA_CD) + TRANSITO_RUTA_R03
        fin_servicio = llegada + SERVICIO_DESCARGA
        if ventana is None:
            dentro = True
            texto = f"sin ventana declarada ({cab['ventana_entrega']})"
        else:
            dias, desde, hasta = ventana
            if llegada.time() < desde:  # el camión espera a que abra la ventana
                llegada = datetime.combine(evento.fecha_negocio, desde)
                fin_servicio = llegada + SERVICIO_DESCARGA
            dentro = evento.fecha_negocio.weekday() in dias and desde <= llegada.time() and fin_servicio.time() <= hasta
            texto = (f"{_NOMBRE_DIA[evento.fecha_negocio.weekday()]} {evento.fecha_negocio:%d/%m}: llega {llegada:%H:%M}, "
                     f"termina {fin_servicio:%H:%M} · ventana {cab['ventana_entrega']}")
        if not self._regla(evento, "L2", "ventana de entrega", dentro, texto, ids=ids):
            esc = self._escalar(evento, f"ESC-{id_entrega}-L2", f"Ventana de {id_pedido} tramo {tramo}",
                                "La entrega no cabe en la ventana del cliente", ["Coordinar otra hora", "Mover al siguiente día hábil"],
                                responsable=f"{self.responsable} y {self._ejecutivo(id_pedido)}", ids=ids, regla="L2")
            return self._cerrar(evento, EstadoResultado.ESCALADO, "La entrega cae fuera de la ventana del cliente.",
                                codigo="FUERA-VENTANA", ids=ids, escalamiento=esc)

        # L3 capacidad del camión
        carga = cantidad + sum(l["pendiente"] for l in extras)
        if not self._regla(evento, "L3", "capacidad del camión", carga <= CAPACIDAD_CAMION_PAQ,
                           f"{carga} paq {'≤' if carga <= CAPACIDAD_CAMION_PAQ else '>'} {CAPACIDAD_CAMION_PAQ} del "
                           f"camión de la ruta R-03 (ACT-CAM-01)", ids=ids):
            esc = self._escalar(evento, f"ESC-{id_entrega}-L3", f"Carga de {id_pedido} tramo {tramo}",
                                f"{carga} paquetes superan la capacidad del camión", ["Dividir en dos viajes", "Asignar otro camión"],
                                ids=ids, regla="L3")
            return self._cerrar(evento, EstadoResultado.ESCALADO, "La carga supera la capacidad del camión.",
                                codigo="SOBRECARGA", ids=ids, escalamiento=esc)

        # L5 registrar entrega y salida (L4 decide el estado)
        pod, receptor = d.get("pod"), d.get("receptor")
        con_pod = bool(pod and receptor)
        estado = "Confirmada" if con_pod else "Pendiente de POD"
        entregado_antes = int(self.conn.execute(
            "SELECT COALESCE(SUM(cantidad_entregada), 0) FROM entregas_det WHERE id_pedido = ?", (id_pedido,)).fetchone()[0])
        pendiente = sum(l["cantidad"] for l in lineas) - entregado_antes - cantidad - sum(l["pendiente"] for l in extras)
        observacion = (f"{cantidad} entregados; {pendiente} pendientes de reposición" if pendiente > 0
                       else "Entrega completa" if tramo == 1 else f"Saldo del pedido ({cantidad}) entregado")
        with self.conn:
            self.conn.execute(
                "INSERT INTO entregas_cab (id_entrega, id_pedido, id_direccion_entrega, id_almacen, fecha_despacho, "
                "fecha_entrega, estado_entrega, prueba_entrega, receptor, observacion) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (id_entrega, id_pedido, cab["id_direccion_entrega"], almacen, evento.fecha_negocio.isoformat(),
                 evento.fecha_negocio.isoformat(), estado, pod, receptor, observacion))
            self.conn.execute(
                "INSERT INTO entregas_det (id_entrega, numero_linea, id_pedido, numero_linea_pedido, id_producto, "
                "cantidad_entregada, lote, unidad_medida) VALUES (?, 1, ?, ?, ?, ?, ?, 'CJ')",
                (id_entrega, id_pedido, linea["numero_linea"], producto, cantidad, f"LOT-{producto[-3:]}-10"))
            self.conn.execute(
                "INSERT INTO movimientos_inventario (id_movimiento_inventario, id_producto, id_almacen, fecha_movimiento, "
                "tipo_movimiento, cantidad_entrada, cantidad_salida, id_entrega, numero_linea_entrega, lote, referencia) "
                "VALUES (?, ?, ?, ?, 'Salida entrega', 0, ?, ?, 1, ?, ?)",
                (f"MOV-{id_entrega}", producto, almacen, evento.fecha_negocio.isoformat(), cantidad, id_entrega,
                 f"LOT-{producto[-3:]}-10", f"Salida por {id_entrega}"))
            for k, l in enumerate(extras, 2):
                self.conn.execute(
                    "INSERT INTO entregas_det (id_entrega, numero_linea, id_pedido, numero_linea_pedido, id_producto, "
                    "cantidad_entregada, lote, unidad_medida) VALUES (?, ?, ?, ?, ?, ?, ?, 'CJ')",
                    (id_entrega, k, id_pedido, l["numero_linea"], l["id_producto"], l["pendiente"],
                     f"LOT-{l['id_producto'][-3:]}-10"))
                self.conn.execute(
                    "INSERT INTO movimientos_inventario (id_movimiento_inventario, id_producto, id_almacen, fecha_movimiento, "
                    "tipo_movimiento, cantidad_entrada, cantidad_salida, id_entrega, numero_linea_entrega, lote, referencia) "
                    "VALUES (?, ?, ?, ?, 'Salida entrega', 0, ?, ?, ?, ?, ?)",
                    (f"MOV-{id_entrega}-{k}", l["id_producto"], almacen, evento.fecha_negocio.isoformat(), l["pendiente"],
                     id_entrega, k, f"LOT-{l['id_producto'][-3:]}-10", f"Salida por {id_entrega}"))
            self.conn.execute("UPDATE pedidos_cab SET estado_pedido = ? WHERE id_pedido = ?",
                              ("Entrega parcial" if pendiente > 0 else "Entregado", id_pedido))
        self._log(evento, "registrar entrega", f"{id_entrega} · {cantidad} paq · {estado} · físico CD {fisico - cantidad}",
                  ids={**ids, "id_movimiento": f"MOV-{id_entrega}"})

        hechos = {"cantidad": cantidad, "pendiente": max(pendiente, 0), "llegada": llegada.strftime("%H:%M"),
                  "pod": pod, "fisico_restante": fisico - cantidad}
        if not self._regla(evento, "L4", "prueba de entrega (POD)", con_pod,
                           f"{pod} firmado por {receptor}" if con_pod else "sin POD firmado: la entrega no se puede facturar",
                           ids=ids):
            esc = self._escalar(evento, f"ESC-{id_entrega}-L4", f"POD de {id_entrega}",
                                "Entrega sin prueba de entrega firmada: no pasa a facturación",
                                ["Obtener POD del transportista", "Registrar incidencia con el cliente"], ids=ids, regla="L4")
            return self._cerrar(evento, EstadoResultado.ESCALADO,
                                f"{id_entrega} quedó sin POD; el {self.responsable} debe regularizarla. Finanzas recibe la "
                                f"entrega y verifica el POD por su cuenta (control F1).",
                                codigo="SIN-POD", ids=ids, escalamiento=esc, hechos=hechos,
                                siguientes=[siguiente("factura", evento.fecha_negocio, prioridad=60, id_entrega=id_entrega)])
        mensaje = (f"{id_entrega}: {carga} paquetes entregados a las {llegada:%H:%M} del {evento.fecha_negocio:%d/%m} "
                   f"con {pod}. " + (f"Quedan {pendiente} pendientes." if pendiente > 0 else "Pedido entregado completo.")
                   + " Pasa a facturación.")
        return self._cerrar(evento, EstadoResultado.COMPLETADO, mensaje, codigo="ENTREGA-CONFIRMADA", ids=ids, hechos=hechos,
                            siguientes=[siguiente("factura", evento.fecha_negocio, prioridad=60, id_entrega=id_entrega)])

    def _ejecutivo(self, id_pedido: str) -> str:
        fila = self.conn.execute(
            "SELECT cl.ejecutivo_cuenta FROM pedidos_cab p JOIN direcciones d ON d.id_direccion = p.id_direccion_entrega "
            "JOIN clientes cl ON cl.id_cliente = d.id_cliente WHERE p.id_pedido = ?", (id_pedido,)).fetchone()
        return (fila["ejecutivo_cuenta"] if fila else None) or "Preventista"
