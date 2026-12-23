/* escena.js: la escena de la altura en Zapopan para la película del panel, seis dibujos con las mismas dos líneas.
   Corre después de wrapped.js (film-N.html, escrito por build.py) y lee solo DATA. Cada cuadro es función de t.
   Tiempos: r1 0–2.5 s (rótulo 0.30, pregunta 0.367: «label, name… 2 frames apart»), sale en su sitio en 0.10 s;
   0.13 s solo fondo («Year change»); r2 entra 2.633 (rótulo) y 2.70 (línea), subiendo 36 px en 0.2333 s (wrapped.js, «sube»).
   El dibujo arranca a 2.85 s. En LUZ la parte alta se enciende en el acento y «mayoría» pasa a blanco (énfasis de la película). */
(() => {
const S = ESC[0], X = DATA, TX = X.texto, V = X.variante, DPR = window.devicePixelRatio || 1;
S.cfg = ["lavender", V === 2 ? "anillos" : "ondas2"];   // 2: el fondo de b09, los anillos (Ricardo, 3 dic 2026)
/* 2 con lámina (X.antes, build.py; Ricardo, 3 dic: «add this slide before the animation, have the map seamlessly turn into the next slide»):
   primero la lámina de la variante 5 tal cual, con sus tiempos; en P2.antes (ini, dur) sus dos mapas vuelan y se juntan en el mapa de la 2,
   que sigue en su propio reloj: el segundo P2.antes.entra del mapa es el final del vuelo. t0() es dónde cae el cero del mapa en la película. */
const LAMINA = V === 2 && !!X.antes, t0 = () => LAMINA ? P2.antes.ini + P2.antes.dur - P2.antes.entra : 0;
/* desde b26 (film-2-b26.html, para la película; Ricardo, 3 dic: «seamlessly transition between these two slides, doesnt matter if you
   remove the "donde estan" slides»): sin r1. El cuadro 0 es el último completo de b26 (su marca y su calor, #b26, quietos en X.desde.lt);
   sus textos se van, Zapopan se enciende encima en la proyección de b26 (X.desde, build.py) y se parte en las dos mitades de la lámina,
   que llegan a su lugar a 2.5 s; la leyenda de b26 viaja con ellas. De ahí en adelante, la lámina y el vuelo de siempre */
const DESDE = LAMINA && !!X.desde, B26 = DESDE ? document.getElementById("b26") : null;
const TD = { rotulos: [0, .4], textos: [.05, .4], mapa: [.15, .35], b26: [.45, .4], parte: [.7, 1.8], fondo: [1.3, 1.2], fin: [.5, .3, .4] };
/* el vuelo, u de 0 a 1 en P2.antes: los dos mapas (y el fondo) en u 0–0.6; luego el titular, con el bloque aún arriba, baja cada palabra
   a su renglón (0.45–0.65), y después las palabras se corren a la izquierda mientras todo el bloque baja a su lugar, con la leyenda
   (0.6–1). Así ninguna palabra pasa sobre otra ni sobre el mapa (medido cuadro a cuadro, 3 dic). El fondo pasa de las ondas de la lámina
   a los anillos en u 0.75–1.25, ya con el bloque bajando: la franja de arriba de los anillos es más alta y tapaba la entradilla en su lugar de la lámina */
const avance = lt => LAMINA ? prog(lt, P2.antes.ini, Math.max(P2.antes.dur, 1e-3)) : 1;
const eMapa = u => vaiven(clamp(u / .6)), eRenglon = u => vaiven(clamp((u - .45) / .2)), eBloque = u => vaiven(clamp((u - .6) / .4));
const eFondo = lt => LAMINA ? vaiven(clamp(((lt - P2.antes.ini) / Math.max(P2.antes.dur, 1e-3) - .75) / .5)) : 1;
/* 2: los anillos de b09 a su velocidad al principio y luego cada vez más lentos, hasta un 15 %, para terminar en su segundo X.fondo_fin,
   cuando el anillo de arriba sigue entero (build.py). tau sale de pedir que al final del mapa (DM s en su reloj) lleguen a ese segundo. */
const DM = X.dur_mapa || DUR;
if (V === 2 && DM > X.fondo_fin) { const k = .15, FIN = X.fondo_fin, va = (lt, tau) => k * lt + (1 - k) * tau * (1 - Math.exp(-lt / tau));
  let tau = 1; if (k * DM < FIN) { let lo = .05, hi = 1e3; for (let i = 0; i < 80; i++) { tau = (lo + hi) / 2; if (va(DM, tau) > FIN) hi = tau; else lo = tau; } }
  FONDO.anillos = k * DM < FIN ? lt => bgRings(null, va(Math.max(0, lt - t0()), tau)) : lt => bgRings(null, Math.max(0, lt - t0()) * FIN / DM); window.FONDO_T = lm => va(lm, tau); }
if (X.acomodo === "arriba") ARRIBA.add(S.id);
const LUZ = { 1: 5.3, 2: 5.2, 3: 4.6, 4: 5.6, 5: 4.8, 6: 5.6 }[LAMINA ? 5 : V];   // con lámina, «mayoría» se enciende en la lámina, como en la 5

/* ---------- colores: un acento (lavanda), el suelo y el blanco de la película ---------- */
const INK = hex(PAL.lavender.ink), SUELO = [26, 26, 26], BLANCO = hex("#f4f4f4");
const mix = (a, b, p) => [0, 1, 2].map(i => lerp(a[i], b[i], p));
const tono = k => mix(SUELO, INK, k);              // .30 = --ink3, .72 = --ink2
const rgb = (c, a = 1) => `rgba(${c.map(v => Math.round(v)).join(",")},${a})`;
const TENUE = tono(.30);

/* ---------- texto ---------- */
const mk = (padre, tag, cls, html, css) => { const n = document.createElement(tag); if (cls) n.className = cls; if (html != null) n.innerHTML = html; if (css) n.style.cssText = css; padre.appendChild(n); return n; };
const r1 = mk(S.el, "div", "txt centro grande", null, "gap:30px");
mk(r1, "p", "l cap", TX.rotulo).dataset.e = "0.30,0.60,sube";
mk(r1, "p", "l tit", `<b>${TX.pregunta}</b>`).dataset.e = "0.367,0.60,sube";
const cls2 = { arriba: "txt ancho", izq: "txt", der: "txt der" }[X.acomodo];
const r2 = mk(S.el, "div", cls2, null, X.acomodo === "arriba" ? "gap:10px" : "gap:18px");
/* con lámina cada palabra va en su caja (.w, build.py) para volar de su lugar en la lámina (el acomodo de arriba) al suyo junto al mapa */
const palabras = (s, marca) => s.split(" ").map(w => w === marca ? `<span class="marca" data-e="${LUZ},1.20,marca"><span class="w">${w}</span></span>` : `<span class="w">${w}</span>`).join(" ");
if (LAMINA && !TX.linea.split(" ").includes(TX.marca)) throw new Error("la marca no es una palabra de la línea");
const cap2 = mk(r2, "p", "l cap", LAMINA ? palabras(TX.rotulo) : TX.rotulo); cap2.dataset.e = "2.633,0.60,sube";
const linea = LAMINA ? palabras(TX.linea, TX.marca) : TX.linea.replace(TX.marca, `<span class="marca" data-e="${LUZ},1.20,marca">${TX.marca}</span>`);
const tit2 = mk(r2, "p", "l tit", `<b>${linea}</b>`); tit2.dataset.e = "2.70,0.60,sube";
/* las entradas de b26 van en el reloj de b26, una vez, en su último cuadro completo: fuera de las de la escena */
S.an = anims(S.el).filter(x => !(B26 && B26.contains(x.n)));
if (B26) for (const x of anims(B26)) aplica(x, X.desde.lt);
/* el mismo texto en el acomodo de la lámina, oculto: de aquí sale dónde va cada palabra mientras dura la lámina */
const r2A = LAMINA ? mk(S.el, "div", "txt ancho", null, "gap:10px;visibility:hidden") : null;
const capA = r2A && mk(r2A, "p", "l cap", palabras(TX.rotulo)), titA = r2A && mk(r2A, "p", "l tit", `<b>${palabras(TX.linea)}</b>`);
/* u, el avance del vuelo: 0, cada palabra en su lugar de la lámina; 1, en el suyo. La bajada de cada palabra es la del bloque (la de la
   primera palabra, que no cambia de renglón) más la de su renglón. Se mide sin las transformaciones de los párrafos (la entrada «sube»
   y el scaleX(1.28) del titular) y el desplazamiento va dentro del párrafo, así que en x se divide entre su escala */
let quietas = false;
function vuelan(u) {
  if (!LAMINA) return;
  if (u >= 1) { if (!quietas) { for (const w of r2.querySelectorAll(".w")) w.style.transform = ""; quietas = true; } return; }
  quietas = false;
  const sg = document.getElementById("lienzo").getBoundingClientRect().width / 1920;
  for (const [pB, pA, k] of [[cap2, capA, 1], [tit2, titA, 1.28]]) {
    const tB = pB.style.transform, wb = [...pB.querySelectorAll(".w")], wa = [...pA.querySelectorAll(".w")];
    pB.style.transform = pA.style.transform = "none"; for (const w of wb) w.style.transform = "";
    const rb = pB.getBoundingClientRect(), ra = pA.getBoundingClientRect();
    const d = wb.map((w, i) => { const b = w.getBoundingClientRect(), a = wa[i].getBoundingClientRect();
      return [((ra.left - rb.left) + k * ((a.left - ra.left) - (b.left - rb.left))) / (k * sg), (a.top - b.top) / sg]; });
    pB.style.transform = tB; pA.style.transform = "";
    const er = eRenglon(u), eb = eBloque(u), dB = d[0][1];
    wb.forEach((w, i) => { w.style.transform = `translate(${(d[i][0] * (1 - eb)).toFixed(2)}px,${(dB * (1 - eb) + (d[i][1] - dB) * (1 - er)).toFixed(2)}px)`; });
  }
}

/* ---------- el dibujo: un lienzo a la resolución del cuadro (a 4K, DPR 2) y etiquetas en HTML ---------- */
const pic = mk(S.el, "div", "pic");
function lienzo2d() { const c = mk(pic, "canvas"); c.width = 1920 * DPR; c.height = 1080 * DPR; const g = c.getContext("2d"); g.setTransform(DPR, 0, 0, DPR, 0, 0); return g; }
function et(html, x, y, cls = "leyenda", css = "") { return mk(pic, "div", "et " + cls, html, `left:${x}px;top:${y}px;` + css); }
const aparece = (n, lt, s, d = 0.3333) => { const o = outC(prog(lt, s, d)); n.style.opacity = o.toFixed(3); n.style.visibility = o > 0 ? "visible" : "hidden"; };
const sube = (n, lt, s, extra = "") => { const e = outC(prog(lt, s, 0.2333)); n.style.opacity = e.toFixed(3); n.style.visibility = e > 0 ? "visible" : "hidden"; n.style.transform = `translateY(${((1 - e) * 36).toFixed(2)}px) ${extra}`; };
const sigue = (lt, s, d = 0.33) => outC(prog(lt, s, d));
const m = n => miles(n);
const COL = X.col;

/* ================= 1. La escalera: reportes por cada 1,000 habitantes por franja de 20 m ================= */
function v1() {
  const g = lienzo2d(), B = X.esc, n = B.length, x0 = 250, x1 = 1670, p = (x1 - x0) / n, w = p * 0.70, yb = 850, k = 430 / Math.max(...B.map(b => b.tasa));
  const xe = e => x0 + (e - B[0].desde) / 20 * p;
  const ticks = [1500, 1600, 1700].map(e => ({ e, n: et(`${m(e)} m`, xe(e), yb + 22, "leyenda", "transform:translateX(-50%)") }));
  const uni = et(TX.unidad, x0 - 10, 352);
  return lt => {
    g.clearRect(0, 0, 1920, 1080);
    const a = sigue(lt, 2.85);
    g.globalAlpha = a; g.fillStyle = rgb(TENUE); g.fillRect(x0 - 16, yb, x1 - x0 + 32, 2);
    for (const t of ticks) { g.fillRect(xe(t.e) - 1, yb, 2, 12); aparece(t.n, lt, 2.85); }
    aparece(uni, lt, 3.0);
    g.globalAlpha = 1;
    B.forEach((b, i) => {
      const h = b.tasa > 0 ? Math.max(2, b.tasa * k) * vaiven(prog(lt, 3.1 + 0.1 * i, 0.8)) : 0;
      if (h <= 0) return;
      const luz = b.desde >= X.luz_desde ? sigue(lt, LUZ + 0.08 * (B.findIndex(q => q.desde >= X.luz_desde) - i) * -1) : 0;
      g.fillStyle = rgb(mix(tono(.42), INK, luz));
      g.beginPath(); g.roundRect(x0 + i * p + (p - w) / 2, yb - h, w, h, [Math.min(3, h / 2), Math.min(3, h / 2), 0, 0]); g.fill();
    });
  };
}

/* ================= 2. El mapa que se inclina: desde arriba, color por reportes por cada 1,000; se inclina, el piso sube con la altura y cada colonia levanta su columna,
   alta según sus reportes (Ricardo, 3 dic 2026: los cinco con nombre son las cinco más altas) ================= */
/* Los números del mapa viven en P2. ajustes-2.html los mueve en vivo; build.py pone en window.AJUSTES los de ajustes-2.json.
   Cada movimiento va de «de» a «a» entre ini e ini + dur por su curva, en el reloj del mapa (con lámina, su cero cae en t0() de la película).
   Sin ajustes-2.json, estos valores dan el rotacion-2.mp4 que se rodó el 3 dic (sin lámina). */
const P2_BASE = {
  inclina: { de: 0, a: 58, ini: 3.9, dur: 1.3, curva: "vaiven" },       // grados desde la vista de arriba
  giro: { de: 0, a: -14, ini: 4.2, dur: 4.8, curva: "vaiven" },         // grados, alrededor del centro de la población
  zoom: { de: .94, a: .94, ini: 3.9, dur: 1.3, curva: "vaiven" },       // por el encuadre que cabe en la caja
  panX: { de: 0, a: 0, ini: 3.9, dur: 1.3, curva: "vaiven" },           // px a la derecha
  panY: { de: 0, a: 212.8, ini: 3.9, dur: 1.3, curva: "vaiven" },       // px hacia abajo
  relieve: { de: 0, a: .035, ini: 3.9, dur: 1.3, curva: "vaiven" },     // km de alto por metro sobre la base
  altura: { de: 0, a: 1, ini: 3.9, dur: 1.3, curva: "vaiven2" },        // color: 0 por reportes, 1 por altura
  columnas: { de: 0, a: 1, ini: 4.8, dur: 1, curva: "vaiven" },         // parte de su alto
  aparece: { ini: 2.85, dur: .33 }, calor: { ini: 3, dur: .7 },
  nombres: { ini: 11.2, dur: .33, paso: .1 },                             // los cinco con más reportes, uno tras otro
  base: 1420, alto: 4.2, ancho: .28, tope: 1.4,
  recorte: { izq: 780, der: 1880, arriba: 150, abajo: 880 },
};
/* antes: la lámina. ini y dur en el reloj de la película (el vuelo); entra, el segundo del mapa en que acaba. Los de build.py (ANTES) */
if (LAMINA) P2_BASE.antes = { ...X.antes };
const funde = (a, b) => { const o = Array.isArray(a) ? a.slice() : { ...a }; for (const k in b || {}) o[k] = a[k] && typeof a[k] === "object" && b[k] && typeof b[k] === "object" ? funde(a[k], b[k]) : b[k]; return o; };
const P2 = V === 2 ? (window.P2 = funde(P2_BASE, window.AJUSTES)) : P2_BASE;
window.P2_BASE = P2_BASE;
const CURVA = { lineal: x => x, vaiven, ioC, outC, inC, vaiven2: x => { const v = vaiven(x); return v * v * (3 - 2 * v); } };
const mov = (M, lt) => lerp(M.de, M.a, (CURVA[M.curva] || vaiven)(prog(lt, M.ini, Math.max(M.dur, 1e-3))));
/* la leyenda del calor de b26: la rampa, 0 · dmax/4 · dmax+ y su unidad centrada debajo (la 5 y la 2: la misma, para que vuele entera) */
function leyenda(x, y) {
  const GRAD = X.stops.map(([p, c]) => `rgba(${c[0]},${c[1]},${c[2]},${(c[3] / 255).toFixed(2)}) ${Math.round(p * 100)}%`).join(",");
  return et(`<div style="height:14px;border-radius:3px;background:linear-gradient(90deg,${GRAD})"></div>` +
    `<div style="position:relative;height:34px"><span style="position:absolute;left:0;top:6px">0</span><span style="position:absolute;left:50%;top:6px;transform:translateX(-50%)">${m(X.dmax / 4)}</span>` +
    `<span style="position:absolute;right:0;top:6px">${m(X.dmax)}+</span></div><div style="text-align:center">${TX.calor}</div>`, x, y, "leyenda", "width:460px");
}

/* la lámina «Dos Zapopan» (la 5, y la primera de la 2 con lámina): las colonias que dibuja, su encuadre en dos mitades y el texto de cada lado.
   L.ox, L.oy: dónde cae la esquina X0, Y0 de cada mitad. textos(lt, crece, sal): las entradas de la 5; sal 0 los apaga */
function lamina() {
  const C = COL.filter(c => c.a.length && (c.pob > 0 || c.r > 0));
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, X0 = 1e9, X1 = -1e9, Y0 = 1e9, Y1 = -1e9;
  for (const c of C) for (const rr of c.a) for (let i = 0; i < rr.length; i += 2) { const x = rr[i], y = rr[i + 1];
    X0 = Math.min(X0, x); X1 = Math.max(X1, x); Y0 = Math.min(Y0, y); Y1 = Math.max(Y1, y);
    if (c.pob > 0) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } }
  const MW = 400, MH = 470, s = Math.min(MW / (x1 - x0), MH / (y1 - y0));
  const lados = [
    { x: 80, nombre: TX.arriba, det: TX.arriba_d, n: X.cuenta.arriba, de: c => c.e >= X.corte },
    { x: 1000, nombre: TX.abajo, det: TX.abajo_d, n: X.cuenta.abajo, de: c => c.e < X.corte }];
  for (const L of lados) {
    L.ox = L.x + (MW - s * (x1 - x0)) / 2 - s * (x0 - X0); L.oy = 360 + (MH - s * (y1 - y0)) / 2 - s * (y0 - Y0);
    const tx = L.x + MW + 40;
    L.nom = et(`<b>${L.nombre}</b>`, tx, 380, "", "font:800 60px/1.1 var(--sans);letter-spacing:-.01em;color:var(--ink);transform-origin:0 50%");
    L.num = et("", tx, 488, "", "font:800 96px/1.1 var(--sans);letter-spacing:-.01em;color:var(--ink);transform-origin:0 50%");
    L.rep = et(TX.reportes, tx, 600, "l cap", "font-size:34px");
    L.det = et(L.det.split(" · ").join("<br>"), tx, 680, "l cap");
  }
  const textos = (lt, crece, sal = 1) => lados.forEach((L, j) => {
    sube(L.nom, lt, 3.05 + .067 * j, "scaleX(1.28)");
    sube(L.num, lt, 3.8, "scaleX(1.28)"); rueda(L.num, L.n, crece);
    sube(L.rep, lt, 3.63); sube(L.det, lt, 4.0 + .067 * j);
    if (sal < 1) for (const n of [L.nom, L.num, L.rep, L.det]) { const o = +n.style.opacity * sal; n.style.opacity = o.toFixed(3); if (o <= 0) n.style.visibility = "hidden"; }
  });
  return { C, X0, Y0, X1, Y1, s, lados, textos };
}

function v2() {
  const g = lienzo2d(), BOX = { x: 800, y: 120, w: 1040, h: 760 };
  const C = COL.map(c => { let sx = 0, sy = 0, k = 0; for (const r of c.a) for (let i = 0; i < r.length; i += 2) { sx += r[i]; sy += r[i + 1]; k++; }
    return { ...c, cx: sx / k, cy: sy / k, en5: c.pob > 0 || c.r > 0, lado: c.e >= X.corte ? 0 : 1 }; }).filter(c => c.a.length);   // en5, lado: como los dibuja la lámina
  const hab = C.filter(c => c.pob > 0), tot = hab.reduce((a, c) => a + c.pob, 0);
  const q = (k, f) => { const o = hab.slice().sort((a, b) => a[k] - b[k]); let acc = 0; for (const c of o) { acc += c.pob; if (acc >= f * tot) return c[k]; } return o[o.length - 1][k]; };
  const X0 = q("cx", .06), X1 = q("cx", .94), Y0 = q("cy", .06), Y1 = q("cy", .94), ocx = (X0 + X1) / 2, ocy = (Y0 + Y1) / 2, BW = X1 - X0 + 2, BH = Y1 - Y0 + 2;
  const ALT = [[1520, tono(.06)], [1600, tono(.20)], [1700, tono(.62)]], COLS = [[0, tono(.45)], [1, mix(INK, BLANCO, .3)]];
  const ramp = (T, x) => { if (x <= T[0][0]) return T[0][1]; for (let i = 1; i < T.length; i++) if (x <= T[i][0]) return mix(T[i - 1][1], T[i][1], (x - T[i - 1][0]) / (T[i][0] - T[i - 1][0])); return T[T.length - 1][1]; };
  const NEUTRO = [40, 40, 52];
  /* columna: alto por número de reportes; la de más reportes llega a 1.4 veces «alto», el mismo máximo que tenía por cada 1,000, y «tope» la recorta */
  const RMAX = Math.max(...C.map(c => c.r)), alza = c => 1.4 * c.r / RMAX;
  /* los cinco con más reportes (build.py TOP5): columna y nombre del mismo color, las cinco paradas de la rampa del calor (X.stops),
     de la más caliente a la más fría (Ricardo, 3 dic: «use colors more adhoc with the gradient colors»); las dos frías, aclaradas para
     leerse sobre el suelo. Las demás columnas, en lavanda */
  const TOPC = X.stops.slice(1).reverse().map(([, c], i) => c.slice(0, 3).map(v => Math.min(255, v * [1, 1, 1, 1.25, 1.6][i])));
  const NOM = (X.top5 || []).map((t, i) => et(t, 0, 0, "nombre", `color:${rgb(TOPC[i])}`));
  /* el suelo con el calor de b26 (Ricardo, 3 dic: «color the map with the heatmaps»), el mismo campo y escala que la variante 5:
     reportes por km², un núcleo gaussiano por polígono, raíz hasta X.dmax. Se calcula una vez en km del mapa (RES px por km) y cada
     colonia lo pinta dentro de su contorno con la transformación de su suelo, así sube con el relieve */
  const RES = 24; let hx0 = 1e9, hx1 = -1e9, hy0 = 1e9, hy1 = -1e9;
  for (const c of C) for (const r of c.a) for (let i = 0; i < r.length; i += 2) { hx0 = Math.min(hx0, r[i]); hx1 = Math.max(hx1, r[i]); hy0 = Math.min(hy0, r[i + 1]); hy1 = Math.max(hy1, r[i + 1]); }
  hx0 -= 1; hy0 -= 1;
  const HW = Math.ceil((hx1 - hx0 + 2) * RES), HH = Math.ceil((hy1 - hy0 + 2) * RES), HF = new Float32Array(HW * HH);
  { const sp = X.sigma * RES, RK = Math.ceil(3 * sp), k0 = 1 / (2 * Math.PI * X.sigma * X.sigma);
    for (const [x, y, n] of X.calor) { const px = (x - hx0) * RES, py = (y - hy0) * RES, a = n * k0;
      for (let j = Math.max(0, Math.floor(py - RK)); j <= Math.min(HH - 1, Math.ceil(py + RK)); j++)
        for (let i = Math.max(0, Math.floor(px - RK)); i <= Math.min(HW - 1, Math.ceil(px + RK)); i++) {
          const d2 = (i + .5 - px) ** 2 + (j + .5 - py) ** 2; if (d2 < RK * RK) HF[j * HW + i] += a * Math.exp(-d2 / (2 * sp * sp)); } } }
  /* la imagen del campo por un factor: 1 en el mapa; en la lámina crece con los contadores, como en la 5 */
  const HCV = document.createElement("canvas"); HCV.width = HW; HCV.height = HH;
  const hcx = HCV.getContext("2d"), himg = hcx.createImageData(HW, HH); let hf = -1;
  const calorPor = f => { if (f === hf) return; hf = f; const o = himg.data, ST = X.stops; o.fill(0);
    for (let p = 0; p < HF.length; p++) { const h = HF[p] * f; if (h <= .5) continue;
      const v = Math.sqrt(Math.min(1, h / X.dmax)); let q = 1; while (q < ST.length - 1 && v > ST[q][0]) q++;
      const [a0, c0] = ST[q - 1], [a1, c1] = ST[q], u = clamp((v - a0) / (a1 - a0)); for (let w = 0; w < 4; w++) o[p * 4 + w] = c0[w] + (c1[w] - c0[w]) * u; }
    hcx.putImageData(himg, 0, 0); };
  /* el trozo del campo que toca a cada colonia, en px del campo; nada si ahí no hay calor */
  for (const c of C) { let a = 1e9, b = 1e9, e = -1e9, d = -1e9;
    for (const r of c.a) for (let i = 0; i < r.length; i += 2) { a = Math.min(a, r[i]); e = Math.max(e, r[i]); b = Math.min(b, r[i + 1]); d = Math.max(d, r[i + 1]); }
    const i0 = Math.max(0, Math.floor((a - hx0) * RES) - 1), j0 = Math.max(0, Math.floor((b - hy0) * RES) - 1), i1 = Math.min(HW, Math.ceil((e - hx0) * RES) + 1), j1 = Math.min(HH, Math.ceil((d - hy0) * RES) + 1);
    let hay = false; for (let j = j0; j < j1 && !hay; j++) for (let i = i0; i < i1; i++) if (HF[j * HW + i] > .5) { hay = true; break; }
    if (hay) c.hb = [i0, j0, i1 - i0, j1 - j0]; }
  const LM = LAMINA ? lamina() : null;
  /* desde b26 la leyenda es la de b26: sale de su reloj al dibujo de la escena, en el mismo punto del cuadro, y viaja de ahí */
  const ley = DESDE ? (() => { const n = B26.querySelector('div[style*="margin-top:34px;width:420px"]'), L = document.getElementById("lienzo").getBoundingClientRect(),
    r = n.getBoundingClientRect(), k = L.width / 1920; n.x0 = (r.left - L.left) / k; n.y0 = (r.top - L.top) / k; n.reloj = n.parentElement;
    pic.appendChild(n); n.className = "et"; n.style.cssText = `left:${n.x0}px;top:${n.y0}px;width:420px`; n.cap = n.querySelector("p"); return n; })() : leyenda(80, 760);
  /* las piezas de b26 que se van: nombres y etiquetas; su texto y su reloj; su mapa y su calor (debajo de la Zapopan de la escena) */
  const P26 = DESDE ? (() => { const capa = B26.querySelector(".capa"), [mapa, calor26, rot] = capa.children;
    return [[rot, TD.rotulos], [B26.querySelector(".txt"), TD.textos], [ley.reloj, TD.textos], [mapa, TD.b26], [calor26, TD.b26]]; })() : [];
  const esconde = () => { NOM.forEach(n => { n.style.visibility = "hidden"; }); };
  /* una cámara: inclinación (grados), giro (rad), escala (px por km), dónde cae el centro de la población (ox, oy) y relieve.
     La del mapa sale de P2 en el reloj del mapa; la de cada mitad de la lámina es la vista de arriba de la 5 */
  const camMapa = lm => { const grados = mov(P2.inclina, lm), ca = Math.cos(grados * Math.PI / 180);
    return { grados, yaw: mov(P2.giro, lm) * Math.PI / 180, rel: mov(P2.relieve, lm), ox: BOX.x + BOX.w / 2 + mov(P2.panX, lm), oy: BOX.y + BOX.h / 2 + mov(P2.panY, lm),
      s: mov(P2.zoom, lm) * Math.min(BOX.w / BW, BOX.h / (BH * Math.max(ca, .55) + 6 * grados / 58)) }; };   // el encuadre cabe en la caja a cada inclinación (6 km de margen para las columnas a 58°)
  const camLado = j => { const L = LM.lados[j]; return { grados: 0, yaw: 0, rel: 0, s: LM.s, ox: L.ox + LM.s * (ocx - LM.X0), oy: L.oy + LM.s * (ocy - LM.Y0) }; };
  /* b26 dibuja con otra proyección: x = ax + bx km, y = ay + by km (build.py la ajusta a sus contornos); asp, el alto por el ancho */
  const camB26 = DESDE ? (() => { const P = X.desde; return { grados: 0, yaw: 0, rel: 0, s: P.bx, asp: P.by / P.bx, ox: P.ax + P.bx * ocx, oy: P.ay + P.by * ocy }; })() : null;
  const entre = (a, b, e) => ({ grados: lerp(a.grados, b.grados, e), yaw: lerp(a.yaw, b.yaw, e), rel: lerp(a.rel, b.rel, e), asp: lerp(a.asp || 1, b.asp || 1, e),
    s: Math.exp(lerp(Math.log(a.s), Math.log(b.s), e)), ox: lerp(a.ox, b.ox, e), oy: lerp(a.oy, b.oy, e) });
  const lente = k => { const ang = k.grados * Math.PI / 180, ca = Math.cos(ang), sa = Math.sin(ang), cy = Math.cos(k.yaw), sy = Math.sin(k.yaw), sv = k.s * (k.asp || 1);
    return { ...k, ca, sa, cy, sy, sv, z: e => Math.max(0, e - P2.base) * k.rel,
      P: (x, y, z) => { const dx = x - ocx, dy = y - ocy, rx = dx * cy - dy * sy, ry = dx * sy + dy * cy; return [k.ox + k.s * rx, k.oy + sv * (ry * ca - z * sa), ry]; } }; };
  const traza = (K, c, z) => { g.beginPath(); for (const r of c.a) { for (let i = 0; i < r.length; i += 2) { const [a, b] = K.P(r[i], r[i + 1], z); i ? g.lineTo(a, b) : g.moveTo(a, b); } g.closePath(); } };
  /* el calor dentro del contorno ya trazado, con la transformación de su suelo: P(x, y, z) como matriz */
  const calor = (K, c, z, a) => { if (!(a > 0) || !c.hb) return; const [i0, j0, iw, jh] = c.hb, k = DPR * K.s, kv = DPR * K.sv, f = K.oy - K.sv * (ocx * K.sy + ocy * K.cy) * K.ca - K.sv * z * K.sa;
    g.save(); g.clip(); g.globalAlpha = a;
    g.setTransform(k * K.cy, kv * K.sy * K.ca, -k * K.sy, kv * K.cy * K.ca, DPR * (K.ox - K.s * (ocx * K.cy - ocy * K.sy)), DPR * f);
    g.drawImage(HCV, i0, j0, iw, jh, hx0 + i0 / RES, hy0 + j0 / RES, iw / RES, jh / RES); g.restore(); };
  return lt => {
    g.clearRect(0, 0, 1920, 1080);
    const A = LAMINA ? P2.antes : null, lm = lt - t0(), u = avance(lt), e = eMapa(u);
    /* con lámina, hasta que vuela: los tiempos de la 5 en el reloj de la película; sus textos y la raya se van al empezar el vuelo */
    let vis, calorIn = 1, f = 1, luz = [1, 1];
    /* desde b26: eP, Zapopan de la proyección de b26 a las dos mitades; hx, el calor del otro lado en cada mitad se apaga en la segunda mitad del viaje */
    const eP = DESDE ? vaiven(prog(lt, ...TD.parte)) : 1, hx = DESDE ? vaiven(prog(lt, TD.parte[0] + TD.parte[1] / 2, TD.parte[1] / 2)) : 1;
    for (const [n, [s, d]] of P26) { const o = 1 - vaiven(prog(lt, s, d)); n.style.opacity = o.toFixed(3); n.style.visibility = o > 0 ? "visible" : "hidden"; }
    if (A) {
      const sal = 1 - prog(lt, A.ini, .25);
      if (DESDE) { vis = outC(prog(lt, ...TD.mapa)); f = 1; } else { vis = sigue(lt, 3.0); f = outC(prog(lt, 3.8, .8)); }
      luz = [0, 1].map(j => sigue(lt, 3.45 + .07 * j, .33));
      g.fillStyle = rgb(TENUE, sigue(lt, 2.85) * sal); g.fillRect(959, 350, 2, 470);
      LM.textos(lt, DESDE ? outC(prog(lt, 3.8, .8)) : f, sal);
    } else { vis = sigue(lm, P2.aparece.ini, P2.aparece.dur); calorIn = sigue(lm, P2.calor.ini, P2.calor.dur); }
    /* la leyenda: en la lámina, centrada abajo (debajo del paso de los mapas); va a su lugar con el bloque del titular, ya pasado el mapa */
    /* la punta sur del mapa izquierdo baja hasta y 883 al cruzar (cuadros 256–267): la leyenda se hace a un lado 60 px antes de que llegue */
    const lo = DESDE ? 1 : A ? outC(prog(lt, 3.8, .3333)) : vis * calorIn, el = eBloque(u), baja = A ? 60 * vaiven(clamp(u / .25)) : 0;
    if (DESDE) {   // de su lugar en b26 a centrada bajo la raya (el pie centrado bajo la rampa), y luego al del mapa con el pie a la izquierda, como en b26
      if (ley.cw == null) { const rg = document.createRange(); rg.selectNodeContents(ley.cap); ley.cw = rg.getBoundingClientRect().width / (document.getElementById("lienzo").getBoundingClientRect().width / 1920); }
      ley.style.left = `${lerp(lerp(ley.x0, 960 - 210, eP), 80, el).toFixed(1)}px`; ley.style.top = `${lerp(lerp(ley.y0, 846, eP) + baja, 760, el).toFixed(1)}px`;
      ley.cap.style.transform = `translateX(${((420 - ley.cw) / 2 * eP * (1 - el)).toFixed(2)}px)`;
    } else { ley.style.left = `${lerp(A ? 730 : 80, 80, el).toFixed(1)}px`; ley.style.top = `${lerp(A ? 846 + baja : 760, 760, el).toFixed(1)}px`; }
    ley.style.opacity = lo.toFixed(3); ley.style.visibility = lo > 0 ? "visible" : "hidden";
    vuelan(u);
    if (vis <= 0) { esconde(); return; }
    if (f > 0) calorPor(f);
    const K2 = lente(camMapa(lm)), fade = mov(P2.altura, lm), tonoMapa = c => mix(NEUTRO, ramp(ALT, c.e), fade);
    g.lineJoin = "round";
    const ANC = [];
    if (e < 1) {
      /* el vuelo de los mapas: cada mitad de la lámina va de su encuadre al del mapa. Primero lo apagado (cada colonia en la mitad del otro lado), que se
         desvanece; encima, lo de cada lado, que pasa de su tono de la lámina al del mapa, así las dos mitades llegan a ser un solo mapa.
         Las colonias sin habitantes ni reportes, que la lámina no dibuja, aparecen. Los contornos pasan de --ink3 al blanco tenue del mapa */
      /* desde b26 cada mitad sale de la Zapopan de b26 (las dos encimadas, una sola); el contorno va debajo del calor, como en b26 y la 5,
         y pasa encima, como en el mapa, con el vuelo; el calor del otro lado sigue en cada mitad hasta hx */
      const K = [0, 1].map(j => lente(entre(DESDE ? entre(camB26, camLado(j), eP) : camLado(j), K2, e)));
      g.strokeStyle = rgb([0, 1, 2].map(i => lerp(TENUE[i], 255, e)), lerp(1, .12, e)); g.lineWidth = lerp(DESDE ? lerp(.7, .5, eP) : .5, .6, e);
      const colonia = (K, c, z, a, h) => { g.globalAlpha = a; traza(K, c, z); g.fill();
        if (!DESDE) { if (h > 0) calor(K, c, z, a * h); g.stroke(); return; }
        if (e < 1) { g.globalAlpha = a * (1 - e); g.stroke(); } if (h > 0) calor(K, c, z, a * h); if (e > 0) { g.globalAlpha = a * e; g.stroke(); } };
      for (const c of C) { if (!c.en5) continue; const j = 1 - c.lado, a = vis * (1 - .7 * luz[j]) * (1 - e); if (a <= .002) continue;
        g.fillStyle = rgb(tono(.11)); colonia(K[j], c, K[j].z(c.e), a, DESDE ? 1 - hx : 0); }
      for (const c of C) { const j = c.lado, a = vis * (c.en5 ? 1 : e); if (a <= .002) continue;
        g.fillStyle = rgb(c.en5 ? mix(tono(.11 + .07 * luz[j]), tonoMapa(c), e) : tonoMapa(c)); colonia(K[j], c, K[j].z(c.e), a, f > 0 ? calorIn : 0); }
    } else {
      const { P, grados, cy: cy_, sy: sy_ } = K2, crece = mov(P2.columnas, lm);
      const lista = C.map(c => ({ c, d: P(c.cx, c.cy, 0)[2] })).sort((a, b) => a.d - b.d);
      g.globalAlpha = vis;
      for (const { c } of lista) {
        const z = K2.z(c.e);
        traza(K2, c, z); g.fillStyle = rgb(tonoMapa(c)); g.fill();
        if (calorIn > 0) calor(K2, c, z, vis * calorIn);
        g.strokeStyle = "rgba(255,255,255,.12)"; g.lineWidth = .6; g.stroke();
        let hc_ = 0;
        if (grados > 1 && c.r > 0 && crece > 0) {
          const h = Math.min(P2.tope, alza(c)) * P2.alto * crece, w = P2.ancho, hc = c.top ? TOPC[c.top - 1] : ramp(COLS, Math.sqrt(c.r / RMAX)); hc_ = h;
          const esq = [[-w, -w], [w, -w], [w, w], [-w, w]].map(([a, b]) => [c.cx + a, c.cy + b]), base = esq.map(([x, y]) => P(x, y, z)), top = esq.map(([x, y]) => P(x, y, z + h));
          for (let i = 0; i < 4; i++) { const j = (i + 1) % 4, ed = [esq[j][0] - esq[i][0], esq[j][1] - esq[i][1]], nx = ed[1], ny = -ed[0];
            if (nx * sy_ + ny * cy_ <= 0) continue;
            g.beginPath(); g.moveTo(base[i][0], base[i][1]); g.lineTo(base[j][0], base[j][1]); g.lineTo(top[j][0], top[j][1]); g.lineTo(top[i][0], top[i][1]); g.closePath();
            g.fillStyle = rgb(mix(SUELO, hc, nx * cy_ - ny * sy_ > 0 ? .62 : .8)); g.fill(); }
          g.beginPath(); top.forEach(([a, b], i) => i ? g.lineTo(a, b) : g.moveTo(a, b)); g.closePath(); g.fillStyle = rgb(hc); g.fill();
        }
        if (c.top) ANC[c.top - 1] = [...P(c.cx, c.cy, z + hc_).slice(0, 2), P(c.cx, c.cy, z)[1]];   // x y de la punta, y de la base
      }
    }
    g.globalAlpha = 1;
    /* lo que cae fuera del recorte se desvanece: el norte rural no entra en las bandas del fondo ni en el texto. En el vuelo el recorte
       entra con e: la lámina no tiene recorte */
    if (e > 0) { const R = P2.recorte, fuera = `rgba(0,0,0,${(1 - e).toFixed(3)})`;
      g.globalCompositeOperation = "destination-in";
      let m = g.createLinearGradient(0, R.arriba, 0, R.abajo); m.addColorStop(0, fuera); m.addColorStop(.12, "#000"); m.addColorStop(.9, "#000"); m.addColorStop(1, fuera);
      g.fillStyle = m; g.fillRect(0, 0, 1920, 1080);
      m = g.createLinearGradient(R.izq, 0, R.der, 0); m.addColorStop(0, fuera); m.addColorStop(.1, "#000"); m.addColorStop(.96, "#000"); m.addColorStop(1, fuera);
      g.fillStyle = m; g.fillRect(0, 0, 1920, 1080);
      g.globalCompositeOperation = "source-over"; }
    if (e < 1) { esconde(); return; }
    /* nombres: cada uno sobre su columna con un trazo hasta ella. Si su columna sube hasta la banda de arriba (MINY), el nombre se queda
       debajo de la banda y se desliza a la derecha de la columna, sin saltar (u va de 0 a 1 en 70 px de subida). Luego se apilan de
       arriba abajo: el que se encima con uno de más arriba baja hasta librarlo, sin pasar de la punta de su columna. El de la columna
       más alta se pone primero y nunca baja (Ricardo, 3 dic: «lomas de primavera goes down at the end»). Todo es continuo en t. */
    const N = P2.nombres, MINY = 150, TECHO = MINY + 6, ss = v => v * v * (3 - 2 * v);
    const rg = document.createRange(); rg.selectNodeContents(tit2); const L = document.getElementById("lienzo").getBoundingClientRect();
    const minX = (rg.getBoundingClientRect().right - L.left) * 1920 / L.width + 40;   // a 40 px del titular, como esté encuadrado
    const its = [];
    NOM.forEach((n, i) => {
      const o = ANC[i] ? outC(prog(lm, N.ini + N.paso * i, Math.max(N.dur, 1e-3))) * vis : 0;
      if (o <= 0) { n.style.visibility = "hidden"; return; }
      const [x, y, yb] = ANC[i], w = n.offsetWidth, h = n.offsetHeight, u = ss(clamp((TECHO + 30 - (y - 22 - h)) / 70));
      its.push({ n, i, o, x, y, yb, w, h, u, l: Math.max(minX, lerp(x - w / 2, x + 18, u)), t: Math.max(TECHO, y - 22 - h), tope: y - 6 - h + 1e3 * u });
    });
    its.sort((p, q) => p.t - q.t || p.i - q.i);
    /* cuánto se enciman a lo ancho (0 a 1 en 20 px), por lo encendido que ya está el otro (al cuadrado: el que entra empuja poco a poco); y si se tocan a lo alto */
    const ancho = (p, q, o) => clamp((Math.min(p.l + p.w, q.l + q.w) - Math.max(p.l, q.l) + 14) / 20) * o * o;
    const toca = (p, q) => p.t + p.h > q.t - 8 && p.t < q.t + q.h + 8;
    its.forEach((it, k) => {
      for (let pasada = 0; pasada < 3; pasada++) for (let j = 0; j < k; j++) { const q = its[j], ov = ancho(it, q, q.o);
        if (ov > 0 && toca(it, q)) it.t += ov * (q.t + q.h + 8 - it.t); }
      it.t = Math.max(TECHO, Math.min(it.t, it.tope));
    });
    /* el que no pudo bajar más (llegó a la punta de su columna) empuja hacia arriba al de encima, nunca dentro de la banda */
    for (let k = its.length - 2; k >= 0; k--) { const it = its[k];
      for (let j = its.length - 1; j > k; j--) { const q = its[j], ov = ancho(it, q, q.o); if (ov > 0 && toca(it, q)) it.t -= ov * (it.t + it.h + 8 - q.t); }
      it.t = Math.max(TECHO, it.t); }
    for (const { n, i, o, x, y, yb, w, h, u, l, t } of its) {
      const sube_ = (1 - o) * 20, ym = t + h / 2 + sube_;
      n.style.left = `${l.toFixed(1)}px`; n.style.top = `${(t + sube_).toFixed(1)}px`; n.style.opacity = o.toFixed(3); n.style.visibility = "visible";
      /* el trazo: de la punta al pie del nombre (encima) o de la columna a su orilla izquierda (al lado), mezclados por u */
      const a0 = [x, y - 4], a1 = [clamp(x, l + 12, l + w - 12), t + h + 6 + sube_], b0 = [x, clamp(ym, y, yb)], b1 = [l - 6, ym];
      const p0 = [lerp(a0[0], b0[0], u), lerp(a0[1], b0[1], u)], p1 = [lerp(a1[0], b1[0], u), lerp(a1[1], b1[1], u)];
      if (Math.hypot(p1[0] - p0[0], p1[1] - p0[1]) > 3 && (u > .5 || p1[1] < p0[1])) {
        g.globalAlpha = o; g.strokeStyle = rgb(TOPC[i]); g.lineWidth = 2; g.beginPath(); g.moveTo(...p0); g.lineTo(...p1); g.stroke(); g.globalAlpha = 1; }
    }
  };
}

/* ================= 3. Cien cuadros: el barrido de cuadrícula; 100 cuadros = los reportes (89 se encienden), luego los habitantes (33) ================= */
function v3() {
  const g = lienzo2d(), N = 10, T = 46, PT = 57, CX = 1360, CY = 560, L = CX - ((N - 1) * PT) / 2, TOP = CY - ((N - 1) * PT) / 2;
  const pos = k => { const r = Math.floor(k / N), c = r % 2 ? N - 1 - k % N : k % N; return [L + c * PT, TOP + r * PT]; };
  /* trayecto del foco: tres pasadas en serpentina con subidas por la orilla izquierda; nunca se detiene (skill, «Grid scan») */
  const tramos = [[3.0, 5.0, "s", 0, 99], [5.0, 5.8, "u"], [5.8, 7.4, "s", 0, 99], [7.4, 8.2, "u"], [8.2, 9.6, "s", 0, 60]];
  const foco = lt => { for (const [a, b, tipo, k0, k1] of tramos) if (lt < b || b === 9.6) { const u = clamp((lt - a) / (b - a));
      if (tipo === "u") { const [x, y0] = pos(99), [, y1] = pos(0); return { x, y: lerp(y0, y1, u), k: -1 }; }
      const f = lerp(k0, k1, u), i = Math.min(98, Math.floor(f)), [xa, ya] = pos(i), [xb, yb] = pos(i + 1), r = f - i; return { x: lerp(xa, xb, r), y: lerp(ya, yb, r), k: f }; } };
  const llega = (k, a, b, k1 = 99) => a + (b - a) * k / k1;           // cuándo pasa el foco por el cuadro k en una pasada
  const BUMP = [[0, 1], [.5, 1], [1, .84], [1.5, .39], [2, 0], [99, 0]];   // tamaño por distancia (en pasos), forma de SCAN_W; amplitud nuestra
  const cab1 = et(TX.cuadro_r, L - T / 2, TOP - T / 2 - 56, "l cap"), cab2 = et(TX.cuadro_p, L - T / 2, TOP - T / 2 - 56, "l cap");
  const clave = et(`<span style="display:inline-block;width:26px;height:26px;background:var(--ink);vertical-align:-4px;margin-right:14px"></span>${TX.clave}`, L - T / 2, TOP + (N - 1) * PT + T / 2 + 26, "l cap");
  return lt => {
    g.clearRect(0, 0, 1920, 1080);
    const vis = sigue(lt, 2.85), F = foco(Math.max(lt, 3.0)), amp = lt < 7.4 ? .3 * sigue(lt, 2.85) : lerp(.3, .18, sigue(lt, 7.4, .8));
    aparece(cab1, lt, 2.95); if (lt >= 5.5) cab1.style.opacity = (1 - prog(lt, 5.5, .1)).toFixed(3);
    aparece(cab2, lt, 5.73); aparece(clave, lt, 3.4);
    for (let k = 0; k < 100; k++) {
      const [x, y] = pos(k), d = Math.hypot(x - F.x, y - F.y) / PT, sc = 1 + amp * pw2(BUMP, d);
      const on1 = k < X.pct_r ? sigue(lt, llega(k, 3.0, 5.0), .2) : 0, p2 = sigue(lt, llega(k, 5.8, 7.4), .2), on = k < X.pct_p ? on1 : on1 * (1 - p2);
      const a = vis * lerp(.15, 1, on), lado = T * sc;
      g.fillStyle = rgb(INK, a); g.fillRect(x - lado / 2, y - lado / 2, lado, lado);
    }
  };
}

/* ================= 4. El altímetro: cada colonia cae como punto a su altura, del tamaño de su población; los reportes llueven y se amontonan ================= */
function v4() {
  const g = lienzo2d(), [E0, E1] = X.regla, YT = 240, YB = 860, RX = 250, XA = 300, XB = 990;
  const ye = e => YT + (E1 - e) / (E1 - E0) * (YB - YT);
  const r = rnd(11), pts = COL.filter(c => c.pob > 0 || c.r > 0).map(c => ({ ...c, r0: 2.5 + Math.sqrt(c.pob) / 16, y: ye(c.e) })).sort((a, b) => b.pob - a.pob);
  const hechos = [];
  for (const p of pts) { let mejor = null, peor = 1e9;   // acomodo en enjambre: el primer lugar libre de 400 al azar (semilla fija), o el que menos se encima
    for (let i = 0; i < 400; i++) { const x = XA + p.r0 + r() * (XB - XA - 2 * p.r0); let enc = 0;
      for (const o of hechos) { const d = Math.hypot(o.x - x, o.y - p.y), lim = o.r0 + p.r0 + 1.5; if (d < lim) enc += lim - d; }
      if (enc < peor) { peor = enc; mejor = x; } if (enc === 0) break; }
    p.x = mejor; hechos.push(p); }
  pts.forEach(p => { p.tc = 3.0 + 1.25 * r(); });
  const GOTAS = [];   // un reporte = una gota; salen entre 4.4 y 6.9 s, caen 0.5 s
  for (const p of pts) { p.llegan = []; for (let j = 0; j < p.r; j++) { const t0 = 4.4 + 2.5 * r(); GOTAS.push({ p, t0, dx: (r() - .5) * p.r0 }); p.llegan.push(t0 + .5); } p.llegan.sort((a, b) => a - b); }
  const marcas = []; for (let e = 1400; e <= 1800; e += 100) marcas.push({ e, n: et(`${m(e)} m`, RX - 24, ye(e) - 16, "leyenda", "transform:translateX(-100%)") });
  return lt => {
    g.clearRect(0, 0, 1920, 1080);
    const a = sigue(lt, 2.85);
    g.globalAlpha = a; g.fillStyle = rgb(TENUE); g.fillRect(RX - 1, YT, 2, YB - YT);
    for (let e = E0; e <= E1; e += 20) { const lg = e % 100 ? 8 : 18; g.fillRect(RX - lg, ye(e) - 1, lg, 2); }
    for (const q of marcas) aparece(q.n, lt, 2.85);
    g.globalAlpha = 1;
    for (const p of pts) { const u = prog(lt, p.tc, .35); if (u <= 0) continue;
      let n = 0; while (n < p.llegan.length && p.llegan[n] <= lt) n++;
      const y = p.y - 90 * (1 - outC(u)), rad = p.r0 + 0.9 * Math.sqrt(n), lit = 1 - Math.exp(-n / 6);
      g.fillStyle = rgb(mix(tono(.38), INK, lit), Math.min(1, u * 4)); g.beginPath(); g.arc(p.x, y, rad, 0, 7); g.fill(); }
    const lluvia = g.createLinearGradient(0, YT - 30, 0, YT + 60); lluvia.addColorStop(0, rgb(INK, 0)); lluvia.addColorStop(1, rgb(INK, .85));
    g.strokeStyle = lluvia; g.lineWidth = 2; g.lineCap = "round"; g.beginPath();
    for (const q of GOTAS) { const u = (lt - q.t0) / .5; if (u < 0 || u >= 1) continue; const y = lerp(YT - 30, q.p.y, u * u), x = q.p.x + q.dx; g.moveTo(x, Math.max(YT - 30, y - 14)); g.lineTo(x, y); }
    g.stroke();
  };
}

/* ================= 5. Dos Zapopan: arriba (1,627 m o más) y abajo; dos contadores que ruedan a la vez ================= */
/* El calor como lo dibuja b26 (Ricardo, 3 dic 2026: «draw them with the heatmap…»): reportes por km², un núcleo gaussiano por polígono
   (X.calor, build.py), la rampa y el mapa de b26. Un solo campo para todo Zapopan con una sola escala (X.dmax); cada lado lo muestra
   solo dentro de sus colonias. Crece con los contadores. */
function v5() {
  const g = lienzo2d(), LM = lamina(), { C, X0, Y0, X1, Y1, s, lados } = LM;
  /* el campo, a la resolución del cuadro, sobre todo lo que se dibuja */
  const FW = Math.ceil(s * (X1 - X0) * DPR) + 2, FH = Math.ceil(s * (Y1 - Y0) * DPR) + 2, F = new Float32Array(FW * FH);
  const sp = X.sigma * s * DPR, RK = Math.ceil(3 * sp), k0 = 1 / (2 * Math.PI * X.sigma * X.sigma);
  for (const [x, y, n] of X.calor) { const px = (x - X0) * s * DPR, py = (y - Y0) * s * DPR, a = n * k0;
    for (let j = Math.max(0, Math.floor(py - RK)); j <= Math.min(FH - 1, Math.ceil(py + RK)); j++)
      for (let i = Math.max(0, Math.floor(px - RK)); i <= Math.min(FW - 1, Math.ceil(px + RK)); i++) {
        const d2 = (i + .5 - px) ** 2 + (j + .5 - py) ** 2; if (d2 < RK * RK) F[j * FW + i] += a * Math.exp(-d2 / (2 * sp * sp)); } }
  const lut = new Uint8ClampedArray(256 * 4);
  for (let k = 0; k < 256; k++) { const v = k / 255; let c = X.stops.at(-1)[1];
    for (let q = 1; q < X.stops.length; q++) if (v <= X.stops[q][0]) { const [a0, c0] = X.stops[q - 1], [a1, c1] = X.stops[q], f = (v - a0) / (a1 - a0); c = c0.map((z, w) => z + (c1[w] - z) * f); break; }
    lut.set(c, k * 4); }
  const traza = (h, c, ox, oy, k) => { h.beginPath(); for (const rr of c.a) { for (let i = 0; i < rr.length; i += 2) { const a = ox + k * (rr[i] - X0), b = oy + k * (rr[i + 1] - Y0); i ? h.lineTo(a, b) : h.moveTo(a, b); } h.closePath(); } };
  for (const L of lados) {
    /* la máscara del lado: sus colonias, a la resolución del campo */
    const mc = document.createElement("canvas"); mc.width = FW; mc.height = FH; const mx = mc.getContext("2d"); mx.fillStyle = "#fff";
    for (const c of C) if (L.de(c)) { traza(mx, c, 0, 0, s * DPR); mx.fill(); }
    const md = mx.getImageData(0, 0, FW, FH).data; L.mask = new Uint8Array(FW * FH); for (let p = 0; p < L.mask.length; p++) L.mask[p] = md[p * 4 + 3];
    L.cv = document.createElement("canvas"); L.cv.width = FW; L.cv.height = FH; L.cx = L.cv.getContext("2d"); L.img = L.cx.createImageData(FW, FH);
  }
  const ley = leyenda(960 - 230, 846);
  const sep = 960;
  return lt => {
    g.clearRect(0, 0, 1920, 1080);
    g.fillStyle = rgb(TENUE, sigue(lt, 2.85)); g.fillRect(sep - 1, 350, 2, 470);
    const crece = outC(prog(lt, 3.8, .8));
    lados.forEach((L, j) => {
      const vis = sigue(lt, 3.0), luz = sigue(lt, 3.45 + .07 * j, .33);
      for (const c of C) { const de = L.de(c), o = vis * (de ? 1 : 1 - .7 * luz);
        traza(g, c, L.ox, L.oy, s); g.fillStyle = rgb(tono(de ? .11 + .07 * luz : .11), o); g.fill(); g.strokeStyle = rgb(TENUE, o); g.lineWidth = .5; g.stroke(); }   // b26: --card y --ink3
      if (crece > 0) {
        const o = L.img.data, M = L.mask;
        for (let p = 0; p < F.length; p++) { const v = F[p] * crece, q = p * 4;
          if (v <= 0.5 || !M[p]) { o[q + 3] = 0; continue; }
          const k = Math.round(Math.sqrt(Math.min(1, v / X.dmax)) * 255) * 4;
          o[q] = lut[k]; o[q + 1] = lut[k + 1]; o[q + 2] = lut[k + 2]; o[q + 3] = lut[k + 3] * M[p] / 255; }
        L.cx.putImageData(L.img, 0, 0); g.drawImage(L.cv, L.ox, L.oy, FW / DPR, FH / DPR);
      }
    });
    LM.textos(lt, crece);
    aparece(ley, lt, 3.8);
  };
}

/* ================= 6. La nube que sube: cada colonia de 500+ habitantes, altura contra reportes por cada 1,000 (raíz) ================= */
function v6() {
  const g = lienzo2d(), XA = 330, XB = 1720, FL = 840, TP = 390, EA = 1380, EB = 1760;
  const xe = e => XA + (e - EA) / (EB - EA) * (XB - XA), yv = v => FL - Math.sqrt(v) / Math.sqrt(X.eje_y) * (FL - TP);
  const P = COL.filter(c => c.pob >= X.min_pob).map(c => ({ x: xe(c.e), v: 1000 * c.r / c.pob, rad: Math.max(4.5, Math.sqrt(c.pob) / 9), u: (c.e - 1390) / 362, alto: c.e >= X.corte })).sort((a, b) => b.rad - a.rad);
  const tx = [1400, 1500, 1600, 1700].map(e => ({ x: xe(e), n: et(`${m(e)} m`, xe(e), FL + 22, "leyenda", "transform:translateX(-50%)") }));
  const ty = [0, 10, 50, 100, 200].map(v => ({ y: yv(v), n: et(m(v), XA - 30, yv(v) - 16, "leyenda", "transform:translateX(-100%)") }));
  const uni = et(TX.unidad, XA - 30, TP - 54, "leyenda");
  return lt => {
    g.clearRect(0, 0, 1920, 1080);
    const a = sigue(lt, 2.85);
    g.fillStyle = rgb(TENUE, a); g.fillRect(XA - 20, FL + 8, XB - XA + 40, 2);
    for (const t of tx) { g.fillRect(t.x - 1, FL + 8, 2, 10); aparece(t.n, lt, 2.85); }
    for (const t of ty) { g.fillStyle = rgb(TENUE, .45 * a); g.fillRect(XA - 20, t.y, XB - XA + 40, 1); aparece(t.n, lt, 2.95); }
    aparece(uni, lt, 3.0);
    for (const p of P) { const pop = outC(prog(lt, 3.0 + 1.3 * p.u, .2)); if (pop <= 0) continue;
      const y = lerp(FL - p.rad, Math.min(FL - p.rad, yv(p.v)), outC(prog(lt, 4.1 + 1.6 * p.u, .7)));
      const luz = p.alto ? sigue(lt, LUZ, .5) : 0;
      g.beginPath(); g.arc(p.x, y, p.rad * pop, 0, 7); g.fillStyle = rgb(mix(tono(.55), INK, luz), .85); g.fill(); g.strokeStyle = rgb(SUELO); g.lineWidth = 1; g.stroke(); }
  };
}

const pinta = { 1: v1, 2: v2, 3: v3, 4: v4, 5: v5, 6: v6 }[V]();
const base = window.renderAt;
window.renderAt = t => {
  /* 2 con lámina: el fondo de la 5 (ondas2, franja de arriba angosta por el texto de arriba) hasta el vuelo; en el vuelo los anillos se
     encienden sobre las ondas, que quedan en la capa de abajo (lb, la del cruce de wrapped.js); después, solo los anillos */
  const tt = clamp(t, 0, DUR - 1 / FPS) - S.a, k = eFondo(tt);
  if (LAMINA) { S.cfg[1] = k > 0 ? "anillos" : "ondas2"; if (k > 0) ARRIBA.delete(S.id); else ARRIBA.add(S.id); }
  base(t);
  if (LAMINA && k > 0 && k < 1) { bx = bxB; ARRIBA.add(S.id); fondo("ondas2", tt, S.id); ARRIBA.delete(S.id); bx = bxA;
    lb.style.transform = ""; lb.style.display = ""; la.style.opacity = k.toFixed(3); }
  /* desde b26: el fondo liso de b26 es el suelo de #lienzo (#1a1a1a); las ondas se encienden sobre él. Al final todo se va y queda el
     liso, el primer cuadro de b26m (que enciende sus arcos sobre el liso de b26): TD.fin, desde cuántos s antes del final, en cuántos el texto y el fondo */
  if (DESDE) {
    if (k <= 0) { la.style.opacity = vaiven(prog(tt, ...TD.fondo)).toFixed(3); lb.style.display = "none"; }
    const [a, dc, df] = TD.fin, sc = 1 - vaiven(prog(tt, DUR - a, dc)), sf = 1 - vaiven(prog(tt, DUR - a, df));
    if (sf < 1) la.style.opacity = (+la.style.opacity * sf).toFixed(3);
    if (sc < 1) { S.el.style.opacity = sc.toFixed(3); S.el.style.visibility = sc > 0 ? "visible" : "hidden"; }
  }
  const lt = tt, o = DESDE ? 0 : 1 - prog(lt, 2.40, 0.10);
  r1.style.opacity = o.toFixed(3); r1.style.visibility = o > 0 ? "visible" : "hidden";
  pinta(lt);
};
if (q.has("f")) renderAt(+q.get("f") / FPS); else if (q.has("t")) renderAt(+q.get("t"));
})();
