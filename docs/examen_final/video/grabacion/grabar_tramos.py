"""Graba los tramos 1-6 de la app real (CDP screencast) con tiempos exactos."""
import os, sys, threading, time, json, base64
DB = "/tmp/vid2/portal.sqlite3"
os.environ["SIE_FECHA_PORTAL"] = "2026-12-18"
os.environ["AGENT_MODE"] = "reglas"
os.environ["SIE_PORTAL_DB"] = DB
for k in ("GEMINI_API_KEY", "ANTHROPIC_API_KEY", "LLM_PROVEEDOR"): os.environ.pop(k, None)
if os.path.exists(DB): os.remove(DB)
sys.path.insert(0, "/home/claude/ge703-agente-sie-cocacola/producto"); sys.path.insert(0, "/tmp/vid2")
from sie.web import servidor
from sie.portal import base as _b
import previas
print("previas", previas.hacer(_b.abrir()))
threading.Thread(target=servidor.servir, kwargs={"puerto": 8821, "abrir": False}, daemon=True).start()
time.sleep(2)
from playwright.sync_api import sync_playwright
U = "http://127.0.0.1:8821"
OUT = "/tmp/vid2/rec"; os.makedirs(OUT, exist_ok=True)
SHOTS = len(sys.argv) > 1 and sys.argv[1] == "shots"
DUR = [50, 65, 65, 60, 15, 25]

INIT = r"""
(()=>{const of=window.fetch;window.fetch=async function(u,o){if(String(u).includes('/api/tienda/pedido')&&window.__retraso){await new Promise(z=>setTimeout(z,window.__retraso))}return of.apply(this,arguments)};
addEventListener('DOMContentLoaded',()=>{const c=document.createElement('div');c.id='__cur';c.style.cssText='position:fixed;z-index:2147483647;left:0;top:0;width:22px;height:22px;pointer-events:none;transform:translate(-3px,-2px);transition:none';
c.innerHTML='<svg width="22" height="22" viewBox="0 0 24 24"><path d="M3 2l7 19 2.6-7.6L20 11z" fill="#fff" stroke="#111" stroke-width="1.5" stroke-linejoin="round"/></svg>';document.body.appendChild(c);
const p=JSON.parse(sessionStorage.getItem('__pos')||'[700,450]');c.style.left=p[0]+'px';c.style.top=p[1]+'px';
addEventListener('mousemove',e=>{c.style.left=e.clientX+'px';c.style.top=e.clientY+'px';sessionStorage.setItem('__pos',JSON.stringify([e.clientX,e.clientY]))},true);
addEventListener('mousedown',e=>{const r=document.createElement('div');r.style.cssText=`position:fixed;z-index:2147483646;left:${e.clientX-18}px;top:${e.clientY-18}px;width:36px;height:36px;border-radius:50%;border:3px solid #fbbf24;pointer-events:none;transition:all .45s ease-out;opacity:1`;document.body.appendChild(r);requestAnimationFrame(()=>{r.style.transform='scale(1.8)';r.style.opacity='0'});setTimeout(()=>r.remove(),600)},true)})})();
"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--force-device-scale-factor=1.2"])
    ctx = b.new_context(viewport={"width": 1600, "height": 900}, device_scale_factor=1.2)
    ctx.add_init_script(INIT)
    pg = ctx.new_page()
    frames = []
    cdp = ctx.new_cdp_session(pg)
    def on_frame(ev):
        frames.append((ev["metadata"]["timestamp"], ev["data"]))
        try: cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
        except Exception: pass
    cdp.on("Page.screencastFrame", on_frame)
    pos = [700, 450]
    def mover(x, y, pasos=28):
        pg.mouse.move(x, y, steps=pasos); pos[:] = [x, y]
    def ir(sel_or_loc, click=True, pasos=28):
        loc = pg.locator(sel_or_loc) if isinstance(sel_or_loc, str) else sel_or_loc
        loc = loc.first
        loc.scroll_into_view_if_needed()
        bb = loc.bounding_box()
        mover(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2, pasos)
        pg.wait_for_timeout(250)
        if click: pg.mouse.down(); pg.wait_for_timeout(90); pg.mouse.up()
    def suave(js_el_expr, block="start", extra=0):
        pg.evaluate(f"(()=>{{const e={js_el_expr};const y=e.getBoundingClientRect().top+scrollY-{extra};scrollTo({{top:y,behavior:'smooth'}})}})()")
    marcas = []
    T0 = [0.0]
    def inicio(n):
        T0[0] = time.time(); marcas.append((n, T0[0])); print("tramo", n, flush=True)
    def hasta(s):
        r = T0[0] + s - time.time()
        if r > 0: pg.wait_for_timeout(int(r * 1000))
    def foto(nombre):
        if SHOTS: pg.screenshot(path=f"{OUT}/{nombre}.png")

    pg.goto(U + "/"); pg.wait_for_timeout(1500)
    cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": 1920, "maxHeight": 1080, "everyNthFrame": 1})
    pg.wait_for_timeout(500)
    # ---------------- Tramo 1 · login (50 s)
    inicio(1); foto("t1"); hasta(DUR[0])
    # ---------------- Tramo 2 · tienda (65 s)
    inicio(2)
    ir('.tabs button[data-r="cliente"]'); pg.wait_for_timeout(500)
    ir(pg.locator("#demo .chip", has_text="Los Olivos")); pg.wait_for_timeout(700)
    ir("#go"); pg.wait_for_timeout(2500); foto("t2a")
    ir("#rk .rk >> nth=0", click=False, pasos=35); hasta(12)
    ir('.prod[data-p="PRD-001"]', click=False); suave('document.querySelector(\'.prod[data-p="PRD-001"]\')', extra=140); pg.wait_for_timeout(1200)
    inp = pg.locator('.prod[data-p="PRD-001"] input').first
    ir(inp); pg.keyboard.press("Control+A"); pg.keyboard.type("600", delay=260); inp.dispatch_event("input"); pg.wait_for_timeout(600); foto("t2b")
    hasta(23)
    pg.evaluate("window.__retraso=9500")
    ir("#revisar"); pg.wait_for_timeout(1800); foto("t2c")
    hasta(27); ir("#confirmar")
    pg.wait_for_timeout(5000); foto("t2d")
    pg.wait_for_selector("text=Aceptar estas fechas", timeout=30000); pg.wait_for_timeout(1500); foto("t2e")
    hasta(47)
    ent = pg.locator("#modal .tramo, #modal .entrega, #modal li")
    for i in range(min(ent.count(), 2)):
        ir(ent.nth(i), click=False); pg.wait_for_timeout(1800)
    hasta(56); ir(pg.get_by_text("Aceptar estas fechas")); pg.wait_for_timeout(2500); foto("t2f")
    hasta(DUR[1])
    # ---------------- Tramo 3 · consulta (65 s)
    inicio(3)
    ir(pg.locator("#modal button", has_text="Hacer otro pedido")); pg.wait_for_timeout(900)
    ir(pg.locator("button:visible, a:visible", has_text="Salir")); pg.wait_for_timeout(1500)
    ir('.tabs button[data-r="interno"]'); pg.wait_for_timeout(500)
    ir(pg.locator("#demo .chip", has_text="gerencia").or_(pg.locator("#demo .chip").first)); pg.wait_for_timeout(600)
    ir("#go"); pg.wait_for_timeout(2200)
    ir(pg.get_by_text("Consulta de pedidos").first); pg.wait_for_timeout(2200); foto("t3a")
    hasta(10); ir("#ultimo"); pg.wait_for_timeout(2500); foto("t3b")
    hasta(15); suave("document.querySelector('#traza')", extra=80); pg.wait_for_timeout(1800); foto("t3c")
    filas = pg.locator(".traza tbody tr")
    for t_, k in ((27, 0), (31, 1), (35, 2), (45, 3), (50, 4)):
        hasta(t_)
        pg.evaluate(f"document.querySelectorAll('.traza tbody tr')[{k}].scrollIntoView({{behavior:'smooth',block:'center'}})")
        pg.wait_for_timeout(700); ir(filas.nth(k), click=False, pasos=18)
        if k == 2: foto("t3d")
    hasta(55); pg.evaluate("document.querySelectorAll('.traza tbody tr')[5].scrollIntoView({behavior:'smooth',block:'center'})")
    pg.wait_for_timeout(700); ir(filas.nth(5)); pg.wait_for_timeout(2500); foto("t3e")
    hasta(DUR[2])
    # ---------------- Tramo 4 · demo del caso (60 s)
    inicio(4)
    ir(pg.get_by_text("Demo de los agentes").first); pg.wait_for_timeout(2200)
    ir(pg.get_by_text("Recorrido normal").first); pg.wait_for_timeout(600)
    ir("#ejecutar"); pg.wait_for_timeout(4000); foto("t4a")
    hasta(8)
    suave("document.querySelector('#play').closest('section')", extra=20); pg.wait_for_timeout(1500); foto("t4b")
    def sig():
        pg.evaluate("document.querySelector('#sig').click()")
        pg.wait_for_timeout(350)
        suave("document.querySelector('#play').closest('section')", extra=20)
    mover(1450, 640, 20)
    for k, t_ in enumerate((13, 17, 21, 26, 29, 32, 35, 38, 42, 45, 49)):
        hasta(t_); sig()
        if k == 1: pg.wait_for_timeout(800); foto("t4c")
    hasta(54); suave("document.querySelector('#s-kpi')", extra=20); pg.wait_for_timeout(2000); foto("t4d")
    hasta(DUR[3])
    # ---------------- Tramo 5 · evidencia (15 s)
    inicio(5); suave("document.querySelector('#s-ver')", extra=20); pg.wait_for_timeout(2500); foto("t5"); hasta(DUR[4])
    # ---------------- Tramo 6 · decisión (25 s)
    inicio(6); suave("document.querySelector('#s-dec')", extra=20); pg.wait_for_timeout(2500); foto("t6"); hasta(DUR[5])
    marcas.append(("fin", time.time()))
    cdp.send("Page.stopScreencast"); pg.wait_for_timeout(500)
    b.close()

# guardar frames
fdir = OUT + "/frames"; os.makedirs(fdir, exist_ok=True)
for f in os.listdir(fdir): os.remove(os.path.join(fdir, f))
meta = []
for i, (ts, data) in enumerate(frames):
    fn = f"{fdir}/{i:06d}.jpg"; open(fn, "wb").write(base64.b64decode(data)); meta.append((ts, fn))
json.dump({"frames": meta, "marcas": marcas}, open(OUT + "/meta.json", "w"))
print("frames", len(frames), "marcas", [(m[0], round(m[1] - marcas[0][1], 1)) for m in marcas])
