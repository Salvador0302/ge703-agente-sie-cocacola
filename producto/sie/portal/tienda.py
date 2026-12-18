"""Tienda del cliente (estilo TUALI) y consulta de pedidos, sobre la base persistente del portal.

Flujo de un pedido:
1. El cliente arma su carrito con el catálogo (precio de su segmento, 5 % de descuento estándar, disponibilidad).
2. Al confirmar, el CRM genera una cotización aceptada (canal TUALI) y el pedido entra al orquestador como evento
   `pedido`. Comercial lo valida con el ERP (C1–C5, ATP); luego mantenimiento, cadena de suministro, logística y
   finanzas revisan su parte (O6–O10) y el CEO consolida y responde al cliente.
3. Si la respuesta es una propuesta en dos entregas, el cliente acepta o rechaza; la decisión vuelve a comercial
   (EV-05 al ERP) y el CEO da la respuesta final (O11).
Cada pedido queda en `portal_pedidos` con la conversación de los agentes para la consulta interna.
"""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any

from sie.agentes.base import Evento, nuevo_run_id
from sie.erp import atp, importes
from sie.erp.promesa import proxima_reposicion
from sie.portal.base import CANDADO, RUTA_BITACORA_PORTAL, asegurar_reposiciones
from sie.supuestos import DESCUENTO_PORTAL, FECHA_PORTAL

CANAL = "TUALI"


class ErrorPortal(ValueError):
    pass


# =========================================================================== sistema de agentes sobre la base

def construir(conn: sqlite3.Connection):
    from sie.bitacora.persistente import BitacoraPersistente
    from sie.config import cargar
    from sie.sistema import construir_sistema

    cfg = cargar()
    sistema = construir_sistema(cfg, conn, bitacora=BitacoraPersistente(conn, RUTA_BITACORA_PORTAL))
    for nombre, agente in (sistema.agentes or {}).items():
        if nombre not in ("comercial", "ceo") and hasattr(agente, "redactor"):
            agente.redactor = None  # la IA redacta la entrada (comercial) y la respuesta (CEO): cuida la cuota
    return sistema


def fecha_negocio() -> date:
    """Fecha de negocio del portal: la fecha actual del equipo, para que las promesas de entrega partan de hoy.

    Para reproducir la demo del examen parcial (07/10/2026) se puede fijar con la variable de entorno
    `SIE_FECHA_PORTAL=2026-10-07` (o `SIE_FECHA_PORTAL=examen`).
    """
    fija = os.environ.get("SIE_FECHA_PORTAL", "").strip().lower()
    if fija in ("examen", "caso", "demo"):
        return FECHA_PORTAL
    if fija:
        try:
            return date.fromisoformat(fija)
        except ValueError:
            pass
    return date.today()


# =========================================================================== catálogo

def _cliente(conn: sqlite3.Connection, id_cliente: str) -> sqlite3.Row:
    cli = conn.execute("SELECT * FROM clientes WHERE id_cliente = ?", (id_cliente,)).fetchone()
    if cli is None:
        raise ErrorPortal("No se encontró el cliente de la sesión.")
    return cli


#: Estado de venta según el puesto en el ranking de los últimos días (paquetes vendidos en el ERP).
DIAS_RANKING = 30
UMBRAL_POCAS_UNIDADES = 60
_ESTADO_VENTA = {"MAS_VENDIDO": "🔥 Más vendido", "TOP": "⭐ Top ventas", "REGULAR": "Venta regular",
                 "MENOS_VENDIDO": "📉 Menos vendido", "SIN_VENTAS": "Sin ventas este mes"}


_MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
          "noviembre", "diciembre")


def ranking(conn: sqlite3.Connection, fecha: date | None = None, dias: int | None = None) -> list[dict[str, Any]]:
    """Paquetes vendidos por producto en el mes en curso, del día 1 hasta la fecha de negocio (pedidos confirmados del
    ERP, incluidos los de todos los clientes de la tienda), con su puesto y estado: más vendido, top, regular, menos
    vendido o sin ventas. Se reinicia al empezar cada mes. Con `dias` se usa una ventana móvil de esos días."""
    from sie.web.imagenes import url as url_imagen

    fecha = fecha or fecha_negocio()
    inicio = fecha.replace(day=1) if dias is None else fecha - timedelta(days=dias - 1)
    desde = inicio.isoformat()
    periodo = f"{_MESES[fecha.month - 1]} {fecha.year}" if dias is None else f"últimos {dias} días"
    dias = (fecha - inicio).days + 1
    filas = conn.execute(
        """
        SELECT p.id_producto, p.descripcion, p.familia,
               COALESCE(SUM(CASE WHEN c.id_pedido IS NOT NULL THEN d.cantidad END), 0) AS vendidos,
               COUNT(DISTINCT c.id_pedido) AS pedidos,
               COALESCE(SUM(CASE WHEN c.id_pedido IS NOT NULL AND c.fecha_confirmacion = ? THEN d.cantidad END), 0) AS hoy
        FROM productos p
        LEFT JOIN pedidos_det d ON d.id_producto = p.id_producto
        LEFT JOIN pedidos_cab c ON c.id_pedido = d.id_pedido AND c.fecha_confirmacion BETWEEN ? AND ?
             AND COALESCE(c.estado_pedido, '') <> 'Anulado'
        WHERE p.estado_producto = 'Activo' AND UPPER(COALESCE(p.vendible, '')) IN ('TRUE', '1', 'SI', 'SÍ')
        GROUP BY p.id_producto ORDER BY vendidos DESC, pedidos DESC, p.id_producto
        """, (fecha.isoformat(), desde, fecha.isoformat())).fetchall()
    maximo = max((f["vendidos"] for f in filas), default=0) or 1
    n = len(filas)
    salida = []
    for i, f in enumerate(filas, 1):
        if not f["vendidos"]:
            estado = "SIN_VENTAS"
        elif i == 1:
            estado = "MAS_VENDIDO"
        elif i <= 3:
            estado = "TOP"
        elif i > n - 2:
            estado = "MENOS_VENDIDO"
        else:
            estado = "REGULAR"
        salida.append({"id_producto": f["id_producto"], "nombre": f["descripcion"].split(" · ")[0],
                       "imagen": url_imagen(f["id_producto"]),
                       "familia": f["familia"], "puesto": i, "vendidos": int(f["vendidos"]), "pedidos": int(f["pedidos"]),
                       "hoy": int(f["hoy"]), "popularidad": round(f["vendidos"] / maximo, 3), "estado_venta": estado,
                       "estado_venta_texto": _ESTADO_VENTA[estado], "dias": dias,
                       "periodo": periodo, "desde": desde})
    return salida


def catalogo(conn: sqlite3.Connection, id_cliente: str, fecha: date | None = None) -> list[dict[str, Any]]:
    fecha = fecha or fecha_negocio()
    asegurar_reposiciones(conn, fecha)
    cli = _cliente(conn, id_cliente)
    f = fecha.isoformat()
    productos = conn.execute(
        "SELECT * FROM productos WHERE UPPER(COALESCE(vendible, '')) IN ('TRUE', '1', 'SI', 'SÍ') "
        "AND estado_producto = 'Activo' ORDER BY CASE familia WHEN 'Gaseosas' THEN 1 WHEN 'Aguas' THEN 2 "
        "WHEN 'Isotónicos' THEN 3 WHEN 'Jugos' THEN 4 ELSE 5 END, id_producto").fetchall()
    from sie.web.imagenes import url as url_imagen

    rank = {r["id_producto"]: r for r in ranking(conn, fecha)}
    salida = []
    for p in productos:
        precio = conn.execute(
            "SELECT * FROM listas_precios WHERE id_producto = ? AND segmento_cliente = ? AND moneda = 'PEN' "
            "ORDER BY CASE WHEN vigente_desde <= ? AND (vigente_hasta IS NULL OR vigente_hasta >= ?) THEN 0 ELSE 1 END, "
            "vigente_desde DESC LIMIT 1", (p["id_producto"], cli["segmento_cliente"], f, f)).fetchone()
        if precio is None:
            continue
        igv = Decimal(str(p["tasa_igv"] or 0.18))
        descuento = min(DESCUENTO_PORTAL, float(precio["descuento_max_sin_aprobacion"] or 0))
        d = atp.calcular(conn, p["id_producto"], fecha)
        rep = proxima_reposicion(conn, p["id_producto"], fecha)
        esperan = max(0, d.reservado - d.fisico)
        salida.append({
            "id_producto": p["id_producto"], "descripcion": p["descripcion"], "familia": p["familia"],
            "nombre": p["descripcion"].split(" · ")[0], "presentacion": (p["descripcion"].split(" · ") + [""])[1],
            "precio_lista": float(precio["precio_unitario"]), "descuento": descuento, "tasa_igv": float(igv),
            "precio_con_igv": float(importes.de_linea(1, float(precio["precio_unitario"]), descuento, igv).total),
            "precio_lista_con_igv": float(importes.de_linea(1, float(precio["precio_unitario"]), 0, igv).total),
            "vigente_desde": precio["vigente_desde"],
            "precio_vigente": precio["estado_lista"] == "Activa" and precio["vigente_desde"] <= f
            and (not precio["vigente_hasta"] or precio["vigente_hasta"] >= f),
            "disponible": max(d.disponible, 0),
            "reposicion": {"fecha": rep["fecha_reprogramada"] or rep["fecha_plan_original"],
                           "cupo": max(0, int(rep["cantidad"]) - esperan)} if rep else None,
            "imagen": url_imagen(p["id_producto"]),
            "estado_stock": "SIN_STOCK" if d.disponible <= 0 else (
                "POCAS_UNIDADES" if d.disponible < UMBRAL_POCAS_UNIDADES else "DISPONIBLE"),
            **{k: v for k, v in rank.get(p["id_producto"], {}).items()
               if k in ("puesto", "vendidos", "pedidos", "hoy", "popularidad", "estado_venta", "estado_venta_texto", "dias",
                        "periodo", "desde")},
        })
    return salida


def _totales(cat: dict[str, dict], cantidades: dict[str, int]) -> dict[str, float]:
    total = lista = importes.CERO
    for pid, q in cantidades.items():
        p = cat[pid]
        total = total + importes.de_linea(q, p["precio_lista"], p["descuento"])
        lista = lista + importes.de_linea(q, p["precio_lista"], 0)
    return {"total": float(total.total), "sin_descuento": float(lista.total), "ahorro": float(lista.total - total.total)}


# =========================================================================== cotización (CRM) desde el carrito

def _numero_libre(conn: sqlite3.Connection) -> int:
    usados = {r[0] for r in conn.execute("SELECT numero_cotizacion FROM cotizaciones_cab")}
    usados |= {"COT-" + r[0][4:] for r in conn.execute("SELECT id_solicitud FROM solicitudes_pedido")}
    usados |= {"COT-" + r[0][4:] for r in conn.execute("SELECT id_pedido FROM pedidos_cab")}
    for n in range(101, 1000):  # el intérprete reconoce COT-NNN-VNN; 001–099 quedan para el modelo del EP
        if f"COT-{n:03d}" not in usados:
            return n
    raise ErrorPortal("Se agotaron los números de cotización del portal (reinicie la base del portal).")


def generar_cotizacion(conn: sqlite3.Connection, id_cliente: str, cantidades: dict[str, int],
                       fecha: date) -> dict[str, Any]:
    cli = _cliente(conn, id_cliente)
    cat = {p["id_producto"]: p for p in catalogo(conn, id_cliente, fecha)}
    seleccion = [(pid, int(q)) for pid, q in cantidades.items() if int(q) > 0]
    if not seleccion:
        raise ErrorPortal("Elige al menos un producto con una cantidad mayor que cero.")
    for pid, q in seleccion:
        if pid not in cat:
            raise ErrorPortal(f"El producto {pid} no está en el catálogo.")
        if q > 5000:
            raise ErrorPortal("La cantidad máxima por producto es 5 000 paquetes.")
    direccion = conn.execute("SELECT id_direccion FROM direcciones WHERE id_cliente = ? AND tipo_direccion = 'Entrega' "
                             "ORDER BY CASE WHEN estado_direccion = 'Activa' THEN 0 ELSE 1 END, id_direccion LIMIT 1",
                             (id_cliente,)).fetchone()
    if direccion is None:
        raise ErrorPortal("El cliente no tiene una dirección de entrega registrada.")
    contacto = conn.execute("SELECT id_contacto FROM contactos WHERE id_cliente = ? AND estado_contacto = 'Activo' "
                            "ORDER BY id_contacto LIMIT 1", (id_cliente,)).fetchone()
    n = _numero_libre(conn)
    id_cot, id_opp = f"COT-{n:03d}-V01", f"OPP-{n:03d}"
    lineas, total = [], importes.CERO
    for num, (pid, q) in enumerate(seleccion, 1):
        p = cat[pid]
        precio = conn.execute(
            "SELECT * FROM listas_precios WHERE id_producto = ? AND segmento_cliente = ? AND moneda = 'PEN' "
            "ORDER BY CASE WHEN vigente_desde <= ? AND (vigente_hasta IS NULL OR vigente_hasta >= ?) THEN 0 ELSE 1 END, "
            "vigente_desde DESC LIMIT 1", (pid, cli["segmento_cliente"], fecha.isoformat(), fecha.isoformat())).fetchone()
        regla = conn.execute("SELECT * FROM reglas_descuento WHERE id_lista_precio = ? AND descuento_desde <= ? "
                             "AND descuento_hasta >= ? ORDER BY descuento_desde DESC LIMIT 1",
                             (precio["id_lista_precio"], p["descuento"], p["descuento"])).fetchone()
        if regla is None:
            raise ErrorPortal(f"No hay una regla de descuento para {pid}.")
        imp = importes.de_linea(q, float(precio["precio_unitario"]), p["descuento"],
                                Decimal(str(p.get("tasa_igv", 0.18) or 0.18)))
        total = total + imp
        lineas.append((num, p, q, precio, regla, imp))
    f = fecha.isoformat()
    with conn:
        conn.execute(
            "INSERT INTO oportunidades (id_oportunidad, id_cliente, id_contacto, necesidad, origen, etapa, probabilidad, "
            "valor_estimado, moneda, fecha_apertura, fecha_cierre_estimada, responsable) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, "
            "?, ?, ?)", (id_opp, id_cliente, contacto["id_contacto"] if contacto else None,
                         "Reposición de bebidas pedida en el portal (TUALI)", "TUALI", "Propuesta", 0.9,
                         float(total.total), "PEN", f, f, cli["ejecutivo_cuenta"]))
        conn.execute(
            "INSERT INTO cotizaciones_cab (id_cotizacion, numero_cotizacion, version, id_oportunidad, "
            "id_direccion_entrega, fecha_emision, vigente_hasta, estado_cotizacion, estado_descuento, "
            "acepta_entrega_parcial, condicion_facturacion, moneda, motivo_excepcion, base_imponible, importe_igv, "
            "importe_total) VALUES (?, ?, 1, ?, ?, ?, ?, 'Aceptada', 'No requerido', 'Si', 'Por entrega', 'PEN', ?, ?, ?, ?)",
            (id_cot, f"COT-{n:03d}", id_opp, direccion["id_direccion"], f, (fecha + timedelta(days=8)).isoformat(),
             f"Carrito del portal; descuento estándar {DESCUENTO_PORTAL:.0%} dentro del máximo sin aprobación",
             float(total.base), float(total.igv), float(total.total)))
        for num, p, q, precio, regla, imp in lineas:
            conn.execute(
                "INSERT INTO cotizaciones_det (id_cotizacion, numero_linea, id_producto, cantidad, id_precio, "
                "precio_unitario, descuento_pct, id_regla_descuento, tasa_igv, importe_bruto, importe_descuento, "
                "base_imponible, importe_igv, importe_total, precio_vigente_desde, requiere_aprobacion) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'No')",
                (id_cot, num, p["id_producto"], q, precio["id_precio"], float(precio["precio_unitario"]), p["descuento"],
                 regla["id_regla_descuento"], 0.18, float(imp.bruto), float(imp.descuento), float(imp.base),
                 float(imp.igv), float(imp.total), precio["vigente_desde"]))
    return {"id_cotizacion": id_cot, "cantidad_total": sum(q for _, _, q, *_ in lineas),
            "importe_total": float(total.total), **_totales(cat, dict(seleccion)),
            "lineas": [{"id_producto": p["id_producto"], "descripcion": p["descripcion"], "cantidad": q,
                        "importe_total": float(imp.total)} for _, p, q, _, _, imp in lineas]}


# =========================================================================== pedido y decisión

def _ahora() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _siguiente_registro(conn: sqlite3.Connection) -> str:
    n = conn.execute("SELECT COALESCE(MAX(CAST(substr(id_registro, 5) AS INTEGER)), 0) FROM portal_pedidos").fetchone()[0]
    return f"WEB-{int(n) + 1:04d}"


def _recorrer(sistema, evento: Evento, desde: int = 1):
    from sie.web.pasos import construir_pasos

    caso = sistema.orquestador.recorrer([evento], programar_entregas=False)
    pasos = construir_pasos(caso.pasos, sistema.bitacora.leer(run_id=evento.run_id), desde=desde)
    ceo = next((p for p in reversed(caso.pasos) if p.resultado.agente == "ceo"), None)
    respuesta = ((ceo.resultado.detalle or {}).get("hechos") or {}).get("respuesta") if ceo else None
    exp = dict((ceo.evento.datos.get("expediente") if ceo else None) or {})
    return pasos, respuesta, exp


def _respuesta_cliente(fila: sqlite3.Row) -> dict[str, Any]:
    r = json.loads(fila["respuesta_json"] or "{}")
    r.pop("id_escalamiento", None)
    return {"id_registro": fila["id_registro"], "registrado_en": fila["registrado_en"], **r,
            "lineas": json.loads(fila["lineas_json"] or "[]"), "cantidad_total": fila["cantidad_total"],
            "importe_total": fila["importe_total"], "resultado": fila["resultado"]}


def registrar_pedido(conn: sqlite3.Connection, usuario: dict, cantidades: dict[str, int]) -> dict[str, Any]:
    if usuario.get("rol") != "cliente" or not usuario.get("id_cliente"):
        raise ErrorPortal("Solo una cuenta de cliente puede hacer pedidos.")
    with CANDADO:
        fecha = fecha_negocio()
        cli = _cliente(conn, usuario["id_cliente"])
        cot = generar_cotizacion(conn, cli["id_cliente"], cantidades, fecha)
        id_registro = _siguiente_registro(conn)
        run_id = nuevo_run_id()
        nombres = [l["descripcion"].split(" · ")[0] for l in cot["lineas"]]
        detalle = nombres[0] if len(nombres) == 1 else ", ".join(nombres[:-1]) + " y " + nombres[-1]
        # Una sola cantidad en el texto (el total), para que el intérprete —reglas o IA— no confunda líneas con total.
        texto = (f"{cli['nombre_comercial']} confirma en TUALI su pedido de la cotización {cot['id_cotizacion']} "
                 f"por {cot['cantidad_total']} paquetes en total: {detalle}.")
        exp = {"id_registro": id_registro, "id_cliente": cli["id_cliente"], "cliente": cli["nombre_comercial"],
               "id_cotizacion": cot["id_cotizacion"], "lineas": cot["lineas"], "cantidad_total": cot["cantidad_total"],
               "importe_total": cot["importe_total"], "fecha_pedido": fecha.isoformat()}
        with conn:
            conn.execute("INSERT INTO portal_pedidos (id_registro, run_id, id_usuario, id_cliente, canal, registrado_en, "
                         "fecha_negocio, id_cotizacion, cantidad_total, importe_total, resultado, lineas_json, "
                         "expediente_json, pasos_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'EN_PROCESO', ?, ?, '[]')",
                         (id_registro, run_id, usuario["id_usuario"], cli["id_cliente"], CANAL, _ahora(),
                          fecha.isoformat(), cot["id_cotizacion"], cot["cantidad_total"], cot["importe_total"],
                          json.dumps(cot["lineas"], ensure_ascii=False), json.dumps(exp, ensure_ascii=False)))
        sistema = construir(conn)
        evento = Evento(tipo="pedido", fecha_negocio=fecha, run_id=run_id, origen="cliente en el portal",
                        datos={"texto": texto, "canal": CANAL, "flujo": "portal", "expediente": exp})
        pasos, respuesta, exp_final = _recorrer(sistema, evento)
        if respuesta is None:
            respuesta = {"resultado": "NO_ACEPTADO", "titulo": "No pudimos procesar tu pedido",
                         "mensaje": "Ocurrió un problema al revisar tu pedido. Inténtalo de nuevo o llama a tu asesor.",
                         "entregas": [], "puede_decidir": False}
        id_pedido = (exp_final.get("comercial") or {}).get("id_pedido")
        with conn:
            conn.execute("UPDATE portal_pedidos SET resultado = ?, mensaje_cliente = ?, respuesta_json = ?, "
                         "expediente_json = ?, pasos_json = ?, id_pedido = ?, actualizado_en = ? WHERE id_registro = ?",
                         (respuesta["resultado"], respuesta["mensaje"], json.dumps(respuesta, ensure_ascii=False),
                          json.dumps(exp_final or exp, ensure_ascii=False, default=str),
                          json.dumps(pasos, ensure_ascii=False, default=str),
                          id_pedido if respuesta["resultado"] == "ACEPTADO" else None, _ahora(), id_registro))
        return _respuesta_cliente(conn.execute("SELECT * FROM portal_pedidos WHERE id_registro = ?",
                                               (id_registro,)).fetchone())


def decidir(conn: sqlite3.Connection, usuario: dict, id_registro: str, acepta: bool) -> dict[str, Any]:
    with CANDADO:
        fila = conn.execute("SELECT * FROM portal_pedidos WHERE id_registro = ?", (id_registro,)).fetchone()
        if fila is None or fila["id_cliente"] != usuario.get("id_cliente"):
            raise ErrorPortal("No encontramos ese pedido en tu cuenta.")
        if fila["resultado"] != "PROPUESTA":
            raise ErrorPortal("Ese pedido ya no espera tu respuesta.")
        respuesta = json.loads(fila["respuesta_json"])
        exp = json.loads(fila["expediente_json"])
        pasos = json.loads(fila["pasos_json"])
        sistema = construir(conn)
        evento = Evento(tipo="decision_humana", fecha_negocio=date.fromisoformat(fila["fecha_negocio"]),
                        run_id=f"{fila['run_id']}-D", origen="decisión del cliente",
                        datos={"id_escalamiento": respuesta.get("id_escalamiento"), "acepta": bool(acepta),
                               "registrada_por": f"{usuario['nombre']} (cliente, en el portal)",
                               "medio": "Portal TUALI · app SIE",
                               "evidencia": f"{'ACEP' if acepta else 'RECH'}-{id_registro}",
                               "flujo": "portal", "expediente": exp})
        nuevos, respuesta2, exp2 = _recorrer(sistema, evento, desde=len(pasos) + 1)
        respuesta2 = respuesta2 or respuesta
        id_pedido = (exp2.get("comercial") or {}).get("id_pedido")
        with conn:
            conn.execute("UPDATE portal_pedidos SET resultado = ?, mensaje_cliente = ?, respuesta_json = ?, "
                         "expediente_json = ?, pasos_json = ?, id_pedido = ?, actualizado_en = ? WHERE id_registro = ?",
                         (respuesta2["resultado"], respuesta2["mensaje"], json.dumps(respuesta2, ensure_ascii=False),
                          json.dumps(exp2 or exp, ensure_ascii=False, default=str),
                          json.dumps(pasos + nuevos, ensure_ascii=False, default=str),
                          id_pedido if respuesta2["resultado"] == "ACEPTADO" else None, _ahora(), id_registro))
        return _respuesta_cliente(conn.execute("SELECT * FROM portal_pedidos WHERE id_registro = ?",
                                               (id_registro,)).fetchone())


def mis_pedidos(conn: sqlite3.Connection, id_cliente: str) -> list[dict[str, Any]]:
    filas = conn.execute("SELECT * FROM portal_pedidos WHERE id_cliente = ? AND resultado <> 'EN_PROCESO' "
                         "ORDER BY registrado_en DESC, id_registro DESC LIMIT 30", (id_cliente,)).fetchall()
    return [_respuesta_cliente(f) for f in filas]


# =========================================================================== consulta interna

_TEXTO_RESULTADO = {"ACEPTADO": "Aceptado", "PROPUESTA": "Propuesta: espera al cliente", "NO_ACEPTADO": "No aceptado",
                    "RECHAZADO_CLIENTE": "Rechazado por el cliente", "EN_PROCESO": "En proceso"}


def listar_pedidos(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Todos los pedidos, del más reciente al más antiguo: los del portal (con la conversación de los agentes) y los
    históricos del modelo del examen parcial que ya estaban en el ERP."""
    salida = []
    for f in conn.execute("SELECT p.*, c.nombre_comercial FROM portal_pedidos p JOIN clientes c "
                          "ON c.id_cliente = p.id_cliente").fetchall():
        r = json.loads(f["respuesta_json"] or "{}")
        salida.append({"id": f["id_registro"], "origen": "portal", "cuando": f["registrado_en"],
                       "fecha_negocio": f["fecha_negocio"], "id_cliente": f["id_cliente"], "cliente": f["nombre_comercial"],
                       "canal": f["canal"], "cantidad": f["cantidad_total"], "importe": f["importe_total"],
                       "resultado": f["resultado"], "resultado_texto": _TEXTO_RESULTADO.get(f["resultado"], f["resultado"]),
                       "id_pedido": f["id_pedido"], "entregas": r.get("entregas", []),
                       "agentes": len(json.loads(f["pasos_json"] or "[]"))})
    portal = {s["id_pedido"] for s in salida if s["id_pedido"]}
    for f in conn.execute(
            "SELECT p.*, cl.id_cliente, cl.nombre_comercial, (SELECT SUM(cantidad) FROM pedidos_det d "
            "WHERE d.id_pedido = p.id_pedido) AS cantidad FROM pedidos_cab p JOIN direcciones d ON "
            "d.id_direccion = p.id_direccion_entrega JOIN clientes cl ON cl.id_cliente = d.id_cliente").fetchall():
        if f["id_pedido"] in portal:
            continue
        salida.append({"id": f["id_pedido"], "origen": "historico", "cuando": f["fecha_confirmacion"],
                       "fecha_negocio": f["fecha_confirmacion"], "id_cliente": f["id_cliente"],
                       "cliente": f["nombre_comercial"], "canal": "Modelo del EP", "cantidad": f["cantidad"],
                       "importe": f["importe_total"], "resultado": "HISTORICO",
                       "resultado_texto": f"Histórico · {f['estado_pedido']}", "id_pedido": f["id_pedido"],
                       "entregas": [{"cantidad": f["cantidad"], "fecha": f["fecha_prometida"]}], "agentes": 0})
    return sorted(salida, key=lambda x: (x["cuando"] or "", x["id"]), reverse=True)


def detalle_pedido(conn: sqlite3.Connection, ident: str) -> dict[str, Any]:
    f = conn.execute("SELECT p.*, c.nombre_comercial, c.segmento_cliente, c.ejecutivo_cuenta FROM portal_pedidos p "
                     "JOIN clientes c ON c.id_cliente = p.id_cliente WHERE p.id_registro = ?", (ident,)).fetchone()
    if f is not None:
        return {"id": f["id_registro"], "origen": "portal", "cuando": f["registrado_en"],
                "actualizado": f["actualizado_en"], "fecha_negocio": f["fecha_negocio"], "run_id": f["run_id"],
                "id_cliente": f["id_cliente"], "cliente": f["nombre_comercial"], "segmento": f["segmento_cliente"],
                "asesor": f["ejecutivo_cuenta"], "canal": f["canal"], "id_cotizacion": f["id_cotizacion"],
                "id_pedido": f["id_pedido"], "cantidad": f["cantidad_total"], "importe": f["importe_total"],
                "resultado": f["resultado"], "resultado_texto": _TEXTO_RESULTADO.get(f["resultado"], f["resultado"]),
                "respuesta": json.loads(f["respuesta_json"] or "{}"), "lineas": json.loads(f["lineas_json"] or "[]"),
                "expediente": json.loads(f["expediente_json"] or "{}"), "pasos": json.loads(f["pasos_json"] or "[]")}
    p = conn.execute("SELECT p.*, cl.id_cliente, cl.nombre_comercial FROM pedidos_cab p JOIN direcciones d ON "
                     "d.id_direccion = p.id_direccion_entrega JOIN clientes cl ON cl.id_cliente = d.id_cliente "
                     "WHERE p.id_pedido = ?", (ident,)).fetchone()
    if p is None:
        raise ErrorPortal(f"No existe el pedido {ident}.")
    return {"id": p["id_pedido"], "origen": "historico", "cuando": p["fecha_confirmacion"], "id_cliente": p["id_cliente"],
            "cliente": p["nombre_comercial"], "id_pedido": p["id_pedido"], "resultado": "HISTORICO",
            "resultado_texto": f"Histórico · {p['estado_pedido']}", "pedido": dict(p),
            "lineas": [dict(x) for x in conn.execute("SELECT * FROM pedidos_det WHERE id_pedido = ?", (ident,))],
            "entregas": [dict(x) for x in conn.execute("SELECT * FROM entregas_cab WHERE id_pedido = ?", (ident,))],
            "facturas": [dict(x) for x in conn.execute("SELECT * FROM facturas_cab WHERE id_pedido = ?", (ident,))],
            "pasos": []}
