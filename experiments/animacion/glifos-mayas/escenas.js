/* glifos-mayas · ten tests. Each pairs one move of the wrapped look with one trait of the glyph block.
   Timings marked «wrapped» are the skill's table (.claude/skills/wrapped-animation/SKILL.md); the rest are by eye.
   Lines and figures on screen come from datos.js (build.py asserts them). */
const lista = z => z.length > 1 ? z.slice(0, -1).join(", ") + " y " + z[z.length - 1] : String(z[0]);

/* Sheet of every sign, numeral and a sample wall, for checking the kit: film.html?hoja */
function hoja() {
  g.setTransform(DPR, 0, 0, DPR, 0, 0); g.clearRect(0, 0, W, H); INK = PAL.lavender.ink; const st = sty(INK, 5);
  MAINS.concat("concha").forEach((n, i) => { const x = 40 + (i % 5) * 205, y = 30 + Math.floor(i / 5) * 222; pill(g, x, y, 190, 190, 50, st); sign(g, n, x + 18, y + 18, 154, 154, st); tx(n, x + 95, y + 205, 20); });
  for (let n = 0; n < 20; n++) numeral(g, n, 30 + (n % 10) * 103, 700 + Math.floor(n / 10) * 140, 95, 120, sty(INK, 3.5, .3));
  muro(3, 12).forEach((sp, i) => block(g, sp, 40 + (i % 4) * 258, 1000 + Math.floor(i / 4) * 235, 200, st));
  bgLo.parentNode.style.display = bgHi.parentNode.style.display = "none";
}

/* 01 · Cartucho. The mark intro: the mark grows about its lower right while a blur clears (wrapped), filled with the ramp;
   the arcs that open around it are the block's own outline repeated, and they beat every 0.75 s (wrapped). */
const MARCA = { lay: 0, main: "gota", pre: "cuentas", top: 1, feet: 1 };
escena("cartucho", 6, "lavender", t => {
  const pal = PAL.lavender, bt = pulso(t), sale = outC(prog(t, 3.04, 1.2));
  for (let i = 6; i >= 1; i--) {
    const a = outC(prog(t, .5 + (i - 1) * .23, .4)); if (a <= 0) continue;
    const sz = (600 + i * 130 + t * 8 + sale * 120) * (1 + .014 * bt) * (.93 + .07 * a), bw = sz * 1.16;
    g.save(); g.filter = "blur(6px)"; g.strokeStyle = pal.ramp[(i - 1) % 6]; g.beginPath(); g.roundRect(540 - bw / 2, 860 - sz / 2, bw, sz, sz * .3);
    g.globalAlpha = a * .2; g.lineWidth = 90; g.stroke(); g.globalAlpha = a * (1 - i * .08); g.lineWidth = 26 * (1 + .6 * bt); g.stroke(); g.restore();
  }
  const S = 520, BW = S * 1.16, x1 = 540 + BW / 2, y1 = 860 + S / 2;
  const sc = outC(prog(t, .3, .37)) * (1 + .02 * Math.max(0, t - .67)), fade = 1 - prog(t, 2.74, .3), blur = 40 * (1 - prog(t, .5, .5)) + 30 * prog(t, 2.74, .3);
  if (sc > 0 && fade > 0) {
    const pad = 20, gr = g.createLinearGradient(pad, pad, pad + BW, pad + S); pal.ramp.slice().reverse().forEach((c, i) => gr.addColorStop(i / 5, c));
    g.save(); g.globalAlpha = fade; if (blur > .3) g.filter = `blur(${blur}px)`; g.translate(x1, y1); g.scale(sc, sc); g.translate(-x1, -y1);
    put(g, stamp(MARCA, S, { ink: GROUND, lw: 10, fill: gr }), 540, 860, BW); g.restore();
  }
  tx(["El agua,", "tallada"], 540, 800, 104, { wide: true, a: prog(t, 3.03, .2), dy: (1 - outC(prog(t, 3.03, .5))) * 100, lh: 1.12 });
  tx("Diez pruebas con la forma de un glifo maya.", 540, 1050, 38, ent(t, 3.93));
  etiqueta(t, 1, "CARTUCHO");
});

/* 02 · Muro. The grid scan and fly-through (wrapped): a wall of dim blocks, one spotlight that never stops, a block's size
   by its distance from it; the chosen block grows to the frame's width, one bare frame, then rests at 63 % of the width. */
const ELEGIDO = { lay: 0, main: "tinaco", pre: "cuentas", top: 1, feet: 1 }, M2 = muro(7, 84); M2[6 * 7 + 3] = ELEGIDO;
const RUTA = [[0, 0], [6, 0], [6, 9], [1, 9], [1, 6], [3, 6]], RUTA_L = 25;
function enRuta(d) { for (let i = 0; i < RUTA.length - 1; i++) { const a = RUTA[i], b = RUTA[i + 1], l = Math.abs(b[0] - a[0]) + Math.abs(b[1] - a[1]); if (d <= l) return [lerp(a[0], b[0], d / l), lerp(a[1], b[1], d / l)]; d -= l; } return RUTA[RUTA.length - 1]; }
const SW = d => d <= .5 ? 178 : d <= 1 ? lerp(178, 155, (d - .5) * 2) : d <= 1.5 ? lerp(155, 96, (d - 1) * 2) : d <= 2 ? lerp(96, 62, (d - 1.5) * 2) : 62;
escena("muro", 7, "coral", t => {
  const pal = PAL.coral, st = sty(pal.ink, 4.5), P = 154, X = c => 77 + c * P, Y = r => 110 + r * P;
  campo(pal, (u, v) => [.03, .75 * (1 - (1 - smooth(.3, 0, v)) * (1 - .7 * smooth(.35, 0, u)))]);   // a still dark glow along the top and the left edge
  const foco = enRuta(RUTA_L * prog(t, .53, 2.22)), k = prog(t, .37, .16), fly = prog(t, 2.9, .7), back = 1 - prog(t, 2.9, .3), gridA = 1 - prog(t, 3.15, .4);
  if (gridA > 0) {
    const tiles = [];
    for (let r = 0; r < 12; r++) for (let c = 0; c < 7; c++) { const el = c === 3 && r === 6; tiles.push({ c, r, el, w: lerp(62, SW(Math.hypot(c - foco[0], r - foco[1])), k * (el ? 1 : back)) }); }
    tiles.sort((a, b) => a.w - b.w);
    for (const q of tiles) if (!(q.el && fly > 0)) put(g, stamp(M2[q.r * 7 + q.c], 154, st), X(q.c), Y(q.r), q.w, gridA * lerp(.2, 1, smooth(62, 150, q.w)));
  }
  if (fly > 0 && t < 3.6 - 1e-6) { const e = ioC(Math.pow(fly, 1.25)), w = lerp(178, 1080, e), S = w / 1.16;   // starts at the spotlight's size, so nothing pops
    g.save(); g.globalAlpha = 1 - .92 * prog(t, 3.6 - 8 / 30, 8 / 30); block(g, ELEGIDO, 540 - w / 2, lerp(Y(6), 800, e) - S / 2, S, sty(pal.ink, 4.5 * w / 178)); g.restore(); }
  const rest = prog(t, 3.633, .13); if (rest > 0) { const w = 680, S = w / 1.16; g.save(); g.globalAlpha = rest; block(g, ELEGIDO, 540 - w / 2, 690 - S / 2, S, sty(pal.ink, 12)); g.restore(); }
  tx("Rotación del SIAPA", 540, 1110, 34, ent(t, 4.0));
  const e2 = ent(t, 4.03); rueda(DATOS.zonas * outC(prog(t, 4.43, .8)), 290, 1240, 130, e2); tx("zonas", 622, 1240, 130, { wide: true, ...e2 });
  tx("Cada una con sus días de corte.", 540, 1385, 40, ent(t, 4.93));
  etiqueta(t, 2, "MURO");
});

/* 03 · Cuenta. The rolling number, counted twice: digits that roll and bar-and-dot numerals in two places (20s over units).
   24 = 1 × 20 + 4: one dot above, four dots below. */
escena("cuenta", 6.5, "lime", t => {
  const pal = PAL.lime, st = sty(pal.ink, 7); bandas(pal, t, -.02, .6, .4);
  etiqueta(t, 3, "CUENTA"); tx("Punto = 1 · barra = 5 · concha = 0", 540, 1610, 32, ent(t, 4.5));
  const v = DATOS.total * outQ(prog(t, 1.0, 2.0)), hi = Math.floor(v / 20 + 1e-9) + clamp(v % 20 - 19), lo = v % 20;
  part(g, 540, 760, prog(t, .35, .4), () => pill(g, 340, 430, 400, 660, 70, st));
  const caja = (y, val, zero, a) => { if (a <= 0) return; g.save(); g.globalAlpha *= a; pill(g, 375, y, 330, 295, 56, st); numeral(g, val, 415, y + 35, 250, 225, sty(pal.ink, 7, .3), zero); g.restore(); };
  caja(460, hi, false, prog(t, .6, .2)); caja(765, lo, true, prog(t, .7, .2));
  tx("× 20", 865, 608, 44, { wide: true, ...ent(t, 3.3) }); tx("× 1", 852, 912, 44, { wide: true, ...ent(t, 3.4) });
  rueda(v, 540, 1260, 150, { n: 2, ...ent(t, .9) });
  tx(["días de corte por semana,", "sumando las 7 zonas."], 540, 1405, 40, ent(t, 3.6));
});

/* 04 · Estela. The ruled list (wrapped): hairlines, rows 0.10 s apart, one open row in near-white; the palette and the open
   row change in a single frame. Each row is a day: its sign, its name and how many zones have a cut, in bar-and-dot. */
const DIA_SIGNOS = ["ola", "tubo", "llave", "lluvia", "cubeta", "tinaco", "gota"];
escena("estela", 7, "lavender", t => {
  const corte = t >= 3.4 - 1e-6, pal = corte ? PAL.coral : PAL.lavender; INK = pal.ink; bandas(pal, t, -.02, .35, .42, 1.08);
  etiqueta(t, 4, "ESTELA"); tx("Zonas con corte, por día", 540, 420, 54, { wide: true, ...ent(t, .2) });
  const abierta = corte ? 6 : 2; let y = 540;
  DATOS.dias.forEach((d, i) => {
    const op = i === abierta, h = op ? 216 : 134, e = ent(t, .5 + i * .1), col = op ? WHITE : pal.ink, bw = op ? 176 : 112;
    g.save(); g.globalAlpha = e.a; g.translate(0, e.dy); g.fillStyle = pal.ink; g.fillRect(43, y, 993, 2);
    put(g, stamp({ lay: 2, main: DIA_SIGNOS[i], feet: 1, top: 0 }, bw / 1.16, sty(col, op ? 5 : 3.6)), 150, y + h / 2 + 1, bw);
    tx(d.n, 270, y + h / 2 - (op ? 24 : 0), op ? 74 : 54, { wide: true, al: "left", col });
    if (op) tx(`${d.z.length} de las ${DATOS.zonas} zonas`, 270, y + h / 2 + 52, 32, { al: "left", col, a: corte ? prog(t, 3.4, .2) : t < 3.3 ? 1 : 0 });
    numeral(g, d.z.length, 880, y + h * .14, 130, h * .72, sty(col, op ? 4.5 : 3.2, .3));
    g.restore(); y += h;
  });
  g.save(); g.globalAlpha = prog(t, 1.2, .2); g.fillStyle = pal.ink; g.fillRect(43, y, 993, 2); g.restore();
  return pal;
});

/* 05 · Rueda. The year change and the time tunnel (wrapped): the week as a wheel that turns one day at a time; old text fades
   in place in 0.10 s, 0.13 s of background only, new text in 0.33 s. Rings are zones 1–7 from the hub out; a ring-dot is a cut. */
escena("rueda", 7.6, "lime", t => {
  const pal = PAL.lime, cx = 540, cy = 800, paso = k => 1.2 + k * .85, st = sty(pal.ink, 4);
  let k = 0; while (k < 6 && t >= paso(k + 1) - 1e-6) k++;
  const giro = k ? k - 1 + ioC(prog(t, paso(k), .27)) : 0;
  campo(pal, (u, v) => [.2, .42 * smooth(.85, 1.4, Math.hypot(u - .5, (v - .42) * 1.1) * 1.7)]);   // the accent as fog in the corners
  const r = rnd(11), ca = prog(t, .3, .5);
  for (let j = 0; j < 16; j++) {   // comets pointing at the hub
    const a = r() * TAU, sp = .22 + r() * .28, ph = r(), len = 180 + r() * 260, d = 400 + ((t * sp + ph) % 1) * 1300, c = Math.cos(a), s = Math.sin(a);
    const gr = g.createLinearGradient(cx + c * d, cy + s * d, cx + c * (d + len), cy + s * (d + len)); gr.addColorStop(0, "rgba(26,26,26,0)"); pal.ramp.slice(1).forEach((col, i) => gr.addColorStop(.2 + i * .2, col));
    g.save(); g.globalAlpha = ca * .9; g.strokeStyle = gr; g.lineWidth = 5; g.lineCap = "round"; g.beginPath(); g.moveTo(cx + c * d, cy + s * d); g.lineTo(cx + c * (d + len), cy + s * (d + len)); g.stroke(); g.restore();
  }
  const wa = prog(t, .25, .3); g.save(); g.globalAlpha = wa;
  g.beginPath(); g.arc(cx, cy, 472, 0, TAU); g.fillStyle = "rgba(26,26,26,.93)"; g.fill(); paint(g, st, false); g.beginPath(); g.arc(cx, cy, 459, 0, TAU); g.lineWidth = 2; g.stroke();
  for (let j = 0; j < 7; j++) {
    const a = -Math.PI / 2 + (j - giro) * TAU / 7; let dd = ((j - giro) % 7 + 7) % 7; dd = Math.min(dd, 7 - dd); const hot = 1 - clamp(dd), as = a + TAU / 14;
    g.save(); g.globalAlpha *= .3; linea(g, { ink: pal.ink, lw: 4 }, [[cx + Math.cos(as) * 92, cy + Math.sin(as) * 92], [cx + Math.cos(as) * 458, cy + Math.sin(as) * 458]]); g.restore();
    for (let z = 1; z <= 7; z++) {
      const rr = 112 + (z - 1) * 44, x = cx + Math.cos(a) * rr, y = cy + Math.sin(a) * rr, on = DATOS.dias[j].z.includes(z), q = outC(prog(t, .35 + z * .06, .25)); if (q <= 0) continue;
      g.save(); g.globalAlpha *= q;
      if (on) ring(g, x, y, lerp(13, 19, hot) * q, hot > .5 ? sty(WHITE, 3.4, .3) : sty(pal.ink, 3, .3)); else { g.globalAlpha *= .35; g.beginPath(); g.arc(x, y, 4, 0, TAU); g.fillStyle = pal.ink; g.fill(); }
      g.restore();
    }
    const xr = cx + Math.cos(a) * 424, yr = cy + Math.sin(a) * 424, col = hot > .5 ? WHITE : pal.ink;
    pill(g, xr - 32, yr - 32, 64, 64, 20, sty(col, 3, .16), false); tx(DATOS.dias[j].n.slice(0, 2), xr, yr + 2, 27, { w: 800, col });
  }
  pill(g, cx - 60, cy - 60, 120, 120, 40, st); sign(g, "dia", cx - 40, cy - 40, 80, 80, sty(pal.ink, 3));
  g.beginPath(); g.roundRect(cx - 44, cy - 466, 88, 392, 40); g.lineWidth = 3; g.strokeStyle = WHITE; g.stroke();          // the fixed marker: today's column
  for (let z = 1; z <= 7; z++) tx(String(z), cx - 68, cy - 112 - (z - 1) * 44, 22, { w: 800 });
  g.restore();
  etiqueta(t, 5, "RUEDA"); tx("La semana de la rotación", 540, 250, 54, { wide: true, ...ent(t, .2) });
  let kt = 0; while (kt < 6 && t >= paso(kt + 1) + .1 - 1e-6) kt++;
  const d = DATOS.dias[kt], a = Math.min(kt ? prog(t, paso(kt) + .23, .33) : ent(t, .9).a, kt < 6 ? 1 - prog(t, paso(kt + 1), .1) : 1);
  tx(d.n, 540, 1400, 96, { wide: true, a }); tx("Zonas con corte: " + lista(d.z), 540, 1505, 40, { a });
});

/* 06 · Relieve. The common ground itself: the wrapped backgrounds are one height per pixel through a colour ramp, and a
   carving is a height too. The drifting bands take a block's relief as their heights, then another's. */
const R_A = { lay: 0, main: "llave", pre: "cuentas", top: 1, feet: 1 }, R_B = { lay: 1, main: "tinaco", alt: "cara", top: 2, feet: 0 }, RELIEVE = {};
function alturas(sp) {
  const key = JSON.stringify(sp); if (RELIEVE[key]) return RELIEVE[key];
  const a = document.createElement("canvas"); a.width = 270; a.height = 480; const c = a.getContext("2d"); c.fillStyle = "#000"; c.fillRect(0, 0, 270, 480);
  block(c, sp, 27, 112, 186, { ink: "#000", lw: 3.4, fill: "#fff" });          // cushions high, carved lines low
  const b = document.createElement("canvas"); b.width = 270; b.height = 480; const d = b.getContext("2d"); d.fillStyle = "#000"; d.fillRect(0, 0, 270, 480); d.globalCompositeOperation = "lighter";
  for (const [r, w] of [[1.2, .45], [5, .3], [13, .25]]) { d.filter = `blur(${r}px)`; d.globalAlpha = w; d.drawImage(a, 0, 0); }
  const px = d.getImageData(0, 0, 270, 480).data, h = new Float32Array(270 * 480); for (let i = 0; i < h.length; i++) h[i] = px[i * 4] / 255;
  return RELIEVE[key] = h;
}
escena("relieve", 7, "lavender", t => {
  const pal = PAL.lavender, A = alturas(R_A), B = alturas(R_B), m1 = ioC(prog(t, .9, 1.3)), m2 = ioC(prog(t, 3.9, 1.1));
  campo(pal, (u, v, i, j) => { const s = lobulo(t, u, v, .34, .42, .8), h = lerp(A[j * 270 + i], B[j * 270 + i], m2); return [lerp(s[0], h * 2.3 - t * .1 + .2, m1), lerp(s[1], smooth(.04, .3, h), m1)]; }, true);
  etiqueta(t, 6, "RELIEVE");
  tx(["Las bandas del fondo", "toman la forma del glifo."], 540, 1400, 40, ent(t, 2.3));
  tx("Una altura por pixel, pasada por una rampa de color.", 540, 1560, 30, ent(t, 4.9));
});

/* 07 · Cincel. Text entrances as carving: six blocks appear part by part in reading order, chips fly, a dashed line runs the
   path. Maya inscriptions were most often written in columns two glyphs wide, each pair read left to right, top to bottom. */
const M7 = [{ lay: 0, main: "tinaco", pre: "cuentas", top: 1, feet: 0 }, { lay: 1, main: "llave", alt: "cara", top: 0, feet: 0 }, { lay: 2, main: "gota", feet: 1, top: 0 },
  { lay: 0, main: "cubeta", pre: "rizos", top: 2, feet: 0 }, { lay: 0, main: "lluvia", pre: "aros", top: 0, feet: 1 }, { lay: 1, main: "garrafon", alt: "ola", top: 1, feet: 0 }];
escena("cincel", 7, "coral", t => {
  const pal = PAL.coral, st = sty(pal.ink, 7), S = 300, BW = S * 1.16, X = [150, 582], Y = [380, 740, 1100]; bandas(pal, t, 1.09, .6, .4, null, .6);
  etiqueta(t, 7, "CINCEL");
  const pos = k => [X[k % 2], Y[Math.floor(k / 2)]], t0 = k => .5 + k * .62;
  g.save(); g.strokeStyle = pal.ink; g.globalAlpha = .5; g.lineWidth = 3; g.setLineDash([3, 13]); g.lineCap = "round"; g.beginPath(); g.moveTo(X[0] + BW / 2, Y[0] + S / 2);
  for (let k = 1; k < 6; k++) { const q = prog(t, t0(k) - .3, .3), a = pos(k - 1), b = pos(k); if (q > 0) g.lineTo(lerp(a[0], b[0], q) + BW / 2, lerp(a[1], b[1], q) + S / 2); }
  g.stroke(); g.restore();
  for (let k = 0; k < 6; k++) {
    const [x, y] = pos(k), tau = t - t0(k); if (tau <= 0) continue;
    block(g, M7[k], x, y, S, st, prog(t, t0(k), .6));
    const r = rnd(70 + k);
    for (let j = 0; j < 10; j++) { const a = -Math.PI * (.15 + .7 * r()), v = 260 + 420 * r(), ox = x + BW * r(), oy = y + S * (.2 + .6 * r()), u = tau - r() * .4, rad = 4 + 5 * r(); if (u <= 0 || u >= .5) continue;
      g.save(); g.globalAlpha = 1 - u / .5; ring(g, ox + Math.cos(a) * v * u, oy + Math.sin(a) * v * u + 900 * u * u, rad, sty(pal.ink, 2)); g.restore(); }
    const na = prog(t, t0(k) + .35, .2); if (na > 0) { g.save(); g.globalAlpha = na; numeral(g, k + 1, k % 2 ? x + BW + 14 : x - 94, y + S / 2 - 45, 80, 90, sty(pal.ink, 3, .3)); g.restore(); }
  }
  tx(["Se lee por pares de columnas:", "de izquierda a derecha y de arriba abajo."], 540, 1500, 40, ent(t, 4.5));
});

/* 08 · Mosaico. The collage (wrapped): tiles fade in at 90 % and settle, one every 50 ms, one big tile tilted 8°; a compact
   list fades up under them 0.10, 0.25, 0.30, 0.45 and 0.52 s after its start, a hint line 1.1 s after it. */
const T8 = (() => { const out = [{ x: 22, y: 499, w: 405, rot: -8, s: "tinaco" }], n = ["gota", "llave", "cubeta", "lluvia", "garrafon", "ola", "tubo", "dia", "campana", "luna", "cara"]; let i = 0;
  for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) out.push({ x: 446 + c * 206, y: 499 + r * 206, w: 198, s: n[i++] });
  for (let c = 0; c < 5; c++) out.push({ x: 28 + c * 206, y: 911, w: 198, s: n[i++] }); return out; })();
const L8 = [["tinaco", "Tinaco"], ["cubeta", "Cubeta"], ["llave", "Llave"], ["garrafon", "Garrafón"], ["gota", "Gota"]], L8_T = [.1, .25, .3, .45, .52];
escena("mosaico", 6.5, "lime", t => {
  const pal = PAL.lime; bandas(pal, t, -.02, .3, .44);
  etiqueta(t, 8, "MOSAICO"); tx("Signos de la rotación", 540, 330, 54, { wide: true, ...ent(t, .2) });
  T8.forEach((q, i) => { const p = outC(prog(t, .5 + i * .05, .25)); if (p <= 0) return; const s = .9 + .1 * p, cx = q.x + q.w / 2, cy = q.y + q.w / 2, st = { ink: GROUND, lw: q.w * .028, fill: pal.ramp[1 + i % 5] };
    g.save(); g.globalAlpha = p; g.translate(cx, cy); g.rotate((q.rot || 0) * Math.PI / 180); g.scale(s, s); g.translate(-cx, -cy);
    pill(g, q.x, q.y, q.w, q.w, q.w * .2, st); sign(g, q.s, q.x + q.w * .17, q.y + q.w * .17, q.w * .66, q.w * .66, st); g.restore(); });
  L8.forEach((q, i) => { const e = ent(t, 1.4 + L8_T[i]), y = 1215 + i * 73; g.save(); g.globalAlpha = e.a; g.translate(0, e.dy);
    pill(g, 318, y - 28, 56, 56, 16, sty(pal.ink, 2.4), false); sign(g, q[0], 327, y - 19, 38, 38, sty(pal.ink, 2.2)); tx(q[1], 400, y + 2, 46, { wide: true, al: "left" }); g.restore(); });
  tx("Signos inventados para esta prueba. No son escritura maya.", 540, 1640, 30, ent(t, 2.5));
});

/* 09 · Tanda. A week of the rotation as a wall of 7 zones by 7 days: the blocks fill from the bottom like a rising level,
   then each day's cuts drain and the count rolls (wrapped rolling number). Zone heads are bar-and-dot numerals. */
escena("tanda", 7.5, "lavender", t => {
  const pal = PAL.lavender, x0 = 150, y0 = 520, px = 126, py = 118, cw = 116, ch = 100, nivel = prog(t, .7, 1.1); bandas(pal, t, -.04, .7, .4);
  etiqueta(t, 9, "TANDA"); tx("Una semana de rotación", 540, 250, 54, { wide: true, ...ent(t, .2) });
  tx("ZONA", 84, 446, 22, { w: 800, ls: 3, a: prog(t, .4, .2) });
  for (let z = 0; z < 7; z++) { const a = prog(t, .4 + z * .04, .2); if (a > 0) { g.save(); g.globalAlpha = a; numeral(g, z + 1, x0 + z * px + 18, 400, 80, 92, sty(pal.ink, 3, .3)); g.restore(); } }
  let v = 0;
  for (let r = 0; r < 7; r++) {
    tx(DATOS.dias[r].n.slice(0, 3).toUpperCase(), 84, y0 + r * py + ch / 2, 26, { w: 800, a: prog(t, .5 + r * .04, .2) });
    for (let z = 0; z < 7; z++) {
      const x = x0 + z * px, y = y0 + r * py, on = DATOS.dias[r].z.includes(z + 1), a = prog(t, .45 + (r + z) * .03, .2); if (a <= 0) continue;
      const vac = on ? prog(t, 2.2 + r * .55 + z * .03, .3) : 0, lleno = clamp(nivel * 8.5 - (6 - r) - z * .12) * (1 - inQ(vac)); v += vac;
      g.save(); g.globalAlpha = a * (on ? lerp(1, .55, vac) : 1);
      g.beginPath(); g.roundRect(x, y, cw, ch, 26); g.fillStyle = mix(BG, hex(pal.ink), .08); g.fill();
      if (lleno > 0) { g.save(); g.clip(); g.fillStyle = pal.ramp[1 + (r + z) % 3]; g.fillRect(x, y + ch * (1 - lleno), cw, ch * lleno); g.restore(); }
      g.beginPath(); g.roundRect(x, y, cw, ch, 26); g.lineWidth = 3.5; g.strokeStyle = pal.ink; g.stroke(); g.beginPath(); g.roundRect(x + 8, y + 8, cw - 16, ch - 16, 18); g.lineWidth = 1.6; g.stroke();
      sign(g, "gota", x + 30, y + 14, cw - 60, ch - 28, { ink: lleno > .55 ? GROUND : pal.ink, lw: 3, fill: "rgba(0,0,0,0)" });
      if (vac > 0 && vac < 1) { g.globalAlpha = a * (1 - vac); ring(g, x + cw / 2, y + ch + 46 * inQ(vac), 9, sty(pal.ink, 2.5, .4)); }
      g.restore();
    }
  }
  const e = ent(t, 2.1); rueda(v, 282, 1470, 130, { n: 2, ...e }); tx("de " + DATOS.casillas, 664, 1470, 130, { wide: true, ...e });
  tx("casillas con corte en una semana: 7 zonas por 7 días.", 540, 1600, 36, ent(t, 2.6));
});

/* 10 · Carta. The crate's rise, the card flip (0.25 s, fast first) and swipe (0.27 s, accelerating, 10°) and the sparkles one
   every 55 ms (wrapped). A card is an object: near-white on black with a side tab in the ramp. Front: a count and a block;
   back: what it says. */
const C10 = [{ num: 2, sp: { lay: 1, main: "dia", alt: "campana", top: 1, feet: 0 }, rot: "DOS DÍAS ANTES", nom: "Aviso" },
             { num: 1, sp: { lay: 1, main: "luna", alt: "campana", top: 2, feet: 0 }, rot: "LA NOCHE ANTES", nom: "Recordatorio" }];
const E10 = [[150, 520, 44], [930, 470, 60], [120, 1190, 70], [960, 1260, 52], [200, 380, 84], [900, 1420, 96], [80, 820, 110], [1000, 880, 120]];
escena("carta", 8, "coral", t => {
  const pal = PAL.coral, CW = 700, CH = 960, cx = 540, cy = 900, TW = 110; bandas(pal, t, -.03, .3, .42);
  etiqueta(t, 10, "CARTA"); tx("Así avisa el bot", 540, 280, 64, { wide: true, ...ent(t, .8) });
  const carta = (C, lado, sx, ox, oy, rot, a) => {
    if (a <= 0) return; g.save(); g.globalAlpha = a; g.translate(cx + ox, cy + oy); g.rotate(rot); g.scale(Math.max(.02, Math.abs(sx)), 1); g.translate(-CW / 2, -CH / 2);
    g.beginPath(); g.roundRect(0, 0, CW, CH, lado ? [34, 170, 34, 34] : [170, 34, 34, 34]); g.fillStyle = "#0c0c0c"; g.fill(); g.lineWidth = 2; g.strokeStyle = "#3a3a3a"; g.stroke();
    g.save(); g.clip(); const gr = g.createLinearGradient(0, 0, 0, CH); pal.ramp.forEach((c, k) => gr.addColorStop(k / 5, c)); g.fillStyle = gr; g.fillRect(lado ? 0 : CW - TW, 0, TW, CH);
    g.translate(lado ? TW / 2 : CW - TW / 2, lado ? 60 : 200); g.rotate(Math.PI / 2); tx("AGUA GDL", 0, 0, 44, { wide: true, al: "left", col: "#111" }); g.restore();
    const bx = lado ? TW : 0, mid = bx + (CW - TW) / 2, wst = sty(WHITE, 7, .1);
    if (!lado) { pill(g, mid - 115, 110, 230, 170, 52, wst); numeral(g, C.num, mid - 85, 128, 170, 134, sty(WHITE, 6, .3)); block(g, C.sp, mid - 232, 350, 400, wst); }
    else { tx(C.rot, mid, 380, 30, { col: WHITE, w: 800, ls: 4 }); tx(C.nom, mid, 480, C.nom.length > 8 ? 56 : 96, { wide: true, col: WHITE }); g.fillStyle = WHITE; g.fillRect(bx + 60, 580, CW - TW - 120, 3);
      g.save(); g.translate(mid, 720); pill(g, -70, -70, 140, 140, 40, sty(WHITE, 5, .1)); sign(g, "campana", -46, -46, 92, 92, sty(WHITE, 4, .1)); g.restore(); }
    g.restore();
  };
  const sube = (1 - outC(prog(t, 0, .85))) * 1300, f1 = outQ(prog(t, 1.9, .25)) * Math.PI, sw = prog(t, 3.5, .27), f2 = outQ(prog(t, 4.5, .25)) * Math.PI;
  for (const o of [36, 18]) { g.save(); g.globalAlpha = .5; g.beginPath(); g.roundRect(cx - CW / 2 + o, cy - CH / 2 + sube + o * .3, CW, CH, [170, 34, 34, 34]); g.fillStyle = "#0c0c0c"; g.fill(); g.strokeStyle = "#3a3a3a"; g.lineWidth = 2; g.stroke(); g.restore(); }
  carta(C10[1], f2 > Math.PI / 2 ? 1 : 0, Math.cos(f2), 0, sube, 0, 1);
  carta(C10[0], f1 > Math.PI / 2 ? 1 : 0, Math.cos(f1), -inQ(sw) * 1150, sube, -inQ(sw) * 10 * Math.PI / 180, 1 - inQ(sw));
  E10.forEach((s, i) => { const p = outC(prog(t, 5.2 + i * .055, .22)); if (p <= 0) return; g.save(); g.globalAlpha = p; g.translate(s[0], s[1]); g.scale(p, p); g.rotate(Math.PI / 4 * (1 - p));
    sign(g, "dia", -s[2] / 2, -s[2] / 2, s[2], s[2], sty(i % 2 ? WHITE : pal.ink, Math.max(2, s[2] * .035), .2)); g.restore(); });
  tx("Gratis, por Telegram: " + DATOS.bot, 540, 1500, 38, ent(t, 5.7));
});
