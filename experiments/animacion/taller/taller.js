/* taller.js: la ventana del taller. Todo lo que cambia una película pasa por __taller (puente.js), dentro de su iframe. Las tomas de cada Día van en tomas.js. */
import { tomas } from "./tomas.js";
const $ = s => document.querySelector(s), el = (tag, at = {}, ...hijos) => { const n = document.createElement(tag); for (const k in at) { if (k === "class") n.className = at[k]; else if (k.startsWith("on")) n.addEventListener(k.slice(2), at[k]); else if (at[k] === true) n.setAttribute(k, k.startsWith("aria-") ? "true" : ""); else if (at[k] != null && at[k] !== false) n.setAttribute(k, at[k]); } n.append(...hijos.filter(h => h != null)); return n; };
const lim = (x, a, b) => Math.min(b, Math.max(a, x)), clon = o => JSON.parse(JSON.stringify(o)), seg = s => s.toFixed(2) + " s";
const E = { pelis: [], peli: null, T: null, O: null, info: null, escena: null, t: 0, juega: false, sel: null, pestana: "escena", z: 1, px: 0, py: 0, atras: [], adelante: [], grupos: [], abiertos: {} };
const mio = $("#f-mio iframe"), orig = $("#f-original iframe"), hojas = $("#hojas"), mesa = $("#mesa");

/* ---------- avisos ---------- */
let reloj0 = 0; function avisa(t, mal) { const a = $("#aviso"); a.textContent = t; a.classList.toggle("mal", !!mal); a.classList.add("ve"); clearTimeout(reloj0); reloj0 = setTimeout(() => a.classList.remove("ve"), mal ? 7000 : 2600); }
const pide = async (u, m = "GET", b) => { let r; try { r = await fetch(u, { method: m, headers: m === "GET" ? {} : { "content-type": "application/json" }, body: m === "GET" ? undefined : JSON.stringify(b || {}) }); } catch { throw new Error("El taller está apagado. Préndelo y vuelve a intentar."); } const j = await r.json(); if (!r.ok) throw Object.assign(new Error(j.error || "No se pudo."), { c: r.status }); return j; };

/* ---------- abrir una película ---------- */
/* f.deja: suelta la apertura que iba a medias en ese marco; su promesa se cumple con null. */
const abre = (f, p) => new Promise((si, no) => { f.deja?.(); let ya = false; const fin = (g, v) => { if (ya) return; ya = true; clearTimeout(tope); if (f.deja === deja) f.deja = f.onload = null; g(v); }, deja = f.deja = () => fin(si, null), tope = setTimeout(() => fin(no, new Error(`${p.nombre} no abrió.`)), 30000);
  f.width = p.w; f.height = p.h; f.style.width = p.w + "px"; f.style.height = p.h + "px";
  f.onload = async () => { let w, mal = []; try { w = f.contentWindow; if (w.location.href === "about:blank") return; mal = w.__ERR || []; } catch { w = null; }   // con el servidor apagado, Chrome pone ahí una página suya que no se deja leer
    try { if (!w?.__taller) throw new Error(mal.join(" · ") || "La página no cargó."); await w.__taller.lista; fin(si, w.__taller); } catch (e) { pide("/api/peliculas").then(() => fin(no, e), q => fin(no, q)); } }; f.src = f === orig && p.limpia || p.url; });
const LLAVE = id => "taller:" + id, lee = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } }, pon = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch { return false; } };
/* Tus cambios se guardan con la huella de la película: si se volvió a construir después, el taller pregunta qué hacer con ellos. */
let lleno = false, callado = false;
const anota = () => { if (callado) return; const ok = pon(LLAVE(E.peli.id), E.T.est) && pon(LLAVE(E.peli.id) + ":v", E.T.M.version); if (!ok && !lleno) avisa("El navegador no pudo guardar tus cambios: guárdalos en Ajustes antes de cerrar.", true); lleno = !ok; };
/* La misma película en otra pestaña: lo que cambies allá se pone también aquí, como un paso que puedes deshacer. */
let ajena = 0; const enOrden = o => JSON.stringify(Object.entries(o).sort(([a], [b]) => a < b ? -1 : 1));
addEventListener("storage", e => { const id = E.peli?.id; if (!E.T || e.key !== LLAVE(id)) return; clearTimeout(ajena);
  ajena = setTimeout(() => { const v = lee(LLAVE(id), {}); if (!E.T || E.peli.id !== id || enOrden(v) === enOrden(E.T.est)) return; E.atras.push(clon(E.T.est)); E.adelante = []; callado = true; try { aplica(v); } finally { callado = false; } }, 250); });
let turno = 0;
async function elige(id, escena) {
  const p = E.pelis.find(x => x.id === id && !x.falta) || E.pelis.find(x => !x.falta), n = ++turno; Dias.cierra(); para(); E.peli = p; E.T = E.O = null; E.sel = null; E.atras = []; E.adelante = []; E.info = null; E.escena = null; document.body.classList.toggle("foto", !!p.foto); if (p.foto && E.pestana === "elemento") E.pestana = "escena"; pinceles(); $("#titulo").replaceChildren(el("b", {}, p.nombre)); lista();
  $("#controles").replaceChildren(el("p", {}, "Abriendo la película…")); $("#capas ol").replaceChildren();
  try { const T = await abre(mio, p); if (n !== turno) return; E.T = T; const mal = T.carga(lee(LLAVE(p.id), {})); if (mal.length) avisa(`${mal.length} de tus cambios ya no existen en esta película y se quitaron.`, true); }
  catch (e) { if (n === turno) { E.T = false; $("#controles").replaceChildren(el("p", {}, "No abrió: " + e.message)); avisa(e.message, true); } return; }
  E.info = E.T.info(); const s = E.info.escenas.find(x => x.id === escena) || E.info.escenas[0]; E.t = asoma(s); pon("taller", { peli: p.id }); ajusta(); try { await original(); } catch (e) { if (n !== turno) return; avisa(e.message, true); $("#comparar").setAttribute("aria-pressed", false); await original(); } if (n !== turno) return; pinta(true); pinceles();
  const v = lee(LLAVE(p.id) + ":v", null); if (v && v !== E.T.M.version && Object.keys(E.T.est).length) cambios(true); }
/* Un momento en que la escena ya tiene algo que ver: poco después de la última entrada de sus primeros dos tercios. */
function asoma(s) { const L = s.b - s.a, u = []; try { E.T.pintaEsc(s.id, 0); for (const g of E.T.controles(s.id)) for (const c of g.controles) { const x = c.valor - (c.base || 0); if (c.pista && x >= 0 && x <= L * .65) u.push(x); } } catch {} return s.oa + Math.min(u.length ? Math.max(...u) + .8 : Math.min(L * .6, 3), L * .9) / s.vel; }
async function original() { const si = $("#comparar").getAttribute("aria-pressed") === "true"; $("#f-original").hidden = !si; mesa.classList.toggle("dos", si); if (!si) { orig.deja?.(); orig.src = "about:blank"; E.O = null; return; } if (!E.O) { const n = turno, O = await abre(orig, E.peli); if (O && n === turno) E.O = O; } }

/* ---------- pintar ---------- */
let sucio = false, fallo = "";
function pinta(todo) { if (!E.T) return; const antes = E.escena; let r; try { r = E.T.pinta(E.t); } catch (e) { r = { escena: antes, lt: 0, err: e.message }; }
  if (r.err && r.err !== fallo) avisa("La película marcó un error: " + String(r.err).split("\n")[0], true); fallo = r.err || ""; E.escena = r.escena; E.lt = r.lt;
  if (E.O) try { E.O.pintaEsc(r.escena, r.lt); } catch {}
  if (todo || antes !== r.escena) { if (antes !== r.escena && E.sel && !E.juega) escoge(null); lista(); todo ? panel() : acomoda(true); capas(); tramos(); pines(); }
  aguja(); marco(); }
const pronto = () => { if (!sucio) { sucio = true; requestAnimationFrame(() => { sucio = false; pinta(); }); } };
const actual = () => E.info?.escenas.find(s => s.id === E.escena);
function va(t) { E.t = lim(t, 0, E.info.dur - .5 / E.info.fps); if (E.juega) { ancla = performance.now(); ancla0 = E.t; } pronto(); }

/* ---------- cambiar un valor ---------- */
let ultimo = { r: "", t: 0 }, prensa = false; addEventListener("pointerdown", () => { prensa = true; ultimo = { r: "", t: 0 }; }, true); for (const x of ["pointerup", "pointercancel"]) addEventListener(x, () => { prensa = false; }, true);   // un arrastre entero es un solo paso de Deshacer
function cambia(r, v, junta = true) { const ahora = performance.now(); if (!(junta && ultimo.r === r && (prensa || ahora - ultimo.t < 700))) { E.atras.push(clon(E.T.est)); if (E.atras.length > 200) E.atras.shift(); } ultimo = { r, t: ahora }; E.adelante = [];
  const s = actual(), lt = E.lt; try { v === undefined ? E.T.quita(r) : E.T.pon(r, v); } catch (e) { avisa(e.message, true); return; } trasCambio(s, lt); refresca(r); }
function trasCambio(s, lt) { E.info = E.T.info(); const n = E.info.escenas.find(x => x.id === s?.id) || E.info.escenas[0]; E.t = lim(n.oa + Math.min(lt, n.b - n.a - .001) / n.vel, 0, E.info.dur); if (E.juega) { ancla = performance.now(); ancla0 = E.t; } anota(); pinceles(); tramos(); pines(); pronto(); }
function aplica(estado) { const s = actual(), lt = E.lt; const mal = E.T.carga(estado); trasCambio(s, lt); panel(); capas(); return mal; }
/* Un número a medias se anota antes: así Deshacer lo quita a él, y no al cambio anterior. */
function mueve(de, a) { if (Dias.D.abierto) return Dias.mueve(de, a); const f = document.activeElement; if (f?.matches?.("#controles input[type=number]")) f.blur(); if (!E.T || !E[de].length) return; E[a].push(clon(E.T.est)); aplica(E[de].pop()); ultimo = { r: "", t: 0 }; }
function pinceles() { const n = E.T ? Object.keys(E.T.est).length : 0; $("#deshacer").disabled = !E.atras.length; $("#rehacer").disabled = !E.adelante.length; $("#copiar").disabled = !n; $("#exportar").disabled = !E.T; if (E.peli) $("#titulo").replaceChildren(el("b", {}, E.peli.nombre), n ? el("button", { id: "cambios", title: "Ver lo que cambiaste", onclick: cambios }, `${n} ${n === 1 ? "cambio" : "cambios"}`) : el("small", {}, "sin cambios")); }

/* ---------- izquierda ---------- */
function lista() { const c = $("#peliculas"), y = c.scrollTop, out = Dias.lista(); let serie = "";
  for (const p of E.pelis) { if (p.serie !== serie) out.push(el("h2", {}, serie = p.serie)); const yo = p === E.peli;
    out.push(el("button", { class: "peli", "aria-current": yo, disabled: !!p.falta, title: p.falta || p.archivo, onclick: () => yo && E.T !== false || elige(p.id) }, p.nombre, p.falta ? el("small", {}, p.falta) : null));
    if (yo && p.foto) out.push(quitaFoto(p)); else if (yo && E.info) { const ul = el("ol", { class: "escenas" }); for (const s of E.info.escenas) ul.append(el("li", {}, el("button", { "aria-current": s.id === E.escena, title: s.id, onclick: () => { E.t = s.oa + 1e-4; if (E.juega) { ancla = performance.now(); ancla0 = E.t; } else if (s.id !== E.escena) E.t = asoma(s); pinta(); } }, el("span", { class: tocada(s.id) ? "tocado" : "" }, s.nombre), el("span", {}, (s.ob - s.oa).toFixed(1))))); out.push(ul); } }
  c.replaceChildren(...out); c.scrollTop = y; const a = c.querySelector(".escenas [aria-current=true]"); if (a && (Dias.D.abierto || E.info.escenas.length > 1)) { const r = a.getBoundingClientRect(), q = c.getBoundingClientRect(); if (r.top < q.top || r.bottom > q.bottom) a.scrollIntoView({ block: "center" }); } }
const quitaFoto = p => { const b = el("button", { class: "quita", onclick: async () => { if (!b.dataset.seguro) { b.dataset.seguro = 1; b.textContent = "¿Quitarla del taller?"; return; }
    try { await manda("/api/fotos/" + p.foto, "DELETE"); for (const k of [LLAVE(p.id), LLAVE(p.id) + ":v"]) localStorage.removeItem(k); E.pelis = await pide("/api/peliculas"); await elige((E.pelis.find(x => x.foto) || {}).id || "wrapped"); } catch (e) { avisa(e.message, true); } } }, "Quitar esta foto"); return b; };
const tocada = id => Object.keys(E.T?.est || {}).some(r => tocaSolo(r, id));
function capas() { const c = $("#capas ol"), l = E.T.elementos(E.escena); $("#capas").hidden = !l.length; c.replaceChildren(...l.map(x => el("li", {}, el("button", { class: x.tocado ? "tocado" : "", style: `padding-left:${8 + x.nivel * 14}px`, "aria-current": x.sel === E.sel, title: x.nombre, onclick: () => { escoge(x.sel); mesa.focus({ preventScroll: true }); }, onmouseenter: () => roce(x.sel), onmouseleave: () => roce(null) }, x.nombre)))); }

/* ---------- derecha ---------- */
const filas = new Map(), grupos = () => E.pestana === "escena" ? E.T.controles(E.escena) : E.pestana === "todo" ? E.T.todos() : E.sel ? E.T.propiedades(E.sel) : [];
/* El panel se dibuja otra vez cuando cambia lo que enseña: otra escena, un valor que apaga a otros, la nota de un grupo.
   Espera mientras tengas un control en la mano (una barra, un texto a medias, un color abierto) y después el teclado sigue en el mismo control. */
const forma = gs => gs.map(g => [g.id, g.nota, ...g.controles.map(c => c.ruta + (c.dormido ? " duerme" : "") + ($("#solo").checked && c.ruta in E.T.est ? " cambió" : ""))].join("|")).join("\n");
let uso = null, debe = 0;   // el control que tienes en la mano; 1: falta ver si cambió el panel, 2: falta dibujarlo de todos modos
function acomoda(fijo) { if (!E.T) return; debe = Math.max(debe, fijo === true ? 2 : 1); if (uso?.isConnected) return; if (debe < 2 && forma(grupos()) === E.forma) { debe = 0; return; }
  const a = document.activeElement, r = a?.closest?.("#controles .c")?.title; panel(); if (r) [...document.querySelectorAll("#controles .c")].filter(d => d.title === r).flatMap(d => [...d.querySelectorAll("input, select, button")]).find(x => x.type === a.type)?.focus({ preventScroll: true }); }
const suelto = () => { uso = null; if (debe) setTimeout(acomoda); };
addEventListener("pointerdown", e => { const u = e.target.closest?.("#controles :is(input, select, textarea)"); if (u) uso = u; else if (uso) suelto(); }, true);
for (const x of ["pointerup", "pointercancel"]) addEventListener(x, () => { if (uso && !uso.matches("textarea, select, [type=color], [type=number]")) suelto(); }, true);
$("#controles").addEventListener("focusin", e => { if (e.target.matches("textarea")) uso = e.target; }); $("#controles").addEventListener("input", e => { if (e.target.matches("[type=number]")) uso = e.target; });
$("#controles").addEventListener("change", e => { if (e.target === uso && !uso.matches("textarea")) suelto(); }); $("#controles").addEventListener("focusout", e => { if (e.target === uso) suelto(); });
function panel() { if (!E.T) return; for (const b of $("#pestanas").children) b.setAttribute("aria-selected", b.dataset.p === E.pestana);
  E.grupos = grupos(); E.forma = forma(E.grupos); debe = 0;
  const q = $("#busca").value.trim().toLowerCase(), solo = $("#solo").checked, c = $("#controles"), y = c.scrollTop; filas.clear(); const out = [];
  for (const g of E.grupos) { let cs = g.controles; if (q && !g.titulo.toLowerCase().includes(q)) cs = cs.filter(x => (x.nombre + " " + x.ruta).toLowerCase().includes(q)); if (solo) cs = cs.filter(x => x.ruta in E.T.est); if (!cs.length) continue;
    const k = E.pestana + g.id, d = el("details", { open: q || solo ? true : E.abiertos[k] ?? !g.cerrado }), cuerpo = el("div", { class: "cuerpo" }); d.append(el("summary", {}, g.codigo ? el("code", {}, g.titulo) : g.titulo, g.nota ? el("small", {}, g.nota) : null), cuerpo);
    const llena = () => { if (cuerpo.childElementCount) return; if (g.muestras) cuerpo.append(el("div", { class: "muestras" }, ...cs.map(muestra))); else cuerpo.append(...cs.map(fila)); }; if (d.open) llena(); d.addEventListener("toggle", () => { if (d.open) llena(); if (!q && !solo) E.abiertos[k] = d.open; }); out.push(d); }
  if (!out.length) out.push(el("p", {}, E.pestana === "elemento" && !E.sel ? (E.T.elementos(E.escena).length ? "Haz clic en algo del lienzo para moverlo, girarlo o cambiar su letra. Doble clic toma la pieza de más adentro." : "Esta animación se dibuja en un solo lienzo: no tiene piezas sueltas. Sus controles están en Escena.") : solo ? "Aquí no has cambiado nada." : q ? "Ningún control se llama así." : "Esta película no tiene más valores que los de Escena."));
  c.replaceChildren(...out); c.scrollTop = y; }
const dec = p => { const s = String(p); return s.includes("e-") ? +s.split("e-")[1] : (s.split(".")[1] || "").length; }, red = (v, p) => +(+v).toFixed(Math.max(dec(p), 0));
function pintaBarra(r, c, v) { const a = Math.min(c.min, c.ini, v), b = Math.max(c.max, c.ini, v), W = 13, pos = x => { const f = b > a ? (x - a) / (b - a) : 0; return `calc(${(f * 100).toFixed(2)}% + ${(W / 2 - W * f).toFixed(2)}px)`; }; r.min = a; r.max = b; r.value = v; r.style.setProperty("--o", pos(c.ini)); r.style.setProperty("--i", pos(Math.min(v, c.ini))); r.style.setProperty("--f", pos(Math.max(v, c.ini))); }
function fila(c) { const id = "c" + filas.size, d = el("div", { class: "c" + (c.sub ? " sub" : ""), title: c.ruta }), lab = el("label", { for: id }, c.nombre), v0 = el("button", { class: "vuelve", onclick: () => cambia(c.ruta, undefined, false), title: "Volver al original", "aria-label": "Volver al original: " + c.nombre }, "↺"); let pone;
  if (c.el) { d.addEventListener("mouseenter", () => roce(c.el)); d.addEventListener("mouseleave", () => roce(null)); }
  if (c.tipo === "num") { const n = el("input", { type: "number", id, step: "any", onchange: () => { if (n.value !== "" && isFinite(+n.value)) cambia(c.ruta, +n.value, false); else pone(E.T.lee(c.ruta)); }, onkeydown: e => { if (e.key === "ArrowUp" || e.key === "ArrowDown") { e.preventDefault(); cambia(c.ruta, red(+n.value + (e.key === "ArrowUp" ? 1 : -1) * c.paso * (e.shiftKey ? 10 : 1), c.paso)); } if (e.key === "Enter") n.blur(); } });
      const r = el("input", { type: "range", step: c.paso, "aria-label": c.nombre, oninput: () => { let v = red(r.value, c.paso); if (Math.abs(v - c.ini) < (r.max - r.min) * .006) v = c.ini; cambia(c.ruta, v); }, onchange: () => { if (/^P2\./.test(c.ruta)) acomoda(true); } }); r.min = c.min; r.max = c.max;
      pone = v => { if (document.activeElement !== n) n.value = +(+v).toFixed(Math.max(dec(c.paso), 2)); else n.value = v; pintaBarra(r, c, v); }; d.append(el("div", { class: "linea" }, lab, v0, n, el("span", { class: "u" }, c.u || "")), r); }
  else if (c.tipo === "color") { const i = el("input", { type: "color", id, oninput: () => cambia(c.ruta, i.value) }), m = el("span", { class: "color" }, i), h = el("span", { class: "hex" }); pone = v => { i.value = v; m.style.background = v; h.textContent = v; }; d.append(el("div", { class: "linea" }, lab, v0, h, m)); }
  else if (c.tipo === "lista") { const s = el("select", { id, onchange: () => cambia(c.ruta, s.value, false) }, ...c.opciones.map(([v, t]) => el("option", { value: v }, t))); pone = v => { s.value = v; }; d.append(el("div", { class: "linea" }, lab, v0, s)); }
  else if (c.tipo === "si") { const i = el("input", { type: "checkbox", id, onchange: () => cambia(c.ruta, i.checked, false) }); pone = v => { i.checked = !!v; }; d.append(el("div", { class: "linea" }, lab, v0, i)); }
  else { const t = el("textarea", { id, rows: 2, oninput: () => cambia(c.ruta, t.value) }); pone = v => { if (document.activeElement !== t) t.value = v; }; d.append(el("div", { class: "linea" }, lab, v0), t); }
  const f = { pon: v => { pone(v); d.classList.toggle("cambio", c.ruta in E.T.est); } }; filas.set(c.ruta, f); f.pon(c.valor); return d; }
function muestra(c) { const i = el("input", { type: "color", "aria-label": c.nombre, oninput: () => cambia(c.ruta, i.value) }), m = el("span", { class: "muestra", title: c.nombre + ". Doble clic: el original" }, i); m.addEventListener("dblclick", e => { e.preventDefault(); cambia(c.ruta, undefined, false); }); const f = { pon: v => { i.value = v; m.style.background = v; m.classList.toggle("cambio", c.ruta in E.T.est); } }; filas.set(c.ruta, f); f.pon(c.valor); return m; }
const afuera = v => Array.isArray(v) && v.length === 3 ? E.T.aHex(v) : v;
function refresca(r) { const f = filas.get(r); if (f) f.pon(afuera(E.T.lee(r))); if (/^(CFG|ESC\[\d+\]\.cfg|SC\[\d+\]\.pal|G\[\d+\]\.(pal|mat))/.test(r)) { E.T.pinta(E.t); acomoda(true); } else acomoda(); if (/^(el|ent):/.test(r)) capas(); }

/* ---------- lienzo: zoom, mover, elegir ---------- */
function coloca() { hojas.style.transform = `translate(${E.px}px,${E.py}px) scale(${E.z})`; hojas.style.setProperty("--inv", 1 / E.z); $("#porciento").textContent = Math.round(E.z * 100) + " %"; }
function ajusta() { if (!E.peli) return; const dos = !$("#f-original").hidden, w = E.peli.w * (dos ? 2 : 1) + (dos ? 60 : 0), m = mesa.getBoundingClientRect(), M = 28; E.z = Math.min((m.width - 2 * M) / w, (m.height - 2 * M) / E.peli.h); E.px = (m.width - w * E.z) / 2; E.py = (m.height - E.peli.h * E.z) / 2; E.suelto = false; coloca(); }
function acerca(k, x, y) { const m = mesa.getBoundingClientRect(); x ??= m.width / 2; y ??= m.height / 2; const z = lim(E.z * k, .05, 8); E.px = x - (x - E.px) * z / E.z; E.py = y - (y - E.py) * z / E.z; E.z = z; E.suelto = true; coloca(); }
mesa.addEventListener("wheel", e => { e.preventDefault(); const m = mesa.getBoundingClientRect(); if (e.ctrlKey || e.metaKey) acerca(Math.exp(-e.deltaY * .01), e.clientX - m.left, e.clientY - m.top); else { E.px -= e.deltaX; E.py -= e.deltaY; E.suelto = true; coloca(); } }, { passive: false });
new ResizeObserver(() => { if (!E.suelto) ajusta(); }).observe(mesa);
$("#lupa").addEventListener("click", e => { const z = e.target.dataset.z; if (z === "0") ajusta(); else if (z) acerca(z === "+" ? 1.25 : .8); });
const toca = $("#toca"), enFilm = e => { const r = toca.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * E.peli.w, (e.clientY - r.top) / r.height * E.peli.h]; };
const caja = (n, sel) => { const c = sel && E.T ? E.T.caja(sel) : null; if (!c || !c.ve || !c.w && !c.h) { n.style.display = "none"; return; } Object.assign(n.style, { display: "block", left: c.x + "px", top: c.y + "px", width: c.w + "px", height: c.h + "px" }); };
const roce = s => caja($("#roce"), s), marco = () => caja($("#marco"), E.sel);
function escoge(s) { E.sel = s; if (s) E.pestana = "elemento"; else if (E.pestana === "elemento") E.pestana = "escena"; panel(); capas(); marco(); }
let espacio = false, gesto = null, golpe = { t: -1e9, x: 0, y: 0, n: 0 };
const veces = e => { const otra = e.timeStamp - golpe.t < 450 && Math.hypot(e.clientX - golpe.x, e.clientY - golpe.y) < 5; golpe = { t: e.timeStamp, x: e.clientX, y: e.clientY, n: otra ? golpe.n + 1 : 1 }; return golpe.n; };   // en pointerdown, e.detail siempre es 0
mesa.addEventListener("pointerdown", e => { if (e.target.closest("#lupa") || !E.T) return; mesa.classList.add("raton"); mesa.focus({ preventScroll: true }); const mano = espacio || e.button === 1;
  if (mano || !e.target.closest("#toca")) { if (espacio) espacio0 = -1e9; gesto = { t: "mano", x: e.clientX, y: e.clientY, px: E.px, py: E.py, quieto: !mano }; mesa.setPointerCapture(e.pointerId); return; } if (e.button) return;
  const [x, y] = enFilm(e); if (e.target.id === "esquina") { const c = E.T.caja(E.sel), r = `el:${E.sel}|escala`; gesto = { t: "talla", r, v: +E.T.lee(r), cx: c.x + c.w / 2, cy: c.y + c.h / 2 }; gesto.d = Math.max(4, Math.hypot(x - gesto.cx, y - gesto.cy)); mesa.setPointerCapture(e.pointerId); return; }
  para(); const n = veces(e), p = E.T.enPunto(x, y, n > 1), dentro = E.sel && (c => c && c.ve && x >= c.x && x <= c.x + c.w && y >= c.y && y <= c.y + c.h)(E.T.caja(E.sel));
  if (!dentro) escoge(p?.sel || null); if (!E.sel) return; gesto = { t: "mueve", x, y, vx: +E.T.lee(`el:${E.sel}|x`), vy: +E.T.lee(`el:${E.sel}|y`), clic: dentro ? p : null };   // qué pieza toma un clic se decide al soltar: si lo arrastras, se mueve la que ya tenías
  mesa.setPointerCapture(e.pointerId); });
mesa.addEventListener("pointermove", e => { if (!E.T) return; if (!gesto) { if (e.target.closest("#toca") && !espacio) { const [x, y] = enFilm(e); roce(E.juega ? null : E.T.enPunto(x, y)?.sel); } else roce(null); return; }
  if (gesto.t === "mano") { if (gesto.quieto && Math.hypot(e.clientX - gesto.x, e.clientY - gesto.y) < 4) return; gesto.quieto = false; gesto.anduvo = true; E.px = gesto.px + e.clientX - gesto.x; E.py = gesto.py + e.clientY - gesto.y; E.suelto = true; coloca(); return; }
  const [x, y] = enFilm(e); if (gesto.t === "talla") { cambia(gesto.r, lim(+(gesto.v * Math.hypot(x - gesto.cx, y - gesto.cy) / gesto.d).toFixed(2), .05, 10)); return; }
  let dx = x - gesto.x, dy = y - gesto.y; if (!gesto.anduvo && Math.hypot(dx, dy) * E.z < 4) return; if (!gesto.anduvo) { gesto.anduvo = true; E.atras.push(clon(E.T.est)); gesto.m = E.T.paso(E.sel); } if (e.shiftKey) Math.abs(dx) > Math.abs(dy) ? dy = 0 : dx = 0;
  const s = E.sel, [ax, ay, bx, by] = gesto.m, D = ax * by - ay * bx; if (Math.abs(D) > 1e-6) [dx, dy] = [(dx * by - dy * bx) / D, (dy * ax - dx * ay) / D];
  for (const [k, v] of [["x", gesto.vx + dx], ["y", gesto.vy + dy]]) { const r = `el:${s}|${k}`; E.T.pon(r, Math.round(v)); filas.get(r)?.pon(E.T.lee(r)); } E.adelante = []; anota(); pinceles(); pronto(); });
const suelta = () => { if (gesto?.t === "mueve") { if (gesto.anduvo) { capas(); acomoda(); } else if (gesto.clic && gesto.clic.sel !== E.sel) escoge(gesto.clic.sel); } else if (gesto?.quieto && E.sel) escoge(null); gesto = null; ultimo = { r: "", t: 0 }; }; mesa.addEventListener("pointerup", suelta); mesa.addEventListener("pointercancel", suelta); mesa.addEventListener("pointerleave", () => roce(null));

/* ---------- tiempo ---------- */
let ancla = 0, ancla0 = 0, cuenta = [], ultimoCuadro = -1;
function paso(n) { if (!E.juega) return; const s = actual(), todo = $("#repite").value === "todo", a = todo ? 0 : s.oa, b = todo ? E.info.dur : s.ob; let t = ancla0 + (n - ancla) / 1000 * +$("#ritmo").value; if (t >= b - .5 / E.info.fps || t < a) { t = a; ancla = n; ancla0 = a; } E.t = t;
  const q = Math.floor(t * E.info.fps + 1e-6); if (q !== ultimoCuadro) { ultimoCuadro = q; pinta(); cuenta.push(n); }   // la pantalla va a 60 y casi todas las películas a 30: el mismo cuadro no se dibuja dos veces
  while (cuenta[0] < n - 1500) cuenta.shift(); if (cuenta.length > 3) { const f = (cuenta.length - 1) / (n - cuenta[0]) * 1000, pide = Math.min(60, E.info.fps * +$("#ritmo").value); $("#lento").textContent = f < pide * .8 ? `Vista previa: ${Math.round(f)} de ${pide} cuadros/s` : ""; } requestAnimationFrame(paso); }
function juega() { if (!E.T) return; E.juega = true; cuenta = []; ultimoCuadro = -1; ancla = performance.now(); ancla0 = E.t; $("#juega").textContent = "Pausa"; $("#juega").setAttribute("aria-label", "Pausa (espacio)"); roce(null); requestAnimationFrame(paso); }
function para() { if (!E.juega) return; E.juega = false; $("#juega").textContent = "Reproducir"; $("#juega").setAttribute("aria-label", "Reproducir (espacio)"); $("#lento").textContent = ""; if (E.T) { acomoda(true); capas(); } }
const alterna = () => E.peli?.foto ? undefined : E.juega ? para() : juega();
function aguja() { const s = actual(); if (!s) return; $("#pistafilm .aguja").style.left = E.t / E.info.dur * 100 + "%"; $("#pistaescena .aguja").style.left = E.lt / (s.b - s.a) * 100 + "%"; $("#reloj").textContent = `${seg(E.t)} de ${seg(E.info.dur)} · cuadro ${Math.round(E.t * E.info.fps)}`; }
function tramos() { $("#pistafilm .tramos").replaceChildren(...E.info.escenas.map(s => el("div", { class: "tramo" + (s.id === E.escena ? " aqui" : ""), style: `flex:${s.ob - s.oa} 0 0`, title: s.nombre }, s.nombre))); }
function pines() { const s = actual(); if (!s) return; const L = s.b - s.a, paso = [.5, 1, 2, 5, 10, 30].find(p => L / p <= 14) || 60, R = []; for (let t = 0; t < L; t += paso) R.push(el("span", { style: `left:${t / L * 100}%` }, +t.toFixed(1) + (t ? "" : s.vel === 1 ? " s" : ` s, a ${+s.vel.toFixed(2)}×`))); $("#pistaescena .reglas").replaceChildren(...R);
  let g; try { g = E.T.controles(s.id).flatMap(g => g.controles).filter(c => c.pista); } catch { g = []; }
  const P = $("#pistaescena .pines"); if (P.dataset.arrastra) { for (const c of g) { const n = P.querySelector(`[data-r="${CSS.escape(c.ruta)}"]`); if (n) { n.style.left = (c.valor - (c.base || 0)) / L * 100 + "%"; n.classList.toggle("cambio", c.ruta in E.T.est); } } return; }
  P.replaceChildren(...g.filter(c => { const x = c.valor - (c.base || 0); return x >= -.01 && x <= L + .01; }).map(c => { const nom = c.pistaNombre || c.nombre, x1 = c.valor - (c.base || 0), n = el("button", { class: "pin" + (c.ruta in E.T.est ? " cambio" : ""), "data-r": c.ruta, style: `left:${x1 / L * 100}%` }), pone = v => { const x = red(lim(v, c.base || 0, (c.base || 0) + L), .001); cambia(c.ruta, x); rotula(x - (c.base || 0)); };
    const rotula = x => { n.title = `${nom}: ${seg(x)}` + (s.vel === 1 ? "" : `; en el video, ${seg(s.oa + x / s.vel)}`); n.setAttribute("aria-label", `${nom}, entra en ${seg(x)}`); }; rotula(x1);
    n.addEventListener("pointerenter", () => { if (c.el) roce(c.el); }); n.addEventListener("pointerleave", () => roce(null));
    n.addEventListener("pointerdown", e => { e.stopPropagation(); para(); n.setPointerCapture(e.pointerId); n.classList.add("vivo"); const w = P.parentElement.getBoundingClientRect(), x0 = e.clientX, v0 = +E.T.lee(c.ruta); let anda = false; n.onpointermove = m => { if (!anda && Math.abs(m.clientX - x0) < 4) return; anda = true; P.dataset.arrastra = 1; pone(red(v0 + (m.clientX - x0) / w.width * L, .01)); }; });   // un clic que tiembla no la mueve
    const fin = () => { n.onpointermove = null; delete P.dataset.arrastra; n.classList.remove("vivo"); ultimo = { r: "", t: 0 }; }; n.addEventListener("pointerup", fin); n.addEventListener("pointercancel", fin);
    n.addEventListener("keydown", e => { const d = e.key === "ArrowLeft" ? -1 : e.key === "ArrowRight" ? 1 : 0; if (!d) return; e.preventDefault(); e.stopPropagation(); P.dataset.arrastra = 1; pone(+E.T.lee(c.ruta) + d * (e.shiftKey ? .1 : 1 / E.info.fps)); delete P.dataset.arrastra; }); return n; })); }
function arrastra(p, f) { p.addEventListener("pointerdown", e => { if (!E.info) return; const r = p.getBoundingClientRect(), v = m => f(lim((m.clientX - r.left) / r.width, 0, 1)); p.setPointerCapture(e.pointerId); v(e); p.onpointermove = v; }); const fin = () => { p.onpointermove = null; }; p.addEventListener("pointerup", fin); p.addEventListener("pointercancel", fin); }
arrastra($("#pistafilm"), f => va(f * E.info.dur)); arrastra($("#pistaescena"), f => { const s = actual(); va(lim(s.oa + f * (s.ob - s.oa), s.oa, s.ob - .5 / E.info.fps)); });
$("#juega").onclick = alterna; document.querySelectorAll("[data-paso]").forEach(b => { b.onclick = () => { para(); va((Math.round(E.t * E.info.fps) + +b.dataset.paso) / E.info.fps + 1e-5); }; });

/* ---------- barra ---------- */
$("#deshacer").onclick = () => mueve("atras", "adelante"); $("#rehacer").onclick = () => mueve("adelante", "atras");
$("#comparar").onclick = async () => { const b = $("#comparar"), v = b.getAttribute("aria-pressed") !== "true"; b.setAttribute("aria-pressed", v); try { await original(); } catch (e) { avisa(e.message, true); b.setAttribute("aria-pressed", false); await original(); } ajusta(); pinta(); };
/* ruta → «Grupo · Control», con la escena si el control es de una sola */
function rotulos() { const R = {}, faltan = new Set(Object.keys(E.T.est)); for (const s of [actual(), ...E.info.escenas]) { if (!faltan.size) break; for (const g of E.T.controles(s.id)) for (const c of g.controles) if (faltan.delete(c.ruta)) R[c.ruta] = (tocaSolo(c.ruta, s.id) ? s.nombre + " · " : "") + g.titulo + " · " + c.nombre; }
  for (const r of faltan) if (r.startsWith("el:")) { const i = r.lastIndexOf("|"), n = E.T.nodo(r.slice(3, i)), c = E.T.propiedades(r.slice(3, i)).flatMap(g => g.controles).find(c => c.ruta === r); R[r] = `${n ? `«${E.T.nombre(n)}»` : r.slice(3, i)} · ${c ? c.nombre : r.slice(i + 1)}`; } return R; }
const tocaSolo = (r, id) => r.startsWith(`esc:${id}.`) || r === `DATA.dur.${id}` || r.startsWith(`S.${id}.`) || r.startsWith(`CFG.${id}[`);
const nombreDe = r => { const m = /^(el|ent):(.*?)(?:\|(\w+))?$/.exec(r); if (!m) return r; const n = E.T.nodo(m[2]); return `${n ? `«${E.T.nombre(n)}» ` : ""}(${m[2]}) ${m[1] === "ent" ? "entra en, s" : m[3]}`; };
$("#copiar").onclick = async () => { const p = E.peli, rot = rotulos(), rs = Object.keys(E.T.est), hay = x => rs.some(r => x.test(r)), notas = [...(E.T.AD.notas || []), [/^el:.*\|texto$/, p.texto], [/^esc:[^.]+\.vel$/, "«Velocidad» es del taller: en la película, divide entre ella lo que dura la escena y cada tiempo de adentro, y recorre las escenas que siguen."]].filter(([x, t]) => t && hay(x)).map(x => x[1]), l = rs.map(r => `- ${nombreDe(r)}${/^(el|ent):/.test(r) || !rot[r] ? "" : ` (${rot[r]})`}: ${JSON.stringify(afuera(E.T.inicial(r)))} → ${JSON.stringify(E.T.est[r])}`);
  const t = [`Cambios del taller en «${p.nombre}»`, `Se ve en: experiments/animacion/${p.archivo}`, "", ...l, "", "Dónde se cambia cada cosa:", ...p.fuente.map(([f, q]) => `- ${f}: ${q}`), p.rehacer, ...notas, "Las rutas «esc:», «g:», «el:» y «ent:» son del taller, no variables de la película: experiments/animacion/taller/README.md dice qué hace cada una."].join("\n");
  try { await navigator.clipboard.writeText(t); avisa(`Copiado: ${l.length} ${l.length === 1 ? "cambio" : "cambios"}. Pégalo en Claude para llevarlo a la película.`); } catch { avisa("El navegador no dejó copiar.", true); } };
document.querySelectorAll("dialog .cierra").forEach(b => { b.onclick = () => b.closest("dialog").close(); });
/* Todo lo que cambiaste en la película, con su regreso. */
const dc = $("#d-cambios"), corto = v => v === true ? "sí" : v === false ? "no" : Array.isArray(v) ? "lista" : String(v).slice(0, 40);
function cambios(vieja) { const rot = rotulos(), l = Object.keys(E.T.est); if (vieja === true) dc.querySelector(".ojo").hidden = false; if (!dc.open) dc.showModal(); if (!l.length) { dc.close(); return; }
  dc.querySelector("ul").replaceChildren(...l.map(r => el("li", {}, el("span", { title: r }, rot[r] || r, el("small", {}, `${corto(afuera(E.T.inicial(r)))} → ${corto(E.T.est[r])}`)), el("button", { "aria-label": "Volver al original: " + (rot[r] || r), title: "Volver al original", onclick: () => { cambia(r, undefined, false); panel(); capas(); cambios(); } }, "↺")))); }
dc.addEventListener("close", () => { dc.querySelector(".ojo").hidden = true; if (E.T) anota(); });
$("#quitatodo").onclick = () => { E.atras.push(clon(E.T.est)); E.adelante = []; aplica({}); dc.close(); avisa("Quedó como el original. «Deshacer» regresa tus cambios."); };
const dg = $("#d-guardados"), errG = dg.querySelector(".error"), intenta = f => async () => { errG.textContent = ""; try { await f(); } catch (e) { errG.textContent = e.message; } };
const cajon = () => E.peli.ajustes || E.peli.id;   // las fotos comparten los suyos
async function guardados() { const l = await pide(`/api/ajustes/${cajon()}`); dg.querySelector("ul").replaceChildren(...l.map(a => { const u = `/api/ajustes/${cajon()}/${encodeURIComponent(a.nombre)}`; const borra = el("button", { onclick: intenta(async () => { if (borra.dataset.seguro) { await pide(u, "DELETE"); await guardados(); } else { borra.dataset.seguro = 1; borra.textContent = "¿Borrar?"; } }) }, "Borrar");
    return el("li", {}, el("span", {}, a.nombre, el("small", {}, new Date(a.fecha).toLocaleString("es-MX", { dateStyle: "medium", timeStyle: "short" }))), el("button", { onclick: intenta(async () => { const j = await pide(u); E.atras.push(clon(E.T.est)); E.adelante = []; const mal = aplica(j.cambios); dg.close(); avisa(mal.length ? `«${a.nombre}» puesto, menos ${mal.length} valores que ya no existen.` : j.version && j.version !== E.T.M.version ? `«${a.nombre}» puesto. La película cambió desde que lo guardaste: revisa cada cambio.` : `«${a.nombre}» puesto.`, mal.length); }) }, "Poner"), borra); }), ...(l.length ? [] : [el("li", {}, "Todavía no guardas ninguno en esta película.")])); }
$("#guardados").onclick = () => { if (!E.T) return; calma(); dg.showModal(); intenta(guardados)(); };
/* Un nombre que ya existe pide otro clic. Las mayúsculas no cuentan: cada ajuste es un archivo, y en esta Mac «Ondas» y «ondas» son el mismo. */
const bg = $("#guardar"), igualito = s => s.normalize("NFC").toLowerCase(), calma = () => { delete bg.dataset.seguro; bg.textContent = "Guardar"; }; $("#nombre").oninput = calma;
const guarda = intenta(async () => { const n = $("#nombre").value.trim(), u = `/api/ajustes/${cajon()}`; if (!n) throw new Error("Ponle un nombre."); if (!Object.keys(E.T.est).length) throw new Error("Todavía no cambias nada en esta película.");
  if (bg.dataset.seguro !== n && (await pide(u)).some(a => igualito(a.nombre) === igualito(n))) { bg.dataset.seguro = n; bg.textContent = "¿Reemplazar?"; return; }
  await pide(`${u}/${encodeURIComponent(n)}`, "PUT", { cambios: E.T.est, version: E.T.M.version }); $("#nombre").value = ""; calma(); await guardados(); });
bg.onclick = guarda; dg.querySelector("form").onsubmit = e => { e.preventDefault(); guarda(); };
const dx = $("#d-exportar"), av = $("#avance"), bar = $("#barrita"); let vigila = 0;
$("#exportar").onclick = () => { para(); const foto = !!E.peli.foto; dx.querySelector("fieldset").hidden = foto; if (foto) $("[name=que][value=png]").checked = true; $("#t1").textContent = `${E.peli.w} × ${E.peli.h}`; $("#t2").textContent = `${E.peli.w * 2} × ${E.peli.h * 2} (tarda más)`; dx.showModal(); mira(); };
async function mira() { clearTimeout(vigila); let t = null, mal = ""; try { t = await pide("/api/exportar"); } catch (e) { mal = e.message; } const corre = t?.estado === "corre"; $("#sale").disabled = corre; $("#cancela").hidden = !corre; bar.hidden = !corre; if (!t) { av.textContent = mal; return; }
  if (corre) { bar.value = t.total ? t.hecho / t.total : 0; const falta = t.hecho > 5 ? (t.ms / t.hecho) * (t.total - t.hecho) / 1000 : 0; av.textContent = t.total ? `Cuadro ${t.hecho} de ${t.total}` + (falta ? `, faltan unos ${falta > 90 ? Math.round(falta / 60) + " min" : Math.ceil(falta) + " s"}` : "") : "Abriendo la película…"; vigila = setTimeout(mira, 600); return; }
  if (t.estado === "listo") av.replaceChildren("Listo: ", el("a", { href: "/salidas/" + t.archivo, target: "_blank" }, t.archivo), " (en experiments/animacion/taller/salidas/)"); else av.textContent = t.estado === "cancelado" ? "Cancelado." : "No salió: " + t.error; }
$("#sale").onclick = async () => { const q = document.querySelector("[name=que]:checked").value, s = actual(); try { await pide("/api/exportar", "POST", { pelicula: E.peli.id, estado: E.T.est, tipo: q === "png" ? "png" : "mp4", escena: q === "todo" ? null : E.escena, de: q === "png" ? E.t : q === "todo" ? 0 : s.oa, a: q === "png" ? E.t : q === "todo" ? E.info.dur : s.ob, escala: +document.querySelector("[name=escala]:checked").value }); } catch (e) { av.textContent = e.message; return; } mira(); };
$("#cancela").onclick = async () => { try { await pide("/api/exportar", "DELETE"); } catch {} mira(); }; dx.addEventListener("close", () => clearTimeout(vigila));
$("#pestanas").onclick = e => { const p = e.target.dataset.p; if (p) { E.pestana = p; $("#controles").scrollTop = 0; panel(); } }; $("#busca").oninput = panel; $("#solo").onchange = panel;

/* ---------- teclado ---------- */
/* Después de un clic del ratón, la barra espaciadora es de la película y no del botón que acabas de usar. Con el teclado, cada botón la conserva. */
let conRaton = false; addEventListener("pointerdown", () => { conRaton = true; }, true); addEventListener("keydown", () => { conRaton = false; }, true);
const sueltaBoton = () => { const a = document.activeElement; if (conRaton && a?.matches?.("button:not(.pin), summary, input[type=checkbox]") && !a.closest("dialog")) a.blur(); };
addEventListener("click", sueltaBoton); for (const d of document.querySelectorAll("dialog")) d.addEventListener("close", sueltaBoton);   // al cerrarse, un cuadro regresa el teclado al botón que lo abrió
addEventListener("keydown", e => { if (e.key === "Tab") mesa.classList.remove("raton"); if (document.querySelector("dialog[open]")) return; const en = e.target.closest?.("input:not([type=range]):not([type=checkbox]), textarea, select, dialog"); const m = e.metaKey || e.ctrlKey;
  if (m && e.key.toLowerCase() === "z" && !e.target.closest?.("textarea, input[type=search], #letrero, dialog")) { e.preventDefault(); e.shiftKey ? mueve("adelante", "atras") : mueve("atras", "adelante"); return; } if (Dias.D.abierto) return Dias.tecla(e); if (en || m || !E.T) return;
  if (e.key === " ") { if (e.target.matches?.("button:not(#juega, .pin), summary, input[type=checkbox]")) return; e.preventDefault(); if (!e.repeat) { espacio = true; espacio0 = performance.now(); mesa.classList.add("mano"); } return; }
  const f = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
  if (f && e.target.type !== "range") { if (E.sel && document.activeElement === mesa) { e.preventDefault(); const k = f[0] ? "x" : "y", r = `el:${E.sel}|${k}`; cambia(r, +E.T.lee(r) + (f[0] || f[1]) * (e.shiftKey ? 10 : 1)); } else if (f[0]) { e.preventDefault(); para(); va((Math.round(E.t * E.info.fps) + f[0] * (e.shiftKey ? 10 : 1)) / E.info.fps + 1e-5); } return; }
  if (e.key === "Escape" && E.sel) escoge(null); if (e.key === "0") ajusta(); if (e.key.toLowerCase() === "c") $("#comparar").click(); });
let espacio0 = 0; addEventListener("keyup", e => { if (e.key !== " " || !espacio) return; espacio = false; mesa.classList.remove("mano"); if (!gesto && performance.now() - espacio0 < 350) alterna(); }); addEventListener("blur", () => { espacio = false; mesa.classList.remove("mano"); });

/* ---------- fotos: con el botón, soltándolas en la ventana o pegándolas ---------- */
const manda = async (u, m, b, mas = {}) => { let r; try { r = await fetch(u, { method: m, headers: { "content-type": "application/octet-stream", ...mas }, body: b }); } catch { throw new Error("El taller está apagado. Préndelo y vuelve a intentar."); } if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || "No se pudo."); return r; };
const LADO = 2048;   // el grano está medido para ese lado largo
const esFoto = f => /^image\//.test(f.type) || /\.(hei[cf]|jpe?g|png|webp|avif|gif)$/i.test(f.name), abreFoto = async f => { try { return await createImageBitmap(f); } catch { return createImageBitmap(await (await manda("/api/fotos/convierte", "POST", f)).blob()); } };
async function agregaFoto(f) { const i = await abreFoto(f),
    k = LADO / Math.max(i.width, i.height), c = document.createElement("canvas"), x = c.getContext("2d"); c.width = Math.max(1, Math.round(i.width * k)); c.height = Math.max(1, Math.round(i.height * k)); x.fillStyle = "#fff"; x.fillRect(0, 0, c.width, c.height); x.imageSmoothingQuality = "high"; x.drawImage(i, 0, 0, c.width, c.height); i.close();
  const b = await new Promise(r => c.toBlob(r, "image/png")); return (await (await manda("/api/fotos/" + encodeURIComponent((f.name || "foto").replace(/\.[^.]*$/, "")), "PUT", b)).json()).id; }
/* Si estás viendo una foto con cambios, la nueva abre con esos mismos. */
async function agregaFotos(l) { l = [...l].filter(esFoto); if (!l.length) return avisa("Ahí no viene ninguna foto.", true); const est = E.peli?.foto && E.T ? clon(E.T.est) : {}, v = E.T?.M?.version; let id, mal = "";
  avisa(l.length > 1 ? `Abriendo ${l.length} fotos…` : "Abriendo la foto…"); for (const f of l) try { id = await agregaFoto(f); if (Object.keys(est).length) { pon(LLAVE(id), est); pon(LLAVE(id) + ":v", v); } } catch (e) { mal = `${f.name || "La foto"}: ${/decode/i.test(e.message) ? "no pude abrirla." : e.message}`; }
  if (id) { E.pelis = await pide("/api/peliculas"); await elige(id); } if (mal) avisa(mal, true); }
$("#agrega").onclick = () => $("#archivo").click(); $("#archivo").onchange = async e => { const l = [...e.target.files]; e.target.value = ""; if (l.length) await agregaFotos(l); };
const traeArchivo = e => [...e.dataTransfer?.types || []].includes("Files");
addEventListener("dragover", e => { if (!traeArchivo(e)) return; e.preventDefault(); if (Dias.D.abierto) return Dias.sobre(e); document.body.classList.add("suelta"); }); addEventListener("dragleave", e => { if (!e.relatedTarget) { document.body.classList.remove("suelta"); Dias.fuera(); } });
addEventListener("drop", e => { if (!traeArchivo(e)) return; e.preventDefault(); document.body.classList.remove("suelta"); if (Dias.D.abierto) return Dias.suelta(e); agregaFotos(e.dataTransfer.files); });
addEventListener("paste", e => { if (e.clipboardData?.files.length && !document.querySelector("dialog[open]")) { e.preventDefault(); if (Dias.D.abierto) return Dias.pega(e.clipboardData.files); agregaFotos(e.clipboardData.files); } });

/* ---------- las tomas de cada Día ---------- */
/* Al abrir un Día la película se cierra: sus cambios ya están guardados, y al volver a elegirla abre como la dejaste. */
function sale() { turno++; para(); mio.deja?.(); orig.deja?.(); mio.src = orig.src = "about:blank"; $("#f-original").hidden = true; mesa.classList.remove("dos"); $("#comparar").setAttribute("aria-pressed", false); Object.assign(E, { peli: null, T: null, O: null, info: null, escena: null, sel: null, atras: [], adelante: [] }); document.body.classList.remove("foto"); }
const Dias = tomas({ $, el, lim, avisa, pide, manda, pon, esFoto, abreFoto, pintaBarra, sale, lista });

window.taller = { E, elige, va, cambia, escoge, pinta, Dias };   // para la prueba y la consola
[E.pelis] = await Promise.all([pide("/api/peliculas"), Dias.trae()]); const q = new URLSearchParams(location.search), antes = lee("taller", {}), dia = q.get("dia") || !q.get("peli") && antes.dia;
if (dia && Dias.D.dias.some(d => d.id === dia)) await Dias.abre(dia, q.get("dia") ? q.get("toma") : antes.toma); else await elige(q.get("peli") || antes.peli || "wrapped", q.get("escena"));
