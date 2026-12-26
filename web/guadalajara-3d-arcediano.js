// El puente colgante de Arcediano, en el fondo de la barranca, para /guadalajara-3d. Usa las piezas de guadalajara-3d-templos3.js.
// Las torres, los cables, el barandal de equis, la duela, las bardas y los pilares de las entradas copian fotos de Wikimedia Commons del 20 de octubre de 2013 y del 26 de marzo de 2024. Dónde está y su rumbo salen de OpenStreetMap; los 71 metros entre torres, del estimado de Bridgemeister. Lo ancho y lo alto se estimaron con la perspectiva, y lo alto del piso sobre el río, con el relieve.
(window.__templosMas ||= []).push(({ por, al, FIERRO }) => {
  const { PI, SQRT2, max, min, abs, sin, cos, hypot } = Math, { mas3 } = window.__masCantera, MAMP = 7, SILLAR = 8;
  const X = 5562.4, Y = 7998.4, A = -1.9857, L = 78.9; // v corre de la orilla norte a la sur; u, río arriba o río abajo
  const PORFIDO = [.60, .29, .25], MAMPOSTERIA = [.70, .50, .44], TAPA = [.60, .56, .50], CORNISA = [.52, .47, .41], EMPEDRADO = [.50, .51, .53], MADERA = [.56, .40, .24], RIEL = [.62, .45, .27], CABLE = [.44, .47, .49], TIRANTE = [.27, .17, .14], PLACA = [.17, .17, .18];
  const D = 4.1, T0 = 4, T1 = L - 4, UT = 2.3, ZC = D + 6.95, N = 29, V0 = T0 + 1, V1 = T1 - 1; // el piso, las torres, el cable y los tramos del barandal
  const piso = (v) => D + .55 * (1 - ((2 * v - L) / (V1 - V0)) ** 2), rampa = (d, w) => D + .02 + (d < 0 ? .06 * max(0, w) : 0), cable = (v) => { const q = (2 * v - L) / (T1 - T0); return D + 1.95 + (ZC - D - 1.95) * q * q; };
  const puente = (h, det) => {
    const { K, plano, viga, torno } = mas3(h, det), G = PI / 4, cuadro = (u, v, F, k, m) => torno(u, v, F.map(([z, r, ...o]) => [z, r * SQRT2, ...o]), 4, k, m, G);
    const LADO = [-1, 1].map((s) => [s, plano([s * 1.5, 0], [s * 1.5, L]), plano([s * UT, 0], [s * UT, L])]);
    // las cuatro torres de cantera roja: zócalo, moldura a media altura, cornisa y punta
    for (const s of [-1, 1]) for (const v of [T0, T1]) { cuadro(s * UT, v, [[-6, .98], [D - .1, .96], [D + .75, .92], [D + .85, .82], [D + 3.05, .74], [D + 3.05, .88], [D + 3.25, .88], [D + 3.25, .73], [D + 6.7, .60], [D + 6.7, .72], [D + 6.85, .86], [D + 7.12, .86]], PORFIDO, SILLAR); cuadro(s * UT, v, [[D + 7.12, .80], [D + 7.3, .62], [D + 7.85, .01]], por(PORFIDO, 1.08), 0); }
    // cada orilla: el macizo de piedra, su rampa empedrada, las bardas y los dos pilares; w cuenta desde la torre hacia tierra
    for (const [v, d] of [[T0, -1], [T1, 1]]) { const y = (w) => v + d * w;
      const W1 = d > 0 ? 21 : 14, e14 = rampa(d, 14) - D, y0 = min(y(-1.4), y(W1)), y1 = max(y(-1.4), y(W1)); K(-3.45, 3.45, y0, y1, -7, D, MAMPOSTERIA, MAMP);
      for (const [a, b] of [[-1.4, 0], [0, 22]]) { const A = [-2.7, y(a), rampa(d, a)], B = [2.7, y(a), rampa(d, a)], F = [2.7, y(b), rampa(d, b)], E = [-2.7, y(b), rampa(d, b)]; d > 0 ? h.cuad(A, B, F, E, EMPEDRADO, MAMP) : h.cuad(B, A, E, F, EMPEDRADO, MAMP); }
      for (const s of [-1, 1]) { const P = plano([s * 2.35, y(.9)], [s * 2.75, y(13.6)]), g = .28, H = D + 1.35, I = H + e14 + .2; // la barda, con su lomo de dos aguas
        const cara = (e) => h.cuad(P(0, D - .3, e), P(P.L, D - .3, e), P(P.L, I, e), P(0, H, e), MAMPOSTERIA, MAMP); cara(-g); cara(g); for (const e of [-g, g]) h.cuad(P(0, H, e * 1.12), P(P.L, I, e * 1.12), P(P.L, I + .24, 0), P(0, H + .24, 0), TAPA, MAMP);
        const u = s * 2.95, w = y(14.1); cuadro(u, w, [[-4, .5], [D + e14 + 2.0, .47]], por(MAMPOSTERIA, .74), MAMP); cuadro(u, w, [[D + e14 + 2.0, .5], [D + e14 + 2.12, .64], [D + e14 + 2.2, .82], [D + e14 + 2.36, .84]], CORNISA, 0); cuadro(u, w, [[D + e14 + 2.36, .80], [D + e14 + 3.0, .03]], TAPA, MAMP);
        // el alero de la barda que se abre hacia la explanada
        const Q = plano([s * 3.3, y(14.4)], [s * 6.6, y(18.4)]), F = (t) => D + e14 + 1.4 + (d < 0 ? .22 : -.08) * t; for (const e of [-.3, .3]) { h.cuad(Q(0, -4, e), Q(Q.L, -4, e), Q(Q.L, F(Q.L), e), Q(0, F(0), e), MAMPOSTERIA, MAMP); h.cuad(Q(0, F(0), e), Q(Q.L, F(Q.L), e), Q(Q.L, F(Q.L) + .22, 0), Q(0, F(0) + .22, 0), TAPA, MAMP); } h.cuad(Q(Q.L, -4, -.3), Q(Q.L, -4, .3), Q(Q.L, F(Q.L), .3), Q(Q.L, F(Q.L), -.3), MAMPOSTERIA, MAMP);
        // el tirante de atrás, de la punta de la torre al ancla detrás del pilar
        const R = plano([s * UT, v], [s * 2.6, y(12.6)]); viga(R, 0, ZC, R.L, D + e14 + 1.25, .11, -.055, .055, CABLE); } }
    // la duela: tablas atravesadas sobre sus vigas
    const n = det ? 138 : 14, dv = (V1 - V0) / n; for (let i = 0; i < n; i++) { const a = V0 + i * dv, b = a + dv * (det ? .955 : 1), k = det ? por(MADERA, .84 + .3 * al(i * 1.7)) : MADERA, za = piso(a), zb = piso(b); h.cuad([-1.5, a, za], [1.5, a, za], [1.5, b, zb], [-1.5, b, zb], k); }
    const b0 = 14, db = (V1 - V0) / b0; for (let i = 0; i < b0; i++) { const a = V0 + i * db, b = a + db, za = piso(a) - .07, zb = piso(b) - .07; h.cuad([-1.5, b, zb], [1.5, b, zb], [1.5, a, za], [-1.5, a, za], por(MADERA, .5)); }
    // el barandal de equis, con su pasamanos, sus placas de fierro y los tirantes que cuelgan del cable
    const p = (V1 - V0) / N; for (const [s, P, C] of LADO) for (let i = 0; i <= N; i++) { const a = V0 + i * p, b = a + p, za = piso(a), zb = piso(b);
      if (i < N) { viga(P, a, za + 1.05, b, zb + 1.05, .13, -.11, .11, por(RIEL, i % 2 ? .97 : 1.05)); viga(P, a, za - .22, b, zb - .22, .24, -.07, .07, por(MADERA, .8)); viga(P, a, za + .02, b, zb + .95, .11, -.05, .01, RIEL); viga(P, a, za + .95, b, zb + .02, .11, -.01, .05, por(RIEL, .86)); const m = (a + b) / 2, zm = (za + zb) / 2; if (det) K(s * 1.5 - .06, s * 1.5 + .06, m - .09, m + .09, zm + .44, zm + .64, PLACA); }
      if (det) K(s * 1.5 - .07, s * 1.5 + .07, a - .06, a + .06, za - .1, za + 1.06, PLACA); const zc = cable(a); if (i && i < N) viga(C, a - .015, za - .3, a + .015, zc, .001, -.018, .018, TIRANTE), h.cuad(C(a - .02, za - .3), C(a + .02, za - .3), C(a + .02, zc), C(a - .02, zc), TIRANTE), det && K(s * UT - .07, s * UT + .07, a - .07, a + .07, zc - .08, zc + .16, PLACA);
      if (s > 0) K(-UT - .15, UT + .15, a - .1, a + .1, za - .42, za - .2, por(MADERA, .66)); }
    // el cable de cada lado
    const c = det ? 40 : 18, dc = (T1 - T0) / c; for (const [, , P] of LADO) for (let i = 0; i < c; i++) { const a = T0 + i * dc; viga(P, a, cable(a), a + dc, cable(a + dc), .13, -.065, .065, CABLE); }
    return h; };
  // por dónde se camina: la duela y las dos rampas; el barandal, las bardas, los pilares y los aleros no dejan pasar
  const S = sin(A), Q = cos(A), en = (u, v) => [X + u * S + v * Q, Y - u * Q + v * S], de = (x, y) => { const a = x - X, b = y - Y; return [a * S - b * Q, a * Q + b * S]; };
  const alto = (x, y) => { if (abs(x - X + 16) > 60 || abs(y - Y + 36) > 70) return -99; const [u, v] = de(x, y), l = v < T0 + 1.4 ? T0 - v : v - T1, d = v < L / 2 ? -1 : 1; if (l < -1.4) return abs(u) < 1.55 ? piso(v) + .02 : -99; return l < 22 && abs(u) < (l < 14.8 ? 2.8 : 2.7) ? rampa(d, l) : -99; };
  const MUROS = [-1, 1].flatMap((s) => [[s * 1.5 - .1, s * 1.5 + .1, V0, V1, 14], ...[[T0, -1], [T1, 1]].flatMap(([v, d]) => { const f = (a, b, c, e, h) => [min(a * s, b * s), max(a * s, b * s), min(v + d * c, v + d * e), max(v + d * c, v + d * e), h]; return [f(1.4, 3.3, -1, 1, 14), f(2.15, 3.45, .9, 13.5, 9), f(2.4, 3.5, 13.5, 14.7, 9)]; })]);
  (window.__vidaMas ||= []).push(({ C }) => { const z = C.altura(X, Y) + .05;
    C.libres.push([[-7, -15], [7, -15], [7, 7], [-7, 7]].map((q) => en(...q)), [[-7, L - 7], [7, L - 7], [7, L + 17], [-7, L + 17]].map((q) => en(...q)), Object.assign([[-3.4, 5], [3.4, 5], [3.4, L - 5], [-3.4, L - 5]].map((q) => en(...q)), { campo: true }));
    (C.altos ||= []).push((x, y) => { const e = alto(x, y); return e < -9 ? 0 : max(0, z + e - C.altura(x, y)); });
    C.solidos.push((x0, y0, x1, y1, pon) => { for (const [v, d] of [[T0, -1], [T1, 1]]) for (const s of [-1, 1]) { const [a, b] = en(s * 3.3, v + d * 14.4), [c, e] = en(s * 6.6, v + d * 18.4), x = (a + c) / 2, y = (b + e) / 2, l = hypot(c - a, e - b); if (x >= x0 && x < x1 && y >= y0 && y < y1) pon(x, y, l / 2, .3, (c - a) / l, (e - b) / l, 6, 0); } });
    return () => ({}); });
  return [{ n: "tem_arcediano", hace: puente, x: X, y: Y, a: A, r: 62, alto: D + 8, nombre: "Puente de Arcediano", punta: [0, L / 2], marco: [-7, 7, -18, L + 18.5], bulto: [], muros: MUROS, luz: [[0, T0 - 4, 17, 1], [0, L * .2, 17, .3], [0, L * .4, 17, .3], [0, L * .6, 17, .3], [0, L * .8, 17, .3], [0, T1 + 4, 17, 1]] }];
});
