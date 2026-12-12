"""Genera el video base del examen final (5:00, 1920x1080) a partir de una ejecución real del caso.

Uso (desde la raíz del repositorio; requiere playwright con Chromium y ffmpeg, solo para generar el video):
    python docs/examen_final/video/generar_video.py [--sin-subtitulos] [--salida ruta.mp4]

Cada escena se dibuja en HTML con los datos de la bitácora del run, se captura como imagen y ffmpeg arma el MP4 con
la duración de cada escena. Los subtítulos son el guion de narración (docs/examen_final/video/GUION_VIDEO.md): el
grupo graba su voz encima. El minuto 1:00–4:00 sigue los 12 pasos del caso en el mismo orden que la bitácora.
"""

from __future__ import annotations

import argparse
import html
import json
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "producto"))

from sie import caso as C  # noqa: E402
from sie.bitacora import BitacoraMemoria  # noqa: E402
from sie.config import Config  # noqa: E402
from sie.sistema import construir_sistema, preparar_base  # noqa: E402

AG = {
    "mantenimiento": ("Mantenimiento", "#d97706"), "cadena_suministro": ("Cadena de suministro", "#0891b2"),
    "comercial": ("Comercial", "#dc2626"), "logistica": ("Logística", "#2563eb"),
    "finanzas_operativas": ("Finanzas operativas", "#059669"), "ceo": ("CEO", "#7c3aed"),
}
ORDEN = list(AG)

# Narración y contenido de cada paso (1:00–4:00). Cifras verificadas contra la ejecución (ver test al final).
PASOS = [
    dict(ag="mantenimiento", fecha="03/10", regla="O1 · evento externo", recibe="OT-2026-0107: 96 h en la llenadora ACT-LLN-01 (60 paq/día)",
         reglas=[("M1", "OT planificada", True), ("M2", "60 × 96 / 24 = 240 paquetes perdidos", True), ("M3", "afecta REP-2026-041", True)],
         entrega="IMPACTO-CAPACIDAD · −240 paquetes de PRD-001", sigue="Orquestador (O1) → cadena de suministro",
         voz="Uno. El 3 de octubre empieza la orden de trabajo 107: noventa y seis horas de parada en la llenadora. "
             "El agente de mantenimiento calcula doscientos cuarenta paquetes perdidos y el orquestador avisa a cadena de suministro."),
    dict(ag="cadena_suministro", fecha="03/10", regla="O1", recibe="REP-2026-041 · 240 paquetes previstos el 06/10",
         reglas=[("S1", "fin de OT 07/10 + 5 días = 12/10", True), ("S2", "ATP 462 < 540 necesarios", False)],
         entrega="Reposición al 12/10 · ALERTA-COBERTURA a Planeamiento CD", sigue="Queda registrada para el comercial",
         voz="Dos. Cadena de suministro mueve la reposición del 6 al 12 de octubre y detecta que el inventario no alcanza: "
             "alerta de quiebre a Planeamiento del CD."),
    dict(ag="comercial", fecha="07/10", regla="evento externo", recibe="Llamada de Los Olivos: 600 paquetes · COT-002-V02",
         reglas=[("C1–C4", "cliente, crédito, precio y 8 % aprobado", True), ("C5", "ATP 380 de 600 · causa OT-2026-0107", False)],
         entrega="ATP-PARCIAL: 380 el 09/10 + 220 el 12/10 · sin pedido", sigue="O5 → decide el Preventista 2",
         voz="Tres. El 7, Comercial Los Olivos pide seiscientos paquetes por teléfono. El ERP valida crédito, precio y descuento, "
             "pero el ATP es trescientos ochenta. Propone una entrega en dos partes y el caso espera a una persona."),
    dict(ag="comercial", fecha="08/10", regla="O5 · decisión humana", recibe="Preventista 2: el cliente acepta (ACEP-SOL-002-2)",
         reglas=[("R6", "parcial con aceptación registrada", True), ("C5b", "EV-05 con 380 + 220", True)],
         entrega="El ERP crea PED-002 · S/ 13 287,74", sigue="Orquestador (O2) → logística, un despacho por tramo",
         voz="Cuatro. El preventista confirma que el cliente acepta. Con esa evidencia el ERP, y solo el ERP, crea el pedido "
             "dos por trece mil doscientos ochenta y siete soles."),
    dict(ag="logistica", fecha="09/10", regla="O2", recibe="Tramo 1 de PED-002: 380 paquetes",
         reglas=[("L1", "stock 380 ≥ 380", True), ("L2", "llega 07:20, ventana 07:00–12:00", True), ("L3", "380 ≤ 400 del camión", True),
                 ("L4", "POD-002 firmado", True)],
         entrega="ENT-002 confirmada", sigue="Orquestador (O3) → finanzas",
         voz="Cinco. Logística verifica stock, la ventana del cliente, la capacidad del camión y la prueba de entrega firmada. "
             "Entrega trescientos ochenta paquetes."),
    dict(ag="finanzas_operativas", fecha="09/10", regla="O3", recibe="ENT-002 con POD-002",
         reglas=[("F1", "entrega con POD", True), ("F2", "380 × 20,40 − 8 % + IGV = S/ 8 415,57", True),
                 ("F4", "vence 24/10 (15 días)", True), ("F5", "exposición 66 % < 80 %", True)],
         entrega="FAC-002 · S/ 8 415,57", sigue="Cuenta por cobrar abierta",
         voz="Seis. Finanzas vuelve a revisar el POD y factura solo lo entregado: ocho mil cuatrocientos quince soles, "
             "con vencimiento el 24 de octubre."),
    dict(ag="cadena_suministro", fecha="12/10", regla="evento externo", recibe="Llega REP-2026-041 al CD",
         reglas=[("S3", "240 recibidos de 240", True), ("S4", "cubre los 220 de PED-002", True)],
         entrega="RECEPCION-CONFORME · stock liberado", sigue="Logística puede despachar el tramo 2",
         voz="Siete. El 12 llega el lote reprogramado. Cadena de suministro lo recibe y libera stock para el saldo del pedido."),
    dict(ag="logistica", fecha="12/10", regla="O2", recibe="Tramo 2 de PED-002: 220 paquetes",
         reglas=[("L1", "stock 240 ≥ 220", True), ("L4", "POD-002-2 firmado", True)],
         entrega="ENT-002-2 · pedido entregado completo", sigue="Orquestador (O3) → finanzas",
         voz="Ocho. Logística entrega los doscientos veinte paquetes restantes, otra vez con prueba de entrega."),
    dict(ag="finanzas_operativas", fecha="12/10", regla="O3", recibe="ENT-002-2 con POD-002-2",
         reglas=[("F2", "220 × 20,40 − 8 % + IGV = S/ 4 872,17", True), ("F3", "facturado 100 % del pedido", True)],
         entrega="FAC-002-2 · S/ 4 872,17 · vence 27/10", sigue="Pedido facturado completo",
         voz="Nueve. Segunda factura por cuatro mil ochocientos setenta y dos soles: el pedido queda facturado al cien por ciento, sin duplicar."),
    dict(ag="finanzas_operativas", fecha="24/10", regla="evento externo", recibe="Abono del banco · referencia SIM-F001-000002",
         reglas=[("F6", "referencia = FAC-002 e importe exacto", True)], entrega="Cobro aplicado", sigue="Falta el segundo cobro",
         voz="Diez. Llega el primer abono. Como la referencia y el importe coinciden con la factura, el agente lo concilia."),
    dict(ag="finanzas_operativas", fecha="27/10", regla="evento externo", recibe="Abono del banco · referencia SIM-F001-000009",
         reglas=[("F6", "conciliado con FAC-002-2", True), ("F7", "pedido cobrado completo", True)],
         entrega="PED-002 cerrado", sigue="Orquestador (O4) → CEO",
         voz="Once. Con el segundo abono el pedido queda cobrado y cerrado, y el orquestador pasa el caso al agente CEO."),
    dict(ag="ceo", fecha="27/10", regla="O4", recibe="PED-002 cobrado + bitácora del caso",
         reglas=[("K1", "380 de 600 a tiempo · OTIF no", False), ("K2", "S/ 4 872,17 diferidos 3 días", False),
                 ("K4", "causa raíz: OT-2026-0107", True), ("K5", "alternativas A, B y C", True)],
         entrega="Recomienda A · DECISION-GERENCIAL", sigue="O5 → decide la Gerencia de Operaciones",
         voz="Doce. El CEO mide el impacto: sesenta y tres por ciento a tiempo y ventas facturadas tres días tarde. Encuentra la "
             "causa raíz en la parada y propone alternativas. No decide: recomienda."),
]

INICIO = [
    dict(t=15, titulo="De la parada de la llenadora al cobro", sub="GE703 · G2 · Coca-Cola Perú / Arca Continental Lindley · seis agentes y un orquestador",
         puntos=["Canal tradicional: bodegas y mayoristas que piden por TUALI, preventa o teléfono",
                 "Un caso: el pedido PED-002 de Comercial Los Olivos", "Datos sintéticos · ejecución real de las reglas"],
         voz="Somos el grupo dos. Trabajamos Coca-Cola en el Perú, a través de Arca Continental Lindley, en el canal tradicional: "
             "bodegas y mayoristas que piden por TUALI, por preventa o por teléfono."),
    dict(t=15, titulo="El problema", sub="Una parada de mantenimiento llega hasta el cliente y la caja",
         puntos=["La llenadora de Inca Kola 500 ml se detiene 96 h por mantenimiento", "El CD se queda sin stock para un pedido grande",
                 "Sin integración: promesas a ciegas, entregas incompletas y cobros tarde"],
         voz="El problema: cuando una línea de producción para por mantenimiento, el impacto llega al cliente. Sin integración, "
             "el preventista promete lo que no hay y la venta se factura y se cobra tarde."),
    dict(t=15, titulo="El evento que inicia el caso", sub="03/10/2026 · OT-2026-0107",
         puntos=["Preventivo mayor de 96 h en ACT-LLN-01 (criticidad A)", "Cuatro días después: Los Olivos pide 600 paquetes por teléfono",
                 "COT-002-V02 · S/ 20,40 · 8 % de descuento aprobado"],
         voz="El caso empieza el 3 de octubre con la orden de trabajo 107. Cuatro días después, Comercial Los Olivos pide "
             "seiscientos paquetes de Inca Kola por teléfono."),
    dict(t=15, titulo="Resultado esperado", sub="Cómo sabremos que el caso está resuelto",
         puntos=["Una promesa realista y aceptada por el cliente", "Cada entrega con prueba de entrega, facturada y cobrada",
                 "Indicadores y una decisión para la gerencia · 16 de 16 verificaciones"],
         voz="Esperamos una promesa realista que el cliente acepte, entregas con evidencia facturadas y cobradas, y una "
             "decisión clara para la gerencia. Veamos cómo lo resuelven los agentes."),
]

FINAL = [
    dict(t=15, tipo="kpi", voz="Resultado: se entregaron trescientos ochenta de seiscientos a tiempo; el resto llegó tres días después. "
                              "Todo se facturó y cobró: trece mil doscientos ochenta y siete soles."),
    dict(t=15, tipo="verif", voz="La evidencia: una sola ejecución, registrada en la bitácora, coincide en dieciséis de dieciséis verificaciones "
                                "con el modelo del examen parcial y con el cálculo a mano."),
    dict(t=20, tipo="decision", voz="La decisión es de una persona: la Gerencia de Operaciones. El agente recomienda la opción A, producir antes "
                                   "doscientos cuarenta paquetes en cada parada, por unos diecisiete soles, frente a mil ciento veinte de margen en riesgo."),
    dict(t=10, tipo="limites", voz="Datos sintéticos, ERP y banco simulados, reglas reales. Las reglas deciden, la IA redacta y las personas aprueban. Gracias."),
]

CSS = """
*{box-sizing:border-box}body{margin:0;width:1920px;height:1080px;font-family:'Segoe UI',system-ui,Roboto,Arial,sans-serif;
background:#f6f7fb;color:#0f172a;overflow:hidden;position:relative}
.top{height:92px;background:linear-gradient(110deg,#7f0019,#c4001f 55%,#e4002b);color:#fff;display:flex;align-items:center;padding:0 56px;gap:24px}
.top b{font-size:28px}.top span{opacity:.85;font-size:22px}.top .t{margin-left:auto;font-size:22px;background:rgba(255,255,255,.18);padding:6px 16px;border-radius:999px}
.sub{position:absolute;left:0;right:0;bottom:0;background:rgba(15,23,42,.92);color:#fff;font-size:30px;line-height:1.35;padding:22px 80px 26px;text-align:center}
.prog{position:absolute;left:0;bottom:0;height:8px;background:#e4002b}
.c{padding:44px 64px}
h1{font-size:92px;margin:90px 0 14px}.lead{font-size:40px;color:#64748b;margin:0 0 60px}
.pt{font-size:46px;margin:30px 0;display:flex;gap:22px;align-items:flex-start}.pt i{flex:none;width:18px;height:18px;border-radius:50%;background:#e4002b;margin-top:16px}
.grid{display:grid;grid-template-columns:1.25fr .75fr;gap:40px;height:760px}
.card{background:#fff;border-radius:28px;box-shadow:0 18px 40px -22px rgba(15,23,42,.35);padding:34px 40px;border-left:14px solid var(--c)}
.hd{display:flex;align-items:center;gap:18px;margin-bottom:18px}.num{width:64px;height:64px;border-radius:50%;background:var(--c);color:#fff;display:grid;place-items:center;font-size:30px;font-weight:800}
.ag{font-size:42px;font-weight:800;color:var(--c)}.fe{margin-left:auto;font-size:30px;color:#64748b}
.lbl{font-size:20px;letter-spacing:.12em;text-transform:uppercase;color:#64748b;margin-top:22px}.val{font-size:36px;margin-top:6px}
.rg{display:flex;gap:14px;align-items:center;font-size:33px;margin:14px 0}.ch{font-weight:800;border-radius:12px;padding:4px 14px;font-size:24px}
.v{background:#dcfce7;color:#166534}.f{background:#fee2e2;color:#991b1b}
.out{margin-top:20px;background:#f8fafc;border-radius:18px;padding:18px 22px;font-size:32px;font-weight:700}
.next{margin-top:16px;font-size:28px;color:#9d174d;font-weight:700}
.pipe{background:#fff;border-radius:28px;padding:26px 28px;box-shadow:0 18px 40px -22px rgba(15,23,42,.35)}
.orq{background:#fdf2f8;border:2px solid #be185d;color:#9d174d;border-radius:18px;padding:14px 18px;font-size:24px;font-weight:700;text-align:center;margin-bottom:18px}
.st{display:flex;align-items:center;gap:16px;padding:12px 16px;border-radius:16px;margin:8px 0;font-size:27px;color:#94a3b8;border:3px solid transparent}
.st .d{width:22px;height:22px;border-radius:50%;background:#cbd5e1}.st.ok{color:#0f172a}.st.ok .d{background:var(--k)}
.st.on{border-color:var(--k);background:color-mix(in srgb,var(--k) 10%,white);color:#0f172a;font-weight:800;transform:scale(1.04)}
.st.on .d{background:var(--k)}.rr{margin-top:16px;font-size:23px;color:#64748b;text-align:center}
.kp{display:grid;grid-template-columns:repeat(4,1fr);gap:26px;margin-top:40px}.k{background:#fff;border-radius:26px;padding:30px;box-shadow:0 18px 40px -22px rgba(15,23,42,.35)}
.k .a{font-size:21px;letter-spacing:.1em;text-transform:uppercase;color:#64748b}.k .b{font-size:54px;font-weight:800;margin:10px 0}.k .s{font-size:25px;color:#64748b}
table{width:100%;border-collapse:collapse;font-size:21px;background:#fff;border-radius:20px;overflow:hidden}td,th{padding:5px 16px;border-bottom:1px solid #e5e7eb;text-align:left}
th{background:#0f172a;color:#fff;font-size:20px;text-transform:uppercase;letter-spacing:.08em}.ok2{color:#166534;font-weight:800}
.ops{display:grid;grid-template-columns:repeat(3,1fr);gap:26px;margin-top:30px}.op{background:#fff;border-radius:26px;padding:30px;font-size:28px;border:3px solid #e5e7eb}
.op b{font-size:34px;display:block;margin-bottom:10px}.op.r{border-color:#7c3aed;background:#faf5ff}.tag{display:inline-block;background:#7c3aed;color:#fff;border-radius:999px;font-size:20px;padding:4px 14px;margin-bottom:10px}
.bars{margin-top:34px}.bar{display:grid;grid-template-columns:560px 1fr 220px;gap:20px;align-items:center;font-size:27px;margin:12px 0}
.bar .x{height:26px;background:#eef2f7;border-radius:14px;overflow:hidden}.bar .x span{display:block;height:100%;border-radius:14px}.bar .y{font-weight:800;text-align:right}
"""


def _e(x):
    return html.escape(str(x))


def marco(contenido, seg, ini, fin, voz, subt, avance):
    s = f'<div class="sub">{_e(voz)}</div>' if subt else ""
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'<div class="top"><b>GE703 · G2 · Coca-Cola / ACL</b><span>{_e(seg)}</span><div class="t">{ini} – {fin}</div></div>'
            f'{contenido}{s}<div class="prog" style="width:{avance * 100:.2f}%"></div></body></html>')


def escena_inicio(e):
    pts = "".join(f'<div class="pt"><i></i><div>{_e(p)}</div></div>' for p in e["puntos"])
    return f'<div class="c"><h1>{_e(e["titulo"])}</h1><p class="lead">{_e(e["sub"])}</p>{pts}</div>'


def escena_paso(n, p):
    nombre, color = AG[p["ag"]]
    reglas = "".join(f'<div class="rg"><span class="ch {"v" if ok else "f"}">{"✔" if ok else "✖"} {_e(r)}</span>{_e(t)}</div>'
                     for r, t, ok in p["reglas"])
    actual = ORDEN.index(p["ag"])
    hechos = {PASOS[i]["ag"] for i in range(n)}
    pipe = "".join(
        f'<div class="st {"on" if k == p["ag"] else "ok" if k in hechos else ""}" style="--k:{c}"><span class="d"></span>{i + 1}. {_e(nm)}</div>'
        for i, (k, (nm, c)) in enumerate(AG.items()))
    _ = actual
    return (f'<div class="c"><div class="grid"><div class="card" style="--c:{color}"><div class="hd"><div class="num" style="width:auto;padding:0 22px;border-radius:999px">Paso {n}</div>'
            f'<div class="ag">{_e(nombre)}</div><div class="fe">{_e(p["fecha"])} · {_e(p["regla"])}</div></div>'
            f'<div class="lbl">Recibe</div><div class="val">{_e(p["recibe"])}</div><div class="lbl">Reglas del negocio</div>{reglas}'
            f'<div class="out">→ {_e(p["entrega"])}</div><div class="next">{_e(p["sigue"])}</div></div>'
            f'<div class="pipe"><div class="orq">Orquestador · O1 · O2 · O3 · O4 · O5</div>{pipe}'
            f'<div class="rr">Bitácora del run · reglas ✔ cumple · ✖ no cumple</div></div></div></div>')


def escena_final(e, k, filas):
    if e["tipo"] == "kpi":
        t = [("Entregado a tiempo", f"{k['a_tiempo']} / {k['pedida']}", f"{k['fill_rate_a_tiempo']:.0%} · OTIF no"),
             ("Venta diferida", "S/ 4 872,17", "facturada 3 días después"), ("Cobrado", "S/ 13 287,74", "100 % del pedido, conciliado"),
             ("Capacidad perdida", "240 paq", "OT-2026-0107 · 96 h")]
        ks = "".join(f'<div class="k"><div class="a">{a}</div><div class="b">{b}</div><div class="s">{s}</div></div>' for a, b, s in t)
        return (f'<div class="c"><h1 style="margin-top:40px">Resultado del caso</h1><p class="lead">Lo calcula el agente CEO con la base y la '
                f'bitácora del run</p><div class="kp">{ks}</div></div>')
    if e["tipo"] == "verif":
        rows = "".join(f'<tr><td>{_e(f.paso)}</td><td>{_e(AG.get(f.agente, (f.agente,))[0])}</td><td>{_e(f.nombre)}</td>'
                       f'<td>{_e(f.esperado)}</td><td>{_e(f.observado)}</td><td class="ok2">{"✔" if f.conforme else "✖"}</td></tr>' for f in filas)
        return (f'<div class="c" style="padding-top:26px"><h1 style="margin:0 0 6px;font-size:52px">Evidencia: '
                f'{sum(f.conforme for f in filas)} de {len(filas)} conformes</h1><p class="lead" style="margin-bottom:16px;font-size:26px">'
                f'Esperado (examen parcial y cálculo a mano) frente a observado (base después del recorrido)</p>'
                f'<table><tr><th>Paso</th><th>Agente</th><th>Verificación</th><th>Esperado</th><th>Observado</th><th></th></tr>{rows}</table></div>')
    if e["tipo"] == "decision":
        barras = [("Pre-producir 240 paquetes (opción A)", 16.69, "#7c3aed"), ("Margen en riesgo por parada", 1120.32, "#f59e0b"),
                  ("Venta en riesgo por parada (con IGV)", 5315.10, "#dc2626")]
        bs = "".join(f'<div class="bar"><div>{a}</div><div class="x"><span style="width:{max(v / 5315.10 * 100, 1):.1f}%;background:{c}">'
                     f'</span></div><div class="y">S/ {f"{v:,.2f}".replace(",", " ").replace(".", ",")}</div></div>' for a, v, c in barras)
        return ('<div class="c"><h1 style="margin-top:20px;font-size:60px">Decisión que toma una persona</h1><p class="lead" '
                'style="margin-bottom:10px">Gerencia de Operaciones · Comité S&amp;OP · el agente CEO recomienda, no decide</p>'
                f'<div class="bars">{bs}</div><div class="ops"><div class="op r"><span class="tag">Recomendada</span><b>A · Pre-producir</b>'
                'Stock de seguridad de 240 paquetes antes de cada parada de un activo A</div><div class="op"><b>B · Mantener</b>'
                'Aceptar entregas parciales y OTIF perdido</div><div class="op"><b>C · Mover paradas</b>A semanas de menor demanda; '
                'riesgo técnico</div></div></div>')
    return ('<div class="c"><h1>Real, sintético y simulado</h1><div class="pt"><i></i><div><b>Real:</b> reglas, cálculos y bitácora de '
            'cada ejecución (python -m sie caso)</div></div><div class="pt"><i></i><div><b>Sintético:</b> datos del modelo del examen '
            'parcial (datos/seed)</div></div><div class="pt"><i></i><div><b>Simulado:</b> ERP, CRM, banco, POD y decisiones de las personas'
            '</div></div><div class="pt"><i></i><div>Las reglas deciden · la IA interpreta y redacta · las personas aprueban</div></div></div>')


def mmss(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sin-subtitulos", action="store_true")
    ap.add_argument("--salida", type=Path, default=RAIZ / "salidas" / "GE703_EF_Video_G2_CocaCola_base.mp4")
    args = ap.parse_args()

    cfg = Config(modo="reglas")
    conn = preparar_base(cfg, C.CORTE, ruta=":memory:")
    sistema = construir_sistema(cfg, conn, bitacora=BitacoraMemoria())
    res = C.ejecutar(sistema, "normal")
    filas = C.verificar(sistema, res, "normal")
    assert all(f.conforme for f in filas), "el caso no está conforme: no se genera el video"
    assert [p.resultado.agente for p in res.pasos] == [p["ag"] for p in PASOS], "el guion no sigue el orden de la bitácora"
    k = sistema.agentes["ceo"].calcular(C.ID_PEDIDO)

    escenas = []
    for e in INICIO:
        escenas.append(("0:00–1:00 · Empresa, problema y evento", escena_inicio(e), e["t"], e["voz"]))
    for n, p in enumerate(PASOS, 1):
        escenas.append(("1:00–4:00 · Recorrido de los agentes", escena_paso(n, p), 15, p["voz"]))
    for e in FINAL:
        escenas.append(("4:00–5:00 · Resultado, evidencia y decisión", escena_final(e, k, filas), e["t"], e["voz"]))
    total = sum(e[2] for e in escenas)
    assert total == 300, total

    from playwright.sync_api import sync_playwright

    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        nav = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pagina = nav.new_page(viewport={"width": 1920, "height": 1080})
        lista, t = [], 0
        for i, (seg, cont, dur, voz) in enumerate(escenas):
            ruta = Path(tmp) / f"e{i:02d}.png"
            pagina.set_content(marco(cont, seg, mmss(t), mmss(t + dur), voz, not args.sin_subtitulos, (t + dur) / total))
            pagina.screenshot(path=str(ruta))
            lista.append((ruta, dur))
            t += dur
        nav.close()
        concat = Path(tmp) / "lista.txt"
        concat.write_text("".join(f"file '{r}'\nduration {d}\n" for r, d in lista) + f"file '{lista[-1][0]}'\n", encoding="utf-8")
        args.salida.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat), "-f", "lavfi",
                        "-i", "anullsrc=r=44100:cl=stereo", "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset",
                        "veryfast", "-crf", "20", "-c:a", "aac", "-shortest", "-t", str(total), str(args.salida)], check=True)
    # Guion de narración con tiempos (para grabar la voz)
    t, lineas = 0, []
    for seg, _, dur, voz in escenas:
        lineas.append(f"| {mmss(t)}–{mmss(t + dur)} | {voz} |")
        t += dur
    (Path(__file__).parent / "narracion_tiempos.md").write_text(
        "| Tiempo | Narración |\n|---|---|\n" + "\n".join(lineas) + "\n", encoding="utf-8")
    print(f"Video: {args.salida} · {total} s · {len(escenas)} escenas")


if __name__ == "__main__":
    main()
