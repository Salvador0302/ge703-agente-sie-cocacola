/* Utilidades comunes del portal (login, tienda, consulta): mismo fondo, animaciones y formato que la demo. */
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const esc = t => String(t ?? "").replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
const S = v => "S/ " + Number(v || 0).toLocaleString("es-PE", {minimumFractionDigits: 2, maximumFractionDigits: 2});
const dm = iso => iso ? iso.slice(8, 10) + "/" + iso.slice(5, 7) : "";
const DIAS = ["domingo", "lunes", "martes", "miércoles", "jueves", "viernes", "sábado"];
const larga = iso => { if (!iso) return ""; const d = new Date(iso.slice(0, 10) + "T12:00:00"); return `${DIAS[d.getDay()]} ${dm(iso)}/${iso.slice(0, 4)}`; };
const hora = iso => iso && iso.length > 10 ? iso.slice(11, 16) : "";
const AG = [["comercial", "Comercial", "Pedido, ERP y ATP", "🤝"], ["mantenimiento", "Mantenimiento", "Paradas y capacidad", "🛠️"],
  ["cadena_suministro", "Cadena de suministro", "Stock y reposición", "🏭"], ["logistica", "Logística", "Camión, fecha y hora", "🚚"],
  ["finanzas_operativas", "Finanzas operativas", "Crédito y factura", "💳"], ["ceo", "CEO", "Consolida y responde", "📊"]];
const AGN = Object.fromEntries(AG.map(a => [a[0], a]));

{ const _f = window.fetch; window.fetch = async (...a) => { const r = await _f(...a);
  if (r.status === 401 && !String(a[0]).includes("/api/login") && location.pathname !== "/") location.href = "/";
  return r; }; }

async function api(url, cuerpo) {
  const r = await fetch(url, cuerpo === undefined ? {} : {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(cuerpo)});
  const d = await r.json().catch(() => ({error: "Respuesta no válida del servidor"}));
  if (!r.ok || d.error) throw new Error(d.error || r.statusText);
  return d;
}

function toast(t) { let e = $("#toast"); if (!e) { e = document.createElement("div"); e.id = "toast"; e.className = "toast"; document.body.appendChild(e); }
  e.textContent = t; e.classList.add("on"); clearTimeout(e._t); e._t = setTimeout(() => e.classList.remove("on"), 4200); }

function tilt(sel) { $$(sel).forEach(el => { el.onmousemove = e => { const r = el.getBoundingClientRect(), px = (e.clientX - r.left) / r.width - .5, py = (e.clientY - r.top) / r.height - .5;
  el.style.transform = `perspective(800px) rotateY(${px * 6}deg) rotateX(${-py * 6}deg) translateY(-4px)`; }; el.onmouseleave = () => el.style.transform = ""; }); }

function revelar() { const io = new IntersectionObserver(es => es.forEach(e => e.isIntersecting && e.target.classList.add("in")), {threshold: .08});
  $$(".reveal:not(.in)").forEach(e => io.observe(e)); }

(function particulas() { const c = $("#fx"); if (!c) return; const x = c.getContext("2d"); let W, H, P = [];
  function r() { W = c.width = innerWidth; H = c.height = innerHeight; P = Array.from({length: Math.min(80, W / 18)}, () => ({x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - .5) * .25, vy: (Math.random() - .5) * .25, r: Math.random() * 1.6 + .4})); }
  r(); addEventListener("resize", r);
  (function f() { x.clearRect(0, 0, W, H); const g = x.createRadialGradient(W * .8, H * .1, 0, W * .8, H * .1, W * .7); g.addColorStop(0, "rgba(244,0,9,.16)"); g.addColorStop(1, "rgba(0,0,0,0)"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    for (const p of P) { p.x += p.vx; p.y += p.vy; if (p.x < 0 || p.x > W) p.vx *= -1; if (p.y < 0 || p.y > H) p.vy *= -1; x.beginPath(); x.arc(p.x, p.y, p.r, 0, 7); x.fillStyle = "rgba(255,255,255,.35)"; x.fill(); }
    for (let a = 0; a < P.length; a++) for (let b = a + 1; b < P.length; b++) { const d = Math.hypot(P[a].x - P[b].x, P[a].y - P[b].y); if (d < 120) { x.strokeStyle = `rgba(255,80,80,${.12 * (1 - d / 120)})`; x.beginPath(); x.moveTo(P[a].x, P[a].y); x.lineTo(P[b].x, P[b].y); x.stroke(); } }
    requestAnimationFrame(f); })(); })();

function iaPill() { fetch("/api/estado").then(r => r.json()).then(s => { const d = $("#ia-dot"), t = $("#ia-txt"); if (!t) return;
  if (s.modo === "llm") { d.classList.add("on"); t.textContent = `IA conectada · ${s.proveedor === "gemini" ? "Gemini" : "Claude"} ${s.modelo}`; } else t.textContent = "Sin API key · modo reglas"; }); }

async function salir() { await fetch("/api/logout", {method: "POST"}); location.href = "/"; }

function confeti() { const c = document.createElement("canvas"); c.style.cssText = "position:fixed;inset:0;z-index:90;pointer-events:none"; document.body.appendChild(c);
  const x = c.getContext("2d"); c.width = innerWidth; c.height = innerHeight; const col = ["#f40009", "#ff8a00", "#fff", "#22c55e", "#a78bfa"];
  const P = Array.from({length: 140}, () => ({x: innerWidth / 2 + (Math.random() - .5) * 200, y: innerHeight / 2, vx: (Math.random() - .5) * 14, vy: -Math.random() * 14 - 4, s: Math.random() * 6 + 3, c: col[Math.floor(Math.random() * col.length)], r: Math.random() * 6}));
  let t = 0; (function f() { x.clearRect(0, 0, c.width, c.height); for (const p of P) { p.x += p.vx; p.y += p.vy; p.vy += .35; p.vx *= .99; p.r += .1; x.save(); x.translate(p.x, p.y); x.rotate(p.r); x.fillStyle = p.c; x.fillRect(-p.s / 2, -p.s / 2, p.s, p.s * .6); x.restore(); }
    if (++t < 140) requestAnimationFrame(f); else c.remove(); })(); }
