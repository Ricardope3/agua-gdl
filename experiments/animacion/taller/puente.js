/* puente.js: corre dentro de cada película (lo agrega servidor.mjs). Guarda los cambios como un mapa ruta → valor y los aplica.
   Rutas:  GOTA.vel, ESC[3].an[0].s …   un valor del código de la película, por su nombre (llaves y corchetes con número)
           css:--tinta                  una variable de color de la página
           esc:<escena>.<clave>         algo del taller para esa escena (velocidad, tono del fondo…)
           g:<clave>                    algo del taller para toda la película
           ent:<selector>               el segundo en que entra un elemento
           el:<selector>|<propiedad>    un elemento: x, y, escala, giro, color, texto…                                         */
(() => {
const M = window.__TALLER, G = (0, eval), clon = o => o === undefined ? undefined : JSON.parse(JSON.stringify(o)), igual = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const RUTA = /^[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*|\[\d+\]|\["[\w .-]+"\])*$/;
const aHex = v => "#" + v.map(x => Math.max(0, Math.min(255, Math.round(x))).toString(16).padStart(2, "0")).join(""), deHex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const DEF = { vel: 1, tono: 0, sat: 1, brillo: 1, contraste: 1, blur: 0, opac: 1, fvel: 1, fdes: 0, "ent.dur": 1, "ent.sube": 1, "ent.curva": "outC", latido: 1, grano: 1, pie: true, linea: 1 };
const est = {}, ini = {}, puesto = {}, B = { escena: null, vistos: {}, usa: {} };   // puesto: el texto que dejó el taller en cada elemento; vistos: por escena, qué elementos entran y cuándo; usa: qué fondos dibuja
const aj = (r, d) => r in est ? est[r] : d;
const clave = r => r.replace(/^(?:g:|esc:[^.]+\.)/, "");   // «esc:b06.g12-ini» es de un grupo de piezas (adaptadores.js)
const T = window.__taller = { M, G, est, ini, B, aj, clon, aHex, deHex };
const AD = T.AD = window.TALLER_AD[M.ad], escenario = T.escenario = document.querySelector("#stage:not([hidden]), #lienzo") || document.body;
const esJS = r => !/^(css|esc|g|ent|el):/.test(r);

/* ---------- leer y escribir ---------- */
function lee(r) {
  if (r.startsWith("css:")) return getComputedStyle(escenario).getPropertyValue(r.slice(4)).trim();
  if (r.startsWith("el:")) return r in est ? est[r] : propIni(r);
  if (r.startsWith("ent:")) return aj(r, B.t0?.[r.slice(4)]);
  if (!esJS(r)) return aj(r, r in (AD.def || {}) ? AD.def[r] : DEF[clave(r)]);
  if (!RUTA.test(r)) throw new Error("ruta no válida: " + r);
  return G("(" + r + ")"); }
function inicial(r) { if (r in ini) return ini[r];
  if (r.startsWith("esc:") || r.startsWith("g:")) return r in (AD.def || {}) ? AD.def[r] : DEF[clave(r)];
  if (r.startsWith("ent:")) return B.t0?.[r.slice(4)];
  if (r.startsWith("el:")) return propIni(r);
  return clon(lee(r)); }
function escribe(r, v) {
  if (r.startsWith("css:")) { for (const n of [document.documentElement, escenario]) n.style.setProperty(r.slice(4), v); return; }
  if (!esJS(r)) return;
  const viejo = lee(r);
  if (Array.isArray(viejo) && typeof v === "string" && /^#[0-9a-f]{6}$/i.test(v)) { deHex(v).forEach((x, i) => { viejo[i] = x; }); return; }   // en su lugar: otras tablas guardan el mismo arreglo
  if (Array.isArray(viejo) && Array.isArray(v)) { viejo.length = v.length; v.forEach((x, i) => { viejo[i] = clon(x); }); return; }
  window.__v = v; G(r + "=window.__v"); }
/* Un color guardado como [r, g, b] se maneja afuera como #rrggbb. */
const afuera = v => Array.isArray(v) && v.length === 3 && v.every(x => Number.isFinite(x) && x >= 0 && x <= 255) ? aHex(v) : v;
function pon(r, v) {
  if (!(r in ini)) { const i = clon(inicial(r)); if (i !== undefined) ini[r] = i; }
  const i = ini[r]; if (igual(v, i) || igual(v, afuera(i))) delete est[r]; else est[r] = v;
  escribe(r, Array.isArray(i) && !(r in est) ? i : v); trasCambio(r); }
const quita = r => { if (r in ini) pon(r, clon(ini[r])); else { delete est[r]; trasCambio(r); } };
let mapa = null, visto = {}, lista = null;   // lista: las piezas del cuadro de ahora
function trasCambio(r) { mapa = lista = null; if (esJS(r)) visto = {}; if (r.startsWith("el:")) { if (r.endsWith("|texto") && !(r in est)) { const n = nodo(r.slice(3, -6)); if (n && r in ini && n.textContent !== ini[r]) n.textContent = ini[r]; delete puesto[r]; } hoja(); } AD.despues?.(r, T); }
/* ¿La película todavía tiene esa ruta? */
const PROPS = new Set(["tam", "peso", "interletra", "interlinea", "color", "texto"]);
function existe(r) { try {
  if (r.startsWith("css:")) return lee(r) !== "";
  if (r.startsWith("ent:")) return Object.hasOwn(B.t0 || {}, r.slice(4));
  if (r.startsWith("el:")) { const i = r.lastIndexOf("|"), k = r.slice(i + 1); return (Object.hasOwn(CERO, k) || PROPS.has(k)) && !!nodo(r.slice(3, i)); }
  if (esJS(r)) return lee(r) !== undefined;
  const e = /^esc:([^.]+)\./.exec(r); return Object.hasOwn(AD.def, r) || Object.hasOwn(DEF, clave(r)) && (!e || escenas().some(s => s.id === e[1])); } catch { return false; } }
/* Una entrada o una pieza puede no existir hasta que su escena se dibuja: si falta alguna, recorre las escenas (primero un momento de cada una) y regresa a donde estaba. */
function aprende(rs) { const falta = () => !rs.every(existe), yo = B.escena, lt = B.lt; if (!falta()) return;
  busca: for (const fs of [[.5], [.02, .35, .65, .98]]) for (const s of escenas()) { for (const f of fs) dibuja(s, s.a + (s.b - s.a) * f); if (!falta()) break busca; } if (yo) pintaEsc(yo, lt); }
/* Deja puestos exactamente estos cambios. Regresa las rutas que la película no tiene. */
function carga(nuevo) { for (const r of Object.keys(est)) if (!(r in nuevo)) quita(r); aprende(Object.keys(nuevo).filter(r => /^(ent|el):/.test(r))); const mal = [];
  for (const r in nuevo) { try { if (!existe(r)) { mal.push(r); if (r in est) quita(r); } else if (!igual(est[r], nuevo[r])) pon(r, clon(nuevo[r])); } catch { delete est[r]; mal.push(r); } } return mal; }

/* ---------- el tiempo: cada escena puede ir más lenta o más rápida ---------- */
function escenas() { if (mapa) return mapa; let o = 0; mapa = AD.escenas(T).map(s => { const v = +aj(`esc:${s.id}.vel`, 1), d = (s.b - s.a) / v, r = { ...s, vel: v, oa: o, ob: o + d }; o += d; return r; }); return mapa; }
const dur = () => { const e = escenas(); return e[e.length - 1].ob; };
function enSalida(t) { const e = escenas(); return e.find(s => t < s.ob - 1e-6) || e[e.length - 1]; }
function pinta(tOut) { const s = enSalida(tOut), t = Math.max(s.a, Math.min(s.b - .001, s.a + (tOut - s.oa) * s.vel)); return dibuja(s, t); }
function pintaEsc(id, lt) { const s = escenas().find(x => x.id === id) || escenas()[0]; return dibuja(s, Math.max(s.a, Math.min(s.b - .001, s.a + lt))); }

/* ---------- capas: filtros del fondo y de la imagen entera ---------- */
const filtro = k => { const g = n => +lee(k + n), p = [];
  if (g("tono")) p.push(`hue-rotate(${g("tono")}deg)`); if (g("sat") !== 1) p.push(`saturate(${g("sat")})`); if (g("brillo") !== 1) p.push(`brightness(${g("brillo")})`);
  if (g("contraste") !== 1) p.push(`contrast(${g("contraste")})`); if (g("blur")) p.push(`blur(${g("blur")}px)`); if (g("opac") !== 1) p.push(`opacity(${g("opac")})`); return p.join(" "); };
const capas = (AD.capas || []).flatMap(s => [...document.querySelectorAll(s)]);
function dibuja(s, t) {
  lista = null; B.escena = s.id; B.t = t; B.lt = t - s.a; window.__err = null; window.__listo = [];
  renderAt(t);
  const f = filtro(`esc:${s.id}.`), g = filtro("g:img."), e = AD.previa && escenas(), p = e && e[e.findIndex(x => x.id === s.id) - 1];   // AD.previa: la capa donde se despide la escena anterior, con sus filtros
  for (const c of capas) c.style.filter = p && c.matches(AD.previa) ? filtro(`esc:${p.id}.`) : f; escenario.style.filter = g;
  for (const r in est) if (r.startsWith("el:") && r.endsWith("|texto")) { const n = nodo(r.slice(3, -6)); if (n && n.textContent !== est[r]) { if (n.textContent !== puesto[r]) ini[r] = n.textContent; n.textContent = puesto[r] = est[r]; } }   // ini: lo último que escribió la película, para cuando lo quites
  for (const s in girados) centra(s);
  return { escena: s.id, t, lt: t - s.a, err: window.__err || null }; }
const img = Object.fromEntries(["tono", "sat", "brillo", "contraste", "blur", "opac"].map(k => ["g:img." + k, DEF[k]])); AD.def = { ...img, ...(AD.def || {}) };

/* ---------- elementos ---------- */
const css = document.head.appendChild(document.createElement("style")), nodo = s => { try { return document.querySelector(s); } catch { return null; } };
const FUERA = "#la, #lb, #bg, #bg2, #grain, #cv, .layer, script, style, defs, defs *, .digit, .digit *, br";
function selector(n) { const p = []; for (let e = n; e && e !== document.body; e = e.parentElement) { if (e.id && /^[A-Za-z][\w-]*$/.test(e.id) && document.querySelectorAll("#" + e.id).length === 1) { p.unshift("#" + e.id); break; } p.unshift(`:nth-child(${[...e.parentElement.children].indexOf(e) + 1})`); } return p.join(" > "); }
const texto = n => { const c = n.cloneNode(true); c.querySelectorAll?.("style, script, defs, .info").forEach(x => x.remove()); for (const x of [...(c.querySelectorAll?.(".num[data-n]") || []), ...(c.matches?.(".num[data-n]") ? [c] : [])]) x.textContent = (+x.dataset.n).toLocaleString("es-MX");   // las cifras que ruedan
  c.querySelectorAll?.(".digit").forEach(x => { x.textContent = x.firstElementChild?.textContent || ""; }); c.querySelectorAll?.("*").forEach(x => { if (!x.matches(".num, .digit, .digit *, .num *, b, i, em, strong, tspan")) x.append(" "); }); return c.textContent.replace(/\s+/g, " ").trim(); };
const COMUN = { doble: "Doble raya", raya: "Raya", gota: "Gota", strip: "Tira", resalta: "Resaltado", tel: "Teléfono", capa: "Capa", fondo: "Fondo", fill: "Barra", lim: "Raya del límite", azul: "Línea azul", naranja: "Línea naranja", aro1: "Aro 1", aro2: "Aro 2", cabeza: "Punta de la línea", mapa: "Mapa", mu0: "Municipio 1", mu1: "Municipio 2", mu2: "Municipio 3", mu3: "Municipio 4" };
function nombre(n) { const t = texto(n); if (t) return t.length > 42 ? t.slice(0, 41) + "…" : t;
  const i = n.tagName === "IMG" ? n : n.querySelector?.("img"), f = i?.getAttribute("src"); if (f) return f.startsWith("data:") ? "Imagen" : "Imagen " + decodeURIComponent(f.split("/").pop());
  const c = [n.id, ...String(n.className?.baseVal ?? n.className ?? "").split(/\s+/)].map(k => Object.hasOwn(COMUN, k) && COMUN[k]).find(Boolean); if (c) return c;
  const g = n.tagName.toLowerCase(), e = getComputedStyle(n), w = n.offsetWidth, h = n.offsetHeight, url = x => /url\(/.test(x || ""); if (g === "canvas") return "Lienzo"; if (g === "svg" || n.ownerSVGElement) return n.id ? "Dibujo " + n.id : "Dibujo";
  if (url(e.backgroundImage) || [...n.querySelectorAll("*")].some(x => url(x.style.backgroundImage))) return "Foto"; if (url(e.maskImage) || n.querySelector("svg")) return "Dibujo"; return w && h && Math.min(w, h) < 9 ? "Raya" : n.id ? "Pieza " + n.id : "Pieza"; }
const raiz = id => AD.raiz?.(id, T) || [escenario];
function opaco(n) { let o = 1; for (let e = n; e && e !== document.documentElement; e = e.parentElement) { const c = getComputedStyle(e); if (c.display === "none" || c.visibility === "hidden" && e === n) return 0; o *= +c.opacity; if (e === escenario) break; } return o; }
/* Hay películas que no separan sus escenas en el DOM (AD.junta): de la escena es lo que se ve en alguno de siete momentos suyos. */
function seVen(id) { if (visto[id]) return visto[id]; const s = escenas().find(x => x.id === id), v = new Set(), yo = B.escena && escenas().find(x => x.id === B.escena), t = B.t, todo = [...escenario.querySelectorAll("*")];
  for (const f of [.05, .2, .35, .5, .65, .8, .95]) { dibuja(s, s.a + (s.b - s.a) * f); for (const n of todo) if (!v.has(n) && opaco(n) > .05) v.add(n); } if (yo) dibuja(yo, t); return visto[id] = v; }
function elementos(id) { if (lista?.id === id) return lista.l; const out = [], vio = new Set(), R = raiz(id), ve = AD.junta ? seVen(id) : null;
  for (const r of R) for (const n of r.querySelectorAll("*")) { if (vio.has(n) || out.length >= 90 || R.includes(n) || ve && !ve.has(n) || n.matches(FUERA)) continue; if (n.ownerSVGElement && !n.id && !(n.dataset?.e && texto(n))) continue;
    if (!(n.parentElement === r || n.id || n.dataset?.e || n.matches(".abs, .tile, .obj, .l, .bloque"))) continue; vio.add(n);
    let h = 0; for (let e = n.parentElement; e && e !== r; e = e.parentElement) if (vio.has(e)) h++; if (h > 2) continue; out.push({ sel: selector(n), nombre: nombre(n), nivel: h, tocado: false }); }
  const toc = new Set(Object.keys(est).filter(r => /^(el|ent):/.test(r)).map(r => r.replace(/^(el|ent):/, "").replace(/\|\w+$/, ""))); for (const e of out) e.tocado = toc.has(e.sel); lista = { id, l: out }; return out; }
function enPunto(x, y, hondo) { const l = elementos(B.escena), de = new Map(l.map(e => [nodo(e.sel), e])), grande = r => r.width * r.height > .92 * M.w * M.h;
  for (const n of document.elementsFromPoint(x, y)) { if (n === escenario || n === document.body || n === document.documentElement || n.matches(".digit, .digit *") === false && n.matches(FUERA) || raiz(B.escena).includes(n) || opaco(n) < .05) continue;
    if (!escenario.contains(n)) continue; let e = n; if (e.closest(".digit")) e = e.closest(".digit").parentElement;
    if (!hondo) { let p = e, alto = null; while (p && p !== escenario && !raiz(B.escena).includes(p)) { if (de.has(p)) alto = p; p = p.parentElement; } if (alto) e = alto; }
    if (grande(e.getBoundingClientRect())) continue; return de.get(e) || { sel: selector(e), nombre: nombre(e) }; }
  /* nada pintado justo ahí (el hueco de una gráfica): la pieza más chica cuya caja lo contiene */
  let mejor = null, area = Infinity; for (const [n, e] of de) { const r = n.getBoundingClientRect(), a = r.width * r.height; if (x >= r.left && x <= r.right && y >= r.top && y <= r.bottom && a < area && !grande(r) && opaco(n) >= .05) { mejor = e; area = a; } } return mejor; }
function caja(sel) { const n = nodo(sel); if (!n) return null; const r = n.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height, ve: opaco(n) > .02 }; }

/* Las propiedades van en una hoja de estilos aparte: translate, scale y rotate se suman al transform que la película pone en cada cuadro.
   Una palabra en medio de un renglón (display: inline) no obedece a translate: se corre con left y top, y solo al escalarla o girarla se vuelve un bloque. */
const sinHoja = f => { css.disabled = true; try { return f(); } finally { css.disabled = false; } }, enLinea = {};
const renglon = s => enLinea[s] ??= sinHoja(() => { const n = nodo(s), c = n && getComputedStyle(n); return !c || n.ownerSVGElement || n.tagName === "IMG" || c.display !== "inline" ? "no" : c.position === "static" ? "si" : "bloque"; });
/* Escalar y girar va alrededor del centro que se ve, no del transform-origin: centra() corrige translate en cada cuadro, porque la película mueve la pieza. */
let girados = {};
function centra(s) { const n = nodo(s); if (!n) return; const c = getComputedStyle(n), M = new DOMMatrixReadOnly(c.transform === "none" ? "" : c.transform), [ox, oy] = c.transformOrigin.split(" ").map(parseFloat); let b; try { b = n.ownerSVGElement ? n.getBBox() : null; } catch { return; }
  const x = (b ? b.x + b.width / 2 : (n.offsetWidth ?? n.clientWidth) / 2) - ox, y = (b ? b.y + b.height / 2 : (n.offsetHeight ?? n.clientHeight) / 2) - oy, vx = M.a * x + M.c * y + M.e, vy = M.b * x + M.d * y + M.f, { k, g } = girados[s], a = g * Math.PI / 180, C = k * Math.cos(a), S = k * Math.sin(a);
  n.style.setProperty("--tax", (vx - C * vx + S * vy).toFixed(2) + "px"); n.style.setProperty("--tay", (vy - S * vx - C * vy).toFixed(2) + "px"); }
/* Cuánto corre en pantalla un paso de «Horizontal» y uno de «Vertical»: hay piezas dentro de otras escaladas o giradas. [ax, ay, bx, by] */
function paso(s) { const n = nodo(s); if (!n) return [1, 0, 0, 1]; const l = renglon(s) === "si" && !(s in girados), ps = l ? ["position", "left", "top"] : ["translate"], antes = ps.map(p => [p, n.style.getPropertyValue(p), n.style.getPropertyPriority(p)]);
  const en = (x, y) => { if (l) { n.style.setProperty("position", "relative", "important"); n.style.setProperty("left", x + "px", "important"); n.style.setProperty("top", y + "px", "important"); } else n.style.setProperty("translate", `${x}px ${y}px`, "important"); const r = n.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; };
  const o = en(0, 0), a = en(100, 0), b = en(0, 100); for (const [p, v, q] of antes) v ? n.style.setProperty(p, v, q) : n.style.removeProperty(p); return [(a[0] - o[0]) / 100, (a[1] - o[1]) / 100, (b[0] - o[0]) / 100, (b[1] - o[1]) / 100]; }
const MAL = /[;{}<\\]/;
function hoja() { const por = {}, gira = {}; for (const r in est) if (r.startsWith("el:")) { const i = r.lastIndexOf("|"), s = r.slice(3, i); (por[s] ||= {})[r.slice(i + 1)] = est[r]; }
  for (const s in girados) for (const v of ["--tax", "--tay"]) nodo(s)?.style.removeProperty(v);
  css.textContent = Object.entries(por).filter(([s]) => !MAL.test(s)).map(([s, p]) => { const d = [], n = k => +p[k], f = [], base = nodo(s)?.style.filter || "", x = n("x") || 0, y = n("y") || 0, g = "escala" in p || "giro" in p, l = renglon(s); if (g) gira[s] = { k: "escala" in p ? n("escala") : 1, g: n("giro") || 0 };
    if (l === "si" && !g) { if (x || y) d.push("position:relative", `left:${x}px`, `top:${y}px`); } else { if (l !== "no" && (x || y || g)) d.push("display:inline-block"); if (g) d.push(`translate:calc(${x}px + var(--tax, 0px)) calc(${y}px + var(--tay, 0px))`); else if (x || y) d.push(`translate:${x}px ${y}px`); } if ("escala" in p) d.push(`scale:${n("escala")}`); if ("giro" in p) d.push(`rotate:${n("giro")}deg`);
    if ("opac" in p) f.push(`opacity(${n("opac")})`); if ("blur" in p) f.push(`blur(${n("blur")}px)`); if ("brillo" in p) f.push(`brightness(${n("brillo")})`); if (f.length) d.push(`filter:${base ? base + " " : ""}${f.join(" ")}`);
    if ("tam" in p) d.push(`font-size:${n("tam")}px`); if ("interletra" in p) d.push(`letter-spacing:${n("interletra")}em`); if ("interlinea" in p) d.push(`line-height:${n("interlinea")}`); if ("peso" in p) d.push(`font-weight:${n("peso")}`);
    if (/^#[0-9a-f]{6}$/i.test(p.color || "")) d.push(`color:${p.color}`, ...(nodo(s)?.ownerSVGElement ? [`fill:${p.color}`] : [])); if (p.oculto) d.push("visibility:hidden");
    return `${s}{${d.map(x => x + "!important").join(";")}}`; }).join("\n"); girados = gira; for (const s in girados) centra(s); }
const CERO = { x: 0, y: 0, escala: 1, giro: 0, opac: 1, blur: 0, brillo: 1, oculto: false };
function propIni(r) { if (r in ini) return ini[r]; const i = r.lastIndexOf("|"), n = nodo(r.slice(3, i)), k = r.slice(i + 1); if (k in CERO) return CERO[k]; if (!n) return undefined;
  css.disabled = true; const c = getComputedStyle(n), px = parseFloat(c.fontSize) || 16; let v;
  if (k === "tam") v = Math.round(px * 10) / 10; else if (k === "interletra") v = Math.round((parseFloat(c.letterSpacing) || 0) / px * 1000) / 1000; else if (k === "interlinea") v = Math.round((parseFloat(c.lineHeight) || px * 1.2) / px * 100) / 100;
  else if (k === "peso") v = +c.fontWeight || 400; else if (k === "color") { const q = n.ownerSVGElement ? c.fill : c.color, m = q.match(/[\d.]+(?:e-\d+)?/g), u = q.startsWith("color(srgb") ? 255 : 1; v = m ? aHex(m.slice(0, 3).map(x => x * u)) : "#000000"; } else if (k === "texto") v = n.textContent;
  css.disabled = false; return v; }
function propiedades(sel) { const n = nodo(sel); if (!n) return []; const r = k => `el:${sel}|${k}`, c = (k, nom, min, max, paso, u) => ({ ruta: r(k), nombre: nom, tipo: "num", min, max, paso, u }), W = M.w, H = M.h, tiene = [...n.childNodes].some(x => x.nodeType === 3 && x.data.trim()), hoja1 = !n.children.length && !!n.textContent.trim(), R = document.createRange(); R.selectNodeContents(n); const renglones = new Set([...R.getClientRects()].map(q => Math.round((q.top + q.bottom) / 20))).size;
  const g = [{ id: "el-lugar", titulo: "Lugar y tamaño", controles: [c("x", "Horizontal", -W, W, 1, "px"), c("y", "Vertical", -H, H, 1, "px"), c("escala", "Tamaño", .1, 4, .01, "×"), c("giro", "Giro", -180, 180, .5, "°")] },
    { id: "el-ver", titulo: "Aspecto", controles: [c("opac", "Opacidad", 0, 1, .01), c("brillo", "Brillo", 0, 3, .01), c("blur", "Desenfoque", 0, 60, .5, "px"), { ruta: r("oculto"), nombre: "Oculto", tipo: "si" }] }];
  if (tiene) g.splice(1, 0, { id: "el-letra", titulo: "Letra", controles: [...(hoja1 ? [{ ruta: r("texto"), nombre: "Texto", tipo: "texto" }] : []), c("tam", "Cuerpo", 8, 400, 1, "px"), c("peso", "Peso", 100, 900, 100), c("interletra", "Entre letras", -.15, .5, .005, "em"), renglones > 1 || r("interlinea") in est ? c("interlinea", "Entre renglones", .6, 2.4, .01) : null, { ruta: r("color"), nombre: "Color", tipo: "color" }] });
  if (!tiene && texto(n)) g.at(-1).nota = "Doble clic en un texto para cambiar su letra";
  const suyos = controles(B.escena).flatMap(g => g.controles).filter(c => c.el === sel); if (suyos.length) g.unshift({ id: "el-tiempo", titulo: "Cuándo", controles: suyos });
  return completa(g); }

/* ---------- controles ---------- */
function completa(gs) { return gs.filter(Boolean).map(g => ({ ...g, controles: g.controles.filter(Boolean).map(c => { try { const v = afuera(clon(lee(c.ruta))), i = afuera(clon(inicial(c.ruta))); return v === undefined ? null : { ...c, valor: v, ini: i }; } catch { return null; } }).filter(Boolean) })).filter(g => g.controles.length); }
const N = (ruta, nombre, min, max, paso, u, mas) => ({ ruta, nombre, tipo: "num", min, max, paso, u, ...mas });
T.N = N; T.C = (ruta, nombre) => ({ ruta, nombre, tipo: "color" }); T.S = (ruta, nombre, opciones) => ({ ruta, nombre, tipo: "lista", opciones }); T.SI = (ruta, nombre) => ({ ruta, nombre, tipo: "si" });
const filtros = k => [N(k + "tono", "Tono", -180, 180, 1, "°"), N(k + "sat", "Saturación", 0, 3, .01, "×"), N(k + "brillo", "Brillo", 0, 2.5, .01, "×"), N(k + "contraste", "Contraste", 0, 2.5, .01, "×"), N(k + "blur", "Desenfoque", 0, 60, .5, "px"), N(k + "opac", "Opacidad", 0, 1, .01)];
function controles(id) { const s = escenas().find(x => x.id === id) || escenas()[0], a = AD.controles(s, T), e = `esc:${s.id}.`;
  return completa([!a.sinRitmo && { id: "ritmo", titulo: "Ritmo", controles: [N(e + "vel", "Velocidad", .1, 4, .01, "×"), ...(a.ritmo || [])] }, ...(a.antes || []),
    !a.sinFondo && capas.some(c => c.checkVisibility()) && { id: "fondo", titulo: "Fondo", controles: [...(a.fondo || []), ...(a.sinFiltros ? [] : filtros(e))] }, ...(a.grupos || []),
    !a.sinImagen && { id: "imagen", titulo: "Toda la película", cerrado: true, controles: [...(a.todo || []), ...filtros("g:img.")] }]); }
/* Todos los números y colores que la película declara al principio de un renglón, tengan o no un control propio. */
const SIN = new Set(["FPS", "DUR", "W", "H", "q", "qs", "G0", "NL", "WC", "HC", "WR", "HR", "OX", "OY", "RX", "RY", "CEL", "CR", "RV", "DPR", "TAU", "REV_N", "CR_N", "CRH_N", "MAPA", "SERIE", "DATOS", "u", "v", "wx", "wy", "d1", "d2", "d3", "d4", "e1", "e2", "c1", "ml", "mf", "mc", "mh", "mt", "md", "SUBE", "bgUsed", "GEO"]);
function todos() { const out = [], vio = new Set();   // vio: un valor con dos nombres se ofrece una sola vez
  for (const n of M.nombres) { if (SIN.has(n) || AD.sin?.(n, T) || /_(GW|GH|FPS|N|K|C|LW|LH)$/.test(n)) continue; let v; try { v = G("(" + n + ")"); } catch { continue; } const cs = [];
    const anda = (v, r, nom, h) => { if (cs.length > 260 || h > 5 || AD.sin?.(r, T)) return; if (typeof v === "number" && Number.isFinite(v)) { const m = Math.abs(v) || 1, ent = Number.isInteger(v) && m > 8; cs.push(N(r, nom, v < 0 ? -3 * m : 0, v === 0 ? 1 : 3 * m, ent ? 1 : +(10 ** Math.floor(Math.log10(m) - 2)).toPrecision(1))); return; }
      if (typeof v === "string") { if (/^#[0-9a-f]{6}$/i.test(v)) cs.push(T.C(r, nom)); return; } if (typeof v === "boolean") { cs.push(T.SI(r, nom)); return; }
      if (!v || typeof v !== "object" || vio.has(v)) return; vio.add(v);
      if (Array.isArray(v)) { if (v.length > 80 || !v.length) return; if (v.length === 3 && v.every(x => Number.isInteger(x) && x >= 0 && x <= 255) && v.some(x => x > 20)) { cs.push(T.C(r, nom)); return; } v.forEach((x, i) => anda(x, `${r}[${i}]`, `${nom} ${i + 1}`.trim(), h + 1)); return; }
      const p = Object.getPrototypeOf(v); if (p !== Object.prototype && p !== null) return; const ks = Object.keys(v); if (ks.length > 120) return;   // más que eso es una tabla de datos; PARAMS, de reflejos-agua, tiene 91
      for (const k of ks) { const rr = /^[A-Za-z_$][\w$]*$/.test(k) ? `${r}.${k}` : /^[\w .-]+$/.test(k) ? `${r}["${k}"]` : null; if (rr) anda(v[k], rr, `${nom} ${k}`.trim(), h + 1); } };
    anda(v, n, typeof v === "object" ? "" : n, 0); if (cs.length) out.push({ id: "v-" + n, titulo: n, cerrado: true, codigo: true, controles: cs }); }
  return completa(out); }

Object.assign(T, { texto, lee, inicial, pon, quita, carga, escenas, dur, pinta, pintaEsc, controles, todos, elementos, enPunto, caja, paso, propiedades, selector, nombre, nodo,
  info: () => ({ w: M.w, h: M.h, fps: M.fps, dur: dur(), escenas: escenas() }), errores: () => window.__ERR });
AD.prepara?.(T);
/* La película termina de acomodarse con sus letras e imágenes cargadas (y sus láminas, si las espera en window.ready); después, el taller manda en el tiempo. */
T.lista = Promise.all([document.readyState === "complete" ? 0 : new Promise(r => addEventListener("load", r, { once: true })), document.fonts?.ready, window.ready]).then(() => new Promise(r => setTimeout(r, 30))).then(() => true);
})();
