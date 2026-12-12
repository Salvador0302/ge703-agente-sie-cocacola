"""Redacción con IA generativa para los agentes de proceso (mantenimiento, cadena, logística, finanzas y CEO).

Mismo principio que el agente comercial (ADR-001): las reglas ya decidieron; el LLM solo reescribe la explicación
para la persona que la lee. Toda cifra que redacte debe estar en los hechos o en la plantilla; si no, se descarta
y queda la plantilla. Un fallo de la API nunca detiene el caso.
"""

from __future__ import annotations

import json
from typing import Any

from sie.llm.cliente import ErrorLLM
from sie.llm.verificacion import cifras_no_respaldadas

SISTEMA = (
    "Eres el redactor de un agente de una empresa embotelladora (Coca-Cola en Perú, canal tradicional). Recibes la "
    "explicación que generaron las reglas del negocio y los hechos en JSON. Reescríbela en español claro para un "
    "supervisor: máximo 3 oraciones, sin inventar datos, cifras ni nombres que no estén en el texto o en los hechos, "
    "sin cambiar la decisión y diciendo qué debe hacer la persona responsable si corresponde. Devuelve solo el texto."
)


class RedactorProceso:
    def __init__(self, cliente: Any) -> None:
        self.cliente = cliente
        self.ultimo_aviso: str | None = None

    def __call__(self, plantilla: str, hechos: dict[str, Any]) -> str | None:
        self.ultimo_aviso = None
        usuario = json.dumps({"explicacion_reglas": plantilla, "hechos": hechos}, ensure_ascii=False, default=str)
        try:
            texto = self.cliente.redactar(SISTEMA, usuario)
        except ErrorLLM as e:
            self.ultimo_aviso = f"Redacción con plantilla: {e}"
            return None
        sueltas = cifras_no_respaldadas(texto, {"plantilla": plantilla, **hechos})
        if sueltas:
            self.ultimo_aviso = f"Redacción del LLM descartada: cifras no respaldadas {sorted(sueltas)}"
            return None
        return texto
