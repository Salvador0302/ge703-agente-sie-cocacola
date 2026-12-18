"""Base del portal: ERP/CRM simulado persistente + cuentas de usuario + registro de pedidos web.

- Archivo `datos/portal_sie.sqlite3`. Se crea UNA vez con el seed cortado al 07/10/2026 (el día del caso del examen
  parcial) y se reutiliza. Los pedidos nuevos usan la fecha actual del sistema (`tienda.fecha_negocio`): los pedidos que hacen los clientes quedan en el ERP y reducen la
  disponibilidad de los siguientes, aunque se cierre la app.
- `usuarios`: cuentas de clientes (celular ficticio) y usuarios internos. La clave se guarda con PBKDF2-SHA256 y sal;
  nunca en texto plano.
- `portal_pedidos`: cada pedido hecho desde la tienda, con la respuesta al cliente y la conversación de los agentes.

Datos 100 % sintéticos: no hay cuentas, teléfonos ni claves reales.
"""

from __future__ import annotations

import hashlib
import os
import secrets
import shutil
import sqlite3
import threading
from datetime import date, datetime, timedelta
from pathlib import Path

from sie.config import RAIZ
from sie.supuestos import DIAS_REPOSICION_SIMULADA, FECHA_PORTAL, REPOSICION_SIMULADA_PAQ

RUTA_PORTAL = Path(os.environ.get("SIE_PORTAL_DB") or RAIZ / "datos" / "portal_sie.sqlite3")
RUTA_BITACORA_PORTAL = RAIZ / "logs" / "bitacora_portal.jsonl"
CANDADO = threading.RLock()

ESQUEMA_PORTAL = """
CREATE TABLE IF NOT EXISTS usuarios (
    id_usuario TEXT NOT NULL PRIMARY KEY,
    usuario TEXT NOT NULL UNIQUE,              -- celular ficticio (clientes) o nombre de usuario (internos)
    nombre TEXT NOT NULL,
    rol TEXT NOT NULL CHECK (rol IN ('cliente', 'interno')),
    id_cliente TEXT REFERENCES clientes (id_cliente),
    sal TEXT NOT NULL,
    hash_clave TEXT NOT NULL,                  -- PBKDF2-SHA256, 120 000 iteraciones
    activo INTEGER NOT NULL DEFAULT 1,
    creado TEXT NOT NULL,
    ultimo_ingreso TEXT,
    CHECK (rol = 'interno' OR id_cliente IS NOT NULL)
);

CREATE TABLE IF NOT EXISTS portal_pedidos (
    id_registro TEXT NOT NULL PRIMARY KEY,     -- WEB-0001
    run_id TEXT NOT NULL,
    id_usuario TEXT REFERENCES usuarios (id_usuario),
    id_cliente TEXT NOT NULL REFERENCES clientes (id_cliente),
    canal TEXT NOT NULL,
    registrado_en TEXT NOT NULL,               -- fecha y hora reales del registro
    actualizado_en TEXT,
    fecha_negocio TEXT NOT NULL,               -- fecha simulada del ERP
    id_cotizacion TEXT,
    id_pedido TEXT,
    cantidad_total INTEGER,
    importe_total REAL,
    resultado TEXT,                            -- ACEPTADO, PROPUESTA, NO_ACEPTADO, RECHAZADO_CLIENTE
    mensaje_cliente TEXT,
    respuesta_json TEXT,
    lineas_json TEXT,
    expediente_json TEXT,
    pasos_json TEXT
);
"""

ITERACIONES = 120_000
CLAVE_CLIENTES = "demo123"
CLAVE_INTERNOS = "sie2026"

#: Celular ficticio → cliente (los mismos que la demo TUALI de la PC3).
CUENTAS_CLIENTE = {"999111222": "CLI-003", "999333444": "CLI-002", **{
    f"9990000{n:02d}": f"CLI-{n:03d}" for n in (1, 4, 5, 6, 7, 8, 9, 10, 11, 12)}}
CUENTAS_INTERNAS = {"gerencia": "Gerencia de Operaciones", "analista": "Analista SIE (equipo G2)"}


def hash_clave(clave: str, sal: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", clave.encode("utf-8"), bytes.fromhex(sal), ITERACIONES).hex()


def _crear_usuario(conn: sqlite3.Connection, usuario: str, nombre: str, rol: str, clave: str,
                   id_cliente: str | None = None) -> None:
    sal = secrets.token_hex(16)
    conn.execute("INSERT OR IGNORE INTO usuarios (id_usuario, usuario, nombre, rol, id_cliente, sal, hash_clave, creado) "
                 "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                 (f"USR-{usuario}", usuario, nombre, rol, id_cliente, sal, hash_clave(clave, sal),
                  datetime.now().isoformat(timespec="seconds")))


def _cuentas_iniciales(conn: sqlite3.Connection) -> None:
    with conn:
        for celular, id_cliente in CUENTAS_CLIENTE.items():
            fila = conn.execute("SELECT nombre_comercial FROM clientes WHERE id_cliente = ?", (id_cliente,)).fetchone()
            if fila:
                _crear_usuario(conn, celular, fila["nombre_comercial"], "cliente", CLAVE_CLIENTES, id_cliente)
        for usuario, nombre in CUENTAS_INTERNAS.items():
            _crear_usuario(conn, usuario, nombre, "interno", CLAVE_INTERNOS)


def asegurar_reposiciones(conn: sqlite3.Connection, fecha: date) -> None:
    """Una reposición didáctica por SKU sin ingreso planificado desde `fecha` (REP-SIM-…), para poder prometer saldos.

    Se llama con la fecha de negocio del portal (la fecha actual): si la fecha avanza y la reposición anterior ya
    pasó, se programa una nueva a `DIAS_REPOSICION_SIMULADA` días de hoy. Nunca duplica ni pisa una existente.
    """
    llegada = fecha + timedelta(days=DIAS_REPOSICION_SIMULADA)
    sufijo = "" if fecha == FECHA_PORTAL else f"-{llegada:%Y%m%d}"  # el ID del caso del examen no cambia
    with conn:
        for p in conn.execute("SELECT id_producto FROM productos WHERE estado_producto = 'Activo'").fetchall():
            existe = conn.execute("SELECT 1 FROM plan_reposicion WHERE id_producto = ? AND "
                                  "COALESCE(fecha_reprogramada, fecha_plan_original) >= ?",
                                  (p["id_producto"], fecha.isoformat())).fetchone()
            if not existe:
                conn.execute("INSERT OR IGNORE INTO plan_reposicion (id_reposicion, id_producto, id_almacen_origen, "
                             "id_almacen_destino, cantidad, fecha_plan_original, estado, sintetico) "
                             "VALUES (?, ?, 'ALM-002', 'ALM-001', ?, ?, 'Programada', 1)",
                             (f"REP-SIM-{p['id_producto']}{sufijo}", p["id_producto"], REPOSICION_SIMULADA_PAQ,
                              llegada.isoformat()))


def _reposiciones_simuladas(conn: sqlite3.Connection) -> None:
    asegurar_reposiciones(conn, FECHA_PORTAL)


def conectar_portal(ruta: Path | str | None = None) -> sqlite3.Connection:
    ruta = Path(ruta) if ruta not in (None, ":memory:") else ruta
    if isinstance(ruta, Path):
        ruta.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(ruta or RUTA_PORTAL), check_same_thread=False, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def abrir(ruta: Path | str | None = None) -> sqlite3.Connection:
    """Abre la base del portal; la crea con el seed solo si no existe (nunca reinicia pedidos ya hechos)."""
    ruta = ruta if ruta is not None else RUTA_PORTAL
    conn = conectar_portal(ruta)
    sin_erp = conn.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'clientes'").fetchone() is None
    if sin_erp:
        from sie.db import seed

        seed.crear_base(conn, FECHA_PORTAL)
        _reposiciones_simuladas(conn)
    conn.executescript(ESQUEMA_PORTAL)
    _cuentas_iniciales(conn)
    return conn


def reiniciar(ruta: Path | None = None) -> Path | None:
    """Respalda la base del portal (si existe) y la borra; la siguiente apertura la crea de nuevo."""
    ruta = Path(ruta or RUTA_PORTAL)
    if not ruta.is_file():
        return None
    respaldo = ruta.with_name(f"{ruta.stem}_respaldo_{datetime.now():%Y%m%d_%H%M%S}{ruta.suffix}")
    shutil.copy2(ruta, respaldo)
    ruta.unlink()
    return respaldo


def autenticar(conn: sqlite3.Connection, usuario: str, clave: str) -> dict | None:
    fila = conn.execute("SELECT * FROM usuarios WHERE usuario = ? AND activo = 1", (usuario.strip(),)).fetchone()
    if fila is None or not secrets.compare_digest(hash_clave(clave, fila["sal"]), fila["hash_clave"]):
        return None
    with conn:
        conn.execute("UPDATE usuarios SET ultimo_ingreso = ? WHERE id_usuario = ?",
                     (datetime.now().isoformat(timespec="seconds"), fila["id_usuario"]))
    return {"id_usuario": fila["id_usuario"], "usuario": fila["usuario"], "nombre": fila["nombre"],
            "rol": fila["rol"], "id_cliente": fila["id_cliente"]}
