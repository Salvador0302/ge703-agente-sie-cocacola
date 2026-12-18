import os, sys, threading, time, json, base64
DB = "/tmp/vid2/portal7.sqlite3"; os.environ["SIE_PORTAL_DB"] = DB
os.environ["SIE_FECHA_PORTAL"] = "2026-12-18"; os.environ["AGENT_MODE"] = "reglas"
for k in ("GEMINI_API_KEY", "ANTHROPIC_API_KEY", "LLM_PROVEEDOR"): os.environ.pop(k, None)
if os.path.exists(DB): os.remove(DB)
sys.path.insert(0, "/home/claude/ge703-agente-sie-cocacola/producto"); sys.path.insert(0, "/tmp/vid2")
from sie.web import servidor
from sie.portal import base as _b, tienda as _t
import previas
_c = _b.abrir(); print("previas", previas.hacer(_c))
_u = _b.autenticar(_c, "999333444", "demo123"); _r = _t.registrar_pedido(_c, _u, {"PRD-001": 600}); print(_r["id_registro"], _t.decidir(_c, _u, _r["id_registro"], True)["resultado"])
threading.Thread(target=servidor.servir, kwargs={"puerto": 8822, "abrir": False}, daemon=True).start(); time.sleep(2)
from playwright.sync_api import sync_playwright
G = json.load(open("/tmp/vid2/gemini_pc_18dic.json")); RESP = [G["r1"], G["r2"]]
INIT = open("/tmp/vid2/grabar.py").read().split('INIT = r"""')[1].split('"""')[0].replace(
    "String(u).includes('/api/tienda/pedido')&&window.__retraso", "(String(u).includes('/api/tienda/pedido')&&window.__retraso)||String(u).includes('/api/tienda/chat')").replace(
    "setTimeout(z,window.__retraso)", "setTimeout(z,String(u).includes('/chat')?1700:window.__retraso)")
U = "http://127.0.0.1:8822"
with sync_playwright() as p:
    b = p.chromium.launch(args=["--force-device-scale-factor=1.2"])
    ctx = b.new_context(viewport={"width": 1600, "height": 900}, device_scale_factor=1.2); ctx.add_init_script(INIT)
    pg = ctx.new_page()
    def chat(route):
        route.fulfill(status=200, content_type="application/json", body=json.dumps(RESP.pop(0)))
    pg.route("**/api/tienda/chat", chat)
    pg.goto(U + "/"); pg.wait_for_timeout(800)
    pg.click('.tabs button[data-r="cliente"]'); pg.locator("#demo .chip", has_text="Don Lucho").first.click(); pg.click("#go")
    pg.wait_for_timeout(2500); pg.mouse.move(900, 500)
    frames = []; cdp = ctx.new_cdp_session(pg)
    def on_frame(ev):
        frames.append((ev["metadata"]["timestamp"], ev["data"]))
        try: cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
        except Exception: pass
    cdp.on("Page.screencastFrame", on_frame)
    cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": 1920, "maxHeight": 1080, "everyNthFrame": 1})
    pg.wait_for_timeout(300); t0 = time.time()
    def hasta(s):
        r = t0 + s - time.time()
        if r > 0: pg.wait_for_timeout(int(r * 1000))
    bb = pg.locator(".chatbtn").bounding_box(); pg.mouse.move(bb["x"] + bb["width"]/2, bb["y"] + bb["height"]/2, steps=30)
    pg.wait_for_timeout(200); pg.mouse.down(); pg.wait_for_timeout(90); pg.mouse.up()
    hasta(5.0)
    bb = pg.locator("#chat-q").bounding_box(); pg.mouse.move(bb["x"] + 60, bb["y"] + bb["height"]/2, steps=20); pg.mouse.down(); pg.mouse.up()
    pg.keyboard.type("¿Qué es lo más vendido?", delay=55); hasta(7.4); pg.keyboard.press("Enter")
    hasta(15.0); fin = time.time()
    pg.screenshot(path="/tmp/vid2/rec/t7.png")
    cdp.send("Page.stopScreencast"); b.close()
d = "/tmp/vid2/rec/f7"; os.makedirs(d, exist_ok=True)
lines = []
sel = [(ts, dat) for ts, dat in frames if ts >= t0 - 1]
for i, (ts, dat) in enumerate(sel):
    fn = f"{d}/{i:05d}.jpg"; open(fn, "wb").write(base64.b64decode(dat))
    nxt = sel[i + 1][0] if i + 1 < len(sel) else fin
    lines.append(f"file '{fn}'\nduration {max(nxt - max(ts, t0), 0.001):.4f}")
lines.append(f"file '{d}/{len(sel)-1:05d}.jpg'")
open("/tmp/vid2/clips/t7.txt", "w").write("\n".join(lines)); print("frames", len(sel))
