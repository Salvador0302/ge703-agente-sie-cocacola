"""Orquestador del Agente SIE: enruta cada evento al agente de su proceso.

Regla simple y auditable: el tipo de evento decide el agente (`RUTAS`). Si el agente de ese tipo
todavía no está implementado, el evento se registra en la bitácora como "no implementado aún" y no
se pierde. Agregar un agente en un incremento posterior es implementar `sie.agentes.base.Agente` y
llamar a `registrar()`; las rutas ya están previstas aquí.
"""

from __future__ import annotations

import heapq
from dataclasses import dataclass, field
from datetime import date
from typing import Any, Callable

from sie.agentes.base import Agente, EstadoResultado, Evento, ResultadoAgente
from sie.bitacora import Bitacora, EntradaBitacora


@dataclass(frozen=True)
class AgentePrevisto:
    nombre: str
    proceso: str
    incremento: str
    nota: str = ""


#: Agentes del proyecto en el orden en que se implementan (plan PC3, §1).
AGENTES_PREVISTOS: tuple[AgentePrevisto, ...] = (
    AgentePrevisto("comercial", "Solicitud de pedido del canal tradicional (contrato I8)", "PC3"),
    AgentePrevisto("cadena_suministro", "Abastecimiento, reposición e inventario", "Examen final"),
    AgentePrevisto("logistica", "Almacén, transporte y entrega", "Examen final"),
    AgentePrevisto("finanzas_operativas", "Factura, cuentas por cobrar y conciliación", "Examen final"),
    AgentePrevisto("ceo", "Indicadores integrados y decisión gerencial", "Examen final",
                   "Previsto en la arquitectura del proyecto; recomienda, no decide"),
    AgentePrevisto("mantenimiento", "Órdenes de trabajo e impacto en la capacidad", "Examen final"),
)

#: Tipo de evento → agente responsable.
RUTAS: dict[str, str] = {
    "pedido": "comercial",
    "decision_humana": "comercial",
    "abastecimiento": "cadena_suministro",
    "reposicion": "cadena_suministro",
    "inventario": "cadena_suministro",
    "entrega": "logistica",
    "transporte": "logistica",
    "factura": "finanzas_operativas",
    "cobro": "finanzas_operativas",
    "pago_proveedor": "finanzas_operativas",
    "conciliacion": "finanzas_operativas",
    "indicadores": "ceo",
    "decision_gerencial": "ceo",
    "orden_trabajo": "mantenimiento",
    "recepcion": "cadena_suministro",
    # Consulta de un pedido del portal (cliente en la tienda): cada agente aporta su parte de la respuesta.
    "revision_capacidad": "mantenimiento",
    "revision_abastecimiento": "cadena_suministro",
    "plan_despacho": "logistica",
    "revision_credito": "finanzas_operativas",
    "respuesta_cliente": "ceo",
}


@dataclass(frozen=True)
class ReglaContinuidad:
    regla: str
    origen: str
    tipo: str
    descripcion: str


#: Qué eventos puede proponer cada agente y con qué regla los despacha el orquestador. Un evento propuesto que no
#: esté aquí se registra como rechazado: ningún agente puede activar a otro fuera del flujo aprobado.
CONTINUIDAD: tuple[ReglaContinuidad, ...] = (
    ReglaContinuidad("O1", "mantenimiento", "reposicion",
                     "Una parada que quita capacidad pasa a cadena de suministro para reprogramar la reposición"),
    ReglaContinuidad("O2", "comercial", "entrega",
                     "El pedido creado por el ERP se programa en logística, un despacho por cada tramo de la promesa"),
    ReglaContinuidad("O3", "logistica", "factura",
                     "Toda entrega registrada pasa a finanzas, que factura solo si tiene POD (control F1)"),
    ReglaContinuidad("O4", "finanzas_operativas", "indicadores",
                     "El pedido cobrado completo cierra el caso y pasa al agente CEO"),
    ReglaContinuidad("O5", "*", "decision_humana",
                     "Si un agente espera a una persona, el caso se pausa hasta que esa persona decide"),
    # Pedido del portal: los seis agentes revisan el pedido antes de responder al cliente.
    ReglaContinuidad("O6", "comercial", "revision_capacidad",
                     "Pedido del portal: comercial pide a mantenimiento revisar paradas que afecten a los productos"),
    ReglaContinuidad("O7", "mantenimiento", "revision_abastecimiento",
                     "Mantenimiento pasa su diagnóstico a cadena de suministro, que revisa stock y reposiciones"),
    ReglaContinuidad("O8", "cadena_suministro", "plan_despacho",
                     "Cadena de suministro confirma de dónde sale cada paquete; logística planifica el despacho"),
    ReglaContinuidad("O9", "logistica", "revision_credito",
                     "Logística pasa el plan de entregas a finanzas, que revisa crédito, facturas y vencimientos"),
    ReglaContinuidad("O10", "finanzas_operativas", "respuesta_cliente",
                     "Finanzas pasa su revisión al CEO, que consolida a las seis áreas y responde al cliente"),
    ReglaContinuidad("O11", "comercial", "respuesta_cliente",
                     "La decisión del cliente sobre una propuesta vuelve al CEO para la respuesta final"),
)


def regla_continuidad(origen: str, tipo: str) -> ReglaContinuidad | None:
    return next((r for r in CONTINUIDAD if r.origen in (origen, "*") and r.tipo == tipo), None)


@dataclass
class PasoCaso:
    evento: Evento
    resultado: ResultadoAgente
    origen: str  # "externo", "orquestador:O2", "decision"


@dataclass
class ResultadoCaso:
    run_id: str
    pasos: list[PasoCaso] = field(default_factory=list)
    pendientes: list[ResultadoAgente] = field(default_factory=list)


class TipoEventoDesconocido(ValueError):
    pass


class Orquestador:
    def __init__(self, bitacora: Bitacora, agentes: list[Agente] | None = None) -> None:
        self.bitacora = bitacora
        self._agentes: dict[str, Agente] = {}
        for agente in agentes or []:
            self.registrar(agente)

    def registrar(self, agente: Agente) -> None:
        previstos = {a.nombre for a in AGENTES_PREVISTOS}
        if agente.nombre not in previstos:
            raise ValueError(f"Agente {agente.nombre!r} no está previsto en AGENTES_PREVISTOS.")
        for tipo in agente.tipos_evento:
            if RUTAS.get(tipo) != agente.nombre:
                raise ValueError(f"El tipo de evento {tipo!r} no está enrutado al agente {agente.nombre!r}.")
        self._agentes[agente.nombre] = agente

    def agente_para(self, tipo: str) -> str:
        if tipo not in RUTAS:
            raise TipoEventoDesconocido(
                f"Tipo de evento desconocido: {tipo!r}. Tipos válidos: {', '.join(sorted(RUTAS))}."
            )
        return RUTAS[tipo]

    def despachar(self, evento: Evento) -> ResultadoAgente:
        nombre = self.agente_para(evento.tipo)
        self.bitacora.registrar(EntradaBitacora(
            agente="orquestador", paso="enrutar", resultado=f"{evento.tipo} → {nombre}",
            fecha_negocio=evento.fecha_negocio, run_id=evento.run_id,
            entrada={"tipo": evento.tipo, "origen": evento.origen, "id_evento": evento.id_evento},
        ))
        agente = self._agentes.get(nombre)
        if agente is None:
            previsto = next(a for a in AGENTES_PREVISTOS if a.nombre == nombre)
            mensaje = f"El agente {nombre!r} ({previsto.proceso}) no está implementado aún: {previsto.incremento}."
            self.bitacora.registrar(EntradaBitacora(
                agente="orquestador", paso="no implementado", resultado=mensaje,
                fecha_negocio=evento.fecha_negocio, run_id=evento.run_id,
                codigo=str(EstadoResultado.NO_IMPLEMENTADO), entrada={"tipo": evento.tipo},
            ))
            return ResultadoAgente(agente=nombre, estado=EstadoResultado.NO_IMPLEMENTADO,
                                   mensaje=mensaje, run_id=evento.run_id)
        resultado = agente.manejar(evento)
        resultado.run_id = resultado.run_id or evento.run_id
        return resultado

    # ----------------------------------------------------------------------- recorrido integrado

    def recorrer(self, externos: list[Evento], decisor: Callable[[ResultadoAgente], Evento | None] | None = None,
                 antes_de: Callable[[date], None] | None = None,
                 complementos: dict[str, dict[str, Any]] | None = None,
                 al_resultado: Callable[[ResultadoAgente], list[Evento]] | None = None,
                 programar_entregas: bool = True) -> ResultadoCaso:
        """Ejecuta un caso completo: eventos externos + los que proponen los agentes, en orden de fecha de negocio.

        - `externos`: eventos que llegan de fuera (una OT que empieza, una llamada, un lote que llega, un abono).
        - Cada resultado puede proponer `detalle["siguientes"]`; el orquestador los despacha solo si hay una regla de
          `CONTINUIDAD` para ese agente y tipo, y lo deja en la bitácora (paso "continuidad").
        - O2: cuando el ERP crea un pedido, el orquestador programa una entrega por tramo de la promesa.
        - O5: si un agente queda en `ESPERA_HUMANO`, se pide la decisión a `decisor`; si no hay decisión, el caso
          queda pendiente con ese escalamiento.
        - `antes_de(fecha)`: se llama antes de cada evento (por ejemplo, para cargar las transacciones de fondo del día).
        - `complementos`: datos que llegan de fuera para un evento generado, por clave "PED-002#1" (p. ej., la prueba
          de entrega que firma el cliente en la ruta). En la simulación los aporta el guion del caso. Acepta comodines
          "*#1" (tramo 1 de cualquier pedido) y "*".
        - `al_resultado(r)`: eventos externos que provoca un resultado (p. ej., el banco simulado paga una factura
          emitida en su vencimiento). Se usa en el caso libre.
        - `programar_entregas=False`: no aplica O2 (pedido del portal: se responde al cliente sin ejecutar aún las
          entregas, que ocurren en su fecha).
        """
        run_id = externos[0].run_id if externos else ""
        caso = ResultadoCaso(run_id=run_id)
        cola: list[tuple[str, int, int, Evento, str]] = []
        n = 0

        def poner(ev: Evento, prioridad: int, origen: str) -> None:
            nonlocal n
            ev.run_id = run_id
            heapq.heappush(cola, (ev.fecha_negocio.isoformat(), prioridad, n, ev, origen))
            n += 1

        for ev in externos:
            poner(ev, int(ev.datos.pop("_prioridad", 30)), "externo")
        while cola:
            _, _, _, ev, origen = heapq.heappop(cola)
            if antes_de is not None:
                antes_de(ev.fecha_negocio)
            r = self.despachar(ev)
            caso.pasos.append(PasoCaso(ev, r, origen))
            for prop in (r.detalle or {}).get("siguientes", []) or []:
                regla = regla_continuidad(r.agente, prop["tipo"])
                destino = RUTAS.get(prop["tipo"], "?")
                if regla is None:
                    self._log_continuidad(ev, f"rechazada: {r.agente} no puede activar {prop['tipo']}", None, run_id)
                    continue
                self._log_continuidad(ev, f"{r.agente} → {destino} · {prop['tipo']} el {prop['fecha']}", regla, run_id)
                poner(Evento(tipo=prop["tipo"], fecha_negocio=date.fromisoformat(prop["fecha"]), datos=dict(prop["datos"]),
                             origen=f"orquestador:{regla.regla}"), int(prop.get("prioridad", 50)), f"orquestador:{regla.regla}")
            if programar_entregas and r.agente == "comercial" and r.codigo in ("OK-ACEPTADO", "OK-PROMESA-ALT") \
                    and r.ids.get("id_pedido"):
                regla = regla_continuidad("comercial", "entrega")
                for tramo in self._tramos_del_pedido(r):
                    self._log_continuidad(ev, f"comercial → logistica · entrega de {r.ids['id_pedido']} tramo "
                                              f"{tramo['tramo']} ({tramo['cantidad']} paq) el {tramo['fecha']}", regla, run_id)
                    poner(Evento(tipo="entrega", fecha_negocio=date.fromisoformat(tramo["fecha"]), origen="orquestador:O2",
                                 datos={"id_pedido": r.ids["id_pedido"], **tramo,
                                        **self._complemento(complementos, r.ids["id_pedido"], tramo["tramo"])}),
                         40, "orquestador:O2")
            if al_resultado is not None:
                for nuevo in al_resultado(r) or []:
                    poner(nuevo, int(nuevo.datos.pop("_prioridad", 30)), "externo")
            if r.estado == EstadoResultado.ESPERA_HUMANO and r.escalamiento is not None:
                decision = decisor(r) if decisor is not None else None
                regla = regla_continuidad("*", "decision_humana")
                if decision is None:
                    self._log_continuidad(ev, f"pausa: {r.escalamiento.id_escalamiento} espera a {r.escalamiento.responsable}",
                                          regla, run_id)
                    caso.pendientes.append(r)
                    continue
                self._log_continuidad(ev, f"reanuda con la decisión de {r.escalamiento.responsable} "
                                          f"({r.escalamiento.id_escalamiento})", regla, run_id)
                poner(decision, 5, "decision")
        return caso

    @staticmethod
    def _complemento(complementos: dict | None, id_pedido: str, tramo: int) -> dict:
        c = complementos or {}
        return c.get(f"{id_pedido}#{tramo}") or c.get(f"*#{tramo}") or c.get("*") or {}

    def _log_continuidad(self, ev: Evento, texto: str, regla: ReglaContinuidad | None, run_id: str) -> None:
        self.bitacora.registrar(EntradaBitacora(
            agente="orquestador", paso="continuidad", resultado=texto, fecha_negocio=ev.fecha_negocio, run_id=run_id,
            regla=regla.regla if regla else None, detalle={"descripcion": regla.descripcion} if regla else {}))

    def _tramos_del_pedido(self, r: ResultadoAgente) -> list[dict[str, Any]]:
        """Tramos de entrega del pedido: los de la promesa aceptada (EV-05) o uno solo en la fecha prometida."""
        comercial = self._agentes.get("comercial")
        conn = getattr(getattr(comercial, "crm", None), "conn", None)
        if conn is None:
            return []
        id_pedido = r.ids["id_pedido"]
        tramos = conn.execute(
            "SELECT t.cantidad, t.fecha FROM promesa_tramos t JOIN solicitudes_pedido s "
            "ON s.id_solicitud = t.id_solicitud AND s.intento = t.intento WHERE s.id_pedido = ? ORDER BY t.numero_tramo",
            (id_pedido,)).fetchall()
        if tramos:
            return [{"tramo": i, "cantidad": int(t["cantidad"]), "fecha": t["fecha"]} for i, t in enumerate(tramos, 1)]
        fila = conn.execute("SELECT p.fecha_prometida, SUM(d.cantidad) AS cantidad FROM pedidos_cab p JOIN pedidos_det d "
                            "ON d.id_pedido = p.id_pedido WHERE p.id_pedido = ?", (id_pedido,)).fetchone()
        if fila and fila["fecha_prometida"]:
            return [{"tramo": 1, "cantidad": int(fila["cantidad"]), "fecha": fila["fecha_prometida"]}]
        return []

    def estado(self) -> list[dict[str, str]]:
        """Lista de agentes previstos con su estado (para `python -m sie agentes`)."""
        filas = []
        for a in AGENTES_PREVISTOS:
            tipos = sorted(t for t, n in RUTAS.items() if n == a.nombre)
            filas.append({
                "agente": a.nombre,
                "proceso": a.proceso,
                "incremento": a.incremento,
                "estado": "implementado" if a.nombre in self._agentes else "no implementado aún",
                "eventos": ", ".join(tipos),
                "nota": a.nota,
            })
        return filas
