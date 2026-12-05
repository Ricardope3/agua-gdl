/* glifos-mayas · gradientes. Ten background loops for the wrapped look, shaped by parts of a carved Maya glyph block
   (README.md, «Research 1»). No text, no data.

   Each pixel gets ONE HEIGHT (0 = ground … 1) and the height goes through a ramp measured from the recordings, as in
   the look's own backgrounds. Third model (5 Dec 2026), built to the numbers of the reference backgrounds
   (wrapped-animation SKILL.md, «Designing a new background»; `fondos/retrato.py`): one simple form repeated as a family
   (a stack, a fan, a nest of rings), every member climbing the whole ramp to a pale core, crests about 5 % of the
   frame's height apart, colour within the outer 20–33 % of the height, two band steps a loop.
   The second model (one plateau per lobe with wide bands: 0–6 % bright cores, bands 7–20 % of the height apart, half
   the reference's motion) and the first (even cosine stripes) are described in the README.

   Each loop is 8 s and seamless: every term of time is a whole number of turns of T (0–1). */
const FPS = 30, LOOP = 8, TAU = Math.PI * 2;
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
/* Height ramps measured by the wrapped-animation skill (plantilla.html): WAVE_RAMP (intro), ARC_A and ARC_B (list). */
const uni = s => s.split(" ").map((c, i, a) => [i / (a.length - 1), hex("#" + c)]);
const RAMPA = {
  lavender: [[0.000,"#1c1c1c"],[0.017,"#211f2b"],[0.033,"#262139"],[0.066,"#2d2557"],[0.095,"#352a70"],[0.145,"#40329d"],[0.187,"#4b3ac3"],[0.213,"#524ad3"],[0.232,"#595ad8"],[0.247,"#5f67db"],[0.281,"#6585e3"],[0.308,"#6d9de6"],[0.342,"#75bce6"],[0.358,"#75bed7"],[0.379,"#70b6c6"],[0.392,"#6eafbc"],[0.420,"#6ba3a5"],[0.474,"#649076"],[0.528,"#5b8845"],[0.590,"#517310"],[0.603,"#577919"],[0.612,"#5a7e20"],[0.638,"#608835"],[0.665,"#6d9547"],[0.758,"#8bb990"],[0.855,"#abe0dc"],[0.873,"#b5e8e7"],[0.882,"#bae8e0"],[0.929,"#ccdbb9"],[0.973,"#dacf94"],[1.000,"#e2c97d"]].map(([x, c]) => [x, hex(c)]),
  lime:  uni("1c1c1a 24281e 273b1e 2f5120 3a6b25 4b7827 616c2a 796d2c 8f662e b45d34 d05436 e84f38 cd5878 a45e8d 8f66a6 8d72e1 8487fc 899cfc 97c7f7 90dfef 62cfdf"),
  coral: uni("1c1c1c 2f2120 452628 692d2f a1383e b04244 9a5c44 815940 7b7247 688648 4f9b48 17d34a 20c863 20ae83 2d8fa1 2875eb 3182eb 4694f3 6bbbf9 9ddafc 9abbfc")
};
/* Materials, each from its photo's own colours, deepest shadow to lit face (measured: README, «Materials»). */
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

/* Distances, negative inside. On the screen x runs −0.5…0.5 and y −0.889…0.889 (widths of the frame, y down). */
const circ = (x, y, cx, cy, r) => Math.hypot(x - cx, y - cy) - r;
const box = (x, y, cx, cy, hw, hh, r) => { const qx = Math.abs(x - cx) - hw + r, qy = Math.abs(y - cy) - hh + r; return Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - r; };
const elip = (x, y, w, h) => { const k = Math.hypot(x / w, y / h); return k < 1e-6 ? -Math.min(w, h) : (k - 1) * k / Math.hypot(x / (w * w), y / (h * h)); };   // about the distance to an oval's edge
const guijarro = (x, y, cx, cy, hw, hh, r, e) => { const d = box(x, y, cx, cy, hw, hh, r); return d + (elip(x - cx, y - cy, hw, hh) - d) * e; };   // a pebble: a rounded box swollen e of the way to the oval it holds (5 Dec 2026: plain boxes read «too squared off»)
const cap = (x, y, ax, ay, bx, by, r) => { const px = x - ax, py = y - ay, ex = bx - ax, ey = by - ay, h = clamp((px * ex + py * ey) / (ex * ex + ey * ey)); return Math.hypot(px - ex * h, py - ey * h) - r; };
const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; };

/* Height profiles. sig: a plateau (1 inside, 0 outside) whose side is about 4w wide. ridge: a line at d = 0.
   banda: repeated bands along p, one per whole number: a flat top of half-width a, sides b wide, ground between.
   falda: the wide dim skirt round a shape (the ramp's first colours). */
const sig = (d, w) => 1 / (1 + Math.exp(d / w));
const ridge = (d, w) => Math.exp(-(d / w) * (d / w));
const banda = (p, a, b) => 1 - smooth(a, a + b, Math.abs(fr(p) - .5));
const falda = (d, l) => Math.exp(-Math.max(d, 0) / l);
/* domo: a plateau that keeps rising inward (0.7 at its edge, 1 deep inside), so its face is a gradient, not a flat colour. */
const domo = (d, w, l) => sig(d, w) * (1 - .3 * Math.exp(Math.min(d, 0) / l));

/* A slow wobble of the screen, so no edge stays a ruled line. */
const azar = (i, j) => { let s = Math.imul(i, 374761393) + Math.imul(j, 668265263) | 0; s = Math.imul(s ^ (s >>> 13), 1274126177); return ((s ^ (s >>> 16)) >>> 0) / 4294967296; };
const ruido = (x, y, px = 0) => {   // value noise, 0 to 1, one lattice step per unit; px: its period along x in steps
  const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
  const i0 = px ? ((i % px) + px) % px : i, i1 = px ? (i0 + 1) % px : i + 1, a = azar(i0, j), b = azar(i1, j), c = azar(i0, j + 1), d = azar(i1, j + 1);
  return a + (b - a) * sx + (c - a) * sy + (a - b - c + d) * sx * sy; };
let wx = 0, wy = 0;
function warp(x, y, T, a) {
  wx = x + a * Math.sin(TAU * (T + y * .9)) + a * .6 * Math.sin(TAU * (2 * T + x * 1.7 + .3));
  wy = y + a * Math.cos(TAU * (T + x * 1.1)) + a * .5 * Math.sin(TAU * (T - y * 1.3 + .6));
}
/* The screen point on a plane seen at a slant: (cx, cy) is the plane's origin on the screen, rot turns it, sq squashes
   it (0.4 = seen low), pe makes it recede upward (its horizon is 1/pe above the origin). Sets u, v (the plane's own
   coordinates) and q (1 at the origin, towards 0 at the horizon: use it to fade what is far). */
let u = 0, v = 0, q = 1;
function tilt(x, y, cx, cy, rot, sq, pe) {
  const dx = x - cx, dy = y - cy, c = Math.cos(rot), s = Math.sin(rot), X = dx * c + dy * s, Y = dy * c - dx * s;
  q = 1 + pe * Y; const k = Math.max(.05, q); u = X / k; v = Y / (sq * k);
}
/* The middle of the frame belongs to the slide's text: full height in the outer 22 % of the frame's height, ground
   from 39 % to 61 % (the reference's lobes reach 18–33 % in from the edge: retrato.py, «llega»). */
const centro = y => Math.max(smooth(.2, .5, y), smooth(-.2, -.5, y));
/* The beat: the reference's waves rise about 5.5 % every 0.75 s, up at once and gone in about 0.27 s. Ten a loop. */
const golpe = T => Math.exp(-fr(T * 10) * 5);

/* lente: a member of a family seen as a lens: 0 at its edge (d = 0), 1 at depth w, steep at the rim, so the ramp's low
   colours are thin rims and the pale core is broad. halo: the dim skirt round it. cresta: travelling crests, one per
   whole number of p, ground between them. ell: an ellipse along X (centre m, half-length hl, half-width hw). */
const lente = (d, w, e = .7) => { const s = clamp(-d / w); return Math.pow(s * (2 - s), e); };   // e over 1: a slower climb, more of the ramp's middle on the face
const halo = (d, l) => Math.exp(-Math.max(d, 0) / l);
const cresta = p => .24 + .76 * banda(p, .2, .24);   // the trough stays in the ramp's first colours: bands touch, a thin rim between them
const ell = (X, Y, m, hl, hw) => (Math.hypot((X - m) / hl, Y / hw) - 1) * hw;
/* ecos: crests leaving a form whose distance is d, `paso` apart, three steps a loop (one every 2.7 s; the reference's petals repeat every 2.8 s), fading from full height at d = a to
   a fifth at d = b and gone a little further. The power makes each band broader than the one before it: even bands
   read as a ruled pattern, the reference's never are. */
const ecos = (d, T, paso, a, b) => (1 - .78 * smooth(a, b, d)) * cresta(Math.pow(Math.max(d, 0) / paso, .8) - 3 * T) * smooth(-.02, .02, d) * (1 - smooth(b, b * 1.3, d));

/* ---- The second set (5 Dec 2026): six signs Ricardo sent as drawings, CHAN «snake», HAAB' «year», MUYAL «cloud»,
   OOL «heart», tu-pa «earspool» and PAKAL «shield» (README, «Research 3»), each as a background twice: in the look's
   own glow, and «carved» (name ending in -relieve): the same forms as a height lit from the upper left, with the
   shadow each raised part throws (`relieve`). A sign's geometry is one function (SIG) that leaves its distances in
   d1…d4 and e1, e2; its two profiles read them. */
let d1 = 0, d2 = 0, d3 = 0, d4 = 0, e1 = 0, e2 = 0;
const arcoU = (x, y, cx, cy, R, L) => { const ax = Math.abs(x - cx), dy = y - cy; return dy > 0 ? Math.abs(Math.hypot(ax, dy) - R) : Math.hypot(ax - R, Math.max(0, -L - dy)); };   // the line of a U open towards −y: half a circle below (cx, cy), sides L long
const arcoLleno = (x, y, cx, cy, R) => y > cy ? Math.abs(x - cx) - R : Math.hypot(x - cx, y - cy) - R;   // an arch standing on the bottom edge, filled
const ese = (x, y, cx, cy, r) => {   // the line of an S lying down: two three-quarter circles that meet at (cx, cy)
  const ax = x - cx + r, bx = x - cx - r, yy = y - cy;
  const a = ax > 0 && yy > 0 ? Math.min(Math.hypot(ax - r, yy), Math.hypot(ax, yy - r)) : Math.abs(Math.hypot(ax, yy) - r);
  const b = bx < 0 && yy < 0 ? Math.min(Math.hypot(bx + r, yy), Math.hypot(bx, yy + r)) : Math.abs(Math.hypot(bx, yy) - r);
  return Math.min(a, b); };
const aro = (d, w) => Math.abs(d + w) - w;                    // the band 2w wide just inside a shape's edge, as a shape
const red = (X, Y, p, T, v = 3) => { const a = banda((X + Y) / p + v * T, .18, .26), b = banda((X - Y) / p - v * T, .18, .26); e1 = Math.max(a, b); e2 = a * b; };   // a net: e1 on a cord, e2 where two cross
const cojin = (d, b = .02) => lente(d, b, .5);                // carved: a flat face with a rounded shoulder b wide
const surco = (d, w = .0045, k = .42) => 1 - k * ridge(d, w);   // carved: a line cut into a face along d = 0
let c1 = 0;
const rayado = (X, Y, p, T, v = 0, w = .004) => { const a = Math.abs(fr((X + Y) / p + v * T) - .5) * p * .707, b = Math.abs(fr((X - Y) / p - v * T) - .5) * p * .707; c1 = 1 - .4 * Math.max(ridge(a, w), ridge(b, w)); };   // carved: cross-hatching cut as thin lines; c1 multiplies the face
const franja = (d, a, b) => Math.max(a - d, d - b);           // carved: the band between two distances from a shape, as a shape (an outline standing off it)
const SIG = {
  chan(x, y, T) { warp(x, y, T, .008); const ph = TAU * (1.3 * wx - T);     // three coils of a body, the wave running along them
    e2 = wy - .94 - .05 * Math.sin(ph + 1.2); e1 = wy - .71 - .07 * Math.sin(ph); d3 = Math.abs(wy - .545 - .04 * Math.sin(ph - 1.4)) - .042;
    d1 = Math.abs(e2) - .12; d2 = Math.abs(e1) - .085; },
  haab(x, y, T) { warp(x, y, T, .008); d1 = arcoLleno(wx, wy, 0, .8, .25); d2 = box(Math.abs(wx), wy, .085, 1.0, .045, .26, .04); },   // the second ceiling and the two bands under it
  muyal(x, y, T) { warp(x, y, T, .01); const a = .4, b = .24, cy = .82;      // the S, the oval, and the dots going round it
    d1 = ese(wx, wy, 0, .8, .1) - .04; d3 = (Math.hypot(wx / a, (wy - cy) / b) - 1) * b; d2 = 9;
    const an = Math.atan2((wy - cy) / b, wx / a), paso = TAU / 16, k = Math.round(an / paso - 2 * T);
    for (let j = k - 1; j <= k + 1; j++) { const t = (j + 2 * T) * paso; d2 = Math.min(d2, circ(wx, wy, a * Math.cos(t), cy + b * Math.sin(t), .043)); } },
  ool(x, y, T) { warp(x, y, T, .008);
    d1 = Math.min(arcoU(wx, wy, 0, .63, .15, .07), cap(Math.abs(wx), wy, .15, .56, .235, .535, 0)) - .036;   // the lipped u
    d2 = circ(wx, wy, 0, .61, .06 * (1 + .12 * golpe(T)));                                                    // the dot in its cup, beating
    d3 = box(Math.abs(wx), wy, .06, 1.02, .028, .2, .025);                                                    // the two struts under it
    d4 = Math.max(wy > .63 ? Math.hypot(wx, wy - .63) - .15 : Math.abs(wx) - .15, .56 - wy) - .036; },        // the u filled in: what the echoes leave
  tuup(x, y, T) { warp(x, y, T, .008); d1 = guijarro(wx, wy, 0, .92, .47, .25, .19, .3); d2 = box(wx, wy, -.1, .565, .25, .078, .07);   // two framed nets, the small one above
    d3 = Math.min(circ(wx, Math.abs(wy - .565), .26, .036, .028), circ(wx, wy, .35, .565, .028)); red(wx, wy, .14, T, 4); },      // and tu's three dots beside it
  pakal(x, y, T) { warp(x, y, T, .008); d1 = guijarro(wx, wy, 0, 1.0, .45, .46, .29, .35); d2 = circ(wx, wy, 0, .93, .085); d4 = circ(Math.abs(wx), wy, .45, .54, .33); d3 = Math.max(d4, d1 + .074); red(wx, wy, .1, T); }   // outline, inner circle, a quarter circle in each corner cut by the outline (d4 its arc, d3 its field; whole discs there were a pair of eyes), hatching between
};
const SEGUNDA = [
  { nombre: "chan", pal: "lime", gira: .85,                 // the snake: three coils crossing the frame, belly scutes running along them
    f(x, y, T) { SIG.chan(x, y, T); const sc = .78 + .22 * banda(wx / .11 - 7 * T, .2, .24);
      return Math.max(sc * lente(d1, .11), sc * lente(d2, .085), .72 * lente(d3, .042), .2 * halo(Math.min(d1, d2, d3), .07)); } },
  { nombre: "haab", pal: "coral", gira: .85,                // the year sign: an arch on the edge with two bands under it, its outline leaving it
    f(x, y, T) { SIG.haab(x, y, T);
      return Math.max(.22 * smooth(.01, -.02, d1), lente(aro(d1, .038), .036), lente(d2, .045) * smooth(-.07, -.1, d1), ecos(d1, T, .1, .03, .22), .15 * halo(d1, .12)); } },
  { nombre: "muyal", pal: "lavender", gira: .85,            // the cloud: an S lying in an oval of dots that go round it
    f(x, y, T) { SIG.muyal(x, y, T);
      return Math.max(.2 * smooth(.02, -.03, d3), lente(d1, .04), lente(d2, .043), ecos(d3 - .06, T, .09, .02, .13), .15 * halo(d3, .14)); } },
  { nombre: "ool", pal: "coral", gira: .85,                 // the heart: a dot in its cup on two struts, and the cup's outline leaving it
    f(x, y, T) { SIG.ool(x, y, T);
      return Math.max(.2 * smooth(.01, -.02, d4), lente(d1, .036), lente(d2, .055), .85 * lente(d3, .028), ecos(d4, T, .1, .03, .22), .15 * halo(d4, .14)); } },
  { nombre: "tuup", pal: "lime", gira: .85,                 // the earspool: two frames, a net sliding inside each, three dots
    f(x, y, T) { SIG.tuup(x, y, T); const n = .2 + .4 * e1 + .4 * e2;
      return Math.max(lente(aro(d1, .04), .04), n * smooth(-.075, -.1, d1), lente(aro(d2, .026), .026), n * smooth(-.05, -.066, d2), lente(d3, .027), .2 * halo(Math.min(d1, d2, d3), .08)); } },
  { nombre: "pakal", pal: "lavender", gira: .85,            // the shield: outline, a quarter circle in each corner, the inner circle and the rings leaving it (the hatching is in the carved one)
    f(x, y, T) { SIG.pakal(x, y, T);
      return Math.max(lente(aro(d1, .034), .034), lente(Math.max(Math.abs(d4) - .024, d1 + .034), .024), lente(d2, .08),   // the corner arcs as bands that run into the outline (their fields filled were almond eyes)
        ecos(d2, T, .085, .02, .34) * smooth(-.07, -.1, d1) * smooth(.01, .04, d3), .2 * halo(d1, .1)); } },

  /* Carved, after the plaster panel Ricardo sent (README, «The second set»): a sign is a broad flat slab (.7) with a
     softly rounded edge, standing on the ground; its parts are a second level (1) or lines cut into the face; a line
     parallel to the edge runs round every slab. Nothing ripples. What moves is what moves in the sign itself
     (scutes, dots, hatching, the heart's beat), the lamp and the colour. */
  { nombre: "chan-relieve", hondo: 26, pal: "lime", gira: .9, rel: 1, lav: 1,
    f(x, y, T) { SIG.chan(x, y, T); const sc = 1 - .4 * ridge((fr(wx / .11 - 7 * T) - .5) * .11, .004);
      return Math.max(.85 * cojin(d1) * surco(e2) * (e2 > 0 ? sc : 1) * surco(d1 + .028), cojin(d2) * surco(e1) * (e1 > 0 ? sc : 1) * surco(d2 + .022), .7 * cojin(d3) * surco(d3 + .042)); } },
  { nombre: "haab-relieve", hondo: 26, pal: "coral", gira: .9, rel: 1,
    f(x, y, T) { SIG.haab(x, y, T); rayado(wx, wy, .045, T); const lado = guijarro(Math.abs(wx), wy, .66, .9, .3, .36, .2, .4);   // a neighbour's slab at each side, cut by the frame
      return Math.max(.7 * cojin(d1) * surco(d1 + .04) * surco(d1 + .052), cojin(Math.abs(Math.abs(wx) - .085) - .045, .01) * c1 * smooth(-.07, -.08, d1), .7 * cojin(lado) * surco(lado + .035)); } },   // the bands hang from the second ceiling (short bars floating in the arch were a pair of eyes)
  { nombre: "muyal-relieve", hondo: 26, pal: "lavender", gira: .9, rel: 1,
    f(x, y, T) { SIG.muyal(x, y, T); const o = d3 - .065;
      return Math.max(.7 * cojin(o) * surco(o + .028), cojin(d1, .01) * surco(d1 + .04), cojin(d2, .012)); } },
  { nombre: "ool-relieve", hondo: 26, pal: "coral", gira: .9, rel: 1,
    f(x, y, T) { SIG.ool(x, y, T); const m = guijarro(wx, wy, 0, .78, .3, .3, .19, .4), lado = guijarro(Math.abs(wx), wy, .7, .86, .3, .34, .2, .4);   // the sign's own block and a neighbour's at each side
      return Math.max(.7 * cojin(m) * surco(m + .032), cojin(d1, .01) * surco(d1 + .036), cojin(d2, .014), cojin(d3, .009), .7 * cojin(lado) * surco(lado + .035)); } },
  { nombre: "tuup-relieve", hondo: 26, pal: "lime", gira: .9, rel: 1, lav: 1,
    f(x, y, T) { SIG.tuup(x, y, T); rayado(wx, wy, .07, T, 3); const pan = Math.min(d1 + .085, d2 + .05) < 0 ? c1 : 1;   // each frame's inner panel sunk a little and hatched
      return Math.max(.7 * cojin(d1) * surco(d1 + .03), .5 * cojin(d1 + .075, .01) * pan + .001, .7 * cojin(d2) * surco(d2 + .02) * (1 - .28 * smooth(-.04, -.05, d2)) * pan, cojin(d3, .011)) * (d1 < -.075 ? .5 / .7 * pan + (1 - pan) * 0 : 1); } },
  { nombre: "pakal-relieve", hondo: 26, pal: "lavender", gira: .9, rel: 1,
    f(x, y, T) { SIG.pakal(x, y, T); rayado(wx, wy, .06, T, 1); const campo = smooth(.085, .092, d2) * smooth(-.07, -.077, d1) * smooth(.022, .029, d3);
      return Math.max(.7 * cojin(d1) * surco(d1 + .03) * surco(d1 + .062) * (1 - campo * (1 - c1)) * surco(d3 - .012), cojin(d2 - .06, .012) * surco(d2 - .03) * surco(d2 + .03)); } }
];

/* Each loop returns the height at a screen point. These are BACKGROUNDS, as the look's petals and arcs are: one family
   of simple forms at the bottom of the frame and one at the top, cut by the edge, the middle left to the ground for
   whatever is set on the slide (renderAt also fades every loop to ground across the middle: `centro`).
   espejo: draw the same form upside down in the top half at that strength, half a loop out of step; gira: turn it
   half a turn instead (left and right swap too). */
const G = [
  { nombre: "barras", pal: "lavender", espejo: 1,           // the numeral's bars, stacked and shrinking towards the middle
    f(x, y, T) { warp(x, y, T, .008); let h = 0; const ph = fr(T * 3);
      for (let i = -1; i < 6; i++) { const s = i + ph, yb = .97 - s * .15, hw = Math.max(.03, .46 - s * .1), th = Math.max(.015, .074 - s * .009),
          top = (1 - .5 * smooth(1.2, 3, s)) * (1 - smooth(2.8, 3.7, s)), X = wx / hw, Y = (wy - yb) / th, r2 = X * X * X * X + Y * Y;   // a bar with blunt ends, domed: the whole ramp from rim to core
        h = Math.max(h, top * Math.pow(Math.max(0, 1 - r2), .85), .3 * top * Math.exp(-Math.max(Math.sqrt(r2) - 1, 0) * th / .08)); }
      return h; } },
  { nombre: "cuentas", pal: "coral", gira: .9,              // the numeral's dots as a string of beads sweeping up to the right, its outline leaving it
    f(x, y, T) { warp(x, y, T, .01); const ax = wx - .9, ay = 2.0 - wy, an = Math.atan2(-ax, ay), paso = .15, k = Math.round(an / paso - T * 2); let d = 9;
      for (let j = k - 1; j <= k + 1; j++) { const a = (j + T * 2) * paso, r = clamp(.07 + .22 * (a - .28), .05, .2); d = smin(d, circ(wx, wy, .9 - 1.45 * Math.sin(a), 2.0 - 1.45 * Math.cos(a), r), .03); }
      return Math.max(lente(d, .09), ecos(d, T, .11, .03, .2), .15 * halo(d, .15)); } },
  { nombre: "voluta", pal: "lime",                          // the curl hook: one spiral arm unwinding, cut by the corner; a smaller curl against it above
    f(x, y, T) { warp(x, y, T, .01); tilt(wx, wy, .2, .76, .15, .62, .3);
      const r = Math.hypot(u, v), th = Math.atan2(v, u);
      const h = (1 - .78 * smooth(.08, .65, r)) * cresta(r / .15 - th / TAU - 3 * T) * smooth(0, .05, r) * (1 - smooth(.65, .85, r));
      tilt(wx, wy, -.26, -.8, 2.6, .62, .3); const r2 = Math.hypot(u, v) * 1.25, t2 = Math.atan2(v, u);
      return Math.max(h, .85 * (1 - .78 * smooth(.08, .65, r2)) * cresta(r2 / .15 + t2 / TAU - 3 * T + .4) * smooth(0, .05, r2) * (1 - smooth(.65, .85, r2))); } },
  { nombre: "aros", pal: "lavender", gira: .85,             // the ring-dot (an ear flare): a dot in the corner and the rings leaving it, seen at a slant
    f(x, y, T) { warp(x, y, T, .01); tilt(wx, wy, -.3, .93, -.3, .6, .25); const d = Math.hypot(u, v) - .16;
      return Math.max(lente(d, .14), ecos(d, T, .13, .07, .66), .15 * halo(d, .25)); } },
  { nombre: "cartucho", pal: "coral", gira: .85,            // the block's rounded square, and its outline again and again
    f(x, y, T) { warp(x, y, T, .01); tilt(wx, wy, .1, .93, .08, .75, .2); const d = box(u, v, 0, 0, .2, .2, .1);
      return Math.max(lente(d, .15), ecos(d, T, .12, .05, .46), .15 * halo(d, .2)); } },
  { nombre: "kin", pal: "lime", gira: .85,                  // the four-petalled day sign grown into a wheel of petals, long and short, turning
    f(x, y, T) { warp(x, y, T, .01); const dx = wx + .08, dy = wy - 1.02, an = Math.atan2(dx, -dy), paso = TAU / 10, k = Math.round(an / paso - 2 * T);
      let h = lente(Math.hypot(dx, dy) - .13, .1);
      for (let j = k - 1; j <= k + 1; j++) { const a = (j + 2 * T) * paso, L = .62 + .1 * Math.cos(Math.PI * j), ca = Math.cos(a), sa = Math.sin(a);
        const d = ell(dx * sa - dy * ca, dx * ca + dy * sa, (L + .17) / 2, (L - .17) / 2, .1); h = Math.max(h, lente(d, .088), .22 * halo(d, .07)); }
      return h; } },
  { nombre: "piramide", pal: "coral", espejo: .85,          // a stepped platform rising from the edge, its outline leaving it step by step
    f(x, y, T) { warp(x, y, T, .01); const d = Math.min(box(wx, wy, 0, 1.04, .5, .14, .03), box(wx, wy, 0, .84, .34, .1, .03), box(wx, wy, 0, .7, .18, .08, .03));
      return Math.max(lente(d, .09), ecos(d, T, .1, .02, .2), .15 * halo(d, .12)); } },
  { nombre: "petate", pal: "lavender", gira: .8,            // the mat sign: cords crossing on a floor, brightest where they cross
    f(x, y, T) { warp(x, y, T, .02); tilt(wx, wy, 0, .95, .12, .6, .45);
      const a = banda((u + v) / .34 + 2 * T, .18, .26), b = banda((u - v) / .34 - 2 * T, .18, .26);
      return (.18 + .3 * Math.max(a, b) + .52 * a * b) * smooth(.74, 1, q); } },
  { nombre: "concha", pal: "lime", gira: .85,               // the shell: a hinge on the edge and scalloped growth lines leaving it
    f(x, y, T) { warp(x, y, T, .01); const dx = wx - .12, dy = wy - 1.0, d = Math.hypot(dx, dy) * (1 + .07 * Math.cos(9 * Math.atan2(dx, -dy))) - .14;
      return Math.max(lente(d, .12), ecos(d, T, .12, .06, .46), .15 * halo(d, .2)); } },
  { nombre: "plumas", pal: "coral", gira: .85,              // a headdress: a fan of feathers from beyond the corner, swaying as it turns
    f(x, y, T) { warp(x, y, T, .01); const dx = wx - .6, dy = wy - 1.0, an = Math.atan2(-dx, -dy), paso = .2, k = Math.round(an / paso - T); let h = 0;
      for (let j = k - 1; j <= k + 1; j++) { const base = (j + T) * paso, a = base + .025 * Math.sin(TAU * 2 * T + base * 4), L = .7 + .3 * smooth(.4, 1.1, base) + .06 * Math.sin(5 * base + 1), ca = Math.cos(a), sa = Math.sin(a);
        const d = ell(-dx * sa - dy * ca, dx * ca - dy * sa, (L + .3) / 2, (L - .3) / 2, .068); const top = (.85 + .15 * Math.sin(base * 6)) * smooth(.3, .62, base); h = Math.max(h, top * lente(d, .06), .22 * top * halo(d, .06)); }
      return h; } },
  ...SEGUNDA
];

/* One canvas holds the frame: the field (344 × 600 cells of 3.5 px, so it runs 62 px past the sides and 90 px past the
   top and bottom and the blur has something to read at the borders), blurred a little; the same field again, blurred
   wide and added as light (the glow round the bright bands); and, only in the ?play preview, the static grain at 10 %
   in overlay. A shot frame carries no grain: with the grain on the page every Page.captureScreenshot of this page hung
   (4 Dec 2026). herramientas/gradientes.py writes the same grain from rnd(42) and ffmpeg lays it over. */
let GRANO = false;
const CEL = 3.5, WC = 344, HC = 600, OX = (WC * CEL - 1080) / 2, OY = (HC * CEL - 1920) / 2;
const cv = document.getElementById("cv"), cx = cv.getContext("2d");
const bg = Object.assign(document.createElement("canvas"), { width: WC, height: HC }), ctx = bg.getContext("2d"), img = ctx.createImageData(WC, HC);
const grain = Object.assign(document.createElement("canvas"), { width: 1080, height: 1920 });
/* Out of focus towards the frame's top and bottom edges, as the reference's nearest bands are: the field again, blurred
   wide, shown only in the outer 15 % of the height. Half size, drawn at twice the scale. */
const lejos = Object.assign(document.createElement("canvas"), { width: 540, height: 960 }), lx = lejos.getContext("2d"), velo = lx.createLinearGradient(0, 0, 0, 960);
[[0, .9], [.15, 0], [.85, 0], [1, .9]].forEach(([p, a]) => velo.addColorStop(p, `rgba(0,0,0,${a})`));
(function () { const x = grain.getContext("2d"), im = x.createImageData(1080, 1920), r = rnd(42);
  for (let i = 0; i < im.data.length; i += 4) { const v = 255 * r(); im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } x.putImageData(im, 0, 0); })();

/* Carved loops (rel): the loop's height is a relief, HONDO cells tall at 1 (or the loop's own hondo), on its own finer field (580 × 1000 cells of
   2 px: at 3.5 px a carved edge shows its steps). Its colour is not its height: a slow, shallow wash of the ramp gives
   the whole lobe nearly one colour, ground and faces alike, as the plaster panel is one material; the ground between
   slabs is that colour at FONDO of its brightness. With mat (yeso, piedra) the colour is the material's own: the
   light alone picks the place on the material's ramp, shadow to lit face, and the ground is as light as the faces.
   The depth is all light: a lamp at the upper left, 53° above the surface, swinging ±29° once a loop. Each cell is
   lit by how its slope faces the lamp, darkened where a taller cell stands between it and the lamp (a thin shadow, as
   high light on low relief throws) and where it lies lower than its surroundings (channels, cut lines), and lifted
   where it faces the lamp more than flat does. The lobe fades to the ground by brightness, not along the ramp.
   piedra also wears the relief (each height half its neighbourhood's mean), pits it and grows moss in the low places. */
const CR = 2, WR = 580, HR = 1000, RX = (WR * CR - 1080) / 2, RY = (HR * CR - 1920) / 2, FONDO = .5, HONDO = 15, RV = 6, MUSGO = [86, 88, 40];
const HF = new Float32Array(WR * HR), CF = new Float32Array(WR * HR), CC = new Float32Array(WR * HR), HB = new Float32Array(WR * HR), HT = new Float32Array(WR * HR);
const bgR = Object.assign(document.createElement("canvas"), { width: WR, height: HR }), ctxR = bgR.getContext("2d"), imgR = ctxR.createImageData(WR, HR);
function media() {   // HB: the mean height round each cell (rows, then columns)
  for (let j = 0; j < HR; j++) { let a = 0; const o = j * WR;
    for (let i = -RV; i < WR + RV; i++) { if (i + RV < WR) a += HF[o + i + RV]; if (i - RV - 1 >= 0) a -= HF[o + i - RV - 1]; if (i >= 0 && i < WR) HT[o + i] = a / (2 * RV + 1); } }
  for (let i = 0; i < WR; i++) { let a = 0;
    for (let j = -RV; j < HR + RV; j++) { if (j + RV < HR) a += HT[(j + RV) * WR + i]; if (j - RV - 1 >= 0) a -= HT[(j - RV - 1) * WR + i]; if (j >= 0 && j < HR) HB[j * WR + i] = a / (2 * RV + 1); } }
}
/* LATR: how much of the beat a carved face takes. A glow loop's beat lifts each height, so a band's rim moves; a carved
   face is one colour, so the whole beat turned the whole face's hue in one frame (5 Dec 2026: 46-75 % of the lobe changed
   by over 20 levels, a step of 13-21 against the glow loops' 4-7). */
const LATR = .35;
function relieve(g, T, L, lat) {
  const D = imgR.data, gi = g.gira || 0, T2 = fr(T + .5), lav = g.lav || 2, mat = g.mat, pie = mat === "piedra", HO = g.hondo || HONDO, lr = 1 + LATR * (lat - 1);   // lav: how many times a loop the colour wash passes
  for (let j = 0, k = 0; j < HR; j++) for (let i = 0; i < WR; i++, k++) {
    const x = ((i + .5) * CR - RX) / 1080 - .5, y = ((j + .5) * CR - RY - 960) / 1080, c = centro(y);
    CC[k] = c; if (!c) { HF[k] = 0; continue; }
    let h = g.f(x, y, T); if (gi) h = Math.max(h, gi * g.f(-x, -y, T2));
    HF[k] = h; CF[k] = .78 + .16 * Math.sin(TAU * (.6 * Math.abs(y) - .25 * x + lav * T));
  }
  media();
  if (pie) { for (let j = 0, k = 0; j < HR; j++) for (let i = 0; i < WR; i++, k++) if (CC[k]) HF[k] = .6 * HF[k] + .4 * HB[k] - .07 * smooth(.7, .8, ruido(i * .38, j * .38)) - .05 * ruido(i * .035, j * .035); media(); }
  const az = Math.atan2(-.6, -.5) + .5 * Math.sin(TAU * T), ux = Math.cos(az), uy = Math.sin(az), px = .6 * ux, py = .6 * uy, pz = .8, tanE = pz / .6, fo = mat ? .86 : FONDO;
  for (let j = 0, k = 0; j < HR; j++) for (let i = 0; i < WR; i++, k++) {
    const o = k * 4, cc = CC[k]; D[o + 3] = 255; if (!cc) { D[o] = D[o + 1] = D[o + 2] = 28; continue; }
    const h = HF[k], gx = (HF[i < WR - 1 ? k + 1 : k] - HF[i > 0 ? k - 1 : k]) * .5 * HO, gy = (HF[j < HR - 1 ? k + WR : k] - HF[j > 0 ? k - WR : k]) * .5 * HO;
    const s = Math.max(0, (-gx * px - gy * py + pz) / (pz * Math.sqrt(gx * gx + gy * gy + 1)));
    let so = 0; for (let n = 1; n <= 22; n++) { const ii = Math.round(i + ux * n), jj = Math.round(j + uy * n); if (ii < 0 || jj < 0 || ii >= WR || jj >= HR) break; so = Math.max(so, (HF[jj * WR + ii] - h) * HO - n * tanE); }
    const bajo = clamp((HB[k] - h) * 3.5);
    so = (1 - .6 * smooth(0, 1.5, so)) * (1 - .45 * bajo);
    const m = (.34 + .66 * Math.min(s, 1)) * so * (fo + (1 - fo) * smooth(0, .5, h)), hi = clamp(s - 1, 0, .3) * so;
    if (mat) {
      const mo = pie ? .9 + .2 * ruido(i * .02, j * .02) : 1, a = Math.min(NL - 1, Math.max(0, (.08 + .8 * Math.pow(m, pie ? 1.35 : .88) * mo + .5 * hi) * (NL - 1) | 0)) * 3;   // the exponents bring each material's shades to its photo's shares (README)
      const mu = pie ? .55 * bajo * smooth(.35, .6, ruido(i * .012 + 7, j * .012)) + .25 * smooth(.55, .8, ruido(i * .008, j * .008 + 3)) : 0;
      for (let c = 0; c < 3; c++) { const v = L[a + c]; D[o + c] = 28 + (v + (MUSGO[c] * m - v) * mu - 28) * cc; }
    } else {
      const a = Math.min(NL - 1, Math.max(0, CF[k] * lr * (NL - 1) | 0)) * 3;
      for (let c = 0; c < 3; c++) { const v = L[a + c] * m; D[o + c] = 28 + (v + (255 - v) * .9 * hi - 28) * cc; }
    }
  }
  ctxR.putImageData(imgR, 0, 0);
}

window.renderAt = t => {
  const n = Math.min(G.length - 1, Math.floor(t / LOOP + 1e-6)), T = (t - n * LOOP) / LOOP, g = G[n], L = LUT[g.mat || g.pal], fino = g.rel || g.pinta, D = img.data, lat = 1 + .055 * golpe(T), esp = g.espejo || 0, gi = g.gira || 0;
  if (g.pinta) pintar(g, T); else if (g.rel) relieve(g, T, L, lat); else {
    for (let j = 0; j < HC; j++) for (let i = 0; i < WC; i++) {
      const x = ((i + .5) * CEL - OX) / 1080 - .5, y = ((j + .5) * CEL - OY - 960) / 1080;
      let h = g.f(x, y, T); if (esp) h = Math.max(h, esp * g.f(x, -y, fr(T + .5))); if (gi) h = Math.max(h, gi * g.f(-x, -y, fr(T + .5)));
      h *= centro(y);
      const a = Math.min(NL - 1, Math.max(0, h * lat * (NL - 1) | 0)) * 3, k = (j * WC + i) * 4;
      D[k] = L[a]; D[k + 1] = L[a + 1]; D[k + 2] = L[a + 2]; D[k + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
  }
  const src = fino ? bgR : bg, sx = fino ? -RX : -OX, sy = fino ? -RY : -OY, sw = fino ? WR * CR : WC * CEL, sh = fino ? HR * CR : HC * CEL;
  cx.globalCompositeOperation = "source-over"; cx.globalAlpha = 1; cx.fillStyle = "#1c1c1c"; cx.fillRect(0, 0, 1080, 1920);
  cx.filter = fino ? "blur(1px)" : "blur(8px)"; cx.drawImage(src, sx, sy, sw, sh);
  if (!fino) {   // carved and painted loops stay in focus to the edge
    lx.globalCompositeOperation = "source-over"; lx.filter = "blur(14px)"; lx.drawImage(bg, -OX / 2, -OY / 2, WC * CEL / 2, HC * CEL / 2); lx.filter = "none";
    lx.globalCompositeOperation = "destination-in"; lx.fillStyle = velo; lx.fillRect(0, 0, 540, 960);
    cx.filter = "none"; cx.drawImage(lejos, 0, 0, 1080, 1920);
  }
  cx.globalCompositeOperation = "lighter"; cx.globalAlpha = g.pinta || g.mat ? .05 : g.rel ? .08 : .22; cx.filter = "blur(46px)"; cx.drawImage(src, sx, sy, sw, sh);
  cx.filter = "none"; cx.globalAlpha = 1; cx.globalCompositeOperation = "source-over";
  if (GRANO) { cx.globalCompositeOperation = "overlay"; cx.globalAlpha = .10; cx.drawImage(grain, 0, 0); cx.globalAlpha = 1; cx.globalCompositeOperation = "source-over"; }
};
