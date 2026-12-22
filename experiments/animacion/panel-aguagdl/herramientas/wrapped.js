/* Motor del look wrapped en 16:9. Cada estilo es función de t; sin relojes ni azar sin semilla.
   Tiempos de la tabla de la skill: entrada de texto 0.23 s subiendo 36 px, salida de escena 0.10 s en su lugar,
   empuje 0.2333 s, número que rueda 0.8 s. Lo demás (crecer barras, mapas) conserva los tiempos del guion aprobado. */
const DUR = D.dur, W = 1920, H = 1080, SUBE = 0;
const $ = id => document.getElementById(id);
const suave = x => 1 - Math.pow(1 - clamp(x), 3);
const vaiven = x => { x = clamp(x); return x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2; };
const miles = n => Math.round(n).toLocaleString("en-US");
const vaYviene = (t, T) => { const p = ((t % (2 * T)) + 2 * T) % (2 * T); return p < T ? p : 2 * T - p; };

/* ---------- fondos en horizontal ----------
   Los fondos de la plantilla son verticales (402 × 874 de la grabación). Aquí cada uno se estira al cuadro 16:9: u y v siguen siendo 0–1 del escenario.
   El lienzo mide 20 px más que el escenario por lado, para que el desenfoque no tenga orilla. */
function res(w, h) { const c = bx.canvas; if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } }
/* MASCARA [te, bs]: las bandas solo se ven arriba (hasta te del alto) y, más tenues, abajo (desde bs); el centro queda oscuro para el contenido.
   Lo que la grabación tiene en su 26 % de arriba y su 25 % de abajo se acomoda en esas dos franjas. */
let MASCARA = null;
let ONDEO = null;
function drawRGB(Wp, Hp, fn0) { const w = Hp, h = Wp; res(w, h); const img = bx.createImageData(w, h), d = img.data, M = MASCARA, G = [26, 26, 26];
  const fn = !M ? fn0 : (u, v) => { let vv, k; if (v < .5) { vv = v * .26 / M[0]; k = 1 - smooth(M[0] - .08, M[0], v); } else { vv = 1 - (1 - v) * .25 / (1 - M[1]); k = .6 * smooth(M[1], M[1] + .07, v); }
    if (k <= 0) return G; const c = fn0(u, vv); return [lerp(26, c[0], k), lerp(26, c[1], k), lerp(26, c[2], k)]; };
  const O = ONDEO, fw = !O ? fn : (u, v) => { const k = 2 * Math.PI, c = v < .5 ? -1 : 1;
    /* ondeo: dos ondas que corren de lado a lado a distinto paso, y las bandas respiran hacia el centro (Ricardo, 2 dic 2026: «more wave like and expressive») */
    const dv = .045 * Math.sin(k * (1.2 * u - .22 * O)) + .02 * Math.sin(k * (2.7 * u + .37 * O) + 1.3) + c * .03 * Math.sin(1.4 * O);
    return fn(u + .015 * Math.sin(k * (.8 * v + .15 * O)), v + dv); };
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const c = fw(((x + .5) / w * (W + 40) - 20) / W, ((y + .5) / h * (H + 40) - 20) / H), i = (y * w + x) * 4; d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2]; d[i + 3] = 255; }
  bx.putImageData(img, 0, 0); }
/* bgArcs con la paleta fija (e = 0 verde-lima, 1 roja) y el remolino de arriba yendo y viniendo por sus rejillas trazadas, para que no se detenga en escenas largas. */
function arcos(t, e) { const rec = t + 4.085, ramp = ARC_K.map((k, i) => [k, [0, 1, 2].map(j => lerp(ARC_A[i][j], ARC_B[i][j], e))]);
  const rt = e ? 7.15 + vaYviene(t, 1.95) : 4.1 + vaYviene(t, 2.35), peak = 685 + 12.5 * (rec - 3.5);
  let k0 = 0; while (k0 < ARC_TT.length - 2 && rt >= ARC_TT[k0 + 1]) k0++; const k1 = k0 + 1, kf = clamp((rt - ARC_TT[k0]) / (ARC_TT[k1] - ARC_TT[k0]));
  drawRGB(270, 480, (u, v) => { const X = u * 402, Y = v * 874; let h = 0;
    if (Y > 560) { const rho = Math.hypot(X - 420, Y - 1458), p = (peak - rho) / 65, rip = pw2(ARC_P, p - Math.floor(p)); h = lerp(.83, rip, smooth(630, 665, rho)) * smooth(748, 700, rho); }
    else if (Y < 250) { const gx = clamp(X / 4, 0, ARC_GW - 1.001), gy = clamp(Y / 4, 0, ARC_GH - 1.001), xi = Math.floor(gx), yi = Math.floor(gy), xf = gx - xi, yf = gy - yi, o = yi * ARC_GW + xi;
      const at = T => lerp(lerp(T[o], T[o + 1], xf), lerp(T[o + ARC_GW], T[o + ARC_GW + 1], xf), yf); h = lerp(at(ARC_T[k0]), at(ARC_T[k1]), kf) / 255; }
    return rampRGB(ramp, h); }); }
function liso() { res(48, 27); bx.fillStyle = "#1a1a1a"; bx.fillRect(0, 0, 48, 27); }
function ondea(t, f) { ONDEO = t; f(); ONDEO = null; }
/* Ondas de gota (Ricardo, 2 dic 2026, noche: «more like the source… how a droplet makes waves when hitting a body of water»). Sustituyen a bgRipple + ondeo en los tres fondos de ondas.
   Anillos que salen del centro del cuadro, vistos como elipses anchas; solo se ven los sectores de arriba y de abajo, como los arcos apilados de la grabación (01-marca-intro).
   La altura pasa por WAVE_RAMP, la rampa trazada. Los valores de GOTA son los que Ricardo fijó con los controles de ondas-prueba.html; ti = segundos desde el impacto. */
const GOTA = { anillos: 2.75, vel: .07, gamma: 1.14, filo: .6, ancho: 2.53, sector: .63, borde: 6.9, hueco: .49, fundido: .2, brillo: .87, frente: 3.25, golpe: .1, latido: .025, blur: 6 };
function gota(ti) { const g = GOTA, PI2 = 2 * Math.PI, rMax = Math.pow(1.15, g.gamma), G0 = WAVE_RAMP[0][1];
  const fr = ti <= 0 ? -1 : 1.6 * (1 - Math.exp(-ti * g.frente / 1.6)), beat = 1 + g.latido * Math.pow(.5 + .5 * Math.cos(PI2 * ti / .75), 3);
  drawRGB(270, 480, (u, v) => { const X = (u - .5) * W / 540 / g.ancho, Y = (v - .5) * H / 540, r = Math.hypot(X, Y);
    if (fr <= 0 || r >= fr + .3) return G0;
    const ph = g.anillos * Math.pow(r, g.gamma) / rMax - g.vel * ti, cresta = Math.pow(.5 + .5 * Math.cos(PI2 * ph), g.filo);
    const sec = Math.exp(-Math.pow(Math.atan2(Math.abs(X), Math.abs(Y)) / g.sector, g.borde)), q = (r - fr + .12) / .2, golpe = 1 + g.golpe * Math.exp(-q * q) * (1 - smooth(1.2, 1.6, fr));
    return rampRGB(WAVE_RAMP, clamp(cresta * smooth(g.hueco, g.hueco + g.fundido, r) * g.brillo * sec * smooth(fr + .05, fr - .25, r) * golpe * beat)); }); }
const FONDO = {
  ondas: t => gota(t),              // con la entrada: el primer frente sale del centro
  ondas2: t => gota(20 + t),        // ya abiertas, sin la entrada
  ondasC: t => gota(20 + t),        // en lugar de los fondos quietos (brillo, cartas): Ricardo, 2 dic 2026
  arcosA: t => arcos(t, 0), arcosB: t => arcos(t, 1),
  anillos: t => bgRings(null, t), petalos: t => bgPetals(null, t),
  remolino: t => bgWhirl(null, .3 + vaYviene(t, 4.6)), caja: t => bgCrate(null, 1.6 + vaYviene(t, 4.9)),
  cartas: () => bgCards(), brillo: () => bgGridGlow(), liso
};
const LADO = { b16: 1 };
const QUIETO = { cartas: 1, brillo: 1, liso: 1 };
const SIN_MASCARA = { ondas: 1, ondas2: 1, cartas: 1, brillo: 1, liso: 1 };
const ARRIBA = new Set("b02 b04 b16 b21 b25 b26f b26r m02 m03 m04 m05 m06 m07 b27 b31".split(" "));   // escenas con texto desde arriba: la franja de arriba es más angosta
function fondo(nombre, t, id) { const c = bx.canvas;
  /* los fondos trazados quietos respiran: deriva lenta y escala (Ricardo, 2 dic 2026: «no tiene animación») */
  c.style.transform = QUIETO[nombre] && nombre !== "liso" ? `translate(${(40 * Math.sin(t * 0.35)).toFixed(1)}px, ${(18 * Math.sin(t * 0.5 + 1)).toFixed(1)}px) scale(${(1.06 + 0.05 * Math.sin(t * 0.6)).toFixed(4)})` : "";
  /* LADO: las ondas giradas a los costados y solo a la izquierda, donde el texto queda solo (Ricardo, 2 dic 2026: b16) */
  if (LADO[id]) { c.style.transform = "rotate(90deg) scale(0.57, 1.75)"; /* la máscara gira con el lienzo: «to top» aquí es la derecha en pantalla */ c.style.maskImage = c.style.webkitMaskImage = "linear-gradient(to top, #000 30%, transparent 60%)"; }
  else c.style.maskImage = c.style.webkitMaskImage = "";
  c.style.filter = /^ondas/.test(nombre) ? `blur(${GOTA.blur}px)` : "";   // las ondas de gota llevan su propio desenfoque; los demás, el de wrapped.css
  if (QUIETO[nombre] && c._k === nombre) return; c._k = nombre;
  /* las ondas de gota son más anchas que las de antes: a cuadro completo solo donde el centro va solo (b01 y el cierre b30); en las demás, en franjas, para no tapar texto */
  MASCARA = SIN_MASCARA[nombre] && !(nombre === "ondas2" && id !== "b30") ? null : [ARRIBA.has(id) ? .12 : .2, .86]; FONDO[nombre](t); MASCARA = null; }
(function grano() { const c = $("grain"); c.width = 1920; c.height = 1080; const x = c.getContext("2d"), im = x.createImageData(1920, 1080), r = rnd(42);
  for (let i = 0; i < im.data.length; i += 4) { const v = 255 * r(); im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } x.putImageData(im, 0, 0); })();

/* ---------- escenas: acento, fondo y si llega por empuje ---------- */
const L = "lavender", C = "coral", V = "lime";
const CFG = {
  b01: [L, "ondas"], b02: [L, "ondas2"],
  b04: [C, "ondasC"], b05: [C, "arcosB"], b06: [C, "ondasC"], b09: [L, "anillos"],
  b07: [V, "petalos", 1], b08: [V, "petalos"], b11: [V, "arcosA"],
  b13: [C, "arcosB", 1], b16: [C, "ondasC"], b17: [C, "arcosB"], b18: [L, "remolino"], b20: [C, "ondasC"], b21: [V, "caja"],
  b22: [L, "ondas2", 1], b24: [L, "ondas2"], b25: [L, "anillos"], b26f: [V, "arcosA"], b26: [L, "liso"], b26m: [C, "arcosB"], b26r: [V, "petalos"],
  m01: [C, "arcosB", 1], m02: [C, "ondasC"], m03: [C, "ondasC"], m04: [V, "arcosA"], m05: [L, "anillos"], m06: [L, "ondas2"], m07: [C, "arcosB"],
  b27: [V, "petalos"], b28: [L, "remolino"], b29: [L, "ondas2"], b30: [L, "ondas2", 1], b31: [V, "arcosA"]
};

const anims = root => [...root.querySelectorAll("[data-e]")].map(n => {
  const [s, d, tipo] = n.dataset.e.split(",");
  return { n, s: +s, d: +d, tipo, v: n.dataset.v ? n.dataset.v.split(",").map(Number) : null, k: +(n.dataset.k || 1), txt: n.dataset.txt ? n.dataset.txt.split("|") : null, tit: n.classList.contains("tit") };
});
// fill y stroke con el acento: los atributos no aceptan var(), así que pasan a style
for (const n of document.querySelectorAll("[data-cf]")) n.style.fill = n.dataset.cf;
for (const n of document.querySelectorAll("[data-cs]")) n.style.stroke = n.dataset.cs;
for (const p of document.querySelectorAll("#foot svg path")) p.setAttribute("fill", p.getAttribute("fill") === "#ffffff" ? "#a0a0f4" : "#1a1a1a");
for (const n of document.querySelectorAll("#b01 .tit b, #b30 .tit b")) n.classList.add("grad");   // la marca de entrada va rellena con la rampa
const ESC = [...document.querySelectorAll(".escena")].map(el => ({ el, id: el.id, a: +el.dataset.a, b: +el.dataset.b, an: anims(el), cfg: CFG[el.id] || [L, "liso"] })).sort((p, q) => p.a - q.a);
const REGLA = $("regla"), RAN = REGLA ? anims(REGLA) : [];
const PIEZAS = [...document.querySelectorAll(".pieza")].map(el => ({ el, w: el.dataset.w.split(",").map(Number), an: anims(el) }));

/* Número que rueda (plantilla: odometer): los dígitos suben como contador y frenan en el valor final; las comas van donde las lleva el valor final. */
/* cuentakilómetros: un dígito sube solo cuando los de abajo pasan de 9 a 0; con «(pos - a) * 4 - 3» 29,316 se quedaba con el 2 a medio subir (2 dic) */
function rueda(node, target, e) {
  const n = String(target).length; let h = "";
  for (let i = n - 1; i >= 0; i--) { const pos = target / Math.pow(10, i) * e, a = Math.floor(pos), p10 = Math.pow(10, i), f = i === 0 ? pos - a : clamp(target * e % p10 - (p10 - 1)), show = i === 0 || pos >= 1;
    h += `<span class="digit" style="opacity:${show ? 1 : 0}"><span style="transform:translateY(${(-f * 100).toFixed(1)}%)">${a % 10}</span><span style="transform:translateY(${(-f * 100).toFixed(1)}%)">${(a + 1) % 10}</span></span>`;
    if (i && i % 3 === 0) h += `<span style="opacity:${pos >= 1 ? 1 : 0}">,</span>`; }
  node.innerHTML = h; }
const mezcla = u => `color-mix(in srgb, var(--blanco) ${(100 * u).toFixed(1)}%, var(--ink))`;
function aplica(x, t) {
  const u = x.d > 0 ? (t - x.s) / x.d : (t >= x.s ? 1 : 0), n = x.n;
  switch (x.tipo) {
    case "sube": { const e = outC(prog(t, x.s, 0.2333)); n.style.opacity = e.toFixed(3); n.style.transform = `translateY(${((1 - e) * 36).toFixed(2)}px)` + (x.tit ? " scaleX(1.28)" : ""); break; }
    case "aparece": n.style.opacity = outC(prog(t, x.s, Math.min(x.d, 0.3333))).toFixed(3); break;
    case "crece": n.style.transform = `scaleX(${vaiven(u).toFixed(4)})`; break;
    case "creceY": n.style.transform = `scaleY(${vaiven(u).toFixed(4)})`; break;
    case "lineal": n.style.transform = `scaleX(${clamp(u).toFixed(4)})`; break;
    case "marca": n.style.color = mezcla(vaiven(u)); break;   // el énfasis es blanco y peso, no resaltador
    case "tacha": n.style.setProperty("--k", vaiven(u).toFixed(4)); break;
    case "zoom": n.style.transform = `scale(${(1 + 0.06 * clamp(u)).toFixed(4)})`; break;
    case "cuenta": rueda(n, x.k, outC(prog(t, x.s, Math.max(0.8, x.d)))); break;
    case "serie": case "serieN": {
      const p = clamp(u) * (x.v.length - 1), i = Math.min(Math.floor(p), x.v.length - 2), v = x.v[i] + (x.v[i + 1] - x.v[i]) * (p - i);
      if (x.tipo === "serieN") n.textContent = miles(v);
      else { n.setAttribute("r", (x.k * Math.sqrt(v)).toFixed(2)); n.style.opacity = v > 0 ? 1 : 0; }
      break;
    }
    case "dia": n.textContent = x.txt[Math.min(Math.floor(clamp(u) * x.txt.length), x.txt.length - 1)]; break;
    case "naranja": n.style.fill = t >= x.s ? "var(--naranja)" : ""; n.style.color = t >= x.s ? "var(--naranja)" : ""; break;
    case "gris": n.classList.toggle("apagado", t >= x.s); break;
    case "atenua": n.style.opacity = (1 - (1 - x.k) * suave(u)).toFixed(3); break;
    case "ancho": n.setAttribute("width", (x.k * clamp(u)).toFixed(1)); break;
    case "mueve": { const e = vaiven(u), [x0, y0, x1, y1] = x.v; n.style.transform = `translate(${(x0 + (x1 - x0) * e).toFixed(1)}px,${(y0 + (y1 - y0) * e).toFixed(1)}px)`; break; }
    case "calor": calor(x, t); break;
    case "cuadro": n.style.opacity = u >= 0 && u < 1 ? 1 : 0; break;
  }
}
function ventana([a, b], t, entra = 0.2, sale = 0.1) {
  if (t < a || t >= b) return 0;
  return Math.min(a > 0 ? outC((t - a) / entra) : 1, b >= DUR - 1e-6 ? 1 : clamp((b - t) / sale));
}
const PUSH = 0.2333, CRUCE = 0.2;
const lienzo = $("lienzo");
window.renderAt = t => {
  t = clamp(t, 0, DUR - 1 / FPS);
  let cur = ESC.findIndex(E => t >= E.a && t < E.b); if (cur < 0) cur = ESC.length - 1;
  const E = ESC[cur], P = ESC[cur - 1], N = ESC[cur + 1], lt = t - E.a;
  const empuja = false, sigEmpuja = false;   /* sin empuje: Ricardo, 2 dic 2026. Todas las escenas cambian por fundido en su sitio */
  const cruza = !empuja && P && lt < CRUCE;
  for (const X of ESC) if (X !== E && !(empuja && X === P)) { X.el.style.visibility = "hidden"; X.el.style.opacity = 0; }
  let y = 0;
  if (empuja) { const p = ioC(lt / PUSH); y = (1 - p) * H;
    bx = bxB; fondo(P.cfg[1], P.b - P.a - 1 / FPS, P.id);
    P.el.style.setProperty("--ink", PAL[P.cfg[0]].ink); P.el.style.visibility = "visible"; P.el.style.opacity = 1;
    P.el.style.transform = lb.style.transform = `translateY(${(-p * H).toFixed(1)}px)`;
    for (const x of P.an) aplica(x, P.b - P.a - 1 / FPS);
  } else if (cruza) { bx = bxB; fondo(P.cfg[1], t - P.a, P.id); lb.style.transform = ""; }
  lb.style.display = empuja || cruza ? "" : "none";
  bx = bxA; fondo(E.cfg[1], lt, E.id);
  la.style.opacity = cruza ? (lt / CRUCE).toFixed(3) : 1;
  la.style.transform = `translateY(${y.toFixed(1)}px)`;
  const ink = PAL[E.cfg[0]].ink;
  lienzo.style.setProperty("--ink", ink); E.el.style.setProperty("--ink", ink);
  const ult = cur === ESC.length - 1;
  const o = Math.min(empuja || cur === 0 ? 1 : outC(prog(lt, 0.0667, 0.2)), ult || sigEmpuja ? 1 : 1 - prog(t, E.b - 0.10, 0.10));
  E.el.style.opacity = o.toFixed(3); E.el.style.visibility = o > 0 ? "visible" : "hidden";
  E.el.style.transform = y ? `translateY(${y.toFixed(1)}px)` : "";
  if (o > 0) for (const x of E.an) aplica(x, lt);
  for (const Q of PIEZAS) { const q = ventana(Q.w, t); Q.el.style.opacity = q.toFixed(3); Q.el.style.visibility = q > 0 ? "visible" : "hidden"; if (q > 0) for (const x of Q.an) aplica(x, t); }
  if (REGLA) { const q = ventana(D.regla, t); REGLA.style.opacity = q.toFixed(3); REGLA.style.visibility = q > 0 ? "visible" : "hidden"; if (q > 0) for (const x of RAN) aplica(x, t); }
};
const q = new URLSearchParams(location.search);
function ajusta() { const s = q.has("f") || q.has("t") ? 1 : Math.min(innerWidth / W, innerHeight / H); lienzo.style.transform = `scale(${s})`; }
ajusta(); addEventListener("resize", ajusta);
if (q.has("f")) renderAt(+q.get("f") / FPS);
else if (q.has("t")) renderAt(+q.get("t"));
else { const t0 = performance.now() - 1000 * (+q.get("desde") || 0); (function paso(ms) { renderAt(((ms - t0) / 1000) % DUR); requestAnimationFrame(paso); })(performance.now()); }
