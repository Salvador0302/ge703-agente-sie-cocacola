"""App web del Agente SIE: `python -m sie web` abre http://127.0.0.1:8765 en el navegador.

Servidor local con la biblioteca estándar (sin instalar nada). La interfaz (`static/index.html`) llama a:
- GET  /api/estado      → versión, modo (llm o reglas), proveedor y modelo de IA, agentes.
- POST /api/caso        → ejecuta el caso integrado {variante, texto} y devuelve pasos, reglas, IA, KPIs y verificación.
- POST /api/decision    → la persona registra la decisión gerencial {opcion: A|B|C}.
- POST /api/preguntar   → copiloto con IA: responde preguntas sobre el caso ejecutado.
"""

from __future__ import annotations

import json
import threading
import traceback
import webbrowser
from datetime import date
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from sie import __version__
from sie import caso as C
from sie.agentes.base import Evento
from sie.bitacora import BitacoraMemoria
from sie.config import cargar
from sie.db.conexion import conectar
from sie.db import seed
from sie.sistema import construir_sistema

ESTATICO = Path(__file__).parent / "static"
NOMBRES = {"mantenimiento": "Mantenimiento", "cadena_suministro": "Cadena de suministro", "comercial": "Comercial",
           "logistica": "Logística", "finanzas_operativas": "Finanzas operativas", "ceo": "CEO",
           "orquestador": "Orquestador", "erp": "ERP simulado", "humano": "Persona"}
_ESTADO: dict[str, Any] = {}
_CANDADO = threading.Lock()


def _json(o: Any) -> Any:
    if isinstance(o, Decimal):
        return float(o)
    if isinstance(o, date):
        return o.isoformat()
    return str(o)


def _cliente_llm(sistema) -> Any:
    return getattr(getattr(sistema.agente, "interprete", None), "cliente", None)


def ejecutar_caso(variante: str, texto: str | None) -> dict[str, Any]:
    cfg = cargar()
    conn = conectar(":memory:")
    conn.close()
    import sqlite3

    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    seed.crear_base(conn, C.CORTE)
    bit = BitacoraMemoria()
    sistema = construir_sistema(cfg, conn, bitacora=bit)
    for a in (sistema.agentes or {}).values():  # la IA narra todo en una sola llamada (cuida la cuota gratuita)
        if hasattr(a, "redactor") and a is not sistema.agente:
            a.redactor = None
    g_texto = texto
    resultado = None
    if g_texto:
        original = C.guion

        def guion_con_texto(*a, **k):
            g = original(*a, **k)
            for ev in g.externos:
                if ev.tipo == "pedido":
                    ev.datos["texto"] = g_texto
            return g

        C.guion = guion_con_texto
        try:
            resultado = C.ejecutar(sistema, variante)
        finally:
            C.guion = original
    else:
        resultado = C.ejecutar(sistema, variante)
    filas = C.verificar(sistema, resultado, variante)
    entradas = bit.leer(run_id=resultado.run_id)

    bloques: list[list[Any]] = []
    for e in entradas:
        if e.agente == "orquestador" and e.paso == "enrutar":
            bloques.append([])
        elif bloques:
            bloques[-1].append(e)
    pasos = []
    for n, (paso, lista) in enumerate(zip(resultado.pasos, bloques), 1):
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
                      "estado": str(r.estado), "codigo": r.codigo or "", "mensaje": r.mensaje, "reglas": reglas,
                      "orquestador": orq, "escalamiento": esc, "interpretacion": ia})

    cliente = _cliente_llm(sistema) if cfg.modo == "llm" else None
    aviso_ia = "Modo reglas: no hay API key en el archivo .env, así que la IA no participa."
    if cliente is not None:
        from sie.llm.narrador import narrar

        textos, aviso_ia = narrar(cliente, pasos)
        for p in pasos:
            p["ia"] = textos.get(p["n"])
    kpis = sistema.agentes["ceo"].calcular(C.ID_PEDIDO) if conn.execute(
        "SELECT 1 FROM facturas_cab WHERE id_pedido = ?", (C.ID_PEDIDO,)).fetchone() else None
    datos = {
        "run_id": resultado.run_id, "variante": variante, "modo": cfg.modo, "proveedor": cfg.proveedor,
        "modelo": cfg.modelo, "aviso_ia": aviso_ia, "pasos": pasos, "kpis": kpis,
        "verificacion": [{"paso": f.paso, "agente": NOMBRES.get(f.agente, f.agente), "nombre": f.nombre,
                          "esperado": f.esperado, "observado": f.observado, "fuente": f.fuente, "ok": f.conforme}
                         for f in filas],
        "pendientes": [p.escalamiento.id_escalamiento for p in resultado.pendientes if p.escalamiento],
    }
    with _CANDADO:
        _ESTADO.update(sistema=sistema, resultado=resultado, datos=datos, cliente=cliente)
    return datos


def registrar_decision(opcion: str) -> dict[str, Any]:
    with _CANDADO:
        sistema, res = _ESTADO.get("sistema"), _ESTADO.get("resultado")
        if sistema is None or not res.pendientes:
            return {"ok": False, "mensaje": "No hay una decisión pendiente: ejecute el caso normal primero."}
        esc = res.pendientes[-1].escalamiento.id_escalamiento
        r = sistema.orquestador.despachar(Evento(
            tipo="decision_gerencial", fecha_negocio=date(2026, 10, 28), run_id=res.run_id, origen="persona",
            datos={"id_escalamiento": esc, "opcion": opcion, "registrada_por": "Gerente de Operaciones (en la app)",
                   "evidencia": "Decisión registrada en la app web del Agente SIE"}))
        res.pendientes.clear()
        return {"ok": True, "codigo": r.codigo, "mensaje": r.mensaje}


def preguntar(pregunta: str) -> dict[str, Any]:
    cliente, datos = _ESTADO.get("cliente"), _ESTADO.get("datos")
    if datos is None:
        return {"respuesta": "Primero ejecute el caso."}
    if cliente is None:
        return {"respuesta": "El copiloto necesita la API key de Gemini en el archivo .env (modo llm)."}
    from sie.llm.narrador import responder

    contexto = {k: datos[k] for k in ("variante", "kpis", "pendientes")} | {
        "pasos": [{k: p[k] for k in ("n", "fecha", "agente_nombre", "codigo", "mensaje")} | {
            "reglas": [r["paso"] + ": " + r["texto"] for r in p["reglas"]]} for p in datos["pasos"]]}
    try:
        return {"respuesta": responder(cliente, pregunta, contexto)}
    except Exception as e:  # noqa: BLE001
        return {"respuesta": f"La IA no respondió ({type(e).__name__}): {str(e)[:160]}"}


class Manejador(BaseHTTPRequestHandler):
    def log_message(self, *a):  # silencioso
        pass

    def _enviar(self, codigo: int, cuerpo: bytes, tipo: str) -> None:
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(cuerpo)

    def _json_resp(self, datos: Any, codigo: int = 200) -> None:
        self._enviar(codigo, json.dumps(datos, ensure_ascii=False, default=_json).encode("utf-8"),
                     "application/json; charset=utf-8")

    def do_GET(self):  # noqa: N802
        if self.path in ("/", "/index.html"):
            self._enviar(200, (ESTATICO / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/estado":
            cfg = cargar()
            self._json_resp({"version": __version__, "modo": cfg.modo, "proveedor": cfg.proveedor, "modelo": cfg.modelo,
                             "api_key": cfg.tiene_api_key, "avisos": list(getattr(cfg, "avisos", []) or [])})
        else:
            self._enviar(404, b"no encontrado", "text/plain")

    def do_POST(self):  # noqa: N802
        largo = int(self.headers.get("Content-Length") or 0)
        try:
            cuerpo = json.loads(self.rfile.read(largo) or b"{}")
            if self.path == "/api/caso":
                variante = cuerpo.get("variante", "normal")
                if variante not in C.VARIANTES:
                    return self._json_resp({"error": "variante no válida"}, 400)
                return self._json_resp(ejecutar_caso(variante, (cuerpo.get("texto") or "").strip() or None))
            if self.path == "/api/decision":
                return self._json_resp(registrar_decision(str(cuerpo.get("opcion", "A"))[:1].upper()))
            if self.path == "/api/preguntar":
                return self._json_resp(preguntar(str(cuerpo.get("pregunta", ""))[:500]))
            self._enviar(404, b"no encontrado", "text/plain")
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            self._json_resp({"error": f"{type(e).__name__}: {e}"}, 500)


def servir(puerto: int = 8765, abrir: bool = True) -> None:
    srv = ThreadingHTTPServer(("127.0.0.1", puerto), Manejador)
    url = f"http://127.0.0.1:{puerto}/"
    cfg = cargar()
    print(f"Agente SIE {__version__} · app web en {url}")
    print(f"IA: modo {cfg.modo}" + (f" · {cfg.proveedor} {cfg.modelo}" if cfg.modo == "llm" else
                                     " · ponga GEMINI_API_KEY en el archivo .env de la raíz para activar la IA"))
    print("Ctrl + C para cerrar.")
    if abrir:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
