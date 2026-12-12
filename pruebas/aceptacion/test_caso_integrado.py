"""Examen final · caso integrado PED-002: seis agentes coordinados por el orquestador.

Cada prueba corre el caso completo sobre una base en memoria (datos sintéticos) y contrasta con los valores del EP
(datos/seed) y con los calculados a mano en `pruebas/ESPERADO_VS_OBSERVADO_FINAL.md`.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from sie import caso as C
from sie.agentes.base import EstadoResultado, Evento
from sie.bitacora import BitacoraMemoria
from sie.config import cargar
from sie.orquestador import CONTINUIDAD, Orquestador
from sie.sistema import construir_sistema, preparar_base


def _sistema():
    cfg = cargar(entorno={}, ruta_env=Path(C.__file__).with_suffix(".no-existe"))  # modo reglas, sin .env
    conn = preparar_base(cfg, C.CORTE, ruta=":memory:")
    bit = BitacoraMemoria()
    return construir_sistema(cfg, conn, bitacora=bit), bit


@pytest.fixture(scope="module")
def normal():
    s, bit = _sistema()
    r = C.ejecutar(s, "normal")
    return s, bit, r


def test_todos_los_agentes_estan_registrados(normal):
    s, _, _ = normal
    estado = {f["agente"]: f["estado"] for f in s.orquestador.estado()}
    assert set(estado) == {"comercial", "cadena_suministro", "logistica", "finanzas_operativas", "ceo", "mantenimiento"}
    assert set(estado.values()) == {"implementado"}


def test_el_caso_normal_coincide_con_lo_esperado(normal):
    s, _, r = normal
    filas = C.verificar(s, r, "normal")
    no_conformes = [(f.nombre, f.esperado, f.observado) for f in filas if not f.conforme]
    assert not no_conformes
    assert len(filas) == 16


def test_los_seis_agentes_participan_en_orden(normal):
    _, _, r = normal
    agentes = []
    for p in r.pasos:
        if not agentes or agentes[-1] != p.resultado.agente:
            agentes.append(p.resultado.agente)
    assert agentes == ["mantenimiento", "cadena_suministro", "comercial", "logistica", "finanzas_operativas",
                       "cadena_suministro", "logistica", "finanzas_operativas", "ceo"]


def test_el_orquestador_deja_la_continuidad_en_la_bitacora(normal):
    _, bit, _ = normal
    reglas = {e.regla for e in bit.entradas if e.agente == "orquestador" and e.paso == "continuidad"}
    assert reglas == {"O1", "O2", "O3", "O4", "O5"}
    assert {r.regla for r in CONTINUIDAD if int(r.regla[1:]) <= 5} == reglas  # O6–O11: pedido del portal


def test_el_caso_termina_esperando_la_decision_gerencial(normal):
    _, _, r = normal
    assert [p.escalamiento.id_escalamiento for p in r.pendientes] == ["ESC-PED-002-K5"]
    final = r.pasos[-1].resultado
    assert final.agente == "ceo" and final.estado == EstadoResultado.ESPERA_HUMANO
    k = final.detalle["hechos"]
    assert (k["a_tiempo"], k["pedida"], k["dias_retraso"]) == (380, 600, 3)
    assert (k["venta_diferida"], k["paquetes_perdidos"], k["costo_prebuild"]) == ("4872.17", 240, "16.69")


def test_facturas_y_pagos_cuadran_al_centimo(normal):
    s, _, _ = normal
    c = s.conn
    total = c.execute("SELECT SUM(importe_total) FROM facturas_cab WHERE id_pedido = 'PED-002'").fetchone()[0]
    cobrado = c.execute("SELECT SUM(importe_aplicado) FROM pagos WHERE id_factura LIKE 'FAC-002%'").fetchone()[0]
    assert round(total, 2) == round(cobrado, 2) == 13287.74
    assert c.execute("SELECT estado_pedido FROM pedidos_cab WHERE id_pedido = 'PED-002'").fetchone()[0] == "Cerrado"


def test_inventario_no_se_duplica_con_el_seed(normal):
    s, _, _ = normal
    salidas = s.conn.execute("SELECT COUNT(*) FROM movimientos_inventario WHERE id_entrega LIKE 'ENT-002%'").fetchone()[0]
    assert salidas == 2  # solo las que registró logística (el seed del EP no se vuelve a cargar)


@pytest.mark.parametrize("variante,codigo,agente", [
    ("sin-pod", "SIN-POD", "logistica"),
    ("abono-sin-referencia", "ABONO-NO-CONCILIADO", "finanzas_operativas"),
])
def test_excepciones_escalan_a_una_persona(variante, codigo, agente):
    s, _, r = _sistema()[0], None, None
    r = C.ejecutar(s, variante)
    assert all(f.conforme for f in C.verificar(s, r, variante))
    paso = next(p for p in r.pasos if p.resultado.codigo == codigo)
    assert paso.resultado.agente == agente
    assert paso.resultado.estado == EstadoResultado.ESCALADO
    assert paso.resultado.escalamiento.responsable


def test_sin_pod_no_se_factura_el_segundo_tramo():
    s, _ = _sistema()
    C.ejecutar(s, "sin-pod")
    assert s.conn.execute("SELECT 1 FROM facturas_cab WHERE id_factura = 'FAC-002-2'").fetchone() is None
    assert s.conn.execute("SELECT estado_entrega FROM entregas_cab WHERE id_entrega = 'ENT-002-2'").fetchone()[0] == \
        "Pendiente de POD"


def test_si_el_cliente_rechaza_no_hay_pedido_ni_documentos():
    s, _ = _sistema()
    r = C.ejecutar(s, "rechaza")
    assert all(f.conforme for f in C.verificar(s, r, "rechaza"))
    for tabla in ("pedidos_cab", "entregas_cab", "facturas_cab"):
        col = "id_pedido"
        assert s.conn.execute(f"SELECT COUNT(*) FROM {tabla} WHERE {col} = 'PED-002'").fetchone()[0] == 0


def test_la_decision_gerencial_la_registra_una_persona():
    s, _ = _sistema()
    r = C.ejecutar(s, "normal", decision_ceo="A")
    assert not r.pendientes
    final = r.pasos[-1].resultado
    assert final.codigo == "DECISION-REGISTRADA"
    fila = s.conn.execute("SELECT estado, respuesta_humana FROM escalamientos WHERE id_escalamiento = 'ESC-PED-002-K5'").fetchone()
    assert tuple(fila) == ("Resuelto", "A")


def test_un_agente_no_puede_activar_a_otro_fuera_de_la_continuidad():
    class Tramposo:
        nombre = "mantenimiento"
        tipos_evento = frozenset({"orden_trabajo"})

        def manejar(self, evento):
            from sie.agentes.base import ResultadoAgente
            return ResultadoAgente(agente="mantenimiento", estado=EstadoResultado.COMPLETADO, mensaje="",
                                   detalle={"siguientes": [{"tipo": "factura", "fecha": "2026-10-03", "datos": {}}]})

    bit = BitacoraMemoria()
    caso = Orquestador(bit, [Tramposo()]).recorrer([Evento(tipo="orden_trabajo", fecha_negocio=date(2026, 10, 3))])
    assert len(caso.pasos) == 1
    assert any("rechazada" in e.resultado for e in bit.entradas)


def test_redaccion_llm_con_cifra_inventada_se_descarta():
    from sie.llm.redaccion_proceso import RedactorProceso

    class Falso:
        def redactar(self, sistema, usuario):
            return "Se facturaron S/ 9,999.99 al cliente."

    r = RedactorProceso(Falso())
    assert r("FAC-002 por S/ 8,415.57", {"total": "8415.57"}) is None
    assert "no respaldadas" in r.ultimo_aviso
