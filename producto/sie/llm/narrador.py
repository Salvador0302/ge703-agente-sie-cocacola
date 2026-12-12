"""IA generativa en la app web: narra el caso y responde preguntas, sin decidir nada.

- `narrar(pasos)`: una sola llamada al LLM redacta, para cada paso, una explicación breve para la persona que lo
  revisa. Se verifica cada texto: si trae una cifra que no está en los hechos de su paso, se descarta y queda la
  explicación de las reglas (ADR-001). Una sola llamada cuida la cuota gratuita de Gemini.
- `responder(pregunta, contexto)`: el «copiloto» responde preguntas sobre el caso solo con los hechos del run.
"""

from __future__ import annotations

import json
import re
from typing import Any

from sie.llm.verificacion import cifras_no_respaldadas

SISTEMA_NARRAR = (
    "Eres el narrador de un sistema de agentes de una embotelladora de Coca-Cola en Perú (canal tradicional). "
    "Recibes los pasos de un caso en JSON (agente, reglas evaluadas, resultado). Para CADA paso escribe 2 oraciones "
    "en español claro para un gerente: qué decidió el agente, por qué (cita la regla) y qué pasa después o quién debe "
    "decidir. No inventes cifras, fechas ni IDs: usa solo los que aparecen en ese paso. Responde SOLO un JSON con la "
    'forma {"pasos": [{"n": 1, "texto": "..."}, ...]}.'
)

SISTEMA_COPILOTO = (
    "Eres el copiloto del Agente SIE (seis agentes y un orquestador de Coca-Cola / Arca Continental Lindley). Respondes "
    "preguntas de un profesor o de un gerente sobre el caso que se acaba de ejecutar. Usa solo los hechos del JSON del "
    "caso; si algo no está, dilo. Recuerda: las reglas deciden, la IA interpreta y redacta, y las personas aprueban. "
    "Responde en español, en 3 a 5 oraciones, con IDs y cifras exactas del caso."
)


def _json_de(texto: str) -> Any:
    m = re.search(r"\{.*\}", texto, re.S)
    return json.loads(m.group(0) if m else texto)


def narrar(cliente: Any, pasos: list[dict[str, Any]]) -> tuple[dict[int, str], str]:
    """Devuelve ({n: texto verificado}, aviso). Nunca lanza: si falla, el caso sigue con las explicaciones de reglas."""
    compactos = [{"n": p["n"], "fecha": p["fecha"], "agente": p["agente_nombre"], "evento": p["tipo"],
                  "reglas": [f"{r['paso']}: {r['texto']}" for r in p["reglas"]][:8], "resultado": p["codigo"],
                  "explicacion_reglas": p["mensaje"]} for p in pasos]
    try:
        texto = cliente.redactar(SISTEMA_NARRAR, json.dumps({"pasos": compactos}, ensure_ascii=False))
        datos = _json_de(texto)
    except Exception as e:  # noqa: BLE001 - la IA nunca detiene el caso
        return {}, f"La IA no respondió ({type(e).__name__}: {str(e)[:120]}); se muestran las explicaciones de las reglas."
    salida, descartados = {}, 0
    por_n = {p["n"]: p for p in pasos}
    for item in datos.get("pasos", []):
        n = int(item.get("n", 0))
        t = str(item.get("texto", "")).strip()
        if n not in por_n or not t:
            continue
        hechos = {"mensaje": por_n[n]["mensaje"], "reglas": " ".join(r["texto"] for r in por_n[n]["reglas"]),
                  "fecha": por_n[n]["fecha"]}
        if cifras_no_respaldadas(t, hechos):
            descartados += 1
            continue
        salida[n] = t
    aviso = f"{len(salida)} explicaciones redactadas por la IA y verificadas"
    if descartados:
        aviso += f"; {descartados} descartadas por traer cifras no respaldadas"
    return salida, aviso


def responder(cliente: Any, pregunta: str, contexto: dict[str, Any]) -> str:
    return cliente.redactar(SISTEMA_COPILOTO, json.dumps({"caso": contexto, "pregunta": pregunta}, ensure_ascii=False,
                                                         default=str))
