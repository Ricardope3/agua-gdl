/* glifos-mayas · the walls and pots Ricardo sent on 5 Dec 2026, as backgrounds (README, «Materials»). Loaded after
   gradientes.js: adds loops to G. Two families share one maker of glyph blocks (diseno, bloque):
   estela-*: a wall of blocks carved in relief (gradientes.js, relieve), in the look's ramp, in plaster and in stone;
   vaso-*, cuenco-*: a pot's wall, turning, painted with a brush (pintar, below). */

/* Blocks, second model (5 Dec 2026; README, «Rounder»). The first were six signs in equal rounded squares, each with
   a straight-sided affix. Ricardo, on seeing them: «too squared off». A block in his photos is a cluster of pebbles:
   a main sign whose corners are rounded over 60-70 % of half its short side and whose sides bow out (his drawings,
   read with herramientas/redondez.py; the old squares read 0.45-0.51), affixes that are beads, pills and small pebbles,
   every part with its own outline, no two blocks alike and nothing ruled.
   diseno(seed, est) throws a block's parts once from a seeded dice and keeps them. bloque(a, b, …) reads the block at
   block coordinates (a across, b down; the block within about ±1.06 by ±0.8) after turning and bending the plane a
   little (the hand), and leaves: mc, the signed distance to the nearest part's edge (negative inside); ml, the
   distance to the nearest line drawn inside a part; mf, the signed distance to the nearest filled spot; mh, the
   distance to the nearest hatching line; mt, the signed distance to the edge of the hatched panel; md, the signed
   distance to the edge of the main sign the point is in; mp, the nearest part. DOBLE: a painter's second line just
   inside a main sign's outline, and a frame round a hatched panel. ANCHO: half the width of a rim band's block.
   Marks are kept away from anything that reads as a letter, a digit or an icon (first pass, 5 Dec: two tall ovals
   read «00», three strokes «III», a curl over a dot «?»; second pass: a dot over a crescent was a smiley, two dots
   and a wave in an oval a face, two mirrored dashes a frown, an S stood upright the letter, a short curl «6»; third
   pass: a crescent beside a dot was a moon and star or an eye, a cup the letter «U», a wave between two dots «÷»,
   an eye and an ear curl over two bars a face seen from the front). What cured it: a lone stroke in an empty room
   reads as a character, so a stroke now runs to the room's wall (a pocket, a lobe, a wave from side to side:
   Math.max(line, d + rim) cuts it there) or the room is split into cells (19, 20), as the real blocks are.
   Fourth pass: two rings round a dot side by side were a pair of eyes and two crescents under a sign its feet, so
   never twins. Fifth: a lobe from the wall with a dot in it was an eye, so a lobe is hatched and holds nothing; five
   dots stretched to a tall room read «÷», so they keep close. The sixth saw nothing more on small stills. Seventh, on
   the sheet of each photo beside its still at full size: the bowl read «08» and «8», then a face, an eye under its
   lashes, «%» and a yin-yang (est 2 and marks 13, 16, 17 say what cured each), and the dark vase a bold «@J» (mark
   5). Small marks loose in a big sign read as punctuation; a mark passed at a small size is looked at again at the
   size a new place uses it.
   FINO: a brush draws the block (a curl has room for two turns, a head for all its lines), not a chisel.
   ORLA: how far inside a main sign's edge its frame reaches (a wall's cut ring, a red block's broad band); a stroke
   that runs to the wall stops there (orla). */
let ml = 9, mf = 9, mc = 9, mh = 9, mt = 9, md = 9, mp = null, DOBLE = 0, ANCHO = 1.5, FINO = 0, ORLA = 0;
const orla = p => Math.max(DOBLE || p.dob ? .15 : 0, ORLA);
const li = d => { d = Math.abs(d); if (d < ml) ml = d; }, ll = d => { if (d < mf) mf = d; };
const arco = (x, y, cx, cy, R, a0, da) => {   // the line of an arc that starts at angle a0 and turns by da, either way
  const px = x - cx, py = y - cy, s = da < 0 ? -1 : 1, t = fr((Math.atan2(py, px) - a0) * s / TAU) * TAU;
  if (t <= da * s) return Math.abs(Math.hypot(px, py) - R);
  const a1 = a0 + da; return Math.min(Math.hypot(px - R * Math.cos(a0), py - R * Math.sin(a0)), Math.hypot(px - R * Math.cos(a1), py - R * Math.sin(a1)));
};
const voluta = (x, y, cx, cy, R, a0, s) => {   // a curl: three quarters of a turn, then half a turn at half the radius, ending at the first circle's centre
  const a1 = a0 + s * TAU * .75; return Math.min(arco(x, y, cx, cy, R, a0, s * TAU * .75), arco(x, y, cx + R * .5 * Math.cos(a1), cy + R * .5 * Math.sin(a1), R * .5, a1, s * TAU * .5)); };
const espiral = (x, y, cx, cy, R, a0, s) => { const ux = Math.cos(a0 + s * Math.PI), uy = Math.sin(a0 + s * Math.PI), D = R * .26; let d = 9;   // two full turns, in four half circles that shrink
  for (let n = 0; n < 4; n++) { const o = n & 1; d = Math.min(d, arco(x, y, cx + o * D * ux, cy + o * D * uy, R - n * D, a0 + n * s * Math.PI, s * Math.PI)); } return d; };
const luna = (x, y, cx, cy, R, a0, da, g) => { const px = x - cx, py = y - cy, t = fr((Math.atan2(py, px) - a0) / TAU) * TAU; return t > da ? 9 : Math.abs(Math.hypot(px, py) - R) - g * Math.sin(Math.PI * t / da); };   // a crescent: an arc from a loaded brush, thick in the middle, pointed at both ends
const lobulo = (X, y, cx, cy, R, p, d) => {   // a lobe swelling from the wall at (cx, cy), filled with a net: painted, its arc and the net; carved, the net and a groove round it
  const o = orla(p), rr = Math.hypot(X - cx, y - cy) - R; if (FINO) li(Math.max(Math.abs(rr), d + o));
  mt = Math.max(rr, d + o) + (FINO ? .045 : 0); if (mt < 0) { const k = .17; mh = Math.min(mh, Math.abs(fr((X + y) / k) - .5) * k * .707, Math.abs(fr((X - y) / k) - .5) * k * .707); } };
const forma = (x, y, p) => {   // a part's edge: a rounded box, swollen towards an oval (e) and bent like a bean (b)
  const xl = x - p.x, yl = y - p.y + (p.b ? p.b * (xl * xl / (p.w * p.w) - .4) : 0), d = box(xl, yl, 0, 0, p.w, p.h, p.r); return p.e ? d + (elip(xl, yl, p.w, p.h) - d) * p.e : d; };
const AX = 1.06, BY = .8, GAP = .045, CAMPO = .3;   // a block's half-sizes; the gap between its parts; from a main sign's edge to its inner marks (a fat rim and a groove)
/* What is drawn inside a part. x, y from the part's centre; iw, ih: half-sizes of the room for it; m: the smaller; d: the part's own distance. */
const MARCA = [null,
  (x, y, iw, ih, m, p) => ll(circ(x, y, 0, 0, Math.max(.07, Math.min(p.w, p.h) * .36))),                                                        // 1 a dot
  (x, y, iw, ih, m, p) => { const v = p.h > p.w, L = v ? p.h : p.w, S = v ? p.w : p.h, u = v ? y : x; li(cap(u - L * .5 * Math.round(clamp(u / (L * .5), -1, 1)), v ? x : y, 0, -S * .5, 0, S * .5, 0)); },   // 2 strokes across a pill
  (x, y, iw, ih, m, p) => { const L = Math.abs(p.h - p.w) + .02; li(p.h > p.w ? cap(x, y, 0, -L, 0, L, 0) : cap(x, y, -L, 0, L, 0, 0)); },      // 3 one stroke along it
  (x, y, iw, ih, m) => { li(box(x, y, 0, 0, iw * .8, ih * .8, m * .8)); ll(circ(x, y, 0, 0, Math.min(m * .28, .14))); if (iw > ih * 1.9) ll(circ(Math.abs(x), y, iw * .42, 0, Math.min(m * .2, .1))); },   // 4 a ring round a dot
  (x, y, iw, ih, m, p) => { const X = x * p.f, u = Math.min(ih, iw / 1.41), sx = iw / 1.41, sy = ih;                                               // 5 a head in profile, front at −X. Carved, or in a small room: an eye, the ear as a tall loop, a bar for the mouth.
    if (!FINO || u < .45) { const re = Math.min(ih * .42, iw * .3); li(circ(X, y, -iw * .3, -ih * .15, re)); ll(circ(X, y, -iw * .3, -ih * .15, re * .38)); li(box(X, y, iw * .66, 0, iw * .15, ih * .82, iw * .15)); if (ih > .3) li(cap(X, y, -iw * .8, ih * .74, iw * .22, ih * .74, 0)); return; }
    const ex = -.42 * sx, ey = -.12 * sy, R = .34 * u, ox = 1.1 * sx, my = .68 * sy;                                                             //   Painted (the dark vase's panel, read beside the photo): fine lines that hang from the panel's own edge, as the photo's do (free in the room they were an «@J»):
    li(circ(X, y, ex, ey, .34 * u)); ll(circ(X, y, ex, ey, .1 * u)); ll(luna(X, y, ex, ey, .58 * u, -Math.PI * .97, Math.PI * .8, .065 * u)); ll(circ(X, y, -1.3 * sx, .08 * sy, .07 * u));   //   a ringed eye under a heavy lid, a nostril,
    li(box(X, y, -1.05 * sx, my, sx, .2 * u, .2 * u)); for (let i = 0; i < 4; i++) li(cap(X, y, (-.28 - .24 * i) * sx, my - .2 * u, (-.28 - .24 * i) * sx, my - .03 * u, 0));   //   a long mouth out of the front edge, its teeth hanging in it,
    li(cap(Math.abs(X - .55 * sx), y, .12 * u, -1.5 * sy, .12 * u, -.42 * sy, 0));                                                               //   two ticks down from the top edge,
    li(Math.min(cap(X, y, ox, -1.5 * sy, ox, .4 * sy, 0), arco(X, y, ox - R, .4 * sy, R, 0, Math.PI)) - .12 * u); },                             //   the ear: a ribbon from the top edge down the back, hooking forward
  (x, y, iw, ih, m, p) => { const w = iw > ih * 1.7; li((FINO && m > .27 ? espiral : voluta)(x, y, w ? p.f * iw * .3 : 0, 0, m * .7, p.q * TAU, p.f)); if (w) ll(circ(x, y, -p.f * iw * .62, 0, Math.min(m * .26, .13))); },   // 6 a curl
  (x, y, iw, ih, m, p, d) => { mt = d + CAMPO + .05; if (mt < 0) { const k = .17; mh = Math.min(mh, Math.abs(fr((x + y) / k) - .5) * k * .707, Math.abs(fr((x - y) / k) - .5) * k * .707); } if (DOBLE) li(mt); },   // 7 a hatched panel
  (x, y, iw, ih, m) => { const N = Math.max(8, Math.round(TAU * Math.sqrt((iw * iw + ih * ih) / 2) / .27)), k = Math.round(Math.atan2(y / ih, x / iw) / (TAU / N)) * TAU / N;   // 8 a ring of beads round an S (muyal)
    ll(circ(x, y, iw * Math.cos(k), ih * Math.sin(k), .085)); const r = Math.min((ih - .16) * .8, (iw - .16) * .42); if (r > .07) li(ese(x, y, 0, 0, r)); },
  (x, y, iw, ih, m, p, d) => lobulo(x, y, 0, -p.h, p.h - ih + ih * (.55 + .4 * p.q), p, d),                                                       // 9 a hatched lobe hanging from the top edge (was a cup holding a dot: the letter «U»)
  (x, y, iw, ih, m) => { const ax = Math.abs(x), ay = Math.abs(y); if (ax < iw + .03 && ay < ih + .03) li(circ(ax, ay, iw + .03, ih + .03, m * .55));   // 10 a quarter circle in each corner, an oval and its dot in the middle (pakal)
    li(box(x, y, 0, 0, iw * .34, ih * .34, m * .34)); ll(circ(x, y, 0, 0, Math.min(m * .13, .07))); },
  (x, y, iw, ih, m, p, d) => { const R = Math.min(iw * .9, ih * 1.5), cy = ih * .5, rr = y < cy ? Math.hypot(x, y - cy) : Math.abs(x);                // 11 arches one inside another, standing on the bottom edge
    li(Math.max(m < .36 ? Math.min(Math.abs(rr - R), Math.abs(rr - R * .5)) : Math.min(Math.abs(rr - R), Math.abs(rr - R * .68), Math.abs(rr - R * .36)), d + orla(p))); },
  (x, y, iw, ih, m) => { const ro = m * .7, r1 = Math.min(m * .22, .11); ll(circ(Math.abs(x), y, ro, 0, r1)); ll(circ(x, Math.abs(y), 0, ro, r1)); ll(circ(x, y, 0, 0, Math.min(m * .25, .12))); },   // 12 four dots close round one (kin)
  (x, y, iw, ih, m, p, d) => { const A = ih * .3, k = Math.PI * 1.5 / iw, r1 = Math.min(m * .2, .1);                                                // 13 a body's wave from side to side and a dot in each hollow (chan)
    li(Math.max(Math.abs(y - A * Math.sin(k * x)) / Math.hypot(1, A * k * Math.cos(k * x)), d + orla(p))); if (!p.liso) { ll(circ(x, y, iw / 3, -ih * .55, r1)); ll(circ(x, y, -iw / 3, ih * .55, r1)); } },   //   (p.liso: the wave alone; in the bowl's big oval the dots made it a yin-yang)
  (x, y, iw, ih, m, p, d) => lobulo(x * p.f, y, p.w, 0, p.w - iw + iw * (.5 + .5 * p.q), p, d),                                                   // 14 a hatched lobe swelling from one side: in a wide sign, about half of it
  (x, y, iw, ih, m) => { const r1 = Math.min(m * .3, ih * .4, iw * .3); li(circ(x, y, 0, -ih * .42, r1)); li(circ(Math.abs(x), y, Math.min(iw * .5, r1 * 1.5), ih * .36, r1)); },   // 15 three rings
  (x, y, iw, ih) => { li(box(x, y, -iw * .3, -ih * .45, iw * .42, ih * .24, ih * .24)); ll(circ(x, y, -iw * .52, -ih * .45, .04)); li(cap(x, y, -iw * .28, -ih * .51, -iw * .04, -ih * .39, 0));   // 16 the bowl's big sign: a small pill to one side holding a dot and a dash, two strokes of a loaded brush sweeping under it (a pill with a ring in it, centred over two level crescents, was a face)
    ll(luna(x, y, -iw * .5, -ih * .7, ih * 1.25, Math.PI * .11, Math.PI * .28, .06)); ll(luna(x, y, -iw * .5, -ih * .7, ih * 1.6, Math.PI * .14, Math.PI * .24, .05)); },
  null,   // 17 was the bowl's filling, three short dashes and two dots: loose in a big sign they read «%» (a slash between two dots); a big sign now holds cells or a wave from wall to wall
  (x, y, iw) => { li(cap(x, y, -iw * .4, .0, -iw * .08, -.07, 0)); li(cap(x, y, iw * .05, .09, iw * .4, .02, 0)); },                                 // 18 two small dashes, one hand
  (x, y, iw, ih, m, p) => { const v = ih > iw * 1.15, L = v ? ih : iw, S = v ? iw : ih, u = (v ? y : x) * p.f, t = v ? x : y, g = Math.min(.06, m * .2), c = (p.q - .5) * .5 * L;   // 19 the room split in two cells (the real blocks nest forms in forms): a dot in one, a dash in the other
    const a = (L + c - g) / 2, b = (L - c - g) / 2, ca = -L + a, cb = L - b, ra = Math.min(a, S), rb = Math.min(b, S);
    li(box(u, t, ca, 0, a, S, ra * .7)); li(box(u, t, cb, 0, b, S, rb * .7)); ll(circ(u, t, ca, 0, Math.max(.04, ra * .3))); if (rb > .11) li(cap(u, t, cb - rb * .3, S * .3, cb + rb * .3, -S * .3, 0)); },
  (x, y, iw, ih, m, p) => { const v = ih > iw * 1.15, L = v ? ih : iw, S = v ? iw : ih, u = (v ? y : x) * p.f, t = v ? x : y, g = Math.min(.06, m * .2), t0 = (p.q - .5) * .4 * S;   // 20 three cells: a big one with a ring round a dot, two small ones beside it, a dot in one
    const a = (L * 1.22 - g) / 2, b = (L * .78 - g) / 2, ca = -L + a, cb = L - b, s1 = (S + t0 - g) / 2, s2 = (S - t0 - g) / 2, ra = Math.min(a, S);
    li(box(u, t, ca, 0, a, S, ra * .7)); li(box(u, t, cb, -S + s1, b, s1, Math.min(b, s1) * .8)); li(box(u, t, cb, S - s2, b, s2, Math.min(b, s2) * .8));
    if (ra > .25) li(circ(u, t, ca, 0, ra * .45)); ll(circ(u, t, ca, 0, ra > .25 ? ra * .15 : ra * .3)); ll(circ(u, t, cb, S - s2, Math.max(.035, Math.min(b, s2) * .32))); }
];
/* An affix: a strip along one side of the block, filled with beads (k 0; mb: a mark for them), a pill (1), two pebbles (2), or a bar and its dots, a number (3). */
function tira(P, x0, x1, y0, y1, r, vert, k, mb) {
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, L = (vert ? y1 - y0 : x1 - x0) / 2, S = (vert ? x1 - x0 : y1 - y0) / 2;
  const pon = (u, v, lu, lv, ro, m) => P.push(vert ? { x: cx + v, y: cy + u, w: lv, h: lu, r: Math.min(lu, lv) * ro, m, q: r(), f: 1 } : { x: cx + u, y: cy + v, w: lu, h: lv, r: Math.min(lu, lv) * ro, m, q: r(), f: 1 });   // u along the strip, v across it
  if (k === 0) { const n = clamp(Math.round(L / S * .8), 2, 4), st = 2 * L / n; for (let i = 0; i < n; i++) pon(-L + st * (i + .5), 0, st / 2 - GAP / 2, S, 1, mb ? (r() < .7 ? mb : 0) : st / 2 - GAP / 2 > .17 && r() < .5 ? 1 : 0); }
  else if (k === 1) pon(0, 0, L, S, .95, r() < .6 ? 2 : 3);
  else if (k === 2) { const c = (r() - .5) * .5 * L; pon((-L + c - GAP / 2) / 2, 0, (L + c - GAP / 2) / 2, S, .75, r() < .5 ? 1 : 0); pon((c + GAP / 2 + L) / 2, 0, (L - c - GAP / 2) / 2, S, .75, r() < .5 ? 3 : 0); }
  else { const bs = S * .5 - GAP / 4, ds = S - bs - GAP / 2, n = clamp(Math.round(L / (ds * 1.6)), 2, 3), st = Math.min(2 * L / n, ds * 3); pon(0, -S + bs, L, bs, 1, 0); for (let i = 0; i < n; i++) pon((i - (n - 1) / 2) * st, S - ds, Math.min(ds, st / 2 - GAP / 2), ds, 1, 0); }
}
/* A main sign: a pebble with a mark that fits the room inside its rim. t: on a wall, a sunk face with raised marks (1) or a flat plate with cut ones (0). */
function principal(P, x0, x1, y0, y1, r, fijo, ro, mas) {
  const w = (x1 - x0) / 2, h = (y1 - y0) / 2, chico = Math.min(w, h) - CAMPO < .2, m = Math.min(w, h) - (chico ? .2 : CAMPO);
  const lista = m < .13 ? [1] : m < .2 ? [1, 4] : m < .28 ? [4, 12, 15, 19] : h > w * 1.1 ? [4, 7, 10, 12, 14, 15, 19, 20] : [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 19, 20];   // a head, a curl, an S and a wave need a wide room
  const p = { x: (x0 + x1) / 2, y: (y0 + y1) / 2, w, h, r: Math.min(w, h) * (ro || .5 + .3 * r()), e: .25 + .35 * r(), m: fijo || lista[Math.floor(r() * lista.length)], q: r(), f: r() < .5 ? -1 : 1, t: r() < .42 ? 1 : 0, pr: 1 };
  if (chico) p.in = .2; P.push(mas ? Object.assign(p, mas) : p); return p;
}
/* est 0: the walls and the white vases (a main sign with a prefix or postfix most times, a strip above or below some
   times, two signs side by side now and then). est 1: the dark vase's panel, the same face on every block.
   est 2: the bowl's loose ovals, with a crescent (S: centre, radius, thickness, first angle, sweep) under some. est 3: a rim band's wide block. */
const DIS = new Map();
function diseno(seed, est) {
  const key = seed * 8 + est; let d = DIS.get(key); if (d) return d;
  const r = rnd(Math.imul(seed + 7, 0x9e3779b1) ^ Math.imul(est + 1, 0x85ebca6b)), P = [], S = []; r(); r();
  let x0 = -AX, x1 = AX, y0 = -BY, y1 = BY, halo = 0;
  if (est === 1) principal(P, x0, x1, y0, y1, r, 5, .45, { e: .12, in: .17, f: 1 });
  else if (est === 3) principal(P, -ANCHO, ANCHO, y0, y1, r, [19, 20, 4, 19][Math.floor(r() * 4)], .7, { e: .2, in: .2 });
  else if (est === 2) { const k = r(), tres = (xa, xb) => { const f = [.3 + .08 * r(), .3 + .08 * r()], ms = r() < .5 ? [18, 0, 18] : [0, 18, 0]; let y = y0;   // a column of three ovals of three heights, as on the bowl (two alike, one on the other, were the digit «8»)
      for (let i = 0; i < 3; i++) { const ya = i < 2 ? y + (y1 - y0) * f[i] : y1; principal(P, xa, xb, y, ya - (i < 2 ? GAP : 0), r, 18, 1, { e: .6, in: .1, b: (r() - .5) * .12, m: ms[i] }); y = ya; } };
    if (k < .45) { const w = .5 + .12 * r(), xa = x0 + w + GAP; tres(x0, x0 + w);                                                    // a column of ovals beside a big sign, one long crescent and a drop under it
      principal(P, xa, x1, y0, y1 - .3, r, r() < .6 ? 16 : 13, .9, { e: .5, in: .24, dob: 1, b: (r() - .5) * .12, liso: 1 });
      const c = (xa + x1) / 2; S.push([c + .1, y1 - .9, .85, .07, Math.PI * .35, Math.PI * .3], [c - .52, y1 - .3, .1, .04, Math.PI * .15, Math.PI * .7]); }   // one crescent, clear of the sign: two alike under it were its feet
    else if (k < .8) { const c = x0 + 1.28 + .15 * r();                                                                            // a big round sign and a column of ovals (a tall oval holding two dashes, beside two stacked ovals, read «08»)
      principal(P, x0, c, y0, y1, r, r() < .5 ? 13 : 20, .85, { e: .5, in: .24, dob: 1, b: (r() - .5) * .12, liso: 1 }); tres(c + GAP, x1); }
    else { principal(P, x0 + .05, x1 - .05, y0 + .14, y1, r, 13, .9, { e: .6, in: .24, b: .1, liso: 1 }); halo = 1; } }                                     // one long sign under a dashed line, a wave across it (holding a ring round a dot, it was an eye under its lashes)
  else { const pre = r() < .72, alto = r(), kp = Math.floor(r() * 4);
    if (pre) { const w = kp === 3 ? .48 + .08 * r() : .34 + .14 * r(); if (r() < .78) { tira(P, x0, x0 + w, y0, y1, r, 1, kp); x0 += w + GAP; } else { tira(P, x1 - w, x1, y0, y1, r, 1, kp); x1 -= w + GAP; } }
    if (alto < .3) { const h = .3 + .1 * r(); tira(P, x0, x1, y0, y0 + h, r, 0, Math.floor(r() * 4)); y0 += h + GAP; }
    else if (alto < .56) { const h = .28 + .1 * r(); tira(P, x0, x1, y1 - h, y1, r, 0, Math.floor(r() * 4)); y1 -= h + GAP; }
    if (!pre && r() < .6) { const c = (x0 + x1) / 2 + (r() - .5) * .3, a = principal(P, x0, c - GAP / 2, y0, y1, r), b = principal(P, c + GAP / 2, x1, y0, y1, r); if (b.m === a.m) b.m = a.m === 18 ? 1 : 18; }   // never twins: two rings round a dot side by side are a pair of eyes
    else principal(P, x0, x1, y0, y1, r); }
  const an = (r() - .5) * (est === 1 ? .03 : .05);
  d = { P, S, c: Math.cos(an), s: Math.sin(an), k: 1 / (.96 + .04 * r()), dx: (r() - .5) * (est === 1 ? .02 : .04), dy: (r() - .5) * (est === 1 ? .02 : .04), o: [r() * 50, r() * 50, r() * 50, r() * 50], halo };
  DIS.set(key, d); return d;
}
function bloque(a, b, seed, onda, est) {
  const D = diseno(seed, est || 0), o = D.o; let x = (a - D.dx) * D.k, y = (b - D.dy) * D.k; const xr = x * D.c - y * D.s; y = x * D.s + y * D.c; x = xr;
  x += onda * 2 * (ruido(a * 1.15 + o[0], b * 1.15 + o[1]) - .5); y += onda * 2 * (ruido(a * 1.15 + o[2], b * 1.15 + o[3]) - .5);
  ml = 9; mf = 9; mc = 9; mh = 9; mt = 9; md = 9; mp = null;
  for (const p of D.P) { const d = forma(x, y, p); if (d < mc) { mc = d; mp = p; }
    if (d < 0) { if (p.pr) { md = d; if (DOBLE || p.dob) li(d + .15); }
      if (p.m) { const q = p.pr ? p.in || CAMPO : 0, iw = Math.max(.05, p.w - q), ih = Math.max(.05, p.h - q);
        MARCA[p.m](x - p.x, y - p.y, iw, ih, Math.min(iw, ih), p, d); } } }
  for (const c of D.S) ll(luna(x, y, c[0], c[1], c[2], c[4], c[5], c[3]));
  return D;
}

/* estela: a wall of blocks, four across, rows hanging from each edge, travelling one pair a loop. As on the plaster
   panel, faces are broad and flat and edges soft: an affix is a flat lump (a bead, a loaf) with its mark cut into
   it; a main sign is either a flat plate with a groove cut round it just inside the edge and its marks cut in, or
   (p.t) a flat rim (RIM, a tenth of a block) round a sunk face whose marks stand up from it as ridges and domes;
   hatching is fine cuts. Parts of a block touch along thin grooves; channels between blocks are narrow and deep.
   hombro: how round the shoulders are (plaster firm, stone worn); lin: half a ridge's width; onda: how far the hand
   bends each block; sal: which blocks (a wall's own seeds). */
const PASO = .25, ALTO = PASO / 1.3, RIM = .021;
const estela = (hombro, lin = .0085, onda = .035, sal = 0) => (x, y, T) => {
  const e = .889 - Math.abs(y) + .015, lobe = y > 0 ? 1 : 0, uu = x + 2 * PASO * T + lobe * .5 * PASO, i = Math.floor(uu / PASO), j = Math.max(0, Math.floor(e / ALTO));   // the field runs a little past the frame's edge
  const h = ALTO / 2 * 1.14, a = (uu - (i + .5) * PASO) / h, b = (lobe ? -1 : 1) * (e - (j + .5) * ALTO) / h, cm = ((i % 2) + 2) % 2;
  DOBLE = 0; FINO = 0; ORLA = RIM / h; bloque(a, b, sal + cm + 2 * j + 16 * lobe, onda, 0);
  const co = mc * h; if (co > 0) return 0;
  const p = mp, corte = 1 - .4 * lente(Math.min(ml * h - lin * .45, mf < 9 ? mf * h - .002 : 9), hombro * .45, .5);   // a mark cut into a face
  if (!p.pr) return lente(co, Math.min(Math.min(p.w, p.h) * h, hombro * .9), .5) * corte;
  if (!p.t) return lente(co, hombro, .5) * surco(co + RIM) * corte * surco(mt * h) * (mt < 0 ? 1 - .3 * ridge(mh * h, .003) : 1);
  let H = Math.max(.5 * lente(co, hombro * 2.4, .5), lente(franja(co, -RIM, 0), hombro * .6, .5), .5 + .5 * lente(Math.min(ml * h - lin, mf < 9 ? mf * h - .003 : 9), hombro * .7, .5));
  if (mt < 0) H = Math.max(H, .5 + .32 * lente(mt * h, hombro * .7, .5) * (1 - .3 * ridge(mh * h, .003)));
  return H;
};

/* pintar: a pot's wall seen close and turning. x is an angle on a cylinder (R wide of the frame's half), so the blocks
   crowd towards the sides; bands sag in the middle as a rim seen from above does. e is the distance down the wall
   from the frame's edge (rim at the top, base at the bottom). The wall is slip; g.bandas paints stripes by e; from
   g.e0 on, blocks of g.paso (g.est: which kind; g.sal: the pot's own seeds; g.onda: how far the hand bends them;
   g.cabe: how much of its cell a block takes; g.prop: a cell's width over its height) are drawn with a brush: a line
   g.w wide that swells with the hand (slow noise), frays at its edge (fine noise), runs thin to a wash and thick to
   the ink's own colour, and has worn off in patches. g.borde, g.gordo: how heavy a part's outline and the lines
   inside it are, in line widths (1.5 and .8); g.doble: a second, finer line inside each main sign; g.halo: a ring of dots round one block in g.n, never
   two neighbours (g.raya: dashes over the blocks that ask for them instead); g.rojo: one block in so many has a
   broad red frame and red affixes; g.negro: the ground between blocks is painted and the blocks are left in slip;
   g.lavado: the share of forms that hold a wash; g.cenefa: [from, to, blocks a loop, line] a band of small wide
   blocks under the rim. One
   crack, where two sherds meet, differ a little in tone. The pot turns g.n blocks a loop and everything on it
   repeats every g.n blocks, so the loop closes. Light: a lamp left of centre that sways, and a soft burnish. */
const C3 = h => hex("#" + h), mix3 = (o, a, b, t) => { o[0] = a[0] + (b[0] - a[0]) * t; o[1] = a[1] + (b[1] - a[1]) * t; o[2] = a[2] + (b[2] - a[2]) * t; };
const RP = .6, SAG = .1, COSE = Math.sqrt(1 - .25 / (RP * RP)), col = [0, 0, 0];
function pintar(g, T) {
  const D = imgR.data, P = g.paso, per = g.n * P, np = k => Math.max(1, Math.round(k * per)), lam = -.42 + .22 * Math.sin(TAU * T);
  for (let j = 0, k = 0; j < HR; j++) for (let i = 0; i < WR; i++, k++) {
    const x = ((i + .5) * CR - RX) / 1080 - .5, y = ((j + .5) * CR - RY - 960) / 1080, cc = centro(y), o = k * 4; D[o + 3] = 255;
    if (!cc || Math.abs(x) > .5) { D[o] = D[o + 1] = D[o + 2] = 28; continue; }
    const th = Math.asin(x / RP), ct = Math.cos(th), uu = RP * th + per * T, lobe = y > 0 ? 1 : 0, e = lobe ? .889 - y + SAG * (ct - COSE) : y + .889 + SAG * (1 - ct);
    const U = uu / per, n1 = ruido(U * np(3), e * 3 + lobe * 9, np(3)), n2 = ruido(U * np(14), e * 14, np(14)), n3 = ruido(U * np(60), e * 60, np(60)), n4 = ruido(U * np(260), e * 260, np(260));
    const gr = ruido(U * np(1.4), e * 1.4 + 5 + lobe * 3, np(1.4)) - .5, tono = 1 + .1 * (n1 - .5) + .05 * (n3 - .5) + (gr > 0 ? .035 : -.02);
    col[0] = g.c.pasta[0] * tono; col[1] = g.c.pasta[1] * tono; col[2] = g.c.pasta[2] * tono;
    const ee = e + .004 * (n2 - .5) + .0015 * (n4 - .5), tin = g.c.tinta, agu = g.c.aguada; let kk = 0, ng = 0, tr = 0;
    for (const [e0, e1, c, den] of g.bandas) if (ee > e0 && ee < e1) { const t = Math.min(smooth(e0, e0 + .003, ee), smooth(e1, e1 - .003, ee)) * (den || 1) * (.8 + .2 * n3); if (c === "tinta") kk = Math.max(kk, t); else mix3(col, col, g.c[c], t); }
    const alto = P / (g.prop || 1.3), er = e - g.e0, row = Math.floor(er / alto);
    if (er > 0 && row < g.filas) {
      const ci = Math.floor(uu / P), h = alto / 2 * (g.cabe || 1), a = (uu - (ci + .5) * P) / h + .05 * (n2 - .5), b = (lobe ? -1 : 1) * (er - (row + .5) * alto) / h + .06 * (n1 - .5), cm = ((ci % g.n) + g.n) % g.n;
      const rojo = g.rojo && (cm * 2 + row + lobe) % g.rojo === 0, w = g.w * (.7 + .8 * n1), fy = .0016, rag = .0012 * (n4 - .5), go = g.gordo || .8;
      DOBLE = g.doble && !rojo ? 1 : 0; FINO = 1; ORLA = rojo ? .24 : 0; const B = bloque(a, b, g.sal + cm + g.n * row + 16 * lobe, g.onda, g.est || 0), bo = g.borde || 1.5;
      const orilla = smooth(bo * w + fy, bo * w - fy, Math.abs(mc) * h + rag);                                             // outlines heavier than what is inside them
      let t = Math.max(smooth(go * w + fy, go * w - fy, ml * h + rag), mf < 9 ? smooth(fy, -fy, mf * h + rag) : 0, mh < 9 ? smooth(.5 * w + fy, .5 * w - fy, mh * h + rag) : 0);
      if (rojo) { tr = md < 9 ? Math.max(orilla, smooth(-.2 * h - fy, -.2 * h + fy, md * h + rag)) : Math.max(orilla, t); if (md === 9) t = 0; }   // a broad red frame, red affixes, black inside
      else t = Math.max(t, orilla);
      if (g.lavado && mc < 0 && mp.q < g.lavado) t = Math.max(t, (.07 + .12 * n1) * smooth(0, -.05, mc));                    // a wash inside some forms
      if (mc > 0 && (g.raya ? B.halo : g.halo && (cm + (g.n - 1) * row + lobe + 1) % g.n === 0)) { const an = Math.atan2(b, a), q = an * 26 / TAU, la = (q - Math.round(q)) * TAU / 26 * Math.hypot(a, b);
        if (!g.raya) t = Math.max(t, smooth(fy, -fy, (Math.hypot(mc - .126, la) - .05) * h + rag));                          // dots following the block's outline
        else if (b < -.2) t = Math.max(t, smooth(fy, -fy, Math.max(Math.abs(mc - .15) - .03, Math.abs(la) - .085) * h + rag)); }   // or dashes over it
      if (g.negro) ng = smooth(0, .004, mc * h + rag * 2);                                                                // the ground between blocks painted over
      kk = Math.max(kk, t);
    }
    if (g.cenefa && e > g.cenefa[0] && e < g.cenefa[1]) { const c0 = g.cenefa[0], c1 = g.cenefa[1], nc = g.cenefa[2], pc = per / nc, hc = (c1 - c0) / 2 / .93, ci = Math.floor(uu / pc), w = g.cenefa[3] * (.7 + .8 * n1), rag = .001 * (n4 - .5);
      ANCHO = pc / 2 / hc - .14; DOBLE = 0; FINO = 0; ORLA = 0; bloque((uu - (ci + .5) * pc) / hc, (lobe ? -1 : 1) * (e - (c0 + c1) / 2) / hc, g.sal + 60 + ((ci % nc) + nc) % nc + 16 * lobe, g.onda * .6, 3);
      kk = Math.max(kk, smooth(1.4 * w + .0014, 1.4 * w - .0014, Math.abs(mc) * hc + rag), smooth(.8 * w + .0014, .8 * w - .0014, ml * hc + rag), mf < 9 ? smooth(.0014, -.0014, mf * hc + rag) : 0);
      if (g.negro) ng = smooth(0, .003, mc * hc + rag * 2); }
    const desg = 1 - g.gasto * smooth(.5, .72, ruido(U * np(9) + 3, e * 9, np(9))) * (.5 + .5 * n4);                         // pooled, and worn off in patches
    kk = Math.max(kk * (.8 + .2 * n3), ng * (.93 + .07 * n2)) * desg; tr *= (.8 + .2 * n3) * desg;
    if (tr > 0) { mix3(col, col, g.c.rojoA, Math.min(1, tr * 2)); if (tr > .5) mix3(col, col, g.c.rojo, tr * 2 - 1); }
    if (kk > 0) { mix3(col, col, agu, Math.min(1, kk * 2)); if (kk > .5) mix3(col, col, tin, kk * 2 - 1); }
    const gk = smooth(.012, 0, Math.abs(gr)) * .5; col[0] *= 1 - gk; col[1] *= 1 - gk; col[2] *= 1 - gk;              // the crack
    const luz = (.42 + .58 * Math.pow(Math.max(0, Math.cos(th - lam)), .8)) * (.55 + .45 * ct), br = g.brillo * Math.exp(-Math.pow((th - .7 * lam + .12) / .13, 2));
    for (let c = 0; c < 3; c++) { const v = col[c] * luz; D[o + c] = 28 + (v + (255 - v) * br - 28) * cc; }
  }
  ctxR.putImageData(imgR, 0, 0);
}

G.push(
  { nombre: "estela-relieve", pal: "lavender", rel: 1, lav: 1, hondo: 22, f: estela(.012) },
  { nombre: "estela-yeso", rel: 1, mat: "yeso", hondo: 22, f: estela(.012, .0085, .035, 40) },
  { nombre: "estela-piedra", rel: 1, mat: "piedra", hondo: 26, f: estela(.016, .01, .045, 80) },
  /* Photo 4: white slip, a fine black line doubled inside each sign, rings of dots round some blocks, an ochre band at the base. */
  { nombre: "vaso-linea", pinta: 1, paso: .21, n: 2, e0: .075, filas: 3, w: .0026, doble: 1, halo: 1, prop: 1.265, cabe: 1.02, sal: 100, onda: .06, gasto: .5, brillo: .05,
    c: { pasta: C3("e4dcd0"), tinta: C3("2a2927"), aguada: C3("685c51"), ocre: C3("c4822f") }, bandas: [[0, .045, "ocre"], [.052, .058, "tinta", .8]] },
  /* Photo 5: the same pot, with one block in three framed in red and an orange base. */
  { nombre: "vaso-rojo", pinta: 1, paso: .24, n: 3, e0: .08, filas: 3, w: .003, doble: 1, halo: 1, rojo: 3, prop: 1.265, cabe: 1.02, sal: 200, onda: .07, gasto: .45, brillo: .05,
    c: { pasta: C3("e9e2d8"), tinta: C3("28221a"), aguada: C3("605045"), rojo: C3("a53a2a"), rojoA: C3("c0563e"), naranja: C3("d9772e") }, bandas: [[0, .05, "naranja"]] },
  /* Photo 3: tan slip, one face repeated in close rows, the ground between blocks painted black, a band of small blocks
     under the rim, red-orange bands at rim and base. Its lines are fine: w was .0046, twice the photo's weight on the still. */
  { nombre: "vaso-fondo-negro", pinta: 1, paso: .27, n: 2, e0: .15, filas: 3, w: .0032, borde: .8, gordo: 1, negro: 1, est: 1, cabe: 1.17, sal: 300, onda: .035, gasto: .25, brillo: .16, cenefa: [.082, .132, 6, .0026],
    c: { pasta: C3("d8be9a"), tinta: C3("2a1e15"), aguada: C3("664627"), naranja: C3("b4562a"), crema: C3("e2cba6") }, bandas: [[0, .07, "naranja"], [.07, .082, "tinta"], [.132, .15, "tinta"], [.775, .79, "tinta"]] },
  /* Photo 6: buff slip, a loose brown brush that runs to washes, one row of loose signs (columns of three small ovals, a big round sign with a second line inside its outline, a long sign under a dashed arc, a crescent under some), a dark line at the rim. */
  { nombre: "cuenco-cafe", pinta: 1, paso: .32, n: 2, e0: .06, filas: 1, w: .0036, gordo: .8, est: 2, raya: 1, lavado: .25, sal: 413, onda: .11, gasto: .35, brillo: .08,
    c: { pasta: C3("f0dbc1"), tinta: C3("352011"), aguada: C3("8f6a4a") }, bandas: [[0, .022, "tinta", .9], [.4, .408, "tinta", .7]] }
);
