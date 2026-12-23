/* Agua GDL · the landing (/): the Maya glyph background loops 1–16 (glow), copied from
   experiments/animacion/glifos-mayas/gradientes.js without its comments; read that file for what each form is. */
(function () {
const FPS = 30, LOOP = 8, TAU = Math.PI * 2;
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const uni = s => s.split(" ").map((c, i, a) => [i / (a.length - 1), hex("#" + c)]);
const RAMPA = {
  lavender: [[0.000,"#1c1c1c"],[0.017,"#211f2b"],[0.033,"#262139"],[0.066,"#2d2557"],[0.095,"#352a70"],[0.145,"#40329d"],[0.187,"#4b3ac3"],[0.213,"#524ad3"],[0.232,"#595ad8"],[0.247,"#5f67db"],[0.281,"#6585e3"],[0.308,"#6d9de6"],[0.342,"#75bce6"],[0.358,"#75bed7"],[0.379,"#70b6c6"],[0.392,"#6eafbc"],[0.420,"#6ba3a5"],[0.474,"#649076"],[0.528,"#5b8845"],[0.590,"#517310"],[0.603,"#577919"],[0.612,"#5a7e20"],[0.638,"#608835"],[0.665,"#6d9547"],[0.758,"#8bb990"],[0.855,"#abe0dc"],[0.873,"#b5e8e7"],[0.882,"#bae8e0"],[0.929,"#ccdbb9"],[0.973,"#dacf94"],[1.000,"#e2c97d"]].map(([x, c]) => [x, hex(c)]),
  lime:  uni("1c1c1a 24281e 273b1e 2f5120 3a6b25 4b7827 616c2a 796d2c 8f662e b45d34 d05436 e84f38 cd5878 a45e8d 8f66a6 8d72e1 8487fc 899cfc 97c7f7 90dfef 62cfdf"),
  coral: uni("1c1c1c 2f2120 452628 692d2f a1383e b04244 9a5c44 815940 7b7247 688648 4f9b48 17d34a 20c863 20ae83 2d8fa1 2875eb 3182eb 4694f3 6bbbf9 9ddafc 9abbfc")
};
RAMPA.yeso = uni("2e281e 4d4231 847966 a9a090 c5c1b5 d7dbd6 e6ebe9 f4f6f3");
RAMPA.piedra = uni("1c1508 382b13 604e2c 846f48 a48d63 bca67c d0bb97 e0cfae");
const NL = 1024, LUT = {};
for (const k in RAMPA) { const r = RAMPA[k], L = LUT[k] = new Float32Array(NL * 3); let j = 1;
  for (let i = 0; i < NL; i++) { const x = i / (NL - 1); while (j < r.length - 1 && r[j][0] < x) j++; const a = r[j - 1], b = r[j], f = Math.min(1, Math.max(0, (x - a[0]) / (b[0] - a[0] || 1)));
    for (let c = 0; c < 3; c++) L[i * 3 + c] = a[1][c] + (b[1][c] - a[1][c]) * f; } }
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = (a, b, x) => { const p = clamp((x - a) / (b - a)); return p * p * (3 - 2 * p); };
const fr = p => p - Math.floor(p);
function rnd(seed) { let s = seed >>> 0; return () => ((s = Math.imul(s ^ (s >>> 15), 2246822507) + 0x9e3779b9 | 0) >>> 0) / 4294967296; }
const circ = (x, y, cx, cy, r) => Math.hypot(x - cx, y - cy) - r;
const box = (x, y, cx, cy, hw, hh, r) => { const qx = Math.abs(x - cx) - hw + r, qy = Math.abs(y - cy) - hh + r; return Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - r; };
const elip = (x, y, w, h) => { const k = Math.hypot(x / w, y / h); return k < 1e-6 ? -Math.min(w, h) : (k - 1) * k / Math.hypot(x / (w * w), y / (h * h)); };
const guijarro = (x, y, cx, cy, hw, hh, r, e) => { const d = box(x, y, cx, cy, hw, hh, r); return d + (elip(x - cx, y - cy, hw, hh) - d) * e; };
const cap = (x, y, ax, ay, bx, by, r) => { const px = x - ax, py = y - ay, ex = bx - ax, ey = by - ay, h = clamp((px * ex + py * ey) / (ex * ex + ey * ey)); return Math.hypot(px - ex * h, py - ey * h) - r; };
const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; };
const sig = (d, w) => 1 / (1 + Math.exp(d / w));
const ridge = (d, w) => Math.exp(-(d / w) * (d / w));
const banda = (p, a, b) => 1 - smooth(a, a + b, Math.abs(fr(p) - .5));
const falda = (d, l) => Math.exp(-Math.max(d, 0) / l);
const domo = (d, w, l) => sig(d, w) * (1 - .3 * Math.exp(Math.min(d, 0) / l));
const azar = (i, j) => { let s = Math.imul(i, 374761393) + Math.imul(j, 668265263) | 0; s = Math.imul(s ^ (s >>> 13), 1274126177); return ((s ^ (s >>> 16)) >>> 0) / 4294967296; };
const ruido = (x, y, px = 0) => {
  const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
  const i0 = px ? ((i % px) + px) % px : i, i1 = px ? (i0 + 1) % px : i + 1, a = azar(i0, j), b = azar(i1, j), c = azar(i0, j + 1), d = azar(i1, j + 1);
  return a + (b - a) * sx + (c - a) * sy + (a - b - c + d) * sx * sy; };
let wx = 0, wy = 0;
function warp(x, y, T, a) {
  wx = x + a * Math.sin(TAU * (T + y * .9)) + a * .6 * Math.sin(TAU * (2 * T + x * 1.7 + .3));
  wy = y + a * Math.cos(TAU * (T + x * 1.1)) + a * .5 * Math.sin(TAU * (T - y * 1.3 + .6));
}
let u = 0, v = 0, q = 1;
function tilt(x, y, cx, cy, rot, sq, pe) {
  const dx = x - cx, dy = y - cy, c = Math.cos(rot), s = Math.sin(rot), X = dx * c + dy * s, Y = dy * c - dx * s;
  q = 1 + pe * Y; const k = Math.max(.05, q); u = X / k; v = Y / (sq * k);
}
const centro = y => Math.max(smooth(.2, .5, y), smooth(-.2, -.5, y));
const golpe = T => Math.exp(-fr(T * 10) * 5);
const lente = (d, w, e = .7) => { const s = clamp(-d / w); return Math.pow(s * (2 - s), e); };
const halo = (d, l) => Math.exp(-Math.max(d, 0) / l);
const cresta = p => .24 + .76 * banda(p, .2, .24);
const ell = (X, Y, m, hl, hw) => (Math.hypot((X - m) / hl, Y / hw) - 1) * hw;
const ecos = (d, T, paso, a, b) => (1 - .78 * smooth(a, b, d)) * cresta(Math.pow(Math.max(d, 0) / paso, .8) - 3 * T) * smooth(-.02, .02, d) * (1 - smooth(b, b * 1.3, d));
let d1 = 0, d2 = 0, d3 = 0, d4 = 0, e1 = 0, e2 = 0;
const arcoU = (x, y, cx, cy, R, L) => { const ax = Math.abs(x - cx), dy = y - cy; return dy > 0 ? Math.abs(Math.hypot(ax, dy) - R) : Math.hypot(ax - R, Math.max(0, -L - dy)); };
const arcoLleno = (x, y, cx, cy, R) => y > cy ? Math.abs(x - cx) - R : Math.hypot(x - cx, y - cy) - R;
const ese = (x, y, cx, cy, r) => {
  const ax = x - cx + r, bx = x - cx - r, yy = y - cy;
  const a = ax > 0 && yy > 0 ? Math.min(Math.hypot(ax - r, yy), Math.hypot(ax, yy - r)) : Math.abs(Math.hypot(ax, yy) - r);
  const b = bx < 0 && yy < 0 ? Math.min(Math.hypot(bx + r, yy), Math.hypot(bx, yy + r)) : Math.abs(Math.hypot(bx, yy) - r);
  return Math.min(a, b); };
const aro = (d, w) => Math.abs(d + w) - w;
const red = (X, Y, p, T, v = 3) => { const a = banda((X + Y) / p + v * T, .18, .26), b = banda((X - Y) / p - v * T, .18, .26); e1 = Math.max(a, b); e2 = a * b; };
const cojin = (d, b = .02) => lente(d, b, .5);
const surco = (d, w = .0045, k = .42) => 1 - k * ridge(d, w);
let c1 = 0;
const rayado = (X, Y, p, T, v = 0, w = .004) => { const a = Math.abs(fr((X + Y) / p + v * T) - .5) * p * .707, b = Math.abs(fr((X - Y) / p - v * T) - .5) * p * .707; c1 = 1 - .4 * Math.max(ridge(a, w), ridge(b, w)); };
const franja = (d, a, b) => Math.max(a - d, d - b);
const SIG = {
  chan(x, y, T) { warp(x, y, T, .008); const ph = TAU * (1.3 * wx - T);
    e2 = wy - .94 - .05 * Math.sin(ph + 1.2); e1 = wy - .71 - .07 * Math.sin(ph); d3 = Math.abs(wy - .545 - .04 * Math.sin(ph - 1.4)) - .042;
    d1 = Math.abs(e2) - .12; d2 = Math.abs(e1) - .085; },
  haab(x, y, T) { warp(x, y, T, .008); d1 = arcoLleno(wx, wy, 0, .8, .25); d2 = box(Math.abs(wx), wy, .085, 1.0, .045, .26, .04); },
  muyal(x, y, T) { warp(x, y, T, .01); const a = .4, b = .24, cy = .82;
    d1 = ese(wx, wy, 0, .8, .1) - .04; d3 = (Math.hypot(wx / a, (wy - cy) / b) - 1) * b; d2 = 9;
    const an = Math.atan2((wy - cy) / b, wx / a), paso = TAU / 16, k = Math.round(an / paso - 2 * T);
    for (let j = k - 1; j <= k + 1; j++) { const t = (j + 2 * T) * paso; d2 = Math.min(d2, circ(wx, wy, a * Math.cos(t), cy + b * Math.sin(t), .043)); } },
  ool(x, y, T) { warp(x, y, T, .008);
    d1 = Math.min(arcoU(wx, wy, 0, .63, .15, .07), cap(Math.abs(wx), wy, .15, .56, .235, .535, 0)) - .036;
    d2 = circ(wx, wy, 0, .61, .06 * (1 + .12 * golpe(T)));
    d3 = box(Math.abs(wx), wy, .06, 1.02, .028, .2, .025);
    d4 = Math.max(wy > .63 ? Math.hypot(wx, wy - .63) - .15 : Math.abs(wx) - .15, .56 - wy) - .036; },
  tuup(x, y, T) { warp(x, y, T, .008); d1 = guijarro(wx, wy, 0, .92, .47, .25, .19, .3); d2 = box(wx, wy, -.1, .565, .25, .078, .07);
    d3 = Math.min(circ(wx, Math.abs(wy - .565), .26, .036, .028), circ(wx, wy, .35, .565, .028)); red(wx, wy, .14, T, 4); },
  pakal(x, y, T) { warp(x, y, T, .008); d1 = guijarro(wx, wy, 0, 1.0, .45, .46, .29, .35); d2 = circ(wx, wy, 0, .93, .085); d4 = circ(Math.abs(wx), wy, .45, .54, .33); d3 = Math.max(d4, d1 + .074); red(wx, wy, .1, T); }
};
const SEGUNDA = [
  { nombre: "chan", pal: "lime", gira: .85,
    f(x, y, T) { SIG.chan(x, y, T); const sc = .78 + .22 * banda(wx / .11 - 7 * T, .2, .24);
      return Math.max(sc * lente(d1, .11), sc * lente(d2, .085), .72 * lente(d3, .042), .2 * halo(Math.min(d1, d2, d3), .07)); } },
  { nombre: "haab", pal: "coral", gira: .85,
    f(x, y, T) { SIG.haab(x, y, T);
      return Math.max(.22 * smooth(.01, -.02, d1), lente(aro(d1, .038), .036), lente(d2, .045) * smooth(-.07, -.1, d1), ecos(d1, T, .1, .03, .22), .15 * halo(d1, .12)); } },
  { nombre: "muyal", pal: "lavender", gira: .85,
    f(x, y, T) { SIG.muyal(x, y, T);
      return Math.max(.2 * smooth(.02, -.03, d3), lente(d1, .04), lente(d2, .043), ecos(d3 - .06, T, .09, .02, .13), .15 * halo(d3, .14)); } },
  { nombre: "ool", pal: "coral", gira: .85,
    f(x, y, T) { SIG.ool(x, y, T);
      return Math.max(.2 * smooth(.01, -.02, d4), lente(d1, .036), lente(d2, .055), .85 * lente(d3, .028), ecos(d4, T, .1, .03, .22), .15 * halo(d4, .14)); } },
  { nombre: "tuup", pal: "lime", gira: .85,
    f(x, y, T) { SIG.tuup(x, y, T); const n = .2 + .4 * e1 + .4 * e2;
      return Math.max(lente(aro(d1, .04), .04), n * smooth(-.075, -.1, d1), lente(aro(d2, .026), .026), n * smooth(-.05, -.066, d2), lente(d3, .027), .2 * halo(Math.min(d1, d2, d3), .08)); } },
  { nombre: "pakal", pal: "lavender", gira: .85,
    f(x, y, T) { SIG.pakal(x, y, T);
      return Math.max(lente(aro(d1, .034), .034), lente(Math.max(Math.abs(d4) - .024, d1 + .034), .024), lente(d2, .08),
        ecos(d2, T, .085, .02, .34) * smooth(-.07, -.1, d1) * smooth(.01, .04, d3), .2 * halo(d1, .1)); } },
];
const G = [
  { nombre: "barras", pal: "lavender", espejo: 1,
    f(x, y, T) { warp(x, y, T, .008); let h = 0; const ph = fr(T * 3);
      for (let i = -1; i < 6; i++) { const s = i + ph, yb = .97 - s * .15, hw = Math.max(.03, .46 - s * .1), th = Math.max(.015, .074 - s * .009),
          top = (1 - .5 * smooth(1.2, 3, s)) * (1 - smooth(2.8, 3.7, s)), X = wx / hw, Y = (wy - yb) / th, r2 = X * X * X * X + Y * Y;
        h = Math.max(h, top * Math.pow(Math.max(0, 1 - r2), .85), .3 * top * Math.exp(-Math.max(Math.sqrt(r2) - 1, 0) * th / .08)); }
      return h; } },
  { nombre: "cuentas", pal: "coral", gira: .9,
    f(x, y, T) { warp(x, y, T, .01); const ax = wx - .9, ay = 2.0 - wy, an = Math.atan2(-ax, ay), paso = .15, k = Math.round(an / paso - T * 2); let d = 9;
      for (let j = k - 1; j <= k + 1; j++) { const a = (j + T * 2) * paso, r = clamp(.07 + .22 * (a - .28), .05, .2); d = smin(d, circ(wx, wy, .9 - 1.45 * Math.sin(a), 2.0 - 1.45 * Math.cos(a), r), .03); }
      return Math.max(lente(d, .09), ecos(d, T, .11, .03, .2), .15 * halo(d, .15)); } },
  { nombre: "voluta", pal: "lime",
    f(x, y, T) { warp(x, y, T, .01); tilt(wx, wy, .2, .76, .15, .62, .3);
      const r = Math.hypot(u, v), th = Math.atan2(v, u);
      const h = (1 - .78 * smooth(.08, .65, r)) * cresta(r / .15 - th / TAU - 3 * T) * smooth(0, .05, r) * (1 - smooth(.65, .85, r));
      tilt(wx, wy, -.26, -.8, 2.6, .62, .3); const r2 = Math.hypot(u, v) * 1.25, t2 = Math.atan2(v, u);
      return Math.max(h, .85 * (1 - .78 * smooth(.08, .65, r2)) * cresta(r2 / .15 + t2 / TAU - 3 * T + .4) * smooth(0, .05, r2) * (1 - smooth(.65, .85, r2))); } },
  { nombre: "aros", pal: "lavender", gira: .85,
    f(x, y, T) { warp(x, y, T, .01); tilt(wx, wy, -.3, .93, -.3, .6, .25); const d = Math.hypot(u, v) - .16;
      return Math.max(lente(d, .14), ecos(d, T, .13, .07, .66), .15 * halo(d, .25)); } },
  { nombre: "cartucho", pal: "coral", gira: .85,
    f(x, y, T) { warp(x, y, T, .01); tilt(wx, wy, .1, .93, .08, .75, .2); const d = box(u, v, 0, 0, .2, .2, .1);
      return Math.max(lente(d, .15), ecos(d, T, .12, .05, .46), .15 * halo(d, .2)); } },
  { nombre: "kin", pal: "lime", gira: .85,
    f(x, y, T) { warp(x, y, T, .01); const dx = wx + .08, dy = wy - 1.02, an = Math.atan2(dx, -dy), paso = TAU / 10, k = Math.round(an / paso - 2 * T);
      let h = lente(Math.hypot(dx, dy) - .13, .1);
      for (let j = k - 1; j <= k + 1; j++) { const a = (j + 2 * T) * paso, L = .62 + .1 * Math.cos(Math.PI * j), ca = Math.cos(a), sa = Math.sin(a);
        const d = ell(dx * sa - dy * ca, dx * ca + dy * sa, (L + .17) / 2, (L - .17) / 2, .1); h = Math.max(h, lente(d, .088), .22 * halo(d, .07)); }
      return h; } },
  { nombre: "piramide", pal: "coral", espejo: .85,
    f(x, y, T) { warp(x, y, T, .01); const d = Math.min(box(wx, wy, 0, 1.04, .5, .14, .03), box(wx, wy, 0, .84, .34, .1, .03), box(wx, wy, 0, .7, .18, .08, .03));
      return Math.max(lente(d, .09), ecos(d, T, .1, .02, .2), .15 * halo(d, .12)); } },
  { nombre: "petate", pal: "lavender", gira: .8,
    f(x, y, T) { warp(x, y, T, .02); tilt(wx, wy, 0, .95, .12, .6, .45);
      const a = banda((u + v) / .34 + 2 * T, .18, .26), b = banda((u - v) / .34 - 2 * T, .18, .26);
      return (.18 + .3 * Math.max(a, b) + .52 * a * b) * smooth(.74, 1, q); } },
  { nombre: "concha", pal: "lime", gira: .85,
    f(x, y, T) { warp(x, y, T, .01); const dx = wx - .12, dy = wy - 1.0, d = Math.hypot(dx, dy) * (1 + .07 * Math.cos(9 * Math.atan2(dx, -dy))) - .14;
      return Math.max(lente(d, .12), ecos(d, T, .12, .06, .46), .15 * halo(d, .2)); } },
  { nombre: "plumas", pal: "coral", gira: .85,
    f(x, y, T) { warp(x, y, T, .01); const dx = wx - .6, dy = wy - 1.0, an = Math.atan2(-dx, -dy), paso = .2, k = Math.round(an / paso - T); let h = 0;
      for (let j = k - 1; j <= k + 1; j++) { const base = (j + T) * paso, a = base + .025 * Math.sin(TAU * 2 * T + base * 4), L = .7 + .3 * smooth(.4, 1.1, base) + .06 * Math.sin(5 * base + 1), ca = Math.cos(a), sa = Math.sin(a);
        const d = ell(-dx * sa - dy * ca, dx * ca - dy * sa, (L + .3) / 2, (L - .3) / 2, .068); const top = (.85 + .15 * Math.sin(base * 6)) * smooth(.3, .62, base); h = Math.max(h, top * lente(d, .06), .22 * top * halo(d, .06)); }
      return h; } },
  ...SEGUNDA
];
window.GLIFOS = { G, LUT, NL, centro, golpe, fr };
})();
