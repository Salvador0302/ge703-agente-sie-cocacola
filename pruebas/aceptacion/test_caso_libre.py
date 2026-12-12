"""Caso libre: los mismos agentes con cualquier cotización aceptada; se verifican invariantes de negocio."""
from datetime import date

import pytest

from sie import caso as C
from sie.bitacora import BitacoraMemoria
from sie.config import Config
from sie.sistema import construir_sistema, preparar_base


def _correr(texto, **kw):
    cfg = Config(modo="reglas")
    conn = preparar_base(cfg, C.CORTE, ruta=":memory:")
    s = construir_sistema(cfg, conn, bitacora=BitacoraMemoria())
    r = C.ejecutar_libre(s, C.ParametrosLibres(texto=texto, **kw))
    return s, r, C.verificar_invariantes(s, r)


@pytest.mark.parametrize("texto,kw", [
    ("Bodega Virgen de Fátima confirma su cotización COT-007.", {"fecha_pedido": date(2026, 10, 5)}),
    ("Distribuidora Norte Chico confirma la cotización COT-009.", {"fecha_pedido": date(2026, 10, 10)}),
    ("Bodega Mi Barrio pide su cotización COT-006.", {"fecha_pedido": date(2026, 10, 5), "con_parada": False}),
    ("Llamada de Comercial Los Olivos: pide 600 paquetes de Inca Kola 500 ml.", {"fecha_pedido": date(2026, 10, 7)}),
])
def test_invariantes_se_cumplen(texto, kw):
    _, r, filas = _correr(texto, **kw)
    assert filas and all(f.conforme for f in filas), [(f.nombre, f.fuente) for f in filas if not f.conforme]
    assert any(p.resultado.codigo == "ABONO-CONCILIADO" for p in r.pasos)


def test_sin_pod_bloquea_la_factura():
    _, r, filas = _correr("Bodega Los Pinos confirma su cotización COT-008.", fecha_pedido=date(2026, 10, 7),
                          con_parada=False, con_pod=False)
    assert "FACTURA-BLOQUEADA" in [p.resultado.codigo for p in r.pasos]
    assert all(f.conforme for f in filas)


def test_cantidad_distinta_a_la_cotizacion_no_llega_al_erp():
    _, r, _ = _correr("Comercial Los Olivos pide 900 paquetes de Inca Kola.", fecha_pedido=date(2026, 10, 7))
    assert "NO-ENVIADA" in [p.resultado.codigo for p in r.pasos]
