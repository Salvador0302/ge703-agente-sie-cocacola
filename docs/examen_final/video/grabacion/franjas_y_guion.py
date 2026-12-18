import re, json
from PIL import Image, ImageDraw, ImageFont
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + {"b": "Inter-Bold.otf", "s": "Inter-SemiBold.otf", "r": "Inter-Regular.otf", "m": "Inter-Medium.otf"}[w], s)
W, H = 1920, 1080
TR = [  # (quien, tema, duracion)
    ("Salvador Barrionuevo", "Contexto, problema y evento", 50),
    ("Gianmarco Leandro", "El cliente pide en la tienda (hoy)", 65),
    ("José Cornejo", "Consulta: trazabilidad de los seis agentes", 65),
    ("David Urbano", "Caso del examen parcial: de la parada al cobro", 60),
    ("Gianmarco Leandro", "Evidencia verificable", 15),
    ("David Urbano", "La decisión es de una persona", 25),
    ("Salvador Barrionuevo", "Asistente con IA y cierre", 15),
]
def caja(d, xy, r, fill): d.rounded_rectangle(xy, r, fill=fill)
def lower(i):
    q, t, _ = TR[i]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f1, f2 = font("b", 30), font("m", 21)
    w = max(d.textlength(q, font=f1), d.textlength(f"Tramo {i+1} · {t}", font=f2)) + 64
    x0, y1 = 36, H - 34; y0 = y1 - 96
    caja(d, (x0, y0, x0 + w, y1), 16, (12, 12, 18, 215))
    d.rounded_rectangle((x0, y0, x0 + 8, y1), 4, fill=(228, 30, 43, 255))
    d.text((x0 + 32, y0 + 14), q, font=f1, fill=(255, 255, 255, 255))
    d.text((x0 + 32, y0 + 56), f"Tramo {i+1} · {t}", font=f2, fill=(190, 190, 200, 255))
    im.save(f"/tmp/vid2/ov/low{i+1}.png")
def titulo():
    im = Image.new("RGBA", (W, H), (8, 8, 12, 236)); d = ImageDraw.Draw(im)
    def c(txt, y, f, fill): d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=fill)
    c("GE703 · SISTEMAS INTEGRADOS EMPRESARIALES · EXAMEN FINAL", 330, font("s", 24), (239, 68, 68, 255))
    c("Agente SIE: de la parada de la llenadora al cobro", 400, font("b", 62), (255, 255, 255, 255))
    c("Seis agentes y un orquestador · Coca-Cola en el Perú (Arca Continental Lindley)", 500, font("m", 30), (210, 210, 220, 255))
    c("Grupo 2 · Barrionuevo · Cornejo · Leandro · Urbano", 590, font("r", 26), (170, 170, 185, 255))
    c("Datos sintéticos · ERP y CRM simulados", 640, font("r", 22), (140, 140, 155, 255))
    im.save("/tmp/vid2/ov/titulo.png")
def guion():
    s = open("/home/claude/ge703-agente-sie-cocacola/docs/examen_final/video/GUION_VIDEO.md", encoding="utf-8").read()
    partes = re.split(r"^## Tramo (\d)", s, flags=re.M)
    out = {}
    for k in range(1, len(partes), 2):
        n = int(partes[k]); cuerpo = partes[k + 1]
        txt = " ".join(l[1:].strip() for l in cuerpo.splitlines() if l.startswith(">") and l[1:].strip())
        out[n] = txt
    return out
def trozos(txt, maxc=118):
    frases = re.findall(r"[^.:;?!]+[.:;?!]?", txt)
    res, cur = [], ""
    for f in (x.strip() for x in frases if x.strip()):
        if cur and len(cur) + len(f) + 1 > maxc: res.append(cur); cur = f
        else: cur = (cur + " " + f).strip()
    if cur: res.append(cur)
    return res
def subt(texto, nombre):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font("s", 34)
    palabras, lineas, l = texto.split(), [], ""
    for p in palabras:
        if d.textlength(l + " " + p, font=f) > 1300 and l: lineas.append(l); l = p
        else: l = (l + " " + p).strip()
    lineas.append(l)
    h = 52 * len(lineas) + 36; y0 = H - 170 - h; x0 = (W - 1380) // 2
    caja(d, (x0, y0, x0 + 1380, y0 + h), 18, (0, 0, 0, 200))
    for j, ln in enumerate(lineas):
        d.text(((W - d.textlength(ln, font=f)) / 2, y0 + 18 + 52 * j), ln, font=f, fill=(255, 236, 160, 255))
    im.save(nombre)
for i in range(7): lower(i)
titulo()
g = guion(); plan = {}
for n, txt in g.items():
    dur = TR[n - 1][2]; ch = trozos(txt); total = sum(len(c) for c in ch)
    t, util = 0.6, dur - 1.2; lst = []
    for j, c in enumerate(ch):
        dd = util * len(c) / total; fn = f"/tmp/vid2/ov/sub{n}_{j}.png"; subt(c, fn); lst.append((round(t, 2), round(t + dd, 2), fn)); t += dd
    plan[n] = lst
json.dump(plan, open("/tmp/vid2/ov/plan.json", "w"), indent=0)
print({k: len(v) for k, v in plan.items()})
