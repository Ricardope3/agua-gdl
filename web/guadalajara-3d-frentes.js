// guadalajara-3d-frentes.js: lo que cada familia le pone al frente de su casa: remate, marcos, protecciones, balcones, tejados, toldos, el cuarto que sale sobre la cochera, el medidor de la luz y las matas en botes.
// Lo llama guadalajara-3d-barrio.js casa por casa y se dibuja con sus piezas. Puerta, cochera y ventanas son las que ya puso guadalajara-3d-fachadas.js: aquí se les pone encima lo que falta.
// Copiado de fotos de Santa Tere, Oblatos y Jardín Real (KartaView, CC BY-SA 4.0); qué casa lleva qué, es un sorteo
"use strict";
window.__frentes = ({ mez, suerte, revuelve, CAL, CONCRETO, FIERRO, BARRO, TEJ, VERDES, FLOR }, l, D, p, pared, muro, ace) => {
  const { L, H, fa, u } = l, i = l.casa; if (fa !== 8 && fa !== 9 || L < 3 || H < 2.7 || H > 12) return;
  // pared(): 0 caja, 1 tubo, 4 mata; dibujos: 1 reja, 2 lámina, 3 teja, 4 hojas, 5 flores, 6 tabla, 7 luz de noche, 8 rayas. u: 0 frente abierto, 1 con reja, 2 a pie de banqueta
  const q = (k) => suerte(l.s, 60 + k), caja = (x, o, z, a, b, h, c, cls = 1, dib = 0, k, sy = 0, tx = 0, ty = 0) => pared(0, x, o, z, a, b, h, c, dib, k, cls, 0, tx, ty, 0, sy);
  // los pisos y las ventanas, como los reparte el relieve de los frentes
  const o8 = fa === 8, n = Math.max(1, Math.floor(L / (o8 ? 3.63 : 3.33) + .36)), an = L / n, b0 = o8 ? 3.1 : 3, p0 = o8 ? 2.87 : 2.83, np = Math.max(0, Math.floor((H - b0) / p0 + .5)), kk = H / (b0 + np * p0), fb = b0 * kk, fh = p0 * kk, hw = Math.min(an * .28, .85), hh = fh * .23;
  const A = D.l[i] * D.w[i] / 100, pre = A < 14 || Math.min(D.l[i], D.w[i]) < 24 ? 0 : H > 10 ? .9 : A > 650 ? .5 : Math.floor(25 + 75 * (revuelve(revuelve(D.cx[i] << 16 | D.cy[i]) + 7 | 0) >>> 8) / 16777216) / 100, T = H + pre;
  // la moldura contrasta con el muro: blanca o de cantera en los de color, pintada en los blancos
  const claro = muro[0] * .3 + muro[1] * .59 + muro[2] * .11 > .78, PIEDRA = [.79, .71, .59], r3 = q(3), BLANCO = [.975, .96, .92];
  const tr = !claro ? r3 < .74 ? BLANCO : r3 < .88 ? PIEDRA : mez(muro, [.25, .16, .14], .42) : u === 0 ? r3 < .4 ? BLANCO : r3 < .75 ? PIEDRA : mez(ace, CAL, .4) : r3 < .42 ? mez(ace, CAL, .1) : r3 < .66 ? [.72, .36, .27] : r3 < .84 ? [.31, .44, .58] : PIEDRA;
  const fi = q(4) < .62 ? FIERRO : q(4) < .82 ? [.93, .92, .89] : [.20, .36, .33], MADERA = [.45, .30, .21];

  // ---- el remate: alero de teja, cornisa, banda pintada, almenas o pretil escalonado ----
  const c = q(1), [ct, cc, cb, ca] = u === 0 ? [.60, .82, 1, 1] : u === 1 ? [.38, .66, .88, .92] : [.15, .48, .74, .84], teja = pre > .2 && c < ct;
  if (teja) { caja(L / 2, .05, T - .36, L, .10, .15, tr); caja(L / 2, .17, T - .04, L + .06, .68, .09, TEJ, 2, 3, undefined, -.42); caja(L / 2, -.15, T + .08, L + .04, .17, .12, mez(TEJ, BARRO, .5)); }
  else if (pre > .2 && c < cc) { caja(L / 2, .045, T - .31, L, .09, .13, tr, 1, 2); caja(L / 2, .09, T - .18, L + .02, .20, .10, tr); caja(L / 2, .13, T - .08, L + .06, .32, .12, tr, 2); }
  else if (pre > .2 && c < cb) { if (pre > .4) caja(L / 2, .02, H + .13, L, .05, pre - .2, claro ? tr : ace, 2); caja(L / 2, .03, T - .06, L + .04, .24, .11, claro ? BLANCO : tr); }
  else if (pre > .2 && c < ca) { const m = Math.max(3, Math.round(L / .92)), a = L / m; caja(L / 2, .05, T - .22, L, .12, .10, tr); for (let j = 0; j < m; j++) { caja((j + .5) * a, -.08, T - .02, a * .54, .2, .30, muro); caja((j + .5) * a, -.08, T + .28, a * .54 + .07, .27, .06, tr, 0); } }
  else if (pre > .2) { caja(L / 2, .04, T - .05, L + .04, .24, .09, tr); for (const [w, z] of [[.56, .32], [.30, .60]]) { caja(L / 2, -.07, T, L * w, .18, z, muro); caja(L / 2, -.05, T + z, L * w + .12, .28, .07, tr); } }

  // ---- el cuarto que sale sobre la cochera o sobre la banqueta ----
  let va = 1, vb = 0; if (np && !l.te && q(6) < [.55, .36, .22][u]) { let a = p.gw ? Math.floor(p.gx / an) : Math.floor(q(8) * n), b = a + 1; if (n > 2 && q(7) < .55) b < n ? b++ : a--; va = a * an + .14; vb = b * an - .14; const w = vb - va, x = (va + vb) / 2, o = u === 2 ? .62 : .95, z0 = fb - .17, z1 = fb + fh - .13, r = q(9);
    const cv = u === 0 ? r < .45 ? mez(muro, BLANCO, .7) : r < .72 ? [.56, .60, .64] : [.66, .52, .42] : r < .5 ? mez(muro, BLANCO, .4) : r < .8 ? ace : muro; caja(x, o / 2, z0, w, o, z1 - z0, cv, 2, u === 0 && r > .86 ? 6 : 0); caja(x, o / 2 + .02, z0 - .06, w + .06, o + .06, .1, tr);
    if (teja) { caja(x, o / 2 + .08, z1 + .07, w + .34, o + .42, .08, TEJ, 2, 3, undefined, -.30); } else caja(x, o / 2 + .03, z1, w + .16, o + .13, .12, tr, 2);
    const ww = Math.min(w * .62, 2.5), h = 1.32, z = fb + fh * .5 - h / 2, noche = q(10) < .5; caja(x, o + .02, z - .1, ww + .22, .06, h + .2, tr); caja(x, o + .05, z, ww, .05, h, [.20, .25, .29], 1, noche ? 7 : 0, [1, .80, .50]); for (const e of ww > 1.7 ? [-.17, .17] : [0]) caja(x + e * ww, o + .08, z, .05, .03, h, fi, 0); caja(x, o + .10, z - .17, ww + .34, .22, .08, tr);
    if (q(11) < .4) caja(x, o + .16, z - .05, ww + .1, .16, h * .62, fi, 0, 1); }

  // ---- marcos, tejaditos, protecciones y un balcón ----
  const e2 = q(2), marco = e2 < [.45, .52, .56][u], tejadito = !marco && e2 < [.75, .66, .66][u], guarda = q(12) < [.08, .34, .42][u]; let bal = np && q(13) < [.42, .30, .38][u] ? p.hay ? p.px : p.gw ? p.gx : an / 2 : -9; if (bal > va - .9 && bal < vb + .9) bal = -9;
  const una = (x, z, a, h, f) => { if (marco) { for (const e of [-1, 1]) caja(x + e * (a + .07), .035, z - h - .02, .13, .07, 2 * h + .04, tr, 0); caja(x, .05, z + h, 2 * a + .36, .10, .16, tr, 0); if (e2 < .2) caja(x, .06, z + h - .03, .16, .13, .25, tr, 0); } else if (tejadito) caja(x, .20, z + h + (f ? .16 : .11), 2 * a + .44, .44, .07, TEJ, 0, 3, undefined, -.42); else caja(x, .06, z + h + .03, 2 * a + .24, .13, .09, tr, 0);
    if (f && x === bal) { const w = 2 * a + .7, zp = z - h - .62; caja(x, .32, zp - .1, w, .66, .12, tr, 1); caja(x, .62, zp + .02, w - .04, .04, .92, fi, 0, 1); for (const e of [-1, 1]) caja(x + e * (w / 2 - .03), .32, zp + .02, .04, .60, .92, fi, 0, 1); for (let j = 0; j < 3; j++) if (q(30 + j) < .7) bote(x + (j - 1) * w * .3, .42, zp + .02, 40 + j * 4); }
    else if (f && guarda) caja(x, .10, z - h - .03, 2 * a + .1, .17, 2 * h + .08, fi, 0, 1); };
  // una mata en un bote: de lata pintada, de pintura o de barro
  const BOTES = [[.86, .30, .24], [.24, .45, .66], [.95, .74, .28], [.92, .91, .87], BARRO, [.36, .58, .42]], bote = (x, o, z, k) => { const r = q(k), g = .19 + .08 * q(k + 1), t = q(k + 2); pared(1, x, o, z, g, g, g * 1.05, BOTES[Math.floor(r * 5.99)], 0, undefined, 0, 0, .12, .12); pared(4, x, o, z + g * .8, g * (1.7 + t), g * (1.7 + t), g * (1.5 + 1.6 * t), VERDES[Math.floor(t * 4.99)], t < .6 ? 5 : 4, FLOR[Math.floor(q(k + 3) * 5.99)], 0, r * 6); };
  for (let j = 0; j < n; j++) { const x = (j + .5) * an; if (!(p.hay && Math.abs(x - p.px) < .1) && !(p.gw && Math.abs(x - p.gx) < .1)) una(x, 1.55, .62, .62, 0); for (let f = 0; f < np; f++) if (f || x < va || x > vb) una(x, fb + fh * (f + .54), hw, hh, f + 1); }

  // ---- sobre la puerta y la cochera: tejado de teja con ménsulas, o toldo de rayas ----
  const x0 = Math.min(p.hay ? p.px - .8 : 1e3, p.gw ? p.gx - p.gw - .22 : 1e3), x1 = Math.max(p.hay ? p.px + .8 : -1e3, p.gw ? p.gx + p.gw + .22 : -1e3), t = q(14);
  if (x1 > x0 && !l.te && fb > 2.95 && (x1 < va || x0 > vb || vb < va)) {
    if (t < [.55, .45, .30][u]) { const a = Math.max(.02, x0), b = Math.min(L - .02, x1), x = (a + b) / 2; caja(x, .44, 2.70, b - a, .96, .09, TEJ, 1, 3, undefined, -.42); caja(x, .05, 2.90, b - a, .12, .10, mez(TEJ, BARRO, .5)); caja(x, .88, 2.42, b - a - .04, .08, .10, MADERA, 1); for (const e of b - a > 3 ? [a + .1, x, b - .1] : [a + .1, b - .1]) { caja(e, .44, 2.44, .09, .86, .10, MADERA, 0); caja(e, .30, 2.18, .08, .56, .09, MADERA, 0, 0, undefined, .8); } }
    else if (u === 2 && t < .56) { const [a, b] = p.gw ? [p.gx - p.gw - .1, p.gx + p.gw + .1] : [x0, x1], x = (a + b) / 2, k = [[.17, .47, .36], [.86, .38, .50], [.20, .42, .66], [.80, .27, .23]][Math.floor(q(15) * 3.99)]; caja(x, .56, 2.62, b - a, 1.12, .05, k, 1, 8, BLANCO, -.42); caja(x, 1.11, 2.20, b - a, .03, .22, k, 1, 8, BLANCO); } }

  // ---- la moldura del guardapolvo, sin cruzar puertas ----
  const seg = [[0, L]]; for (const [a, b] of [p.hay && [p.px - .64, p.px + .64], p.gw && [p.gx - p.gw - .1, p.gx + p.gw + .1]].filter(Boolean)) for (let j = seg.length; j--;) { const [e, f] = seg[j]; if (b < e || a > f) continue; seg.splice(j, 1); if (a > e + .1) seg.push([e, a]); if (f > b + .1) seg.push([b, f]); } for (const [a, b] of seg) caja((a + b) / 2, .03, .82, b - a, .07, .08, tr, 0);

  // ---- junto a la puerta: farol y medidor de la luz con su tubo; en la esquina, la bajada del agua de lluvia ----
  if (p.hay) { const s = p.gw && p.gx > p.px ? -1 : 1, xf = p.px - s * .78; let xm = p.px + s * (an / 2 - .02); if (xm < .3 || xm > L - .3 || xm > va && xm < vb) xm = p.px - s * (an / 2 - .02); // entre dos ventanas, para que el tubo suba sin cruzar nada
    if (marco) { for (const e of [-1, 1]) caja(p.px + e * .60, .035, 0, .14, .07, 2.2, tr, 0); if (x1 < x0 || t >= .55) caja(p.px, .05, 2.40, 1.5, .10, .14, tr, 0); }
    if (q(16) < .55 && xf > .1 && xf < L - .1) { caja(xf, .10, 1.80, .11, .11, .24, [1, .94, .80], 0, 7, [1, .86, .58], 0, .3, .3); caja(xf, .09, 2.04, .19, .19, .05, FIERRO, 0, 0, undefined, 0, -.4, -.4); }
    if (u && q(17) < .62 && xm > .3 && xm < L - .3 && !(xm > va && xm < vb)) { caja(xm, .09, 1.32, .27, .18, .42, [.63, .65, .64], 0); pared(1, xm, .05, 1.72, .055, .055, T + .55 - 1.72, [.60, .61, .60], 0, undefined, 0); caja(xm, .11, T + .50, .09, .20, .09, [.42, .43, .43], 0); } }
  if (u && q(18) < .5) { const x = q(19) < .5 ? .16 : L - .16; pared(1, x, .075, .12, .10, .10, H - .2, q(20) < .6 ? BARRO : mez(muro, CONCRETO, .5), 0, undefined, 0); caja(x, .09, H - .14, .20, .17, .20, CONCRETO, 0); }
  // botes con matas en el pretil de las casas de un piso
  if (u && !np && !teja && c < cb && pre > .2 && q(21) < .34) { const m = 3 + Math.floor(q(22) * 4), d = Math.min(.75, (L - 1.2) / m), x = .6 + q(23) * Math.max(0, L - 1.2 - m * d); for (let j = 0; j < m; j++) if (q(70 + j) < .85) bote(x + (j + .5) * d, -.06, T + .05, 80 + j * 4); }
};
