"""Pasos de un recorrido para la interfaz: une cada resultado de agente con lo que dejó en la bitácora.

Lo usan la demo del caso (servidor) y el portal (consulta de pedidos): cada bloque de la bitácora empieza con el
"enrutar" del orquestador, y dentro quedan las reglas V/F del agente, la interpretación de la IA, los avisos de
continuidad del orquestador y el escalamiento.
"""

from __future__ import annotations

from typing import Any

NOMBRES = {"mantenimiento": "Mantenimiento", "cadena_suministro": "Cadena de suministro", "comercial": "Comercial",
           "logistica": "Logística", "finanzas_operativas": "Finanzas operativas", "ceo": "CEO",
           "orquestador": "Orquestador", "erp": "ERP simulado", "humano": "Persona"}


def construir_pasos(pasos_caso: list[Any], entradas: list[Any], desde: int = 1) -> list[dict[str, Any]]:
    bloques: list[list[Any]] = []
    for e in entradas:
        if e.agente == "orquestador" and e.paso == "enrutar":
            bloques.append([])
        elif bloques:
            bloques[-1].append(e)
    pasos = []
    for n, (paso, lista) in enumerate(zip(pasos_caso, bloques), desde):
        r = paso.resultado
        reglas, orq, ia = [], [], None
        for e in lista:
            if e.paso == "resultado":
                continue
            if e.agente == "orquestador":
                orq.append({"regla": e.regla, "texto": e.resultado})
                continue
            if e.paso == "interpretar":
                ia = {"modo": str(e.modo or ""), "herramientas": (e.detalle or {}).get("herramientas", []),
                      "texto": e.resultado, "avisos": (e.detalle or {}).get("avisos", [])}
            ok = None
            texto_r = e.resultado
            if e.resultado.startswith(("V · ", "F · ")):
                ok = e.resultado.startswith("V")
                texto_r = e.resultado[4:]
            reglas.append({"agente": e.agente, "agente_nombre": NOMBRES.get(e.agente, e.agente), "paso": e.paso,
                           "texto": texto_r, "ok": ok, "escalado_a": e.escalado_a})
        esc = None
        if r.escalamiento is not None:
            esc = {"id": r.escalamiento.id_escalamiento, "responsable": r.escalamiento.responsable,
                   "causa": r.escalamiento.causa, "opciones": r.escalamiento.opciones,
                   "recomendada": (r.escalamiento.datos or {}).get("recomendada")}
        pasos.append({"n": n, "fecha": paso.evento.fecha_negocio.isoformat(), "agente": r.agente,
                      "agente_nombre": NOMBRES.get(r.agente, r.agente), "tipo": paso.evento.tipo, "origen": paso.origen,
                      "estado": str(r.estado), "codigo": r.codigo or paso.evento.tipo.upper().replace("_", "-"),
                      "mensaje": r.mensaje, "reglas": reglas, "orquestador": orq, "escalamiento": esc,
                      "interpretacion": ia})
    return pasos
