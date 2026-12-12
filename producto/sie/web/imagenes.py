"""Imágenes referenciales de los productos de la tienda.

Son ilustraciones propias en SVG (envase, color del producto, volumen y unidades por paquete), sin logotipos ni
diseños de marca. Si el equipo tiene fotos propias, basta con dejarlas en `web/static/productos/` con el código del
producto como nombre (por ejemplo `PRD-001.jpg`): la tienda las usa en lugar de la ilustración.
"""

from __future__ import annotations

import random
from pathlib import Path

CARPETA = Path(__file__).parent / "static" / "productos"
EXTENSIONES = (".webp", ".png", ".jpg", ".jpeg", ".svg")
TIPOS = {".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
         ".svg": "image/svg+xml"}

#: envase, alto, ancho, líquido (claro, oscuro), etiqueta, tapa, fondo, volumen, unidades, gas
ESTILOS: dict[str, dict] = {
    "PRD-001": dict(envase="pet", h=150, w=56, liq=("#ffd84a", "#e0a100"), eti="#1f4fa8", tapa="#1f4fa8",
                    fondo="#f5c518", vol="500 ml", und=12, gas=True),
    "PRD-002": dict(envase="pet", h=150, w=56, liq=("#5a2814", "#1a0905"), eti="#d7141c", tapa="#d7141c",
                    fondo="#e11d2a", vol="500 ml", und=12, gas=True),
    "PRD-003": dict(envase="pet", h=178, w=72, liq=("#ffd84a", "#e0a100"), eti="#1f4fa8", tapa="#1f4fa8",
                    fondo="#f5c518", vol="1.5 L", und=6, gas=True),
    "PRD-004": dict(envase="pet", h=192, w=92, liq=("#5a2814", "#1a0905"), eti="#d7141c", tapa="#d7141c",
                    fondo="#e11d2a", vol="3 L", und=4, gas=True),
    "PRD-005": dict(envase="agua", h=158, w=58, liq=("#d9f3ff", "#8fd3f5"), eti="#0a8fc7", tapa="#6cc8f0",
                    fondo="#22b8e6", vol="625 ml", und=15, gas=False),
    "PRD-006": dict(envase="pet", h=150, w=56, liq=("#ffa23a", "#f05a00"), eti="#1e3a8a", tapa="#f97316",
                    fondo="#fb8a1e", vol="500 ml", und=12, gas=True),
    "PRD-007": dict(envase="deportiva", h=156, w=58, liq=("#ff5ba7", "#b0145e"), eti="#111827", tapa="#111827",
                    fondo="#ec4899", vol="500 ml", und=12, gas=False),
    "PRD-008": dict(envase="caja", h=150, w=74, liq=("#ffc27a", "#ff9a3c"), eti="#fff3d6", tapa="#fde68a",
                    fondo="#fb923c", vol="1 L", und=6, gas=False),
}


def archivo_propio(id_producto: str) -> Path | None:
    for ext in EXTENSIONES:
        p = CARPETA / f"{id_producto}{ext}"
        if p.is_file():
            return p
    return None


def url(id_producto: str) -> str:
    p = archivo_propio(id_producto)
    return f"/productos/{p.name}" if p else f"/productos/{id_producto}.svg"


def _botella(e: dict, cx: float, y0: float, escala: float, uid: str, frente: bool) -> str:
    h, w = e["h"] * escala, e["w"] * escala
    top = y0 - h
    cap_h, cap_w = h * (0.10 if e["envase"] == "deportiva" else 0.075), w * 0.38
    nw = w * 0.34
    yn = top + cap_h + h * 0.035
    ys = top + h * (0.30 if e["envase"] != "agua" else 0.26)
    l, r = cx - w / 2, cx + w / 2
    cintura = e["envase"] in ("pet", "deportiva")
    yc1, yc, yc2 = top + h * 0.62, top + h * 0.70, top + h * 0.78
    pinch = w * (0.09 if e["envase"] == "deportiva" else 0.05)
    lado_i = (f"L{l:.1f},{yc1:.1f} Q{l + pinch:.1f},{yc:.1f} {l:.1f},{yc2:.1f} " if cintura else "")
    lado_d = (f"L{r:.1f},{yc2:.1f} Q{r - pinch:.1f},{yc:.1f} {r:.1f},{yc1:.1f} " if cintura else "")
    d = (f"M{cx - nw / 2:.1f},{yn:.1f} C{cx - nw / 2:.1f},{yn + h * .1:.1f} {l:.1f},{ys - h * .12:.1f} {l:.1f},{ys:.1f} "
         f"{lado_i}L{l:.1f},{y0 - h * .07:.1f} Q{l:.1f},{y0:.1f} {l + w * .2:.1f},{y0:.1f} "
         f"L{r - w * .2:.1f},{y0:.1f} Q{r:.1f},{y0:.1f} {r:.1f},{y0 - h * .07:.1f} {lado_d}"
         f"L{r:.1f},{ys:.1f} C{r:.1f},{ys - h * .12:.1f} {cx + nw / 2:.1f},{yn + h * .1:.1f} {cx + nw / 2:.1f},{yn:.1f} Z")
    nivel = top + h * (0.24 if e["envase"] != "agua" else 0.2)
    eti_y, eti_h = top + h * 0.40, h * 0.19
    rnd = random.Random(uid)
    burbujas = "".join(
        f'<circle cx="{cx + rnd.uniform(-w * .32, w * .32):.1f}" cy="{rnd.uniform(nivel + 6, y0 - 8):.1f}" '
        f'r="{rnd.uniform(.8, 2.4) * escala:.1f}" fill="#fff" opacity="{rnd.uniform(.25, .6):.2f}"/>'
        for _ in range(14)) if e["gas"] else ""
    estrias = "".join(f'<path d="M{l:.1f},{top + h * f:.1f} Q{cx:.1f},{top + h * f + 5:.1f} {r:.1f},{top + h * f:.1f}" '
                      f'stroke="#fff" stroke-opacity=".35" fill="none" stroke-width="1.2"/>'
                      for f in (0.66, 0.74, 0.82, 0.9)) if e["envase"] == "agua" else ""
    tapa = (f'<rect x="{cx - cap_w / 2:.1f}" y="{top:.1f}" width="{cap_w:.1f}" height="{cap_h:.1f}" rx="{3 * escala:.1f}" '
            f'fill="{e["tapa"]}"/>'
            f'<rect x="{cx - cap_w / 2 - 1.5:.1f}" y="{top + cap_h - 1:.1f}" width="{cap_w + 3:.1f}" height="{3 * escala:.1f}" '
            f'rx="1.5" fill="{e["tapa"]}" opacity=".8"/>')
    if e["envase"] == "deportiva":
        tapa += (f'<rect x="{cx - cap_w * .22:.1f}" y="{top - h * .045:.1f}" width="{cap_w * .44:.1f}" height="{h * .05:.1f}" '
                 f'rx="2" fill="{e["tapa"]}" opacity=".9"/>')
    texto = (f'<text x="{cx:.1f}" y="{eti_y + eti_h * .64:.1f}" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" '
             f'font-weight="800" font-size="{max(8, w * .2):.1f}" fill="#fff" opacity=".95">{e["vol"]}</text>') if frente else ""
    return (f'<g opacity="{1 if frente else .5}"><defs><clipPath id="c{uid}"><path d="{d}"/></clipPath>'
            f'<linearGradient id="l{uid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{e["liq"][1]}"/>'
            f'<stop offset=".45" stop-color="{e["liq"][0]}"/><stop offset="1" stop-color="{e["liq"][1]}"/></linearGradient></defs>'
            f'<path d="{d}" fill="#ffffff" fill-opacity=".16"/>'
            f'<g clip-path="url(#c{uid})"><rect x="{l - 2:.1f}" y="{nivel:.1f}" width="{w + 4:.1f}" height="{y0 - nivel + 2:.1f}" '
            f'fill="url(#l{uid})"/>{burbujas}{estrias}'
            f'<rect x="{l - 2:.1f}" y="{eti_y:.1f}" width="{w + 4:.1f}" height="{eti_h:.1f}" fill="{e["eti"]}"/>'
            f'<rect x="{l - 2:.1f}" y="{eti_y + 3:.1f}" width="{w + 4:.1f}" height="1.6" fill="#fff" opacity=".55"/>'
            f'<rect x="{l - 2:.1f}" y="{eti_y + eti_h - 4.6:.1f}" width="{w + 4:.1f}" height="1.6" fill="#fff" opacity=".55"/>'
            f'<rect x="{l + w * .16:.1f}" y="{top:.1f}" width="{w * .1:.1f}" height="{h:.1f}" rx="4" fill="#fff" opacity=".28"/></g>'
            f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.4"/>{tapa}{texto}</g>')


def _caja(e: dict, cx: float, y0: float, escala: float, uid: str, frente: bool) -> str:
    h, w = e["h"] * escala, e["w"] * escala
    l, top, prof = cx - w / 2, y0 - h, w * 0.32
    techo = top - w * 0.22
    cara = f'<rect x="{l:.1f}" y="{top:.1f}" width="{w:.1f}" height="{h:.1f}" fill="url(#f{uid})"/>'
    lado = (f'<path d="M{l + w:.1f},{top:.1f} L{l + w + prof:.1f},{top - prof * .45:.1f} L{l + w + prof:.1f},{y0 - prof * .45:.1f} '
            f'L{l + w:.1f},{y0:.1f} Z" fill="{e["liq"][1]}" opacity=".85"/>')
    gablete = (f'<path d="M{l:.1f},{top:.1f} L{cx:.1f},{techo:.1f} L{l + w:.1f},{top:.1f} Z" fill="{e["tapa"]}"/>'
               f'<path d="M{l + w:.1f},{top:.1f} L{cx:.1f},{techo:.1f} L{cx + prof:.1f},{techo - prof * .45:.1f} '
               f'L{l + w + prof:.1f},{top - prof * .45:.1f} Z" fill="{e["tapa"]}" opacity=".7"/>'
               )
    fruta = (f'<circle cx="{cx:.1f}" cy="{top + h * .48:.1f}" r="{w * .22:.1f}" fill="#ffb07a"/>'
             f'<circle cx="{cx - w * .07:.1f}" cy="{top + h * .45:.1f}" r="{w * .1:.1f}" fill="#ffd0a6" opacity=".8"/>'
             f'<path d="M{cx:.1f},{top + h * .48 - w * .22:.1f} q{w * .12:.1f},{-w * .14:.1f} {w * .24:.1f},{-w * .04:.1f} '
             f'q{-w * .1:.1f},{w * .1:.1f} {-w * .24:.1f},{w * .04:.1f}" fill="#4caf50"/>')
    franja = (f'<rect x="{l:.1f}" y="{top + h * .74:.1f}" width="{w:.1f}" height="{h * .16:.1f}" fill="{e["eti"]}" opacity=".95"/>'
              + (f'<text x="{cx:.1f}" y="{top + h * .86:.1f}" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" '
                 f'font-weight="800" font-size="{w * .2:.1f}" fill="#c2410c">{e["vol"]}</text>' if frente else ""))
    return (f'<g opacity="{1 if frente else .5}"><defs><linearGradient id="f{uid}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{e["liq"][0]}"/><stop offset="1" stop-color="{e["liq"][1]}"/></linearGradient></defs>'
            f'{lado}{cara}{gablete}{fruta}{franja}'
            f'<rect x="{l + w * .08:.1f}" y="{top:.1f}" width="{w * .08:.1f}" height="{h:.1f}" fill="#fff" opacity=".25"/></g>')


def svg_producto(id_producto: str) -> str | None:
    e = ESTILOS.get(id_producto)
    if e is None:
        return None
    dibujar = _caja if e["envase"] == "caja" else _botella
    piso = 212
    atras = 0.84
    separacion = e["w"] * 0.78
    figuras = (dibujar(e, 160 - separacion, piso - 6, atras, f"{id_producto}a", False)
               + dibujar(e, 160 + separacion, piso - 6, atras, f"{id_producto}b", False)
               + dibujar(e, 160, piso, 1.0, f"{id_producto}c", True))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 240" role="img" '
            f'aria-label="Ilustración referencial del producto">'
            f'<defs><radialGradient id="bg{id_producto}" cx=".5" cy=".45" r=".5"><stop offset="0" stop-color="{e["fondo"]}" stop-opacity=".55"/>'
            f'<stop offset=".6" stop-color="{e["fondo"]}" stop-opacity=".14"/><stop offset="1" stop-color="{e["fondo"]}" stop-opacity="0"/>'
            f'</radialGradient></defs><ellipse cx="160" cy="120" rx="150" ry="110" fill="url(#bg{id_producto})"/>'
            f'<ellipse cx="160" cy="{piso + 4}" rx="{e["w"] * 1.9:.0f}" ry="9" fill="#000" opacity=".45"/>{figuras}'
            f'<g transform="translate(262,16)"><rect width="46" height="24" rx="12" fill="#000" opacity=".55"/>'
            f'<text x="23" y="16.5" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-weight="800" '
            f'font-size="12" fill="#fff">x{e["und"]}</text></g></svg>')
