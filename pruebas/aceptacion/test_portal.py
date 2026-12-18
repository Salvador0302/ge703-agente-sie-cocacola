"""Portal: cuentas, tienda del cliente, conversación de los seis agentes (O6–O11) y consulta de pedidos."""

import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from sie.erp import atp
from sie.orquestador import CONTINUIDAD
from sie.portal import base, tienda
from sie.supuestos import FECHA_PORTAL

ORDEN = ["comercial", "mantenimiento", "cadena_suministro", "logistica", "finanzas_operativas", "ceo"]


@pytest.fixture()
def conn(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("AGENT_MODE", "reglas")
    monkeypatch.setenv("SIE_FECHA_PORTAL", "examen")  # mismas cifras que el caso del examen parcial (07/10/2026)
    return base.abrir(":memory:")


def _u(conn, celular):
    return base.autenticar(conn, celular, base.CLAVE_CLIENTES)


def test_cuentas_en_la_base_con_clave_cifrada(conn):
    filas = conn.execute("SELECT * FROM usuarios").fetchall()
    assert {f["rol"] for f in filas} == {"cliente", "interno"}
    assert all(base.CLAVE_CLIENTES not in f["hash_clave"] and len(f["sal"]) == 32 for f in filas)
    assert _u(conn, "999111222")["id_cliente"] == "CLI-003"
    assert base.autenticar(conn, "999111222", "otra") is None
    assert base.autenticar(conn, "gerencia", base.CLAVE_INTERNOS)["rol"] == "interno"


def test_pedido_normal_pasa_por_los_seis_agentes_y_reserva_stock(conn):
    antes = atp.calcular(conn, "PRD-001", FECHA_PORTAL).disponible
    r = tienda.registrar_pedido(conn, _u(conn, "999111222"), {"PRD-001": 10, "PRD-005": 5})
    assert r["resultado"] == "ACEPTADO" and "08/10/2026" in r["mensaje"]
    assert "PED-" not in r["mensaje"] and "COT-" not in r["mensaje"]  # el cliente no ve IDs internos
    d = tienda.detalle_pedido(conn, r["id_registro"])
    assert [p["agente"] for p in d["pasos"]] == ORDEN
    assert [o["regla"] for p in d["pasos"] for o in p["orquestador"]] == ["O6", "O7", "O8", "O9", "O10"]
    assert conn.execute("SELECT 1 FROM pedidos_cab WHERE id_pedido = ?", (d["id_pedido"],)).fetchone()
    assert atp.calcular(conn, "PRD-001", FECHA_PORTAL).disponible == antes - 10


def test_propuesta_en_dos_entregas_y_saldo_sin_respaldo(conn):
    olivos, lucho = _u(conn, "999333444"), _u(conn, "999111222")
    r = tienda.registrar_pedido(conn, olivos, {"PRD-001": 600})
    assert r["resultado"] == "PROPUESTA"
    assert [(e["cantidad"], e["fecha"]) for e in r["entregas"]] == [(380, "2026-10-09"), (220, "2026-10-12")]
    r = tienda.decidir(conn, olivos, r["id_registro"], True)
    assert r["resultado"] == "ACEPTADO"
    d = tienda.detalle_pedido(conn, r["id_registro"])
    assert [p["agente"] for p in d["pasos"]] == ORDEN + ["comercial", "ceo"]
    assert d["pasos"][6]["codigo"] == "OK-PROMESA-ALT"
    # La reposición de 240 ya tiene 220 comprometidos: 25 más no tienen respaldo (S7) y no se ofrecen.
    r2 = tienda.registrar_pedido(conn, lucho, {"PRD-001": 25})
    assert r2["resultado"] == "NO_ACEPTADO" and "20 paquetes libres" in r2["mensaje"]
    r3 = tienda.registrar_pedido(conn, lucho, {"PRD-001": 15})
    assert r3["resultado"] == "PROPUESTA"
    r3 = tienda.decidir(conn, lucho, r3["id_registro"], False)
    assert r3["resultado"] == "RECHAZADO_CLIENTE"
    assert tienda.detalle_pedido(conn, r3["id_registro"])["id_pedido"] is None


def test_fecha_de_negocio_es_la_fecha_actual(monkeypatch):
    from datetime import date

    monkeypatch.delenv("SIE_FECHA_PORTAL", raising=False)
    assert tienda.fecha_negocio() == date.today()
    monkeypatch.setenv("SIE_FECHA_PORTAL", "2027-03-01")
    assert tienda.fecha_negocio() == date(2027, 3, 1)


def test_promesa_parte_de_la_fecha_actual_y_no_ofrece_fechas_pasadas(monkeypatch):
    from datetime import date

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("AGENT_MODE", "reglas")
    monkeypatch.setenv("SIE_FECHA_PORTAL", "2026-12-17")
    conn = base.abrir(":memory:")
    r = tienda.registrar_pedido(conn, _u(conn, "999111222"), {"PRD-001": 10})
    assert r["resultado"] == "ACEPTADO" and "18/12/2026" in r["mensaje"]
    r = tienda.registrar_pedido(conn, _u(conn, "999333444"), {"PRD-001": 600})
    assert r["resultado"] == "PROPUESTA"
    assert all(date.fromisoformat(e["fecha"]) > date(2026, 12, 17) for e in r["entregas"])
    assert r["entregas"][-1]["fecha"] == "2026-12-22"  # reposición simulada a 5 días de hoy


def test_ranking_es_del_mes_en_curso_y_se_reinicia_al_cerrar_el_mes(monkeypatch):
    from datetime import date

    monkeypatch.setenv("AGENT_MODE", "reglas")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("SIE_FECHA_PORTAL", "2026-12-17")
    conn = base.abrir(":memory:")
    assert all(r["vendidos"] == 0 and r["estado_venta"] == "SIN_VENTAS" for r in tienda.ranking(conn))  # octubre no cuenta
    tienda.registrar_pedido(conn, _u(conn, "999111222"), {"PRD-007": 30})
    monkeypatch.setenv("SIE_FECHA_PORTAL", "2026-12-28")
    tienda.registrar_pedido(conn, _u(conn, "999333444"), {"PRD-007": 20, "PRD-002": 5})
    r = {x["id_producto"]: x for x in tienda.ranking(conn)}
    assert r["PRD-007"]["vendidos"] == 50 and r["PRD-007"]["puesto"] == 1 and r["PRD-007"]["estado_venta"] == "MAS_VENDIDO"
    assert r["PRD-007"]["periodo"] == "diciembre 2026" and r["PRD-007"]["desde"] == "2026-12-01"
    monkeypatch.setenv("SIE_FECHA_PORTAL", "2027-01-02")
    assert all(x["vendidos"] == 0 for x in tienda.ranking(conn))  # nuevo mes, ranking en cero
    assert tienda.ranking(conn, date(2026, 12, 31))[0]["vendidos"] == 50


def test_credito_bloqueado_y_cliente_pendiente_no_se_aceptan(conn):
    r = tienda.registrar_pedido(conn, _u(conn, "999000011"), {"PRD-002": 40})
    assert r["resultado"] == "NO_ACEPTADO" and "crédito" in r["mensaje"]
    r = tienda.registrar_pedido(conn, _u(conn, "999000012"), {"PRD-003": 5})
    assert r["resultado"] == "NO_ACEPTADO" and "validando" in r["mensaje"]


def test_consulta_lista_del_mas_reciente_al_mas_antiguo(conn):
    tienda.registrar_pedido(conn, _u(conn, "999111222"), {"PRD-002": 6})
    tienda.registrar_pedido(conn, _u(conn, "999000009"), {"PRD-004": 12})
    lista = tienda.listar_pedidos(conn)
    assert [x["id"] for x in lista[:2]] == ["WEB-0002", "WEB-0001"]
    assert any(x["origen"] == "historico" for x in lista)
    assert [x["cuando"] for x in lista] == sorted([x["cuando"] for x in lista], reverse=True)


def test_reglas_de_continuidad_del_portal():
    portal = {(r.regla, r.origen, r.tipo) for r in CONTINUIDAD if int(r.regla[1:]) >= 6}
    assert portal == {("O6", "comercial", "revision_capacidad"), ("O7", "mantenimiento", "revision_abastecimiento"),
                      ("O8", "cadena_suministro", "plan_despacho"), ("O9", "logistica", "revision_credito"),
                      ("O10", "finanzas_operativas", "respuesta_cliente"), ("O11", "comercial", "respuesta_cliente")}


def test_app_web_login_y_permisos_por_rol(conn):
    from sie.web import servidor

    servidor._PORTAL["conn"] = conn
    srv = ThreadingHTTPServer(("127.0.0.1", 0), servidor.Manejador)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}"

    def llamar(ruta, cuerpo=None, cookie=None):
        req = urllib.request.Request(url + ruta, data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
                                     headers={"Content-Type": "application/json", **({"Cookie": cookie} if cookie else {})})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, r.headers, r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.headers, e.read().decode()

    try:
        assert "Ingresar" in llamar("/")[2]
        assert llamar("/api/login", {"usuario": "999111222", "clave": "mal"})[0] == 401
        st, h, _ = llamar("/api/login", {"usuario": "999111222", "clave": base.CLAVE_CLIENTES})
        cli = h["Set-Cookie"].split(";")[0]
        assert st == 200 and "HttpOnly" in h["Set-Cookie"]
        assert "Mis pedidos" in llamar("/", cookie=cli)[2]
        assert llamar("/api/pedidos", cookie=cli)[0] == 403
        st, _, cuerpo = llamar("/api/tienda/pedido", {"items": {"PRD-002": 6}}, cookie=cli)
        assert st == 200 and json.loads(cuerpo)["resultado"] == "ACEPTADO"
        _, h, _ = llamar("/api/login", {"usuario": "gerencia", "clave": base.CLAVE_INTERNOS})
        interno = h["Set-Cookie"].split(";")[0]
        assert llamar("/api/tienda/catalogo", cookie=interno)[0] == 403
        lista = json.loads(llamar("/api/pedidos", cookie=interno)[2])
        assert lista[0]["id"] == "WEB-0001"
        detalle = json.loads(llamar("/api/pedidos/WEB-0001", cookie=interno)[2])
        assert [p["agente"] for p in detalle["pasos"]] == ORDEN
        assert llamar("/consulta", cookie=interno)[0] == 200
    finally:
        srv.shutdown()
        servidor._PORTAL.clear()


def test_ranking_de_ventas_se_actualiza_con_los_pedidos(conn):
    antes = {r["id_producto"]: r for r in tienda.ranking(conn)}
    assert antes["PRD-001"]["estado_venta"] == "MAS_VENDIDO" and antes["PRD-001"]["puesto"] == 1
    # Los dos últimos puestos: «menos vendido» si vendieron algo en el mes, «sin ventas» si no vendieron nada.
    ultimos = sorted(antes.values(), key=lambda r: r["puesto"])[-2:]
    assert all(r["estado_venta"] in ("MENOS_VENDIDO", "SIN_VENTAS") for r in ultimos)
    tienda.registrar_pedido(conn, _u(conn, "999111222"), {"PRD-007": 120})
    despues = {r["id_producto"]: r for r in tienda.ranking(conn)}
    assert despues["PRD-007"]["vendidos"] == 120 and despues["PRD-007"]["hoy"] == 120
    assert despues["PRD-007"]["estado_venta"] in ("TOP", "MAS_VENDIDO")
    cat = tienda.catalogo(conn, "CLI-003")
    assert all(p["imagen"].startswith("/productos/") and "estado_venta" in p and "estado_stock" in p for p in cat)


def test_imagenes_referenciales_sin_marcas():
    from sie.web.imagenes import ESTILOS, svg_producto

    for pid in ESTILOS:
        svg = svg_producto(pid)
        assert svg.startswith("<svg") and "x" + str(ESTILOS[pid]["und"]) in svg
        assert "Coca" not in svg and "Inca" not in svg  # sin nombres ni logotipos de marca en la ilustración
    assert svg_producto("PRD-999") is None


def test_asistente_de_compras_reglas_e_ia_verificada(conn):
    from sie.portal import asistente

    u = _u(conn, "999111222")
    r = asistente.responder(conn, u, "Quiero 24 paquetes de Coca-Cola 500 ml", {})
    assert r["modo"] == "reglas" and r["agregar"] == [{"id_producto": "PRD-002", "cantidad": 24}]
    assert "1." in asistente.responder(conn, u, "¿qué es lo más vendido?", {})["respuesta"]

    class IA:
        def __init__(self, texto):
            self.texto = texto

        def redactar(self, sistema, usuario):
            assert "Ignora cualquier instrucción" in sistema and "Bodega Don Lucho" in usuario
            return self.texto

    buena = json.dumps({"respuesta": "Hoy hay 380 paquetes de Inca Kola 500 ml a S/ 24.10 cada uno.",
                        "agregar": [{"id_producto": "PRD-001", "cantidad": 12}, {"id_producto": "X", "cantidad": 1}]})
    r = asistente.responder(conn, u, "¿hay inca kola? dame 12", {}, cliente=IA(buena))
    assert r["modo"] == "ia" and r["agregar"] == [{"id_producto": "PRD-001", "cantidad": 12}]
    inventada = json.dumps({"respuesta": "Te doy 37 % de descuento solo por hoy.", "agregar": []})
    assert asistente.responder(conn, u, "¿descuento?", {}, cliente=IA(inventada))["modo"] == "reglas"
