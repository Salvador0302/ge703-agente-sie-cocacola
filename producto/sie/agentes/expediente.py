"""Expediente de un pedido del portal (O6–O11).

Cuando un cliente confirma su carrito en la tienda, el orquestador hace pasar el pedido por los seis agentes. Cada
agente lee el expediente, agrega su parte (comercial, mantenimiento, abastecimiento, despacho, crédito) y lo propone
al siguiente; el agente CEO lo consolida y redacta la respuesta al cliente. El expediente solo lleva IDs, cantidades,
fechas e importes (nada de datos personales).
"""

from __future__ import annotations

from datetime import date
from typing import Any

_DIAS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")

#: Códigos del ERP que significan "pedido creado".
OK_PEDIDO = ("OK-ACEPTADO", "OK-PROMESA-ALT")


def a_fecha(valor: Any) -> date | None:
    if valor in (None, ""):
        return None
    if isinstance(valor, date):
        return valor
    return date.fromisoformat(str(valor)[:10])


def fecha_larga(valor: Any) -> str:
    f = a_fecha(valor)
    return f"{_DIAS[f.weekday()]} {f:%d/%m/%Y}" if f else "fecha por confirmar"


def expediente(evento) -> dict[str, Any]:
    return dict(evento.datos.get("expediente") or {})


def siguiente_portal(tipo: str, fecha: date, exp: dict[str, Any]) -> dict[str, Any]:
    from sie.agentes.proceso import siguiente

    return siguiente(tipo, fecha, prioridad=10, flujo="portal", expediente=exp)


def tramos(exp: dict[str, Any]) -> list[dict[str, Any]]:
    """Entregas del pedido según lo último que se sabe: plan de logística o promesa del comercial."""
    desp = (exp.get("despacho") or {}).get("tramos")
    if desp:
        return desp
    return list((exp.get("comercial") or {}).get("tramos") or [])


def ids_base(exp: dict[str, Any]) -> dict[str, Any]:
    com = exp.get("comercial") or {}
    return {k: v for k, v in {"id_cliente": exp.get("id_cliente"), "id_cotizacion": exp.get("id_cotizacion"),
                              "id_solicitud": com.get("id_solicitud"), "id_pedido": com.get("id_pedido")}.items() if v}
