/* glifos-mayas · kit. The wrapped look (near-black ground, grain, one accent per slide, contour bands through a ramp,
   two type voices; values from .claude/skills/wrapped-animation/plantilla.html) and a glyph-block grammar drawn on canvas.
   The grammar comes from a photo of a carved Maya wall measured on 4 Dec 2026: rounded-square blocks a little wider than
   tall (1.16), a narrow sign beside a large one, double outlines, ring-dots, curl hooks, beads, bars, a three-lobed foot.
   The signs are invented for these tests (tinaco, llave, cubeta…). They are not Maya writing. The bar-and-dot numerals are
   the real system: dot = 1, bar = 5, shell = 0, base 20, higher places on top.
   Every frame is a function of t alone: no timers, no Date, no unseeded random. */
const FPS = 30, W = 1080, H = 1920, GROUND = "#1a1a1a", BG = [26, 26, 26], WHITE = "#f2f2f2";
const FONT = '"Helvetica Neue", Helvetica, Arial, sans-serif';
const PAL = {
  lavender: { ink: "#a0a0f4", ramp: ["#4838a0", "#7388d8", "#87b9ea", "#a9d6c9", "#5b7c25", "#f8c058"] },
  coral:    { ink: "#f49088", ramp: ["#8a2f2c", "#f49088", "#3fae5a", "#58c8e0", "#7388d8", "#c8d8ff"] },
  lime:     { ink: "#c8e870", ramp: ["#33451a", "#5b7c25", "#c8e870", "#f49088", "#7388d8", "#a0a0f4"] }
};
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const prog = (t, t0, d) => clamp((t - t0) / d);
const lerp = (a, b, p) => a + (b - a) * p;
const outC = p => 1 - Math.pow(1 - p, 3), inC = p => p * p * p, outQ = p => 1 - (1 - p) * (1 - p), inQ = p => p * p;
const ioC = p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
const smooth = (a, b, x) => { const p = clamp((x - a) / (b - a)); return p * p * (3 - 2 * p); };
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const mix = (a, b, p) => `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], p))).join(",")})`;
function rnd(seed) { let s = seed >>> 0; return () => ((s = Math.imul(s ^ (s >>> 15), 2246822507) + 0x9e3779b9 | 0) >>> 0) / 4294967296; }
const TAU = Math.PI * 2;

const stage = document.getElementById("stage"), cv = document.getElementById("cv"), DPR = window.devicePixelRatio || 1;
cv.width = W * DPR; cv.height = H * DPR; const g = cv.getContext("2d");
const bgLo = document.getElementById("bg"), bgHi = document.getElementById("bgh");
let INK = PAL.lavender.ink, bgUsed = 0;

(function grain() { const c = document.getElementById("grain"), x = c.getContext("2d"), im = x.createImageData(1080, 1920), r = rnd(42);
  for (let i = 0; i < im.data.length; i += 4) { const v = 255 * r(); im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } x.putImageData(im, 0, 0); })();

/* ---------- type ---------- */
/* o: a (opacity), dy, wide (the heavy voice, stretched 1.28), w (weight), al (align), col, lh, ls */
function tx(s, x, y, px, o = {}) {
  const a = o.a == null ? 1 : o.a; if (a <= 0) return;
  g.save(); g.globalAlpha *= a; g.translate(x, y + (o.dy || 0)); if (o.wide) g.scale(1.28, 1);
  g.font = `${o.w || (o.wide ? 800 : 400)} ${px}px ${FONT}`; g.textAlign = o.al || "center"; g.textBaseline = "middle"; g.fillStyle = o.col || INK;
  g.letterSpacing = (o.ls || 0) + "px";
  (Array.isArray(s) ? s : [s]).forEach((l, i) => g.fillText(l, 0, i * px * (o.lh || 1.3)));
  g.restore();
}
/* Standard entrance: 0.2 s fade while rising 36 px, then still. */
const ent = (t, t0, d = .2, rise = 36) => { const p = outC(prog(t, t0, d)); return { a: p, dy: (1 - p) * rise }; };
/* The test's label, on a dark chip so it reads over the bands. */
function etiqueta(t, n, nombre) {
  const s = `PRUEBA ${String(n).padStart(2, "0")} · ${nombre}`, e = ent(t, .1); if (e.a <= 0) return;
  g.save(); g.font = `800 28px ${FONT}`; g.letterSpacing = "5px"; const w = g.measureText(s).width + 60; g.letterSpacing = "0px";
  g.globalAlpha = e.a * .78; g.beginPath(); g.roundRect(540 - w / 2, 118 + e.dy - 31, w, 60, 30); g.fillStyle = GROUND; g.fill(); g.restore();
  tx(s, 540, 118, 28, { w: 800, ls: 5, ...e });
}
/* A counter whose digits roll upward; a digit moves only while the ones below pass 9 → 0, so it lands at rest. */
function rueda(v, x, y, px, o = {}) {
  const n = o.n || 1, cw = px * .62 * 1.28, x0 = x - n * cw / 2, dy = o.dy || 0, H1 = px * 1.12;
  g.save(); g.globalAlpha *= o.a == null ? 1 : o.a; g.beginPath(); g.rect(x0 - 20, y + dy - H1 / 2, n * cw + 40, H1); g.clip();
  for (let k = 0; k < n; k++) {
    const p10 = Math.pow(10, k), whole = Math.floor(v / p10 + 1e-9), f = k ? clamp((v % p10) / p10 * 10 - 9) : v - Math.floor(v + 1e-9);
    const d = whole % 10, cx = x0 + (n - k - .5) * cw;
    if (!(k > 0 && whole === 0)) tx(String(d), cx, y - f * H1, px, { wide: true, dy, col: o.col });   // a leading zero is not drawn
    tx(String((d + 1) % 10), cx, y + (1 - f) * H1, px, { wide: true, dy, col: o.col });
  }
  g.restore();
}

/* ---------- backgrounds: one height per pixel through a colour ramp ---------- */
function rampAt(ramp, x) { const n = ramp.length - 1, f = clamp(x) * n, i = Math.min(n - 1, Math.floor(f)), a = ramp[i], b = ramp[i + 1], p = f - i; return [lerp(a[0], b[0], p), lerp(a[1], b[1], p), lerp(a[2], b[2], p)]; }
function campo(pal, fn, hi) {
  const c = hi ? bgHi : bgLo, x = c.getContext("2d"), Wc = c.width, Hc = c.height, img = x.createImageData(Wc, Hc), ramp = pal.ramp.map(hex);
  for (let j = 0; j < Hc; j++) for (let i = 0; i < Wc; i++) {
    const r = fn(i / Wc, j / Hc, i, j), col = rampAt(ramp, .5 - .5 * Math.cos(r[0] * TAU)), k = (j * Wc + i) * 4, m = clamp(r[1]);
    img.data[k] = lerp(BG[0], col[0], m); img.data[k + 1] = lerp(BG[1], col[1], m); img.data[k + 2] = lerp(BG[2], col[2], m); img.data[k + 3] = 255;
  }
  x.putImageData(img, 0, 0); bgUsed = hi ? 2 : 1;
}
/* Contour bands around a slow drifting centre in one lobe of the frame (cy), or two (cy2). */
function lobulo(t, u, v, cy = .06, cx0 = .35, size = .6, cy2 = null, k = 1) {
  if (cy2 != null && v > .5) { v = cy + (cy2 - v); u = 1 - u; k *= .6; }
  const cx = cx0 + .12 * Math.sin(t * .21), dx = u - cx, dy = (v - cy) * 2.6;
  const ang = Math.atan2(dy, dx), r = Math.hypot(dx, dy) + .07 * Math.sin(ang * 2 + t * .5) + .04 * Math.sin(u * 9 + t * .33);
  return [r * 2.4 - t * .09, k * smooth(size, size * .5, r) * smooth(.02, .2, r)];
}
const bandas = (pal, t, cy, cx0, size, cy2, k) => campo(pal, (u, v) => lobulo(t, u, v, cy, cx0, size, cy2, k));
/* The intro's beat: every 0.75 s from 0.733 s, up within two frames at 60 fps, held 0.1 s, gone 0.27 s after the beat. */
function pulso(t) { if (t < .733) return 0; const l = (t - .733) % .75; return l < .033 ? l / .033 : l < .133 ? 1 : l < .27 ? 1 - (l - .133) / .137 : 0; }

/* ---------- glyph grammar ---------- */
const sty = (ink, lw, fa = .13) => ({ ink, lw, fill: mix(BG, hex(ink), fa) });
const fino = st => ({ ...st, lw: st.lw * .55 });
function paint(c, st, fill) { if (fill !== false) { c.fillStyle = st.fill; c.fill(); } c.lineWidth = st.lw; c.strokeStyle = st.ink; c.lineJoin = c.lineCap = "round"; c.stroke(); }
/* A raised cushion with a second line parallel to its edge. */
function pill(c, x, y, w, h, r, st, dbl = true) {
  c.beginPath(); c.roundRect(x, y, w, h, r); paint(c, st);
  const d = st.lw * 2.3; if (dbl && w > d * 3.2 && h > d * 3.2) { c.beginPath(); c.roundRect(x + d, y + d, w - 2 * d, h - 2 * d, Math.max(1, r - d)); c.lineWidth = st.lw * .5; c.stroke(); }
}
function ring(c, x, y, r, st) { c.beginPath(); c.arc(x, y, r, 0, TAU); paint(c, st); c.beginPath(); c.arc(x, y, Math.max(.8, r * .3), 0, TAU); c.fillStyle = st.ink; c.fill(); }
function curl(c, x, y, s, a, dir, st) { c.beginPath(); for (let i = 0; i <= 26; i++) { const p = i / 26, th = a + dir * p * 4.6, rr = s * (1 - .8 * p); c[i ? "lineTo" : "moveTo"](x + Math.cos(th) * rr, y + Math.sin(th) * rr); } paint(c, st, false); }
function beads(c, x, y, len, n, vert, st) { const r = len / n / 2 * .8; for (let i = 0; i < n; i++) { const d = (i + .5) * len / n; c.beginPath(); c.arc(vert ? x : x + d, vert ? y + d : y, r, 0, TAU); paint(c, st); } }
function bar(c, x, y, w, h, st) {
  pill(c, x, y, w, h, Math.min(w, h) * .45, st, false); const m = Math.min(w, h) * .55; c.beginPath();
  if (w > h) { c.moveTo(x + m, y + h / 2); c.lineTo(x + w - m, y + h / 2); } else { c.moveTo(x + w / 2, y + m); c.lineTo(x + w / 2, y + h - m); }
  c.lineWidth = st.lw * .5; c.stroke();
}
function feet(c, x, y, w, h, st) {
  const gp = st.lw * .9, fw = (w - 2 * gp) / 3;
  for (let i = 0; i < 3; i++) { const fx = x + i * (fw + gp); c.beginPath(); c.roundRect(fx, y, fw, h, [h * .2, h * .2, h * .55, h * .55]); paint(c, st);
    if (i !== 1) curl(c, fx + fw / 2, y + h * .5, h * .24, i ? 0 : Math.PI, i ? 1 : -1, fino(st)); else { c.beginPath(); c.arc(fx + fw / 2, y + h * .5, h * .13, 0, TAU); c.fillStyle = st.ink; c.fill(); } }
}
function net(c, x, y, w, h, st) {
  c.save(); c.beginPath(); c.ellipse(x + w / 2, y + h / 2, w / 2, h / 2, 0, 0, TAU); paint(c, st); c.clip(); c.beginPath(); const k = Math.max(w, h) / 5;
  for (let d = -h - w; d < w + h; d += k) { c.moveTo(x + d, y); c.lineTo(x + d + h, y + h); c.moveTo(x + d + h, y); c.lineTo(x + d, y + h); }
  c.lineWidth = st.lw * .5; c.stroke(); c.restore();
}
const linea = (c, st, pts) => { c.beginPath(); pts.forEach((p, i) => c[i ? "lineTo" : "moveTo"](p[0], p[1])); c.lineWidth = st.lw * .5; c.strokeStyle = st.ink; c.lineCap = "round"; c.stroke(); };

/* Main signs, drawn in a unit square: X(a), Y(b) map 0–1 to the square, s is its side. */
const SIGN = {
  gota(c, X, Y, s, st) { const r = .26 * s; c.beginPath(); c.moveTo(X(.5), Y(.08)); c.bezierCurveTo(X(.58), Y(.3), X(.5) + r * 1.1, Y(.42), X(.5) + r, Y(.62)); c.arc(X(.5), Y(.62), r, 0, Math.PI);
    c.bezierCurveTo(X(.5) - r * 1.1, Y(.42), X(.42), Y(.3), X(.5), Y(.08)); c.closePath(); paint(c, st); ring(c, X(.43), Y(.67), .075 * s, st); curl(c, X(.6), Y(.56), .07 * s, -1, 1, fino(st)); },
  llave(c, X, Y, s, st) { pill(c, X(.365), Y(.2), .07 * s, .2 * s, .03 * s, st, false); bar(c, X(.24), Y(.11), .32 * s, .11 * s, st);
    pill(c, X(.56), Y(.36), .19 * s, .36 * s, .08 * s, st, false); bar(c, X(.1), Y(.36), .64 * s, .18 * s, st); ring(c, X(.13), Y(.45), .085 * s, st); ring(c, X(.655), Y(.86), .07 * s, st); },
  tinaco(c, X, Y, s, st) { pill(c, X(.36), Y(.08), .28 * s, .16 * s, .05 * s, st, false); pill(c, X(.17), Y(.2), .66 * s, .7 * s, .14 * s, st);
    linea(c, st, [[X(.28), Y(.44)], [X(.72), Y(.44)]]); linea(c, st, [[X(.28), Y(.6)], [X(.72), Y(.6)]]); ring(c, X(.5), Y(.75), .055 * s, st); },
  cubeta(c, X, Y, s, st) { c.beginPath(); c.arc(X(.5), Y(.4), .3 * s, Math.PI, TAU); paint(c, st, false);
    c.beginPath(); c.moveTo(X(.16), Y(.4)); c.lineTo(X(.84), Y(.4)); c.lineTo(X(.71), Y(.9)); c.lineTo(X(.29), Y(.9)); c.closePath(); paint(c, st);
    c.beginPath(); c.moveTo(X(.26), Y(.56)); c.quadraticCurveTo(X(.34), Y(.48), X(.42), Y(.56)); c.quadraticCurveTo(X(.5), Y(.64), X(.58), Y(.56)); c.quadraticCurveTo(X(.66), Y(.48), X(.74), Y(.56)); paint(c, fino(st), false);
    ring(c, X(.5), Y(.75), .055 * s, st); },
  ola(c, X, Y, s, st) { for (let i = 0; i < 3; i++) curl(c, X(.22 + i * .28), Y(.4), .125 * s, Math.PI, 1, st); bar(c, X(.08), Y(.66), .84 * s, .14 * s, st); },
  lluvia(c, X, Y, s, st) { c.beginPath(); c.arc(X(.3), Y(.38), .15 * s, Math.PI * .5, Math.PI * 1.5); c.arc(X(.5), Y(.3), .19 * s, Math.PI * 1.1, Math.PI * 1.9); c.arc(X(.72), Y(.38), .15 * s, Math.PI * 1.5, Math.PI * .5); c.closePath(); paint(c, st);
    ring(c, X(.28), Y(.72), .06 * s, st); ring(c, X(.5), Y(.82), .06 * s, st); ring(c, X(.72), Y(.72), .06 * s, st); },
  tubo(c, X, Y, s, st) { const p = () => { c.beginPath(); c.moveTo(X(.14), Y(.34)); c.lineTo(X(.5), Y(.34)); c.quadraticCurveTo(X(.69), Y(.34), X(.69), Y(.54)); c.lineTo(X(.69), Y(.86)); };
    c.lineCap = "butt"; c.lineJoin = "round"; p(); c.lineWidth = .2 * s; c.strokeStyle = st.ink; c.stroke(); p(); c.lineWidth = .2 * s - 2 * st.lw; c.strokeStyle = st.fill; c.stroke();
    bar(c, X(.07), Y(.19), .09 * s, .3 * s, st); bar(c, X(.54), Y(.82), .3 * s, .09 * s, st); ring(c, X(.63), Y(.4), .05 * s, st); },
  dia(c, X, Y, s, st) { for (let k = 0; k < 4; k++) { c.save(); c.translate(X(.5), Y(.5)); c.rotate(k * Math.PI / 2); pill(c, -.075 * s, -.44 * s, .15 * s, .25 * s, .07 * s, st, false); c.restore(); }
    ring(c, X(.5), Y(.5), .14 * s, st); for (let k = 0; k < 4; k++) { const a = Math.PI / 4 + k * Math.PI / 2; c.beginPath(); c.arc(X(.5) + Math.cos(a) * .29 * s, Y(.5) + Math.sin(a) * .29 * s, .035 * s, 0, TAU); c.fillStyle = st.ink; c.fill(); } },
  cara(c, X, Y, s, st) { const P = [[.46, .08], [.22, .36], [.08, .5], [.22, .55], [.16, .62], [.25, .66], [.18, .73], [.27, .86], [.56, .92], [.84, .66], [.82, .22]], n = P.length, m = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    c.beginPath(); let q = m(P[n - 1], P[0]); c.moveTo(X(q[0]), Y(q[1])); for (let i = 0; i < n; i++) { q = m(P[i], P[(i + 1) % n]); c.quadraticCurveTo(X(P[i][0]), Y(P[i][1]), X(q[0]), Y(q[1])); } c.closePath(); paint(c, st);
    ring(c, X(.37), Y(.42), .055 * s, st); curl(c, X(.63), Y(.5), .1 * s, 0, 1, fino(st)); ring(c, X(.65), Y(.74), .055 * s, st); linea(c, st, [[X(.33), Y(.2)], [X(.78), Y(.26)]]); },
  garrafon(c, X, Y, s, st) { bar(c, X(.38), Y(.06), .24 * s, .09 * s, st); pill(c, X(.42), Y(.14), .16 * s, .22 * s, .04 * s, st, false); pill(c, X(.2), Y(.32), .6 * s, .6 * s, .2 * s, st);
    linea(c, st, [[X(.32), Y(.52)], [X(.68), Y(.52)]]); linea(c, st, [[X(.32), Y(.7)], [X(.68), Y(.7)]]); },
  campana(c, X, Y, s, st) { c.beginPath(); c.moveTo(X(.16), Y(.74)); c.quadraticCurveTo(X(.28), Y(.64), X(.28), Y(.44)); c.arc(X(.5), Y(.42), .22 * s, Math.PI, 0); c.quadraticCurveTo(X(.72), Y(.64), X(.84), Y(.74)); c.closePath(); paint(c, st);
    ring(c, X(.5), Y(.86), .065 * s, st); ring(c, X(.5), Y(.13), .055 * s, st); curl(c, X(.5), Y(.5), .08 * s, 0, 1, fino(st)); },
  luna(c, X, Y, s, st) { const R = .32 * s, r = .27 * s, d = .17 * s, al = Math.acos((d * d + R * R - r * r) / (2 * d * R)), be = Math.atan2(R * Math.sin(al), R * Math.cos(al) - d), cx = X(.44), cy = Y(.5);
    c.beginPath(); c.arc(cx, cy, R, al, TAU - al); c.arc(cx + d, cy, r, TAU - be, be, true); c.closePath(); paint(c, st); ring(c, X(.76), Y(.26), .055 * s, st); ring(c, X(.84), Y(.6), .04 * s, st); },
  concha(c, X, Y, s, st) { c.beginPath(); c.moveTo(X(.08), Y(.5)); c.quadraticCurveTo(X(.5), Y(.08), X(.92), Y(.5)); c.quadraticCurveTo(X(.5), Y(.92), X(.08), Y(.5)); c.closePath(); paint(c, st);
    for (const k of [-.18, 0, .18]) { c.beginPath(); c.moveTo(X(.5 + k), Y(.36 + Math.abs(k) * .35)); c.quadraticCurveTo(X(.5 + k * 1.5), Y(.5), X(.5 + k), Y(.64 - Math.abs(k) * .35)); paint(c, fino(st), false); } },
  red(c, X, Y, s, st) { net(c, X(.2), Y(.08), .6 * s, .84 * s, st); }
};
function sign(c, name, x, y, w, h, st) { const s = Math.min(w, h), bx = x + (w - s) / 2, by = y + (h - s) / 2; SIGN[name](c, a => bx + a * s, b => by + b * s, s, st); }

/* Bar-and-dot numeral for 0–19. v may be fractional while a counter runs: the next dot grows, five dots turn into a bar,
   and 19 gives way to the shell as the place above takes one. zero=false leaves 0 empty (a place not yet in use). */
function numeral(c, v, x, y, w, h, st, zero = true) {
  const n = Math.floor(v + 1e-9), f = v - n < 1e-6 ? 0 : v - n, cx = x + w / 2, cy = y + h / 2;
  const shell = a => { if (a > 0) { c.save(); c.globalAlpha *= a; sign(c, "concha", x + w * .12, y + h * .12, w * .76, h * .76, st); c.restore(); } };
  if (n === 0 && zero) shell(1 - f);
  if (n === 19 && f > 0) { shell(f); c.save(); c.globalAlpha *= 1 - f; }
  const b = Math.floor(n / 5), d = n % 5, turn = d === 4 && f > 0 && n !== 19 ? f : 0;         // five dots turning into a bar
  const dn = d + (d < 4 && n !== 19 ? f : 0), wd = turn ? 1 - turn : Math.min(1, dn), R = b + turn + wd;
  const rh = Math.min(h / 4.4, w * .24), bw = Math.min(w * .9, rh * 4.3), pitch = bw / 4;
  const row = k => cy + R * rh / 2 - (k + .5) * rh;
  for (let k = 0; k < b; k++) bar(c, cx - bw / 2, row(k) - rh * .36, bw, rh * .72, st);
  if (turn) { c.save(); c.globalAlpha *= turn; bar(c, cx - bw * turn / 2, row(b) - rh * .36, bw * turn, rh * .72, st); c.restore(); }
  const yd = row(b + turn);
  for (let i = 0; i < Math.ceil(dn - 1e-9); i++) { const sc = i === d && !turn ? f || 1 : 1, a = turn ? 1 - turn : 1; c.save(); c.globalAlpha *= a; ring(c, cx + (i - (dn - 1) / 2) * pitch, yd, rh * .36 * (i < d ? 1 : outC(sc)), st); c.restore(); }
  if (n === 19 && f > 0) c.restore();
}

/* A glyph block. sp: { lay: 0 narrow sign + large one | 1 two equal signs | 2 thin beaded strip + one mass,
   main, alt, pre: cuentas|rizos|barra|aros|red, top: 0|1|2, feet: 0|1 }. Block width = 1.16 × S, height S.
   p builds it part by part (frame, sign, prefix, top, foot). */
function part(c, cx, cy, q, fn) { if (q <= 0) return; if (q >= 1) return fn(); const s = .55 + .45 * outC(q); c.save(); c.globalAlpha *= q; c.translate(cx, cy); c.scale(s, s); c.translate(-cx, -cy); fn(); c.restore(); }
const PRE = {
  cuentas(c, x, y, w, h, st) { beads(c, x + w * .17, y + h * .03, h * .94, 6, true, st); bar(c, x + w * .4, y, w * .6, h, st); },
  cuentas2(c, x, y, w, h, st) { pill(c, x, y, w, h, w * .4, st, false); beads(c, x + w / 2, y + h * .06, h * .88, 6, true, fino(st)); },
  rizos(c, x, y, w, h, st) { pill(c, x, y, w, h, w * .42, st, false); for (let i = 0; i < 3; i++) curl(c, x + w / 2, y + h * (.2 + i * .3), w * .27, i % 2 ? 0 : Math.PI, i % 2 ? -1 : 1, fino(st)); },
  barra(c, x, y, w, h, st) { bar(c, x + w * .14, y, w * .72, h, st); ring(c, x + w / 2, y + w * .5, w * .2, st); ring(c, x + w / 2, y + h - w * .5, w * .2, st); },
  aros(c, x, y, w, h, st) { pill(c, x, y, w, h, w * .42, st, false); for (let i = 0; i < 3; i++) ring(c, x + w / 2, y + h * (.2 + i * .3), w * .26, st); },
  red(c, x, y, w, h, st) { net(c, x, y + h * .03, w, h * .94, st); }
};
function topStrip(c, kind, x, y, w, h, st) {
  if (kind === 1) { pill(c, x, y, w, h, h * .45, st, false); for (let i = 0; i < 4; i++) ring(c, x + w * (.14 + i * .24), y + h / 2, h * .27, fino(st)); }
  else { bar(c, x, y, w, h, st); curl(c, x + h * .55, y + h / 2, h * .24, Math.PI, 1, fino(st)); curl(c, x + w - h * .55, y + h / 2, h * .24, 0, -1, fino(st)); }
}
function block(c, sp, x, y, S, st, p = 1) {
  const BW = S * 1.16, gp = st.lw * 1.4, parts = [], add = (cx, cy, fn) => parts.push([cx, cy, fn]);
  let mx = x, mw = BW, my = y, mh = S, pre = null;
  if (sp.lay !== 1) { const pw = BW * (sp.lay === 2 ? .17 : .29), kind = sp.lay === 2 ? "cuentas2" : sp.pre || "cuentas"; pre = [x + pw / 2, y + S / 2, () => PRE[kind](c, x, y, pw, S, st)]; mx = x + pw + gp; mw = BW - pw - gp; }
  let top = null, foot = null;
  if (sp.top) { const th = S * .17, tx0 = mx, ty0 = y, tw = mw; top = [tx0 + tw / 2, ty0 + th / 2, () => topStrip(c, sp.top, tx0, ty0, tw, th, st)]; my += th + gp; mh -= th + gp; }
  if (sp.feet) { const fh = S * .15, fy = y + S - fh, fx = mx + mw * .08, fw = mw * .84; foot = [fx + fw / 2, fy + fh / 2, () => feet(c, fx, fy, fw, fh, st)]; mh -= fh + gp * .3; }
  const cart = (x0, w0, name) => { const r = Math.min(w0, mh) * .28, y0 = my, h0 = mh, ins = st.lw * 3.3;
    add(x0 + w0 / 2, y0 + h0 / 2, () => pill(c, x0, y0, w0, h0, r, st)); add(x0 + w0 / 2, y0 + h0 / 2, () => sign(c, name, x0 + ins, y0 + ins, w0 - 2 * ins, h0 - 2 * ins, { ...st, lw: st.lw * .85 })); };
  if (sp.lay === 1) { const w2 = (mw - gp) / 2; cart(mx, w2, sp.main); cart(mx + w2 + gp, w2, sp.alt || "cara"); } else cart(mx, mw, sp.main);
  if (pre) parts.push(pre); if (top) parts.push(top); if (foot) parts.push(foot);
  parts.forEach(([cx, cy, fn], i) => part(c, cx, cy, clamp(p * (parts.length + .8) - i), fn));
}
const MAINS = ["gota", "llave", "tinaco", "cubeta", "ola", "lluvia", "tubo", "dia", "cara", "garrafon", "campana", "luna", "red"], PRES = ["cuentas", "rizos", "barra", "aros", "red"];
/* A wall of n blocks in the measured mix: 9 in 15 narrow + large, 4 in 15 two equal signs, 2 in 15 a thin strip. */
function muro(seed, n) { const r = rnd(seed), out = [], pick = a => a[Math.floor(r() * a.length)];
  for (let i = 0; i < n; i++) { const k = r(); out.push({ lay: k < .6 ? 0 : k < .87 ? 1 : 2, main: pick(MAINS), alt: r() < .5 ? "cara" : pick(MAINS), pre: pick(PRES), top: r() < .45 ? 1 + Math.floor(r() * 2) : 0, feet: r() < .3 ? 1 : 0 }); } return out; }
/* A block drawn once and reused: stamp() makes it, put() draws it centred at a given block width. */
const _st = new Map();
function stamp(sp, S, st) {
  const k = JSON.stringify(sp) + "|" + S + st.ink + st.fill + st.lw; let o = _st.get(k);
  if (!o) { const pad = Math.ceil(st.lw * 2); o = document.createElement("canvas"); o.width = Math.ceil((S * 1.16 + 2 * pad) * DPR); o.height = Math.ceil((S + 2 * pad) * DPR); const c = o.getContext("2d"); c.scale(DPR, DPR); block(c, sp, pad, pad, S, st); o.S = S; _st.set(k, o); }
  return o;
}
function put(c, o, cx, cy, wOut, a = 1) { const k = wOut / (o.S * 1.16), w = o.width / DPR * k, h = o.height / DPR * k; c.save(); c.globalAlpha *= a; c.drawImage(o, cx - w / 2, cy - h / 2, w, h); c.restore(); }

/* ---------- scenes and the clock ---------- */
const SC = [];
function escena(nombre, dur, pal, draw) { SC.push({ nombre, dur, pal, draw }); }
function duracion() { return SC.reduce((a, s) => a + s.dur, 0); }
window.renderAt = t => {
  let i = 0, t0 = 0; while (i < SC.length - 1 && t >= t0 + SC[i].dur - 1e-6) t0 += SC[i++].dur;
  const s = SC[i], lt = t - t0; INK = PAL[s.pal].ink; bgUsed = 0;
  g.setTransform(DPR, 0, 0, DPR, 0, 0); g.clearRect(0, 0, W, H); g.globalAlpha = 1; g.filter = "none";
  const pal = s.draw(lt, s) || PAL[s.pal];
  stage.style.setProperty("--ink", pal.ink);
  bgLo.parentNode.style.display = bgUsed === 1 ? "" : "none"; bgHi.parentNode.style.display = bgUsed === 2 ? "" : "none";
  const out = 1 - prog(lt, s.dur - .1, .1); cv.style.opacity = out; bgLo.parentNode.style.opacity = bgHi.parentNode.style.opacity = out;   // scenes leave in 0.10 s without moving
};
