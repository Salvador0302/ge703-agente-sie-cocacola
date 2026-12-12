"""Informe visual del caso integrado: un HTML autocontenido (sin internet, sin dependencias) para la demo y el video.

`python -m sie caso` lo escribe en `salidas/caso_PED-002_<variante>.html`. Muestra los indicadores del agente CEO, el
recorrido de los seis agentes con el orquestador, cada regla evaluada (V/F) desde la bitácora, el esperado frente a
observado y la decisión que queda para una persona. Incluye un modo presentación (botón ▶ o teclas ← →).
"""

from __future__ import annotations

import html
import json
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

from sie import __version__
from sie.config import RAIZ

AGENTES = [
    ("mantenimiento", "Mantenimiento", "#d97706", "OT → capacidad perdida"),
    ("cadena_suministro", "Cadena de suministro", "#0891b2", "Reposición y cobertura"),
    ("comercial", "Comercial", "#dc2626", "Pedido I8, ATP y promesa"),
    ("logistica", "Logística", "#2563eb", "Despacho, ventana y POD"),
    ("finanzas_operativas", "Finanzas operativas", "#059669", "Factura, cobro, conciliación"),
    ("ceo", "CEO", "#7c3aed", "Indicadores y decisión"),
]
COLOR = {a[0]: a[2] for a in AGENTES} | {"orquestador": "#be185d", "erp": "#64748b", "humano": "#0f172a"}
NOMBRE = {a[0]: a[1] for a in AGENTES} | {"orquestador": "Orquestador", "erp": "ERP simulado", "humano": "Persona"}
VARIANTE = {"normal": "Recorrido normal", "sin-pod": "Excepción: entrega sin POD",
            "abono-sin-referencia": "Excepción: abono sin referencia", "rechaza": "Excepción: el cliente rechaza"}


def _e(x: Any) -> str:
    return html.escape(str(x), quote=True)


def _soles(v: Any) -> str:
    return f"S/ {Decimal(str(v)):,.2f}"


def _dm(iso: str | date | None) -> str:
    if not iso:
        return "—"
    d = iso if isinstance(iso, date) else date.fromisoformat(str(iso)[:10])
    return d.strftime("%d/%m")


def _flujo_svg(pasos_por_agente: dict[str, str]) -> str:
    """Diagrama del recorrido: seis agentes en fila, el orquestador arriba con las reglas de continuidad."""
    w, h, n = 1100, 250, len(AGENTES)
    paso_x = w / n
    partes = [f'<svg viewBox="0 0 {w} {h}" class="flujo" role="img" aria-label="Recorrido de los agentes">',
              '<defs><marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
              '<path d="M0,0 L10,5 L0,10 z" fill="#94a3b8"/></marker></defs>',
              f'<rect x="20" y="14" width="{w - 40}" height="46" rx="14" fill="#fdf2f8" stroke="#be185d" stroke-width="1.5"/>',
              f'<text x="{w / 2}" y="35" text-anchor="middle" class="t-orq">Orquestador · enruta por tipo de evento y aplica la continuidad</text>',
              f'<text x="{w / 2}" y="52" text-anchor="middle" class="t-orq2">O1 mantenimiento→cadena · O2 pedido→logística · O3 entrega→finanzas · '
              f'O4 cobro→CEO · O5 pausa hasta la decisión de una persona</text>']
    for i, (clave, nombre, color, rol) in enumerate(AGENTES):
        cx = paso_x * i + paso_x / 2
        estado = pasos_por_agente.get(clave, "sin")
        relleno = {"ok": color, "alerta": "#f59e0b", "pendiente": "#f59e0b", "falla": "#ef4444"}.get(estado, "#cbd5e1")
        partes.append(f'<line x1="{cx}" y1="60" x2="{cx}" y2="98" stroke="#e2a3c7" stroke-dasharray="4 3"/>')
        partes.append(f'<g class="nodo" data-agente="{clave}"><rect x="{cx - 84}" y="100" width="168" height="92" rx="16" '
                      f'fill="white" stroke="{relleno}" stroke-width="3"/>'
                      f'<circle cx="{cx}" cy="100" r="15" fill="{relleno}"/><text x="{cx}" y="105" text-anchor="middle" '
                      f'class="t-num">{i + 1}</text>'
                      f'<text x="{cx}" y="140" text-anchor="middle" class="t-nom">{_e(nombre)}</text>'
                      f'<text x="{cx}" y="160" text-anchor="middle" class="t-rol">{_e(rol)}</text>'
                      f'<text x="{cx}" y="180" text-anchor="middle" class="t-est" fill="{relleno}">'
                      f'{ {"ok": "✔ completado", "alerta": "⚠ alerta", "pendiente": "● espera a una persona", "falla": "✖ escalado"}.get(estado, "— no interviene")}'
                      f'</text></g>')
        if i < n - 1:
            partes.append(f'<line x1="{cx + 85}" y1="146" x2="{cx + paso_x - 87}" y2="146" stroke="#94a3b8" '
                          f'stroke-width="2" marker-end="url(#fl)"/>')
    partes.append(f'<text x="{w / 2}" y="228" text-anchor="middle" class="t-pie">Las reglas deciden · la IA solo redacta '
                  f'(opcional) · las personas aprueban promesas, excepciones y la política final</text></svg>')
    return "".join(partes)


def _linea_tiempo_svg(pasos) -> str:
    """Línea de tiempo de negocio (03/10 → 27/10): un punto por paso, del color de su agente."""
    fechas = [p.evento.fecha_negocio for p in pasos]
    if not fechas:
        return ""
    d0, d1 = min(fechas), max(fechas)
    dias = max((d1 - d0).days, 1)
    w, x0, x1 = 1100, 60, 1040
    partes = [f'<svg viewBox="0 0 {w} 150" class="flujo" role="img" aria-label="Línea de tiempo del caso">',
              f'<line x1="{x0}" y1="70" x2="{x1}" y2="70" stroke="#cbd5e1" stroke-width="4" stroke-linecap="round"/>']
    vistos: dict[str, int] = {}
    for n, p in enumerate(pasos, 1):
        f = p.evento.fecha_negocio
        x = x0 + (f - d0).days / dias * (x1 - x0)
        k = vistos.get(f.isoformat(), 0)
        vistos[f.isoformat()] = k + 1
        y = 70 - k * 22 if k else 70
        color = COLOR.get(p.resultado.agente, "#334155")
        borde = "#f59e0b" if str(p.resultado.estado) in ("ESPERA_HUMANO",) else "#ef4444" if str(p.resultado.estado) in (
            "ESCALADO", "ERROR") else "white"
        partes.append(f'<g class="tp" data-paso="{n}"><circle cx="{x:.1f}" cy="{y}" r="11" fill="{color}" stroke="{borde}" '
                      f'stroke-width="3"><title>Paso {n} · {_dm(f)} · {_e(NOMBRE.get(p.resultado.agente, ""))} · '
                      f'{_e(p.resultado.codigo or "")}</title></circle><text x="{x:.1f}" y="{y + 4}" text-anchor="middle" '
                      f'class="t-tp">{n}</text></g>')
        if k == 0:
            partes.append(f'<text x="{x:.1f}" y="104" text-anchor="middle" class="t-fe">{_dm(f)}</text>')
    hitos = [("Parada OT-2026-0107", "2026-10-03"), ("Pedido 600 paq", "2026-10-07"), ("Entrega 1", "2026-10-09"),
             ("Lote y entrega 2", "2026-10-12"), ("Cobro 1", "2026-10-24"), ("Cobro 2 y CEO", "2026-10-27")]
    from datetime import date as _date
    for t, iso in hitos:
        f = _date.fromisoformat(iso)
        if d0 <= f <= d1:
            x = x0 + (f - d0).days / dias * (x1 - x0)
            partes.append(f'<text x="{x:.1f}" y="128" text-anchor="middle" class="t-hi">{_e(t)}</text>')
    partes.append("</svg>")
    return "".join(partes)


def construir_html(sistema, caso, filas, variante: str, run_id: str) -> str:
    from sie.caso import ID_PEDIDO, TITULO, resumen

    entradas = sistema.bitacora.leer(run_id=run_id)
    pasos = iter(caso.pasos)
    bloques: list[tuple[Any, list[Any]]] = []
    for e in entradas:
        if e.agente == "orquestador" and e.paso == "enrutar":
            bloques.append((next(pasos, None), []))
        elif bloques:
            bloques[-1][1].append(e)

    estado_agente: dict[str, str] = {}
    for p in caso.pasos:
        a, est, cod = p.resultado.agente, str(p.resultado.estado), p.resultado.codigo or ""
        nuevo = ("pendiente" if est == "ESPERA_HUMANO" else "falla" if est in ("ESCALADO", "ERROR", "CERRADO_SIN_PEDIDO")
                 else "alerta" if cod.startswith("ALERTA") else "ok")
        if a == "comercial" and est == "COMPLETADO":
            nuevo = "ok"
        prioridad = {"falla": 3, "pendiente": 2, "alerta": 1, "ok": 0}
        if a not in estado_agente or prioridad[nuevo] > prioridad[estado_agente[a]] or (a == "comercial" and nuevo == "ok"):
            estado_agente[a] = nuevo

    k = resumen(sistema, caso)["kpis"]
    conformes = sum(f.conforme for f in filas)

    # ------------------------------------------------------------------ KPI
    if k:
        facturado = Decimal(str(sistema.conn.execute(
            "SELECT COALESCE(SUM(importe_total), 0) FROM facturas_cab WHERE id_pedido = ?", (ID_PEDIDO,)).fetchone()[0]))
        por_facturar = Decimal(k["total_pedido"]) - facturado
        tiles = [
            ("Entregado a tiempo", f"{k['a_tiempo']} / {k['pedida']}", f"{k['fill_rate_a_tiempo']:.0%} del pedido · OTIF {'sí' if k['otif'] else 'no'}",
             k['fill_rate_a_tiempo']),
            (("Venta diferida", _soles(k["venta_diferida"]),
              f"facturada {k['dias_diferimiento']} días después de la promesa del {_dm(k['fecha_prometida'])}", None)
             if por_facturar <= 0 else
             ("Por facturar (bloqueado)", _soles(por_facturar), "entrega sin POD: finanzas no emite la factura (F1)", None)),
            ("Cobrado del pedido", _soles(k["cobrado"]), f"de {_soles(k['total_pedido'])} del pedido",
             float(Decimal(k["cobrado"]) / Decimal(k["total_pedido"]))),
            ("Capacidad perdida", f"{k['paquetes_perdidos']} paq", f"{k['id_ot']} · {k['horas_parada']} h en {k['id_activo']}", None),
        ]
    else:
        tiles = [("Pedido", "sin pedido" if variante == "rechaza" else "—", "el cliente rechazó la promesa alternativa", None)]
    html_tiles = "".join(
        f'<div class="kpi"><div class="kpi-t">{_e(t)}</div><div class="kpi-v">{_e(v)}</div><div class="kpi-s">{_e(s)}</div>'
        + (f'<div class="barra"><span style="width:{p * 100:.0f}%"></span></div>' if p is not None else "") + "</div>"
        for t, v, s, p in tiles)

    # ------------------------------------------------------------------ pasos
    items = []
    numero = 0
    for paso, lista in bloques:
        if paso is None:
            continue
        numero += 1
        r = paso.resultado
        a = r.agente
        origen = {"externo": "Evento externo", "decision": "Decisión de una persona"}.get(
            paso.origen, f"Orquestador · regla {paso.origen.split(':')[-1]}")
        reglas, otros = [], []
        for e in lista:
            if e.paso in ("resultado",):
                continue
            if e.agente == "orquestador":
                otros.append(f'<li class="orq"><b>Orquestador</b> {_e(e.regla or "")} · {_e(e.resultado)}</li>')
                continue
            if e.resultado.startswith(("V · ", "F · ")):
                ok = e.resultado.startswith("V")
                reglas.append(f'<li class="{"v" if ok else "f"}"><span class="chip {"cv" if ok else "cf"}">{"✔" if ok else "✖"} '
                              f'{_e(e.paso)}</span><span class="who" style="color:{COLOR.get(e.agente, "#334155")}">'
                              f'{_e(NOMBRE.get(e.agente, e.agente))}</span> {_e(e.resultado[4:])}</li>')
            else:
                esc = (f' <span class="esc">→ escala a {_e(e.escalado_a)}'
                       + (f" · límite {_dm(e.fecha_limite)}" if e.fecha_limite else "") + "</span>") if e.escalado_a else ""
                reglas.append(f'<li class="n"><span class="chip cn">{_e(e.paso)}</span><span class="who" style="color:'
                              f'{COLOR.get(e.agente, "#334155")}">{_e(NOMBRE.get(e.agente, e.agente))}</span> {_e(e.resultado)}{esc}</li>')
        est = str(r.estado)
        clase = "ok" if est == "COMPLETADO" else "wait" if est == "ESPERA_HUMANO" else "bad"
        escal = ""
        if r.escalamiento is not None:
            ops = "".join(f"<li>{_e(o)}</li>" for o in r.escalamiento.opciones)
            escal = (f'<div class="decide"><div class="decide-t">● Decide una persona: {_e(r.escalamiento.responsable)}'
                     f' · {_e(r.escalamiento.id_escalamiento)}</div><div>{_e(r.escalamiento.causa)}</div><ul>{ops}</ul></div>')
        items.append(
            f'<article class="paso" data-agente="{a}" style="--c:{COLOR.get(a, "#334155")}" id="p{numero}">'
            f'<div class="paso-l"><div class="fecha">{_dm(paso.evento.fecha_negocio)}</div><div class="punto">{numero}</div></div>'
            f'<div class="paso-c"><header><span class="ag">{_e(NOMBRE.get(a, a))}</span><span class="ev">{_e(paso.evento.tipo)}</span>'
            f'<span class="org">{_e(origen)}</span><span class="res {clase}">{_e(est)} · {_e(r.codigo or "sin código")}</span></header>'
            f'<p class="msg">{_e(r.mensaje)}</p>{escal}'
            f'<details{" open" if numero <= 0 else ""}><summary>Reglas y bitácora ({len(reglas)} registros)</summary>'
            f'<ul class="reglas">{"".join(reglas)}</ul><ul class="reglas">{"".join(otros)}</ul></details></div></article>')

    # ------------------------------------------------------------------ esperado vs observado
    filas_html = "".join(
        f'<tr><td>{_e(f.paso)}</td><td><span class="dot" style="background:{COLOR.get(f.agente, "#334155")}"></span>'
        f'{_e(NOMBRE.get(f.agente, f.agente))}</td><td>{_e(f.nombre)}</td><td class="mono">{_e(f.esperado)}</td>'
        f'<td class="mono">{_e(f.observado)}</td><td class="muted">{_e(f.fuente)}</td>'
        f'<td><span class="pill {"pv" if f.conforme else "pf"}">{"Conforme" if f.conforme else "No conforme"}</span></td></tr>'
        for f in filas)

    # ------------------------------------------------------------------ decisión gerencial
    decision = ""
    if k and any(p.escalamiento and p.escalamiento.id_escalamiento.endswith("-K5") for p in caso.pendientes):
        maximo = float(Decimal(k["venta_en_riesgo"]))
        barras = [("Costo de pre-producir 240 paquetes (opción A)", float(Decimal(k["costo_prebuild"])), "#7c3aed"),
                  ("Costo financiero de la venta diferida en este caso", float(Decimal(k["costo_diferimiento"])), "#0891b2"),
                  ("Margen bruto en riesgo por parada", float(Decimal(k["margen_en_riesgo"])), "#f59e0b"),
                  ("Venta en riesgo por parada (con IGV)", maximo, "#dc2626")]
        decision = ('<section class="card"><h2>Decisión que toma una persona</h2><p class="lead">El agente CEO compara alternativas '
                    'para la próxima parada planificada de un activo crítico y <b>recomienda</b>; la Gerencia de Operaciones '
                    'decide en el Comité S&amp;OP.</p><div class="cmp">'
                    + "".join(f'<div class="cmp-f"><div class="cmp-t">{_e(t)}</div><div class="cmp-b"><span style="width:'
                              f'{max(v / maximo * 100, 0.8):.1f}%;background:{c}"></span></div><div class="cmp-v">{_soles(v)}</div></div>'
                              for t, v, c in barras)
                    + '</div><div class="ops"><div class="op rec"><b>A · Pre-producir</b><span>Recomendada</span><p>Antes de cada '
                    f'parada planificada de un activo A, producir {k["paquetes_perdidos"]} paquetes de stock de seguridad. Costo ≈ '
                    f'{_soles(k["costo_prebuild"])} por parada ({k["dias_stock_prebuild"]} días en el CD). Supone holgura de la línea antes de la parada.</p></div>'
                    '<div class="op"><b>B · Mantener la política</b><p>Aceptar entregas parciales: OTIF perdido y '
                    f'{_soles(k["venta_diferida"])} de venta diferida como en este caso.</p></div>'
                    '<div class="op"><b>C · Mover las paradas</b><p>Programarlas en semanas de menor demanda; requiere validar el '
                    'riesgo técnico con mantenimiento.</p></div></div></section>')

    datos_js = json.dumps({"pasos": numero})
    titulo = f"{TITULO} · {VARIANTE.get(variante, variante)}"
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_e(titulo)}</title>
<style>
:root{{--bg:#f6f7fb;--card:#fff;--ink:#0f172a;--mut:#64748b;--line:#e5e7eb;--red:#e4002b}}
*{{box-sizing:border-box}}body{{margin:0;font:15px/1.5 "Segoe UI",system-ui,-apple-system,Roboto,Helvetica,Arial,sans-serif;color:var(--ink);background:var(--bg)}}
.top{{background:linear-gradient(120deg,#7f0019 0%,#c4001f 45%,#e4002b 100%);color:#fff;padding:34px 48px 90px;position:relative;overflow:hidden}}
.top:after{{content:"";position:absolute;right:-120px;top:-120px;width:420px;height:420px;border-radius:50%;background:rgba(255,255,255,.08)}}
.top .eyebrow{{text-transform:uppercase;letter-spacing:.14em;font-size:12px;opacity:.85}}
.top h1{{margin:6px 0 8px;font-size:30px;line-height:1.2;font-weight:700;max-width:900px}}
.top .meta{{opacity:.9;font-size:13px}} .tag{{display:inline-block;background:rgba(255,255,255,.18);border-radius:999px;padding:3px 11px;margin-right:6px}}
main{{max-width:1180px;margin:-62px auto 60px;padding:0 24px;position:relative}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px}}
.kpi{{background:var(--card);border-radius:18px;padding:18px 20px;box-shadow:0 10px 30px -12px rgba(15,23,42,.25)}}
.kpi-t{{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--mut)}} .kpi-v{{font-size:28px;font-weight:700;margin:4px 0}}
.kpi-s{{font-size:13px;color:var(--mut)}} .barra{{height:6px;background:#eef2f7;border-radius:9px;margin-top:10px;overflow:hidden}}
.barra span{{display:block;height:100%;background:linear-gradient(90deg,#e4002b,#ff6b6b);border-radius:9px}}
.card{{background:var(--card);border-radius:18px;padding:24px 26px;margin-top:22px;box-shadow:0 4px 18px -10px rgba(15,23,42,.18)}}
h2{{margin:0 0 6px;font-size:20px}} .lead{{color:var(--mut);margin:0 0 14px}}
.flujo{{width:100%;height:auto}} .t-orq{{font-weight:700;font-size:15px;fill:#9d174d}} .t-orq2{{font-size:11.5px;fill:#9d174d}}
.t-num{{fill:#fff;font-weight:700;font-size:13px}} .t-nom{{font-weight:700;font-size:14px;fill:#0f172a}} .t-rol{{font-size:11px;fill:#64748b}}
.t-est{{font-size:12px;font-weight:600}} .t-tp{{fill:#fff;font-size:10px;font-weight:700;pointer-events:none}}
.t-fe{{font-size:12px;fill:#334155;font-weight:600}} .t-hi{{font-size:11.5px;fill:#64748b}} .tp{{cursor:pointer}}
.tp.on circle{{r:15;stroke:#0f172a}} .nodo.on rect{{filter:drop-shadow(0 6px 12px rgba(15,23,42,.35))}} .nodo.on{{transform:translateY(-4px)}} .t-pie{{font-size:12px;fill:#64748b}} .nodo{{cursor:pointer;transition:transform .2s}} .nodo:hover{{transform:translateY(-3px)}}
.bar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:4px 0 16px}}
.fil{{border:1px solid var(--line);background:#fff;border-radius:999px;padding:6px 12px;cursor:pointer;font:inherit;font-size:13px}}
.fil.on{{background:#0f172a;color:#fff;border-color:#0f172a}} .fil i{{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px}}
.play{{margin-left:auto;background:var(--red);color:#fff;border:0;border-radius:999px;padding:8px 16px;font:inherit;font-weight:600;cursor:pointer}}
.paso{{display:grid;grid-template-columns:78px 1fr;gap:0;position:relative}}
.paso-l{{position:relative;display:flex;flex-direction:column;align-items:center}} .paso-l:before{{content:"";position:absolute;top:0;bottom:0;width:2px;background:var(--line)}}
.fecha{{position:relative;background:var(--bg);font-size:12px;color:var(--mut);margin-top:16px;padding:2px 0}}
.punto{{position:relative;width:30px;height:30px;border-radius:50%;background:var(--c);color:#fff;display:grid;place-items:center;font-weight:700;font-size:13px;box-shadow:0 0 0 5px var(--bg)}}
.paso-c{{background:#fff;border:1px solid var(--line);border-left:5px solid var(--c);border-radius:14px;padding:14px 18px;margin:10px 0;transition:box-shadow .25s,transform .25s}}
.paso.foco .paso-c{{box-shadow:0 0 0 3px color-mix(in srgb,var(--c) 35%,transparent),0 14px 30px -14px rgba(15,23,42,.35);transform:translateX(4px)}}
.paso.oculto{{display:none}}
header{{display:flex;flex-wrap:wrap;gap:8px;align-items:center}} .ag{{font-weight:700;color:var(--c)}}
.ev{{font-family:ui-monospace,Consolas,monospace;font-size:12px;background:#f1f5f9;border-radius:6px;padding:2px 7px}}
.org{{font-size:12px;color:var(--mut)}} .res{{margin-left:auto;font-size:12px;font-weight:700;border-radius:999px;padding:3px 10px}}
.res.ok{{background:#dcfce7;color:#166534}} .res.wait{{background:#fef3c7;color:#92400e}} .res.bad{{background:#fee2e2;color:#991b1b}}
.msg{{margin:8px 0 6px}} details summary{{cursor:pointer;color:var(--mut);font-size:13px}}
.reglas{{list-style:none;padding:0;margin:8px 0 0;font-size:13.5px}} .reglas li{{padding:5px 0;border-top:1px dashed var(--line)}}
.chip{{display:inline-block;font-size:12px;font-weight:600;border-radius:7px;padding:1px 8px;margin-right:8px}}
.cv{{background:#dcfce7;color:#166534}} .cf{{background:#fee2e2;color:#991b1b}} .cn{{background:#f1f5f9;color:#334155}}
.who{{font-size:12px;font-weight:600;margin-right:6px}} .esc{{color:#b45309;font-weight:600}} li.orq{{color:#9d174d}}
.decide{{background:#fffbeb;border:1px solid #fcd34d;border-radius:12px;padding:10px 14px;margin:8px 0;font-size:14px}}
.decide-t{{font-weight:700;color:#92400e}} .decide ul{{margin:6px 0 0 18px;padding:0}}
table{{width:100%;border-collapse:collapse;font-size:13.5px}} th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line)}}
th{{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--mut)}} .mono{{font-family:ui-monospace,Consolas,monospace}}
.muted{{color:var(--mut);font-size:12.5px}} .dot{{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:7px}}
.pill{{font-size:12px;font-weight:700;border-radius:999px;padding:3px 10px}} .pv{{background:#dcfce7;color:#166534}} .pf{{background:#fee2e2;color:#991b1b}}
.score{{font-size:40px;font-weight:800;color:#166534}}
.cmp-f{{display:grid;grid-template-columns:330px 1fr 120px;gap:12px;align-items:center;margin:8px 0}}
.cmp-t{{font-size:13.5px}} .cmp-b{{height:14px;background:#f1f5f9;border-radius:9px;overflow:hidden}} .cmp-b span{{display:block;height:100%;border-radius:9px}}
.cmp-v{{font-weight:700;text-align:right}}
.ops{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin-top:18px}}
.op{{border:1px solid var(--line);border-radius:14px;padding:14px 16px}} .op p{{margin:6px 0 0;color:var(--mut);font-size:13.5px}}
.op.rec{{border:2px solid #7c3aed;background:#faf5ff}} .op span{{float:right;font-size:11px;font-weight:700;background:#7c3aed;color:#fff;border-radius:999px;padding:2px 9px}}
.pie{{font-size:13px;color:var(--mut)}} .pie code{{background:#f1f5f9;border-radius:5px;padding:1px 6px}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:18px}} @media (max-width:800px){{.grid2{{grid-template-columns:1fr}}.cmp-f{{grid-template-columns:1fr}}}}
@media print{{.bar,.play{{display:none}}details{{display:block}}.top{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}}}
</style></head><body>
<div class="top"><div class="eyebrow">GE703 Sistemas Integrados Empresariales · G2 · Coca-Cola / Arca Continental Lindley · Agente SIE {__version__}</div>
<h1>{_e(TITULO)}</h1>
<div class="meta"><span class="tag">{_e(VARIANTE.get(variante, variante))}</span><span class="tag">{numero} pasos · 6 agentes + orquestador</span>
<span class="tag">{conformes}/{len(filas)} verificaciones conformes</span><span class="tag">modo {_e(sistema.config.modo)}</span>
<span class="tag">run {_e(run_id)}</span><span class="tag">datos sintéticos</span></div></div>
<main>
<div class="kpis">{html_tiles}</div>
<section class="card"><h2>Recorrido integrado</h2><p class="lead">Un evento inicia el caso (la parada de la llenadora) y el orquestador
lo lleva de un proceso al siguiente con reglas de continuidad. Cada agente recibe información, aplica reglas del negocio y entrega un
resultado que usa el siguiente.</p>{_flujo_svg(estado_agente)}
<h2 style="margin-top:18px">Línea de tiempo del negocio</h2><p class="lead">Del 03/10 al 27/10: cada punto es un paso
(color del agente; borde ámbar = espera a una persona, rojo = escalado).</p>{_linea_tiempo_svg(caso.pasos)}</section>
<section class="card"><h2>Paso a paso, desde la bitácora</h2>
<p class="lead">Cada regla evaluada queda con su resultado (✔ cumple · ✖ no cumple), los IDs y a quién se escala. Haga clic en un agente
del diagrama o en un filtro; use ▶ o las teclas ← → para presentar.</p>
<div class="bar"><button class="fil on" data-f="*">Todos</button>{"".join(f'<button class="fil" data-f="{a}"><i style="background:{c}"></i>{_e(n)}</button>' for a, n, c, _ in AGENTES)}
<button class="fil" id="abrir">Ver todas las reglas</button><button class="play" id="play">▶ Presentar</button></div>
{"".join(items)}
</section>
{decision}
<section class="card"><div class="grid2"><div><h2>Esperado frente a observado</h2><p class="lead">Lo esperado viene del modelo del examen
parcial (datos/seed) y del cálculo a mano; lo observado, de la base después del recorrido.</p></div>
<div style="text-align:right"><div class="score">{conformes}/{len(filas)}</div><div class="muted">verificaciones conformes</div></div></div>
<table><thead><tr><th>Paso</th><th>Agente</th><th>Verificación</th><th>Esperado</th><th>Observado</th><th>Fuente</th><th>Estado</th></tr></thead>
<tbody>{filas_html}</tbody></table></section>
<section class="card pie"><h2>Datos, simulación y límites</h2>
<div class="grid2"><div><p><b>Real:</b> la ejecución de las reglas, los cálculos y la bitácora de este run ({_e(run_id)}).<br>
<b>Sintético:</b> clientes, precios, pedidos, la OT-2026-0107, el plan de reposición y la capacidad (datos/seed, escala didáctica).<br>
<b>Simulado:</b> la llamada del cliente, la firma del POD, la llegada del lote, los abonos del banco y las decisiones de las personas
(guion en <code>producto/sie/caso.py</code>). El ERP y el CRM son simulados en SQLite; no hay conexión con SAP ni con TUALI.</p></div>
<div><p><b>IA generativa:</b> opcional (modo <code>llm</code>, Gemini o Claude). Solo interpreta el pedido y redacta explicaciones; toda cifra
redactada se verifica contra los hechos. Las decisiones las toman las reglas y las personas.<br>
<b>Reproducir:</b> <code>cd producto</code> · <code>python -m sie caso</code> · variantes <code>--variante sin-pod</code>,
<code>abono-sin-referencia</code>, <code>rechaza</code>.<br><b>Supuestos:</b> <code>producto/sie/supuestos.py</code> · reglas:
<code>procesos/REGLAS_FINAL.md</code>.</p></div></div></section>
</main>
<script>
const D={datos_js};
const pasos=[...document.querySelectorAll('.paso')];
function filtrar(f){{document.querySelectorAll('.fil[data-f]').forEach(b=>b.classList.toggle('on',b.dataset.f===f));
 pasos.forEach(p=>p.classList.toggle('oculto',f!=='*'&&p.dataset.agente!==f));}}
document.querySelectorAll('.fil[data-f]').forEach(b=>b.onclick=()=>filtrar(b.dataset.f));
document.querySelectorAll('.nodo').forEach(n=>n.onclick=()=>{{filtrar(n.dataset.agente);document.querySelector('.bar').scrollIntoView({{behavior:'smooth'}});}});
let abiertos=false;document.getElementById('abrir').onclick=()=>{{abiertos=!abiertos;document.querySelectorAll('details').forEach(d=>d.open=abiertos);}};
let i=-1,t=null;function foco(n){{i=Math.max(0,Math.min(pasos.length-1,n));pasos.forEach((p,k)=>p.classList.toggle('foco',k===i));
 const p=pasos[i];p.querySelector('details').open=true;p.scrollIntoView({{behavior:'smooth',block:'center'}});
 document.querySelectorAll('.nodo').forEach(n=>n.classList.toggle('on',n.dataset.agente===p.dataset.agente));
 document.querySelectorAll('.tp').forEach(t=>t.classList.toggle('on',+t.dataset.paso===i+1));}}
document.querySelectorAll('.tp').forEach(t=>t.onclick=()=>{{filtrar('*');foco(+t.dataset.paso-1);}});
document.getElementById('play').onclick=function(){{filtrar('*');if(t){{clearInterval(t);t=null;this.textContent='▶ Presentar';return;}}
 this.textContent='❚❚ Pausa';if(i>=pasos.length-1)i=-1;foco(i+1);t=setInterval(()=>{{if(i>=pasos.length-1){{clearInterval(t);t=null;
 document.getElementById('play').textContent='▶ Presentar';return;}}foco(i+1);}},4500);}};
document.addEventListener('keydown',e=>{{if(e.key==='ArrowRight'||e.key===' '){{e.preventDefault();foco(i+1);}}if(e.key==='ArrowLeft'){{e.preventDefault();foco(i-1);}}}});
</script></body></html>"""


def escribir_reporte(sistema, caso, filas, variante: str, run_id: str, carpeta: Path | None = None) -> Path:
    carpeta = carpeta or RAIZ / "salidas"
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / f"caso_PED-002_{variante}.html"
    ruta.write_text(construir_html(sistema, caso, filas, variante, run_id), encoding="utf-8")
    return ruta
