// El Pájaro de Fuego, de Mathias Goeritz, y la caja de agua de la avenida Arcos, para /guadalajara-3d. Usa las piezas de guadalajara-3d-templos3.js y los planta guadalajara-3d-templos.js; se carga entre los dos.
// El pájaro sale de resolver a la vez cinco fotos (tres de 2015, una de 2022 y una de prensa de 2023) con la foto aérea; el color es el de 2023. La caja copia de frente una foto de 2022; los costados y el fondo son a ojo.
(window.__templosMas ||= []).push(({ por, al, PIEDRA, SILLAR, NEGRO, FIERRO }) => {
  const { PI, sin, cos } = Math, { mas3 } = window.__masCantera;

  // ---- el pájaro: u al oriente a lo largo de la losa, v al norte (la calle queda en v negativa) ----
  const XP = -3726.8, YP = -214.05, AP = PI / 2 + 10 * PI / 180, ROJO = [.85, .29, .15], E = .32, FIN = 5.65, COLA = 3.8, DOB = 31 * PI / 180, HM = 3.44;
  const ORILLA = [[-10.66, 5.94], [.26, 3.6], [5.2, 0], [5.2, -.8], [FIN, -.8], [FIN, HM], [3.36, HM], [2.93, 5.39], [10.67, 6.21], [1.4, 8.23], [-2.82, 12.51], [-2.65, 11.59], [-3.57, 12.22], [-1.22, 6.83]];
  const TRI = [[0, 1, 13], [13, 9, 11], [9, 10, 11], [13, 11, 12], [1, 6, 7], [1, 7, 9], [1, 9, 13], [7, 8, 9], [1, 2, 6], [2, 5, 6], [2, 3, 4], [2, 4, 5]];
  const pajaro = (h, det) => { const k = ROJO, P = (i, v) => [ORILLA[i][0], v, ORILLA[i][1]];
    for (const [a, b, c] of TRI) { h.tri(P(a, 0), P(b, 0), P(c, 0), k); h.tri(P(c, E), P(b, E), P(a, E), k); }
    ORILLA.forEach((_, i) => { const j = (i + 1) % ORILLA.length; h.cuad(P(i, 0), P(i, E), P(j, E), P(j, 0), por(k, ORILLA[j][0] < ORILLA[i][0] ? 1.05 : .9)); });
    // la cola, doblada hacia atrás
    const G = mas3(h, det), A = [FIN, 0], B = [FIN + COLA * cos(DOB), COLA * sin(DOB)], F = G.plano(A, B), D = G.plano(B, A); G.caja(F, 0, F.L, -.8, HM, 0, E, por(k, .97)); h.cuad(D(0, -.8, -E), D(D.L, -.8, -E), D(D.L, HM, -E), D(0, HM, -E), por(k, .97));
    // el apoyo: una cuña atravesada, que recibe la panza y asoma hacia la calle
    const a = [-.17, -3.01, 5.27], b = [.17, -3.01, 5.27], c = [-.29, -1.16, -.8], d = [.29, -1.16, -.8], e = [-.64, 6.93, -.8], f = [.64, 6.93, -.8]; p = [-.33, 0, 3.8], q = [.33, 0, 3.8]; h.cuad(c, d, b, a, por(k, 1.04)); h.tri(e, c, a, k); h.tri(e, a, p, k); h.tri(d, f, q, k); h.tri(d, q, b, k); h.cuad(f, e, p, q, k); h.cuad(q, p, a, b, k);
    // las tablas de la cimbra, marcadas en el concreto
    if (det) for (let i = 0; i < 40; i++) { const z = .28 + i * .31, X = []; ORILLA.forEach(([x, y], n) => { const [p, q] = ORILLA[(n + 1) % ORILLA.length]; if ((y <= z) !== (q <= z)) X.push(x + (p - x) * (z - y) / (q - y)); }); X.sort((p, q) => p - q);
      for (let n = 0; n + 1 < X.length; n += 2) for (let x = X[n] + .12 + al(i * 7 + n) * .6, j = 0; x < X[n + 1] - .5; j++) { const l = Math.min(X[n + 1] - .12 - x, 1.4 + 2.6 * al(i * 13 + j * 5 + n)); if (l < .3) break; for (const s of [0, 1]) { const v = s ? E + .012 : -.012, q = [[x, v, z], [x + l, v, z], [x + l, v, z + .028], [x, v, z + .028]]; h.cuad(...(s ? q.reverse() : q), por(k, .84 + .08 * al(i + j * 3))); } x += l + .25 + al(i * 3 + j) * .9; } }
    return h; };

  // ---- la caja de agua: una fortaleza chica de cantera; u al norte, v al poniente ----
  const XC = -3734.9, YC = -13.1, AC = PI + .05, AN = 3.15, FO = 5.3, CEN = 1.12, HUN = .42;
  const OCRE = [.71, .63, .495], ZOC = [.40, .33, .31], TIN = [.50, .355, .33], GRIS = [.585, .535, .44], PLACA = [.63, .575, .46], CLARA = [.83, .72, .60];
  const caja = (h, det) => { const G = mas3(h, det), { K, plano, caja, muro, lamina, anillo, torno } = G, N = [1, -1];
    // cada lado: el zócalo de piedra bruta, las hiladas que se van angostando, la faja roja, el muro, el friso y la cornisa
    const CONT = (s, f = HUN - s) => [[-AN - s, -s], [-CEN - s * .2, -s], [-CEN - s * .2, f], [CEN + s * .2, f], [CEN + s * .2, -s], [AN + s, -s], [AN + s, FO + s], [-AN - s, FO + s]];
    let antes = null; const nivel = (z0, z1, s0, s1, k, m, techo = 0) => { const f = z0 < 2.75 ? HUN + .1 : undefined, A = CONT(s0, f), B = CONT(s1, f); if (antes !== null && Math.abs(antes - s0) > .004) { const D = CONT(antes, f); A.forEach((p, i) => { const j = (i + 1) % 8; if (i === 2 && z0 < 2.75) return; const q = [[...D[i], z0], [...D[j], z0], [...A[j], z0], [...p, z0]]; h.cuad(...q, por(k, 1.05)); }); } antes = s1; A.forEach((p, i) => { const j = (i + 1) % 8, q = A[j]; if (i === 2 && z0 < 2.75 && !techo) return; h.cuad([...p, z0], [...q, z0], [...B[j], z1], [...B[i], z1], k, m); }); if (techo) for (const [a, b, c, d] of [[0, 1, 1, 0], [4, 5, 5, 4], [2, 3, 3, 2]].map(([i, j]) => [B[i], B[j], [B[j][0], FO + s1], [B[i][0], FO + s1]])) h.cuad([...a, z1], [...b, z1], [...c, z1], [...d, z1], por(k, 1.06)); };
    nivel(-.8, .72, .17, .15, ZOC, PIEDRA); nivel(.72, .80, .17, .13, por(TIN, .9), 0); nivel(.80, 1.5, .10, .03, OCRE, SILLAR); nivel(1.5, 1.68, .05, .05, TIN, 0); nivel(1.68, 2.76, 0, 0, OCRE, SILLAR); nivel(2.76, 3.68, 0, 0, OCRE, SILLAR); nivel(3.68, 3.76, .05, .05, por(TIN, 1.1), 0); nivel(3.76, 4.3, .02, .02, TIN, SILLAR); nivel(4.3, 4.4, .02, .20, por(TIN, .85), 0); nivel(4.4, 4.52, .22, .18, por(GRIS, .92), 0, 1); nivel(4.52, 4.72, .02, .02, GRIS, 0, 1);
    // el muro de en medio, hundido, con su puerta de arco y su reja
    const P = plano([-CEN - .06, HUN], [CEN + .06, HUN]), M = CEN + .06; { const a = .48, zs = 2.18; muro([-CEN - .06, HUN], [CEN + .06, HUN], -.8, 2.76, OCRE, SILLAR, [{ c: M, w: 2 * a, zb: .02, zs }], .5); lamina(P, M, 2 * a, -.02, zs, .49, por(ZOC, .62), PIEDRA, 0); lamina(P, M, 2 * a, zs, zs, .22, [.90, .82, .70]); anillo(P, M, zs, a - .09, a, .20, .24, [.78, .37, .27]);
      anillo(P, M, zs, a, a + .17, -.07, 0, TIN); for (const s of N) { for (let i = 0; i < 6; i++) caja(P, ...[M + s * a, M + s * (a + (i % 2 ? .22 : .17))].sort((p, q) => p - q), .02 + i * .34, .33 + i * .34, -.035, .12, por(TIN, .92 + .16 * al(i + s * 3)), 0); caja(P, ...[M + s * a, s > 0 ? 2 * M : 0].sort((p, q) => p - q), 2.05, 2.18, -.09, 0, por(TIN, 1.06)); }
      caja(P, M - a, M + a, 2.12, 2.18, .1, .16, FIERRO); caja(P, M - .02, M + .02, .02, 2.12, .1, .16, FIERRO); caja(P, M + .02, M + a, .05, .62, .12, .14, por(FIERRO, 1.3)); if (det) for (let i = 1; i < 14; i++) { const t = M - a + 2 * a * i / 14; caja(P, t - .009, t + .009, i > 7 ? .62 : .05, 2.12, .12, .14, FIERRO); } if (det) for (const z of [.62, 1.15, 1.65]) caja(P, M - a, M + a, z, z + .035, .115, .145, FIERRO);
      // los tubos que se ven adentro, blancos
      if (det) for (const [t, z] of [[-.27, .75], [-.08, .55]]) { const [x, y] = P(M + t, 0, .36); h.tubo(x, y, .02, z, .06, .06, 7, [.86, .85, .82]); h.bola(x, y, z, .085, .085, .085, 0, [.86, .85, .82], 0); } }
    // la clave, la placa con su año y el letrero
    h.cuad(P(M - .14, 2.7, -.06), P(M + .14, 2.7, -.06), P(M + .21, 3.17, -.06), P(M - .21, 3.17, -.06), CLARA); caja(P, M - .34, M + .34, 3.17, 3.44, -.09, 0, PLACA); caja(P, M - .27, M + .27, 3.44, 3.55, -.11, 0, por(PLACA, 1.04)); caja(P, M - .19, M + .19, 3.2, 3.42, -.10, -.09, por(PLACA, 1.08));
    caja(P, M - 1.0, M + 1.0, 3.84, 4.1, -.05, 0, PLACA); if (det) { const { rotulo } = window.__trastes; for (const [i, T] of [[[2, 3, 0, 9]], [[0, 1, 5, 9], [4, 5, 0, 9], [0, 5, 8, 9], [0, 5, 4, 5]], [[0, 1, 0, 9], [4, 5, 0, 9], [0, 5, 8, 9], [0, 5, 0, 1]], [[2, 3, 0, 9]]].entries()) for (const [a, b, c, d] of T) caja(P, M - .145 + i * .078 + a * .0112, M - .145 + i * .078 + b * .0112, 3.235 + c * .0166, 3.235 + d * .0166, -.108, -.10, por(PLACA, .38), 0); rotulo(h, "AGUAS DE GUADALAJARA", 0, HUN - .058, 3.895, 1.62, .15, por(PLACA, .36), 0, 3); }
    // las dos torres: la ventana de rendija con su marco rojizo y el follaje labrado en su piedra
    const T = plano([-AN, 0], [AN, 0]); for (const s of N) { const c = AN + s * 2.2; lamina(T, c, .38, 1.93, 3.3, -.015, NEGRO, 0, 0); for (const e of N) caja(T, c + e * .245 - .06, c + e * .245 + .06, 1.93, 3.3, -.05, 0, por(TIN, .95)); caja(T, c - .33, c + .33, 3.3, 3.46, -.06, 0, por(TIN, 1.08)); caja(T, c - .36, c + .36, 1.8, 1.93, -.09, 0, TIN);
      if (det) { for (const e of [-.1, 0, .1]) caja(T, c + e - .009, c + e + .009, 1.93, 3.3, -.035, -.02, por(FIERRO, 1.7)); for (let i = 0; i < 6; i++) { const [x, y] = T(c, 0, -.03), z = 2.06 + i * .225; for (const e of N) h.bola(x + e * .055, y, z, .042, .012, .05, 0, por(FIERRO, 1.7), 0); } }
      const f = AN + s * 2.28; caja(T, f - .45, f + .45, 3.84, 4.12, -.05, 0, por(CLARA, .92)); if (det) { h.bola(...T(f, 3.98, -.06), .07, .04, .07, 0, por(CLARA, 1.08), 0); for (const e of N) for (let i = 0; i < 4; i++) { h.bola(...T(f + e * (.13 + i * .085), 3.98 + (i % 2 ? .055 : -.045), -.06), .062, .028, .04, 0, por(CLARA, i % 2 ? 1.12 : 1), 0); h.bola(...T(f + e * (.15 + i * .085), 3.98 + (i % 2 ? -.06 : .06), -.055), .035, .02, .03, 0, por(CLARA, .96), 0); } } }
    // las almenas de todo el contorno: tres por torre y, en las esquinas, su pilar rojizo; ninguna es igual de alta
    let n = 0; const almena = (x, y, a, b, z = .3, k = GRIS) => { const u = z * (.94 + .1 * al(n++ * 3.7)); K(x - a, x + a, y - b, y + b, 4.72, 4.72 + u, por(k, .93 + .13 * al(n))); };
    for (const s of N) { for (const [u, a] of [[1.29, .18], [1.84, .235], [2.46, .25]]) almena(s * u, .14, a, .14, .36); almena(s * 3.0, .15, .15, .15, .36, TIN); almena(s * .98, HUN + .13, .14, .18, .33); for (const e of N) almena(s * .52 + e * .11, HUN + .14, .06, .13, .34); almena(s * .52, HUN + .14, .06, .06, .33, por(GRIS, .75)); almena(s * 3.0, FO - .15, .15, .15, .36, TIN); for (let i = 0; i < 7; i++) almena(s * (AN - .15), .72 + i * .64, .14, .22, .36); } for (let i = 0; i < 9; i++) almena(-2.44 + i * .61, FO - .15, .21, .14, .36);
    // la bola de piedra en su pedestal
    const y = HUN + .2; for (const s of N) K(s * .17 - .08, s * .17 + .08, y - .16, y + .16, 4.52, 5.06, TIN); K(-.25, .25, y - .16, y + .16, 4.52, 4.66, TIN); K(-.25, .25, y - .16, y + .16, 4.95, 5.08, TIN); K(-.29, .29, y - .22, y + .22, 5.08, 5.15, por(TIN, 1.1)); for (const [a, b, z] of [[.09, .16, 4.95], [.29, .22, 5.08]]) h.cuad([-a, y + b, z], [a, y + b, z], [a, y - b, z], [-a, y - b, z], por(TIN, .7)); torno(0, y, [[5.15, .17], [5.24, .12]], det ? 10 : 6, por(TIN, .8)); h.bola(0, y, 5.47, .255, .255, .255, det ? 2 : 1, por(TIN, 1.02), 0);
    return h; };

  // ---- el suelo, los árboles y la gente. El árbol del pájaro está en las fotos de 2015 y de 2023; los de la caja, en la foto aérea ----
  const en = (x, y, a) => (u, v) => [x + u * sin(a) + v * cos(a), y - u * cos(a) + v * sin(a)], AV = en(XP, YP, AP), CA = en(XC, YC, AC);
  (window.__vidaMas ||= []).push(({ C }) => { const vuelta = (f, Q) => Q.map((q) => f(...q));
    C.libres.push(vuelta(AV, [[-6, -15.5], [11, -15.5], [11, 6], [-6, 6]]), vuelta(CA, [[-5, -5.5], [5, -5.5], [5, FO + .3], [-5, FO + .3]]));
    C.siembran?.push((q) => q.siembra("pajaro", [[...AV(8.2, -4.4), null, 5.4, "laurel", 2, 1.3], [...CA(7.6, 1.5), null, 9, "laurel", 4.2, .4], [...CA(-8.4, -4), null, 9.5, "laurel", 4.6, 2.2], [...CA(3.4, -12), null, 9, "laurel", 3.7, 3.1]])); });
  // la plazoleta de losa gris que se ve en la foto; hasta dónde llega es a ojo
  (window.__pisos ||= []).push({ t: 10, eje: AC, de: [XC, YC], z: .07, p: [[-6.6, -8.2], [6.2, -8.2], [6.2, 6.8], [-6.6, 6.8]].map((q) => CA(...q)) });
  (window.__puestos ||= []).push({ sitios: [[-1.4, -3.2, 1.3, "foto"], [2.6, -4.6, 2.4, "pareja"], [-4.2, -5.6, .3, "solo"]].map(([u, v, g, c], i) => [...CA(u, v), g, c, 700 + i * 3]) });
  return [
    { n: "gc_pajaro", hace: pajaro, x: XP, y: YP, a: AP, r: 34, alto: 12.6, nombre: "El Pájaro de Fuego", punta: [-2.8, 0], marco: [-10.7, 10.6, -2.6, 6.8], bulto: [[-6, 0, 4, 7], [-1.5, 0, 3, 12], [4, 1, 5, 8]], muros: [[-.5, .5, -2.2, 5.9, 4], [4.4, FIN, 0, E, 3.4], [FIN - .1, FIN + 1.2, .1, 1.3, 3.4], [FIN + 1, FIN + 2.2, .7, 1.9, 3.4], [FIN + 2, FIN + 3.1, 1.3, 2.6, 3.4]], luz: [[-3, -5, 9, .9], [4, -5, 8, .8]] },
    { n: "gc_cajaagua", hace: caja, x: XC, y: YC, a: AC, r: 22, alto: 5.7, punta: [0, 2], bulto: [[0, 2.6, 4, 5.5]], muros: [[-AN - .2, AN + .2, -.2, FO + .2, 4.6]], luz: [[0, -3.4, 7, .9]] }];
});
