"""Base común de los agentes de proceso del examen final (mantenimiento, cadena, logística, finanzas, CEO).

Cada agente:
- recibe un `Evento` del orquestador y lee la base del ERP/CRM simulado (SQLite, datos sintéticos);
- aplica reglas de negocio con identificador (M1, S1, L1, F1, K1...), que **deciden**;
- registra cada paso en la bitácora (regla, IDs, cifras) y escala a una persona cuando la regla lo exige;
- devuelve un `ResultadoAgente` con `detalle["siguientes"]`: los eventos que propone al orquestador para
  continuar el caso. El orquestador decide si los despacha (tabla `CONTINUIDAD`).

Opcionalmente, un LLM redacta la explicación final (`redactor`); si no hay LLM se usa una plantilla.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import date
from typing import Any, Callable

from sie.agentes.base import Escalamiento, EstadoResultado, Evento, ResultadoAgente
from sie.bitacora import Bitacora, EntradaBitacora
from sie.supuestos import PLAZO_ESCALAMIENTO


def siguiente(tipo: str, fecha: date, prioridad: int = 50, **datos: Any) -> dict[str, Any]:
    """Evento propuesto al orquestador. `prioridad` ordena eventos del mismo día (menor primero)."""
    return {"tipo": tipo, "fecha": fecha.isoformat(), "prioridad": prioridad, "datos": datos}


class AgenteProceso:
    nombre: str = ""
    tipos_evento: frozenset[str] = frozenset()
    #: Responsable humano por defecto de las excepciones del proceso.
    responsable: str = ""

    def __init__(self, conn: sqlite3.Connection, bitacora: Bitacora, modo: str = "reglas",
                 redactor: Callable[[str, dict[str, Any]], str | None] | None = None) -> None:
        self.conn = conn
        self.bitacora = bitacora
        self.modo = modo
        self.redactor = redactor

    # ----------------------------------------------------------------------- contrato con el orquestador

    def manejar(self, evento: Evento) -> ResultadoAgente:
        metodo = getattr(self, f"_{evento.tipo}", None)
        if metodo is None:
            raise ValueError(f"El agente {self.nombre} no atiende eventos {evento.tipo!r}")
        return metodo(evento)

    # ----------------------------------------------------------------------- utilidades

    def _log(self, evento: Evento, paso: str, resultado: str, **campos: Any) -> None:
        campos.setdefault("modo", self.modo)
        self.bitacora.registrar(EntradaBitacora(agente=self.nombre, paso=paso, resultado=resultado,
                                                fecha_negocio=evento.fecha_negocio, run_id=evento.run_id, **campos))

    def _regla(self, evento: Evento, regla: str, nombre: str, cumple: bool, texto: str, **campos: Any) -> bool:
        """Registra la evaluación de una regla como V/F (mismo formato que C1–C5 del ERP)."""
        self._log(evento, f"{regla} {nombre}", f"{'V' if cumple else 'F'} · {texto}", regla=regla, **campos)
        return cumple

    def _escalar(self, evento: Evento, id_escalamiento: str, objeto: str, causa: str, opciones: list[str],
                 responsable: str | None = None, ids: dict | None = None, datos: dict | None = None,
                 regla: str | None = None) -> Escalamiento:
        responsable = responsable or self.responsable
        esc = Escalamiento(id_escalamiento=id_escalamiento, objeto=objeto, causa=causa, responsable=responsable,
                           fecha_limite=evento.fecha_negocio + PLAZO_ESCALAMIENTO, opciones=opciones,
                           datos=datos or {})
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO escalamientos (id_escalamiento, run_id, id_solicitud, intento, objeto, causa, "
                "responsable, fecha_limite, estado, opciones_json, datos_json) "
                "VALUES (?, ?, NULL, NULL, ?, ?, ?, ?, 'Pendiente', ?, ?)",
                (esc.id_escalamiento, evento.run_id, objeto, causa, responsable, esc.fecha_limite.isoformat(),
                 json.dumps(opciones, ensure_ascii=False), json.dumps(esc.datos, ensure_ascii=False, default=str)))
        self._log(evento, "escalar", f"{esc.id_escalamiento} · {objeto}", ids=ids or {}, escalado_a=responsable,
                  motivo=causa, fecha_limite=esc.fecha_limite, regla=regla)
        return esc

    def _resolver_escalamiento(self, evento: Evento, id_escalamiento: str, respuesta: str, evidencia: str) -> None:
        with self.conn:
            self.conn.execute(
                "UPDATE escalamientos SET estado = 'Resuelto', respuesta_humana = ?, fecha_respuesta = ?, "
                "evidencia = ? WHERE id_escalamiento = ?",
                (respuesta, evento.fecha_negocio.isoformat(), evidencia, id_escalamiento))

    def _explicar(self, plantilla: str, hechos: dict[str, Any]) -> str:
        """Explicación final: el LLM redacta si está activo; si falla o no hay LLM, queda la plantilla."""
        if self.redactor is not None:
            try:
                texto = self.redactor(plantilla, hechos)
            except Exception as exc:  # noqa: BLE001 - el LLM nunca rompe el flujo (ADR-001)
                self._log_aviso = f"LLM no disponible ({type(exc).__name__}); se usó la plantilla"
                texto = None
            if texto:
                return texto
        return plantilla

    def _cerrar(self, evento: Evento, estado: EstadoResultado, mensaje: str, codigo: str | None = None,
                ids: dict | None = None, escalamiento: Escalamiento | None = None,
                siguientes: list[dict] | None = None, hechos: dict | None = None) -> ResultadoAgente:
        ids = {k: v for k, v in (ids or {}).items() if v not in (None, "")}
        plantilla = mensaje
        mensaje = self._explicar(mensaje, {**(hechos or {}), **ids, "estado": str(estado), "codigo": codigo})
        if self.redactor is not None:
            aviso = getattr(self.redactor, "ultimo_aviso", None) or getattr(self, "_log_aviso", None)
            self._log(evento, "redactar con IA",
                      "explicación redactada por el LLM; cifras verificadas contra los hechos" if mensaje != plantilla
                      else f"se usó la plantilla de reglas ({aviso or 'sin cambios'})", regla="ADR-001")
        self._log(evento, "resultado", f"{estado} · {codigo or 'sin código'}", codigo=codigo, ids=ids,
                  detalle={"siguientes": [s["tipo"] for s in siguientes or []], "hechos": hechos or {}})
        return ResultadoAgente(agente=self.nombre, estado=estado, mensaje=mensaje, codigo=codigo, ids=ids,
                               escalamiento=escalamiento, run_id=evento.run_id,
                               detalle={"siguientes": siguientes or [], "hechos": hechos or {}})
