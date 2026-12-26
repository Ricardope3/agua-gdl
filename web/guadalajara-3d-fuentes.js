// Las fuentes de barrio y de glorieta que OpenStreetMap trae como un pedazo de agua, para /guadalajara-3d: sin esto se pintan como charcos en el pasto. Aquí llevan su pretil de cantera y su agua en alto, encima del charco pintado.
// El contorno es el de OpenStreetMap. Cada una se vio desde arriba en la foto aérea de Esri: de ahí salen el color del agua, si es un piso con chorros y qué tan ancho es lo que tiene en medio. El pretil mide lo mismo en todas, 40 cm sobre el punto más alto de su orilla: es un cálculo nuestro, igual que la forma de lo de en medio. Todas llevan agua, aunque el día de la foto alguna estuviera seca. Las que tienen piso propio (Plaza Guadalajara, Liberación, Tapatía…) no van aquí, ni los estanques de verdad, ni las que no se alcanzan a ver desde arriba.
{
  const { PI, sin, cos, hypot, min, max, round } = Math, TAU = 2 * PI, por = (k, f) => k.map((v) => min(1, v * f));
  // x, y, el agua (a: taza pintada de azul, v: verde, o: oscura, c: clara, p: piso con chorros, e: en escalones), radio de lo de en medio, 1 si el mapa le ponía encima plantas o postes y el contorno, en decímetros desde x, y
  const FUENTES = [
    [-3717.9, -414.6, "c", 4.4, 0, [-94, 130, -125, 102, -149, 69, -162, 30, -166, -11, -159, -51, -142, -89, -116, -121, -83, -145, -44, -160, -4, -165, 37, -160, 76, -144, 109, -120, 132, -91, 148, -58, 157, -23, 157, 14, 149, 49, 132, 82, 109, 111, 80, 133, 47, 149, 11, 156, -26, 156, -62, 146]], // Fuente El Espejo
    [1451.2, 2061.3, "o", 0, 1, [64, 254, -12, 146, -69, 33, -123, -89, -162, -205, -164, -223, -161, -241, -152, -257, -138, -269, -122, -276, -105, -277, -88, -274, -73, -265, -62, -253, 12, -149, 72, -39, 125, 83, 162, 207, 164, 225, 160, 242, 150, 258, 136, 269, 121, 275, 105, 276, 90, 273, 76, 266]], // Fuente Olímpica
    [-3739.4, 6276.3, "p", 0, 0, [58, 84, 72, 127, 38, 136, 0, 132, -29, 120, -50, 105, -69, 82, -90, 51, -125, 70, -134, 31, -134, -3, -120, -33, -94, -68, -57, -92, -77, -137, -33, -145, 2, -139, 39, -121, 68, -95, 86, -58, 135, -82, 142, -43, 142, -4, 123, 32, 96, 59]], // Fuente Interactiva Parque De Las Niñas Y Los Niños
    [-1218.6, -873.6, "v", 0, 0, [-57, 87, -82, 63, -99, 33, -104, 0, -99, -34, -82, -64, -57, -87, -26, -101, 8, -104, 41, -96, 71, -78, 92, -50, 104, -18, 104, 17, 93, 50, 71, 77, 42, 96, 8, 104, -26, 101]],
    [4124.2, 6039.7, "e", 0, 0, [-117, -222, 172, 183, 118, 221, -172, -183]],
    [-3872.1, 6286.6, "p", 0, 0, [-27, 43, -78, 38, -153, 24, -137, -65, 109, -108, 162, -31, 82, 16, 36, 36, 4, 42]], // Fuente Danzarina Parque De Las Niñas Y Los Niños
    [-2091, 988, "c", 5, 0, [-66, 48, -79, 16, -79, -18, -64, -49, -39, -71, -6, -82, 33, -77, 66, -55, 84, -20, 85, 19, 68, 54, 36, 78, -3, 84, -41, 71]],
    [12721.7, -11405.5, "v", 0, 0, [-51, -64, -29, -77, -2, -82, 25, -79, 50, -66, 70, -46, 81, -21, 84, 6, 77, 33, 61, 56, 39, 73, 12, 82, -16, 81, -40, 71, -61, 55, -75, 32, -82, 7, -80, -20, -69, -44]],
    [3565.1, 6269.2, "o", 1, 0, [-62, -41, -44, -59, -21, -70, 2, -72, 25, -67, 44, -56, 60, -39, 69, -18, 72, 5, 67, 27, 55, 47, 38, 62, 17, 72, -9, 74, -33, 67, -54, 53, -69, 32, -75, 7, -73, -18]],
    [-4072.9, -1443.6, "o", 0, 1, [-121, -49, -97, -87, 120, 48, 96, 86]],
    [3531.8, 6277.8, "v", 0, 0, [87, 1, -74, 44, -86, 0, 75, -44]],
    [3513.2, 6283, "v", 0, 0, [86, 1, -74, 44, -86, 0, 74, -43]],
    [-1427.3, 5421.5, "a", 0, 0, [-58, 4, -4, -58, 59, -4, 5, 58]],
    [324.1, 2101.3, "o", 0, 0, [-11, -43, 3, -45, 16, -42, 28, -35, 37, -25, 43, -13, 45, 0, 43, 14, 37, 26, 28, 36, 16, 42, 3, 45, -10, 44, -23, 39, -33, 30, -41, 20, -44, 7, -44, -6, -41, -19, -33, -30, -23, -38]],
    [3382.7, -3131.8, "c", 1, 0, [-1, 43, -20, 38, -35, 26, -43, 8, -42, -11, -33, -28, -18, -39, 1, -43, 20, -38, 34, -26, 42, -9, 42, 11, 33, 28, 18, 39]],
    [270.9, -144.5, "o", 1, 0, [-27, -32, -14, -38, 0, -41, 12, -38, 24, -32, 33, -22, 38, -11, 40, 2, 37, 15, 31, 26, 21, 34, 9, 40, -4, 41, -18, 38, -29, 30, -38, 19, -42, 6, -41, -8, -36, -21]],
    [-891.3, 40.2, "o", 1.7, 0, [-27, -29, -16, -36, -2, -39, 10, -37, 21, -32, 30, -24, 36, -13, 38, -1, 37, 11, 31, 22, 23, 31, 12, 37, 0, 39, -13, 37, -25, 31, -34, 21, -39, 8, -40, -5, -36, -18]],
    [619, -270.8, "o", .8, 0, [28, -24, 34, -13, 36, 0, 34, 11, 28, 21, 20, 29, 10, 34, -2, 35, -13, 33, -23, 27, -31, 19, -36, 8, -37, -3, -34, -16, -27, -26, -17, -34, -5, -38, 7, -37, 19, -32]],
    [-813.6, 2362.3, "a", .7, 0, [-39, -1, -22, -15, -15, -32, 1, -26, 18, -32, 23, -13, 38, 1, 21, 14, 17, 31, -1, 25, -20, 31, -25, 12]],
    [351.8, 306.4, "o", .9, 0, [-19, -19, -11, -24, -2, -26, 6, -25, 14, -22, 20, -16, 24, -9, 26, -1, 24, 7, 21, 15, 16, 21, 8, 25, 0, 26, -9, 25, -17, 21, -23, 14, -27, 6, -27, -3, -24, -12]],
    [22.1, -890.8, "o", 0, 0, [-122, 81, -179, -40, -100, -86, -10, -100, 84, -73, 195, 0, 103, 110, 78, 55, 12, 19, -64, 29]],
    [24.8, -912.5, "o", 1.4, 0, [-30, 26, -46, 16, -54, -3, -43, -21, -27, -28, -16, -46, 4, -53, 23, -43, 30, -25, 46, -16, 55, 4, 44, 22, 26, 29, 16, 47, -3, 56, -22, 44]],
    [-5079.8, -1207.7, "o", 0, 1, [-108, 74, -118, 37, -106, 2, 43, -94, 82, -92, 109, -74, 119, -36, 103, -1, -44, 93, -76, 94]],
    [-164.6, -1121.4, "v", 0, 0, [-66, -28, 23, -67, 65, 28, -23, 67]],
    [142.4, 1129.5, "v", 0, 0, [-31, -23, -21, -32, -10, -37, 3, -38, 15, -35, 26, -28, 33, -18, 37, -6, 37, 7, 33, 18, 25, 28, 15, 35, 2, 38, -10, 36, -22, 31, -31, 22, -36, 12, -38, -1, -36, -13]]
  ];
  const AGUA = { a: [.47, .72, .82], v: [.42, .56, .43], o: [.30, .43, .43], c: [.62, .74, .74], e: [.47, .69, .67], p: [.84, .83, .78] }, PIEDRA = [[.80, .74, .64], [.76, .70, .62], [.83, .79, .71], [.74, .66, .57]];
  // la que baja por una ladera va en escalones de seis metros, cada uno con su nivel
  const SUELTAS = FUENTES.flatMap(([x, y, a, m, s, q]) => { if (a !== "e") return [[x, y, a, m, s, q]]; const [A, B, D, E] = hypot(q[2] - q[0], q[3] - q[1]) > hypot(q[4] - q[2], q[5] - q[3]) ? [0, 2, 4, 6] : [2, 4, 6, 0], n = round(hypot(q[B] - q[A], q[B + 1] - q[A + 1]) / 60), en = (i, j, t) => [q[i] + (q[j] - q[i]) * t, q[i + 1] + (q[j + 1] - q[i + 1]) * t]; return Array.from({ length: n }, (_, i) => [x, y, a, m, s, [...en(A, B, i / n), ...en(A, B, (i + 1) / n), ...en(E, D, (i + 1) / n), ...en(E, D, i / n)]]); });
  const T = SUELTAS.map(([x, y, a, m, s, q], i) => { const P = Array.from({ length: q.length / 2 }, (_, j) => [x + q[2 * j] / 10, y + q[2 * j + 1] / 10]), r = max(...P.map((p) => hypot(p[0] - x, p[1] - y))); return { x, y, a, m, s, P, r, g: a === "p" ? .3 : .38, k: PIEDRA[i * 7 % 4], i }; });
  // el contorno, corrido d metros hacia afuera
  const corre = (P, d) => P.map((p, i) => { const a = P[(i || P.length) - 1], b = P[(i + 1) % P.length], u = hypot(p[0] - a[0], p[1] - a[1]) || 1, w = hypot(b[0] - p[0], b[1] - p[1]) || 1, nx = (p[1] - a[1]) / u, ny = (a[0] - p[0]) / u, mx = (b[1] - p[1]) / w, my = (p[0] - b[0]) / w, k = d / max(.45, 1 + nx * mx + ny * my); return [p[0] + (nx + mx) * k, p[1] + (ny + my) * k]; });
  const dentro = (P, x, y) => { let si = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if (P[i][1] > y !== P[j][1] > y && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) si = !si; return si; };
  const orejas = (P) => { const id = P.map((_, i) => i), sal = [], cruz = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); for (let v = 0; id.length > 3 && v < 4000; v++) { const n = id.length, i = v % n, a = P[id[(i || n) - 1]], b = P[id[i]], c = P[id[(i + 1) % n]]; if (cruz(a, b, c) <= 0 || id.some((k) => { const p = P[k]; return p !== a && p !== b && p !== c && cruz(a, b, p) >= 0 && cruz(b, c, p) >= 0 && cruz(c, a, p) >= 0; })) continue; sal.push(id[(i || n) - 1], id[i], id[(i + 1) % n]); id.splice(i, 1); } if (id.length === 3) sal.push(...id); return sal; };
  let C = null;
  const nivel = (t) => { if (t.z !== undefined) return; const l = corre(t.P, t.g).map((p) => C.altura(...p)); t.z0 = min(...l) - .4; t.z = max(...l) + (t.a === "p" ? .05 : .4); };

  (window.__figurasMas ||= []).push(({ hoja, FIG }) => { FIG.fu_todas = () => { const h = hoja(); for (const t of T) una(h, t); return h; }; const una = (h, t) => { nivel(t); const S = t.a === "p", Z = t.z, en = (P, z) => P.map(([x, y]) => [x, y, z]), cinta = (A, B, k) => A.forEach((a, i) => { const j = (i + 1) % A.length; h.cuad(a, A[j], B[j], B[i], typeof k === "function" ? k(i) : k); });
      const llano = (P, z, k) => { const q = en(P, z), l = orejas(P); for (let i = 0; i < l.length; i += 3) h.tri(q[l[i]], q[l[i + 1]], q[l[i + 2]], k); }, K = t.k, W = AGUA[t.a], fuera = corre(t.P, t.g), vuelo = corre(t.P, t.g + .07), borde = corre(t.P, -.05);
      const luz = (P) => (i) => { const a = P[i], b = P[(i + 1) % P.length], l = hypot(b[0] - a[0], b[1] - a[1]) || 1; return .93 + .09 * ((b[1] - a[1]) * -.6 + (b[0] - a[0]) * .8 * -1) / l; };
      if (S) { cinta(en(fuera, t.z0), en(fuera, Z + .06), por(K, .9)); cinta(en(fuera, Z + .06), en(t.P, Z + .06), K); cinta(en(t.P, Z + .06), en(t.P, Z + .01), por(K, .85)); llano(t.P, Z + .01, W); llano(corre(t.P, -.9), Z + .025, por(W, 1.06)); return; }
      // el pretil: su paño, la tapa volada y la cara de adentro; el agua, con la sombra del pretil y un claro
      const f = luz(fuera); cinta(en(fuera, t.z0), en(fuera, Z - .1), (i) => por(K, .92 * f(i))); cinta(en(fuera, Z - .1), en(vuelo, Z - .1), por(K, .7)); cinta(en(vuelo, Z - .1), en(vuelo, Z), (i) => por(K, 1.02 * f(i))); cinta(en(vuelo, Z), en(borde, Z), por(K, 1.13)); cinta(en(borde, Z), en(borde, Z - .2), por(K, .74));
      const orilla = corre(t.P, -.3), agua = Z - .16; llano(borde, agua, por(W, .8)); llano(orilla, agua + .015, W);
      if (t.m) { const n = t.m > 3 ? 28 : 16, aro = (r, z) => Array.from({ length: n }, (_, i) => [t.x + r * cos(TAU * i / n), t.y + r * sin(TAU * i / n), Z + z]), a = agua - Z - .1, V = t.m > 3 ? [[t.m, a], [t.m, .22], [t.m + .12, .24], [t.m + .12, .36], [t.m - .4, .36], [t.m - .4, .26], [t.m * .32, .26], [t.m * .28, .8], [t.m * .4, .9], [t.m * .4, 1], [.01, 1]] : [[t.m * .55, a], [t.m * .4, .1], [t.m * .3, .62], [t.m, .86], [t.m * 1.02, .96], [t.m * .86, .96], [t.m * .2, .84], [t.m * .14, 1.25], [.01, 1.36]];
        for (let i = 1; i < V.length; i++) { const A = aro(...V[i - 1]), B = aro(...V[i]), plano = V[i][1] <= V[i - 1][1] + .02 && V[i][0] < V[i - 1][0]; for (let j = 0; j < n; j++) { const u = (j + 1) % n; h.cuad(A[j], A[u], B[u], B[j], por(K, plano ? 1.12 : .9 + .08 * cos(TAU * j / n - 2.2))); } } }
    }; });

  (window.__vidaMas ||= []).push((V) => { const { obras, cerca2, monton, mete, sube, chico } = V; C = V.C; const toca = (m) => (x, y) => T.some((t) => hypot(x - t.x, y - t.y) < t.r + m && dentro(corre(t.P, t.g + m), x, y));
    (C.sinGente ||= []).push(toca(.35)); (window.__sinGente ||= []).push(toca(1.8)); (window.__sinVenta ||= []).push(toca(1.8));
    (C.libres ||= []).push(...T.filter((t) => t.s).map((t) => corre(t.P, t.g)));
    // todas son una sola pieza: se dibuja si alguna queda a la vista. Los chorros, de cerca
    const LEJOS = chico ? 1300 : 2600, CHORROS = chico ? 120 : 240, ve = (t) => { nivel(t); return C.seVe(t.x - t.r - 1, t.y - t.r - 1, t.x + t.r + 1, t.y + t.r + 1, t.z - 1, t.z + 3); }; let todas = null, agua = null;
    obras.push((ojo) => { const l = T.filter((t) => cerca2(t.x, t.y, ojo, LEJOS + t.r) && ve(t)); if (!l.length) return []; if (!todas) { todas = monton("fu_todas", C.gl.STATIC_DRAW); mete(todas, 0, 0, 0, 1, 1, 0); sube(todas); }
      if (!l.some((t) => t.a === "p" && cerca2(t.x, t.y, ojo, CHORROS))) return [todas];
      if (!agua) { agua = monton("aa_chorro", C.gl.STATIC_DRAW); for (const t of T) if (t.a === "p") t.P.forEach(([x, y], i) => { if (i % 2 === 0 || t.P.length < 9) for (const k of [.35, .68]) mete(agua, t.x + (x - t.x) * k, t.y + (y - t.y) * k, t.z + .02, 1.1, 1, 0, i * 1.7 + k, 69); }); sube(agua); } return [todas, agua]; });
    // el pretil detiene a quien camina y a los coches, en tramos de a lo más cinco metros
    const B = []; for (const t of T) if (t.a !== "p") { const P = corre(t.P, t.g / 2); P.forEach((a, i) => { const b = P[(i + 1) % P.length], L = hypot(b[0] - a[0], b[1] - a[1]), n = max(1, round(L / 5)); for (let j = 0; j < n; j++) { const f = (j + .5) / n; B.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, L / n / 2 + .05, t.g / 2 + .06, (b[0] - a[0]) / L, (b[1] - a[1]) / L, .55, 0]); } }); if (t.m) B.push([t.x, t.y, t.m, t.m, 1, 0, 1.4, 3]); }
    C.solidos.push((x0, y0, x1, y1, pon) => { for (const q of B) if (q[0] >= x0 && q[0] < x1 && q[1] >= y0 && q[1] < y1) pon(...q); }); });
}
