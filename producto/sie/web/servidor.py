"""App web del Agente SIE: `python -m sie web` abre http://127.0.0.1:8765 en el navegador.

Servidor local con la biblioteca estándar (sin instalar nada). La interfaz (`static/index.html`) llama a:
Inicio de sesión: GET / muestra el login; un cliente entra a la tienda (tienda.html) y un usuario interno a la demo
de los agentes (index.html) y a la consulta de pedidos (/consulta). Rutas del portal (sesión por cookie HttpOnly):
- POST /api/login {usuario, clave} · POST /api/logout · GET /api/yo
- Cliente: GET /api/tienda/catalogo · POST /api/tienda/pedido {items} · POST /api/tienda/decision {id_registro, acepta}
  · GET /api/tienda/mis-pedidos · GET /api/tienda/ranking · POST /api/tienda/chat {mensaje, carrito, historial}
- Imágenes: GET /productos/PRD-001.svg (ilustración propia; o la foto que el equipo deje en static/productos/)
- Interno: GET /api/pedidos · GET /api/pedidos/<id> · GET /api/portal/buscar?id=
Demo del caso (interno):
- GET  /api/estado      → versión, modo (llm o reglas), proveedor y modelo de IA, agentes.
- POST /api/caso        → ejecuta el caso integrado {variante, texto} y devuelve pasos, reglas, IA, KPIs y verificación.
- GET  /api/catalogo    → cotizaciones aceptadas del CRM para armar un caso libre.
- POST /api/decision    → la persona registra la decisión gerencial {opcion: A|B|C}.
- POST /api/preguntar   → copiloto con IA: responde preguntas sobre el caso ejecutado.
"""

from __future__ import annotations

import json
import threading
import traceback
import webbrowser
from datetime import date, datetime, timedelta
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
from sie.web.pasos import NOMBRES, construir_pasos

ESTATICO = Path(__file__).parent / "static"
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


def _params_libres(libre: dict[str, Any], texto: str | None) -> C.ParametrosLibres:
    si = lambda k, d=True: bool(libre.get(k, d))  # noqa: E731
    return C.ParametrosLibres(
        texto=texto or "", canal=str(libre.get("canal") or "Teléfono")[:30],
        fecha_pedido=date.fromisoformat(str(libre.get("fecha") or "2026-10-07")), con_parada=si("parada"),
        cliente_acepta=si("acepta"), con_pod=si("pod"), banco_con_referencia=si("referencia"),
        dias_atraso_pago=max(0, min(int(libre.get("atraso") or 0), 60)))


def catalogo() -> list[dict[str, Any]]:
    import sqlite3

    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    seed.crear_base(conn, date(2026, 10, 31))
    try:
        return C.catalogo(conn)
    finally:
        conn.close()


def ejecutar_caso(variante: str, texto: str | None, libre: dict[str, Any] | None = None) -> dict[str, Any]:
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
    if variante == "libre":
        resultado = C.ejecutar_libre(sistema, _params_libres(libre or {}, texto))
    elif g_texto:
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
    filas = (C.verificar_invariantes(sistema, resultado) if variante == "libre"
             else C.verificar(sistema, resultado, variante))
    id_pedido = C.ID_PEDIDO
    if variante == "libre":
        id_pedido = next((p.resultado.ids["id_pedido"] for p in resultado.pasos if p.resultado.agente == "comercial"
                          and p.resultado.ids.get("id_pedido") and p.resultado.codigo.startswith("OK")), None)
    entradas = bit.leer(run_id=resultado.run_id)

    pasos = construir_pasos(resultado.pasos, entradas)

    cliente = _cliente_llm(sistema) if cfg.modo == "llm" else None
    aviso_ia = "Modo reglas: no hay API key en el archivo .env, así que la IA no participa."
    if cliente is not None:
        from sie.llm.narrador import narrar

        textos, aviso_ia = narrar(cliente, pasos)
        for p in pasos:
            p["ia"] = textos.get(p["n"])
    kpis = sistema.agentes["ceo"].calcular(id_pedido) if id_pedido and conn.execute(
        "SELECT 1 FROM facturas_cab WHERE id_pedido = ?", (id_pedido,)).fetchone() else None
    ids: list[str] = []
    for p in resultado.pasos:
        for k, v in (p.resultado.ids or {}).items():
            if isinstance(v, str) and k.startswith("id_") and v not in ids and "-" in v:
                ids.append(v)
    if id_pedido:
        cli = conn.execute("SELECT d.id_cliente FROM pedidos_cab c JOIN direcciones d ON d.id_direccion = "
                           "c.id_direccion_entrega WHERE c.id_pedido = ?", (id_pedido,)).fetchone()
        if cli:
            ids.append(cli[0])
    datos = {
        "run_id": resultado.run_id, "variante": variante, "modo": cfg.modo, "proveedor": cfg.proveedor,
        "modelo": cfg.modelo, "aviso_ia": aviso_ia, "pasos": pasos, "kpis": kpis,
        "verificacion": [{"paso": f.paso, "agente": NOMBRES.get(f.agente, f.agente), "nombre": f.nombre,
                          "esperado": f.esperado, "observado": f.observado, "fuente": f.fuente, "ok": f.conforme}
                         for f in filas],
        "pendientes": [p.escalamiento.id_escalamiento for p in resultado.pendientes if p.escalamiento],
        "id_pedido": id_pedido, "ids": ids[:14],
    }
    with _CANDADO:
        ultima = max((p.evento.fecha_negocio for p in resultado.pasos), default=C.CORTE)
        _ESTADO.update(sistema=sistema, resultado=resultado, datos=datos, cliente=cliente,
                       fecha_decision=ultima + timedelta(days=1))
    return datos


TABLAS_ID = [("pedidos_cab", "id_pedido"), ("entregas_cab", "id_entrega"), ("facturas_cab", "id_factura"),
             ("pagos", "id_pago"), ("ordenes_trabajo", "id_ot"), ("plan_reposicion", "id_reposicion"),
             ("clientes", "id_cliente"), ("cotizaciones_cab", "id_cotizacion"), ("activos", "id_activo"),
             ("escalamientos", "id_escalamiento"), ("productos", "id_producto")]
#: Verificación → (tabla, columna clave, ID) para mostrar la fila del examen parcial (CSV) y la de la base.
FUENTES = {"REP-2026-041 reprogramada": ("plan_reposicion", "id_reposicion", "REP-2026-041"),
           "Total del pedido PED-002": ("pedidos_cab", "id_pedido", "PED-002"),
           "ENT-002 entregados": ("entregas_det", "id_entrega", "ENT-002"),
           "FAC-002 total": ("facturas_cab", "id_factura", "FAC-002"),
           "FAC-002 vencimiento": ("facturas_cab", "id_factura", "FAC-002"),
           "Impacto de OT-2026-0107": ("ordenes_trabajo", "id_ot", "OT-2026-0107")}


def buscar(ident: str) -> dict[str, Any]:
    """Consulta el ERP/CRM simulado por ID (lo que el profesor quiera comprobar)."""
    sistema = _ESTADO.get("sistema")
    if sistema is None:
        return {"error": "Primero ejecute el caso."}
    ident = ident.strip().upper()
    with _CANDADO:
        for tabla, col in TABLAS_ID:
            filas = sistema.conn.execute(f"SELECT * FROM {tabla} WHERE UPPER({col}) = ?", (ident,)).fetchall()
            if filas:
                extra = {}
                if tabla in ("pedidos_cab", "entregas_cab", "facturas_cab"):
                    det = tabla.replace("_cab", "_det")
                    extra["detalle"] = [dict(r) for r in sistema.conn.execute(
                        f"SELECT * FROM {det} WHERE {col} = ?", (filas[0][col],)).fetchall()]
                return {"tabla": tabla, "filas": [dict(r) for r in filas], **extra}
    return {"error": f"No existe {ident} en el ERP/CRM simulado. Pruebe PED-002, ENT-002, FAC-002, FAC-002-2, "
                     f"PAG-002-1, OT-2026-0107, REP-2026-041, CLI-002 o COT-002-V02."}


def fuente(nombre: str) -> dict[str, Any]:
    """Para una verificación: la fila del modelo del examen parcial (datos/seed) y la fila que dejaron los agentes."""
    sistema = _ESTADO.get("sistema")
    if sistema is None or nombre not in FUENTES or (_ESTADO.get("datos") or {}).get("variante") == "libre":
        return {"error": "sin fuente tabular"}
    tabla, col, ident = FUENTES[nombre]
    from sie.db.seed import _leer_csv

    _, filas = _leer_csv(tabla)
    ep = [f for f in filas if f.get(col) == ident]
    with _CANDADO:
        base = [dict(r) for r in sistema.conn.execute(f"SELECT * FROM {tabla} WHERE {col} = ?", (ident,)).fetchall()]
    return {"tabla": tabla, "archivo": f"datos/seed/{tabla}.csv", "ep": ep, "base": base}


def registrar_decision(opcion: str) -> dict[str, Any]:
    with _CANDADO:
        sistema, res = _ESTADO.get("sistema"), _ESTADO.get("resultado")
        if sistema is None or not res.pendientes:
            return {"ok": False, "mensaje": "No hay una decisión gerencial pendiente en esta ejecución."}
        esc = res.pendientes[-1].escalamiento.id_escalamiento
        r = sistema.orquestador.despachar(Evento(
            tipo="decision_gerencial", fecha_negocio=_ESTADO.get("fecha_decision") or date(2026, 10, 28), run_id=res.run_id, origen="persona",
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


# =========================================================================== portal: sesiones y base persistente

_SESIONES: dict[str, dict[str, Any]] = {}
_PORTAL: dict[str, Any] = {}
DURACION_SESION = timedelta(hours=8)
COOKIE = "sie_sesion"


def portal():
    """Conexión única a la base del portal (se crea la primera vez con el seed al 07/10/2026)."""
    from sie.portal import base

    with base.CANDADO:
        if "conn" not in _PORTAL:
            _PORTAL["conn"] = base.abrir()
        return _PORTAL["conn"]


def iniciar_sesion(usuario: str, clave: str) -> tuple[str, dict] | None:
    import secrets

    from sie.portal import base

    conn = portal()
    with base.CANDADO:
        u = base.autenticar(conn, usuario, clave)
    if u is None:
        return None
    token = secrets.token_urlsafe(24)
    _SESIONES[token] = {**u, "expira": datetime.now() + DURACION_SESION}
    return token, u


def buscar_portal(ident: str) -> dict[str, Any]:
    from sie.portal import base

    ident = ident.strip().upper()
    conn = portal()
    with base.CANDADO:
        for tabla, col in TABLAS_ID + [("solicitudes_pedido", "id_solicitud")]:
            filas = conn.execute(f"SELECT * FROM {tabla} WHERE UPPER({col}) = ?", (ident,)).fetchall()
            if filas:
                extra = {}
                if tabla in ("pedidos_cab", "entregas_cab", "facturas_cab", "cotizaciones_cab"):
                    det = tabla.replace("_cab", "_det")
                    extra["detalle"] = [dict(r) for r in conn.execute(f"SELECT * FROM {det} WHERE {col} = ?",
                                                                      (filas[0][col],)).fetchall()]
                return {"tabla": tabla, "filas": [dict(r) for r in filas], **extra}
    return {"error": f"No existe {ident} en la base del portal."}


PAGINAS = {"login": "login.html", "cliente": "tienda.html", "interno": "index.html"}


class Manejador(BaseHTTPRequestHandler):
    def log_message(self, *a):  # silencioso
        pass

    def _enviar(self, codigo: int, cuerpo: bytes, tipo: str, extra: dict[str, str] | None = None) -> None:
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(cuerpo)

    def _json_resp(self, datos: Any, codigo: int = 200, extra: dict[str, str] | None = None) -> None:
        self._enviar(codigo, json.dumps(datos, ensure_ascii=False, default=_json).encode("utf-8"),
                     "application/json; charset=utf-8", extra)

    def _pagina(self, nombre: str) -> None:
        self._enviar(200, (ESTATICO / nombre).read_bytes(), "text/html; charset=utf-8")

    def _redirigir(self, destino: str) -> None:
        self.send_response(302)
        self.send_header("Location", destino)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _sesion(self) -> dict[str, Any] | None:
        from http.cookies import SimpleCookie

        c = SimpleCookie(self.headers.get("Cookie") or "")
        token = c[COOKIE].value if COOKIE in c else None
        s = _SESIONES.get(token or "")
        if s is None or s["expira"] < datetime.now():
            _SESIONES.pop(token or "", None)
            return None
        return {**s, "token": token}

    def _exigir(self, rol: str) -> dict[str, Any] | None:
        s = self._sesion()
        if s is None:
            self._json_resp({"error": "Inicie sesión.", "login": True}, 401)
            return None
        if s["rol"] != rol:
            self._json_resp({"error": "Esta función no está disponible para su tipo de cuenta."}, 403)
            return None
        return s

    def _consulta(self) -> dict[str, list[str]]:
        from urllib.parse import parse_qs, urlparse

        return parse_qs(urlparse(self.path).query)

    def do_GET(self):  # noqa: N802
        from urllib.parse import urlparse

        ruta = urlparse(self.path).path
        try:
            if ruta in ("/", "/index.html"):
                s = self._sesion()
                return self._pagina(PAGINAS[s["rol"]] if s else PAGINAS["login"])
            if ruta == "/consulta":
                s = self._sesion()
                return self._pagina("consulta.html") if s and s["rol"] == "interno" else self._redirigir("/")
            if ruta == "/base.css":
                return self._enviar(200, (ESTATICO / "base.css").read_bytes(), "text/css; charset=utf-8")
            if ruta.startswith("/productos/"):
                import re as _re

                from sie.web import imagenes

                nombre = ruta.rsplit("/", 1)[1]
                if not _re.fullmatch(r"[A-Za-z0-9_-]{1,40}\.(svg|png|jpe?g|webp)", nombre):
                    return self._enviar(404, b"no encontrado", "text/plain")
                propio = imagenes.CARPETA / nombre
                if propio.is_file():
                    return self._enviar(200, propio.read_bytes(), imagenes.TIPOS[propio.suffix.lower()],
                                        {"Cache-Control": "max-age=600"})
                svg = imagenes.svg_producto(nombre.rsplit(".", 1)[0]) if nombre.endswith(".svg") else None
                if svg is None:
                    return self._enviar(404, b"no encontrado", "text/plain")
                return self._enviar(200, svg.encode("utf-8"), "image/svg+xml; charset=utf-8")
            if ruta == "/comun.js":
                return self._enviar(200, (ESTATICO / "comun.js").read_bytes(), "text/javascript; charset=utf-8")
            if ruta == "/api/estado":
                cfg = cargar()
                return self._json_resp({"version": __version__, "modo": cfg.modo, "proveedor": cfg.proveedor,
                                        "modelo": cfg.modelo, "api_key": cfg.tiene_api_key,
                                        "avisos": list(getattr(cfg, "avisos", []) or [])})
            if ruta == "/api/yo":
                s = self._sesion()
                if s is None:
                    return self._json_resp({"error": "sin sesión"}, 401)
                from sie.portal.tienda import fecha_negocio

                return self._json_resp({k: s[k] for k in ("usuario", "nombre", "rol", "id_cliente")}
                                       | {"fecha_negocio": fecha_negocio()})
            # ---------------------------------------------------------------- cliente
            if ruta.startswith("/api/tienda/"):
                s = self._exigir("cliente")
                if s is None:
                    return None
                from sie.portal import base, tienda

                conn = portal()
                with base.CANDADO:
                    if ruta == "/api/tienda/catalogo":
                        return self._json_resp(tienda.catalogo(conn, s["id_cliente"]))
                    if ruta == "/api/tienda/mis-pedidos":
                        return self._json_resp(tienda.mis_pedidos(conn, s["id_cliente"]))
                    if ruta == "/api/tienda/ranking":
                        return self._json_resp(tienda.ranking(conn))
                return self._enviar(404, b"no encontrado", "text/plain")
            # ---------------------------------------------------------------- interno
            if ruta.startswith("/api/"):
                s = self._exigir("interno")
                if s is None:
                    return None
                q = self._consulta()
                if ruta == "/api/buscar":
                    return self._json_resp(buscar(q.get("id", [""])[0]))
                if ruta == "/api/fuente":
                    return self._json_resp(fuente(q.get("n", [""])[0]))
                if ruta == "/api/catalogo":
                    return self._json_resp(catalogo())
                if ruta == "/api/pedidos":
                    from sie.portal import base, tienda

                    with base.CANDADO:
                        return self._json_resp(tienda.listar_pedidos(portal()))
                if ruta.startswith("/api/pedidos/"):
                    from sie.portal import base, tienda

                    with base.CANDADO:
                        return self._json_resp(tienda.detalle_pedido(portal(), ruta.rsplit("/", 1)[1]))
                if ruta == "/api/ranking":
                    from sie.portal import base, tienda

                    with base.CANDADO:
                        return self._json_resp(tienda.ranking(portal()))
                if ruta == "/api/portal/buscar":
                    return self._json_resp(buscar_portal(q.get("id", [""])[0]))
            self._enviar(404, b"no encontrado", "text/plain")
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            self._json_resp({"error": f"{type(e).__name__}: {e}"}, 400 if type(e).__name__ == "ErrorPortal" else 500)

    def do_POST(self):  # noqa: N802
        largo = int(self.headers.get("Content-Length") or 0)
        try:
            cuerpo = json.loads(self.rfile.read(largo) or b"{}")
            if self.path == "/api/login":
                r = iniciar_sesion(str(cuerpo.get("usuario", ""))[:40], str(cuerpo.get("clave", ""))[:80])
                if r is None:
                    return self._json_resp({"error": "Usuario o contraseña incorrectos."}, 401)
                token, u = r
                return self._json_resp({"ok": True, "rol": u["rol"], "nombre": u["nombre"]},
                                       extra={"Set-Cookie": f"{COOKIE}={token}; HttpOnly; SameSite=Strict; Path=/"})
            if self.path == "/api/logout":
                s = self._sesion()
                if s:
                    _SESIONES.pop(s["token"], None)
                return self._json_resp({"ok": True}, extra={"Set-Cookie": f"{COOKIE}=; Max-Age=0; Path=/"})
            if self.path.startswith("/api/tienda/"):
                s = self._exigir("cliente")
                if s is None:
                    return None
                from sie.portal import tienda

                conn = portal()
                if self.path == "/api/tienda/pedido":
                    items = {str(k)[:12]: int(v) for k, v in (cuerpo.get("items") or {}).items() if int(v) > 0}
                    return self._json_resp(tienda.registrar_pedido(conn, s, items))
                if self.path == "/api/tienda/chat":
                    from sie.portal import asistente

                    carrito = {str(k)[:12]: int(v) for k, v in (cuerpo.get("carrito") or {}).items()
                               if str(v).isdigit() and int(v) > 0}
                    return self._json_resp(asistente.responder(
                        conn, s, str(cuerpo.get("mensaje", ""))[:500], carrito,
                        [h for h in (cuerpo.get("historial") or []) if isinstance(h, dict)][-6:]))
                if self.path == "/api/tienda/decision":
                    return self._json_resp(tienda.decidir(conn, s, str(cuerpo.get("id_registro", ""))[:12],
                                                          bool(cuerpo.get("acepta"))))
                return self._enviar(404, b"no encontrado", "text/plain")
            if self._exigir("interno") is None:
                return None
            if self.path == "/api/caso":
                variante = cuerpo.get("variante", "normal")
                if variante not in C.VARIANTES and variante != "libre":
                    return self._json_resp({"error": "variante no válida"}, 400)
                return self._json_resp(ejecutar_caso(variante, (cuerpo.get("texto") or "").strip()[:600] or None,
                                                     cuerpo.get("libre") if isinstance(cuerpo.get("libre"), dict) else None))
            if self.path == "/api/decision":
                return self._json_resp(registrar_decision(str(cuerpo.get("opcion", "A"))[:1].upper()))
            if self.path == "/api/preguntar":
                return self._json_resp(preguntar(str(cuerpo.get("pregunta", ""))[:500]))
            self._enviar(404, b"no encontrado", "text/plain")
        except Exception as e:  # noqa: BLE001
            if type(e).__name__ != "ErrorPortal":
                traceback.print_exc()
            self._json_resp({"error": str(e) if type(e).__name__ == "ErrorPortal" else f"{type(e).__name__}: {e}"},
                            400 if type(e).__name__ == "ErrorPortal" else 500)


def servir(puerto: int = 8765, abrir: bool = True) -> None:
    srv = ThreadingHTTPServer(("127.0.0.1", puerto), Manejador)
    url = f"http://127.0.0.1:{puerto}/"
    cfg = cargar()
    print(f"Agente SIE {__version__} · app web en {url}")
    print(f"IA: modo {cfg.modo}" + (f" · {cfg.proveedor} {cfg.modelo}" if cfg.modo == "llm" else
                                     " · ponga GEMINI_API_KEY en el archivo .env de la raíz para activar la IA"))
    from sie.portal.base import CLAVE_CLIENTES, CLAVE_INTERNOS, RUTA_PORTAL

    portal()
    print(f"Base del portal: {RUTA_PORTAL}")
    print(f"Cuentas de prueba · cliente: 999111222 / {CLAVE_CLIENTES} (Bodega Don Lucho), 999333444 / {CLAVE_CLIENTES} "
          f"(Comercial Los Olivos) · interno: gerencia / {CLAVE_INTERNOS}")
    print("Ctrl + C para cerrar.")
    if abrir:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
