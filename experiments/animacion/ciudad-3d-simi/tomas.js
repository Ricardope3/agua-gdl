// Las tomas. Un compás del video son 2.5 s, 150 cuadros: tres compases del jarabe, seis golpes de .4167 s. c: compás donde entra; n: cuántos dura; noche: 0 de día, 1 de noche; cam(u), u de 0 a 1.
// Corre dentro de la página. Las cámaras están en metros del mapa: x al este, y al norte, alturas sobre el suelo.
window.__TOMAS = (() => {
  const C = window.__ciudad, mez = (a, b, t) => a + (b - a) * t, S = (t) => t * t * (3 - 2 * t), sale = (t, k = 3) => 1 - (1 - t) ** k, lim = (t) => Math.min(1, Math.max(0, t));
  const P = (x, y, h) => [x, y, C.altura(x, y) + h], M = (a, b, t) => a.map((v, i) => mez(v, b[i], t));
  // orb: de una vista a otra alrededor de un punto; e es la curva
  const orb = (a, b, e = (t) => t) => (u) => { const t = e(u), o = {}; for (const k of ["x", "y", "d", "r", "a", "h", "fov"]) o[k] = mez(a[k] ?? (k === "fov" ? 45 : 0), b[k] ?? a[k] ?? (k === "fov" ? 45 : 0), t); return o; };
  // va: por puntos [cuándo, ojo, mira, lente], sin brincos de velocidad y sin pasarse de un punto (si se pasa, la cámara se mete en una pared)
  const va = (K, e = (t) => t) => (u) => { const t = e(u); let i = 0; while (i < K.length - 2 && K[i + 1][0] <= t) i++; const A = K[i], B = K[i + 1], Z = K[i - 1] || A, D = K[i + 2] || B, L = B[0] - A[0], w = lim((t - A[0]) / L), h = (a, b, z, d) => { const e = b - a, corta = (p) => (p * e <= 0 ? 0 : Math.abs(p) > 3 * Math.abs(e) ? 3 * e : p), m = corta(Z === A ? e : (b - z) / (B[0] - Z[0]) * L), n = corta(D === B ? e : (d - a) / (D[0] - A[0]) * L), q = w * w, c = q * w; return (2 * c - 3 * q + 1) * a + (c - 2 * q + w) * m + (3 * q - 2 * c) * b + (c - q) * n; };
    return { ojo: A[1].map((v, k) => h(v, B[1][k], Z[1][k], D[1][k])), mira: A[2].map((v, k) => h(v, B[2][k], Z[2][k], D[2][k])), fov: h(A[3] ?? 45, B[3] ?? 45, Z[3] ?? 45, D[3] ?? 45) }; };
  const simi = (i, a, b, e = (t) => t) => (u) => { const o = { simi: i }; for (const k of Object.keys(a)) o[k] = mez(a[k], b?.[k] ?? a[k], e(u)); return o; };
  // el encuadre que se repite de esquina en esquina: el Simi queda en el mismo lugar y cambia la ciudad
  const F = { dist: 4.4, lado: -12, alto: 1.15, mira: 1.02, fov: 36 }, F2 = { dist: 3.9, lado: -4, alto: 1.05, mira: 1.04, fov: 36 };
  // los pasos: cada uno dura ocho golpes del jarabe (3.33 s) y empieza a contar en el cuadro cero
  const BAILE = ["manos", "brinco", "vuelta", "saluda", "cadera", "cadera", "cadera", "cadera", "cadera", "vuelta", "trompo", "cadera", "cadera", "cadera", "cadera", "cadera", "patadas", "saluda", "cadera", "cadera", "cadera", "cadera", "cadera", "cadera", "cadera", "vuelta", "trompo", "brinco", "cadera", "cadera", "cadera", "cadera", "cadera", "aplaude", "brinco", "saluda", "aplaude", "saluda"];
  // Arcos de Zapopan: del lado de la fuente (v positiva) al andador
  const G = -120.8 * Math.PI / 180, arco = (u, v, h) => P(-4131.4 + u * Math.cos(G) - v * Math.sin(G), 5534.6 + u * Math.sin(G) + v * Math.cos(G), h);
  const corte = (c, k, i, noche, n = 1 / 3) => ({ n: `${c}-${k}-simi${i}`, c: c + k * n, l: n, noche, cam: (u) => simi(i, F, F2)((k + u) * n) });
  const T = [
    { n: "00-simi", c: 0, l: 1, cam: simi(6, { ...F, dist: 3.5, lado: -20 }, { ...F, dist: 4.4, lado: -12 }, (t) => sale(t, 2)) },
    ...[10, 11, 50].map((i, k) => corte(1, k, i, 0)),
    { n: "02-grua", c: 2, l: 2, sub: 10, cam: null },
    { n: "04-catedral", c: 4, l: 1, cam: orb({ x: 118, y: 787.5, d: 96, r: 74, a: 3, h: 27 }, { x: 130, y: 787.5, d: 84, r: 92, a: 5, h: 27 }) },
    { n: "05-tejuino", c: 5, l: 1, cam: orb({ x: 122.2, y: 743.6, d: 15, r: 40, a: 6, h: 1.7 }, { x: 123.6, y: 741.6, d: 8, r: 58, a: 5, h: 1.45 }, (t) => sale(t, 1.5)) },
    { n: "06-jarabe", c: 6, l: 1, cam: orb({ x: 176.8, y: 841.2, d: 5.2, r: -26, a: 6, h: 1.3, fov: 54 }, { x: 176.8, y: 841.2, d: 4.4, r: 10, a: 4, h: 1.2, fov: 54 }) },
    { n: "07-paraguas", c: 7, l: 1, cam: va([[0, P(3862, -3357.2, 2.4), P(3842, -3357.6, 6.4), 58], [.45, P(3852, -3357.4, 2.3), P(3830, -3357.8, 4.6), 54], [1, P(3838, -3357.8, 2.2), P(3812, -3358.4, 2.6), 48]]) },
    { n: "08-parian", c: 8, l: 1, cam: orb({ x: 3967.4, y: -3415.8, d: 12, r: 36, a: 6, h: 2.1, fov: 45 }, { x: 3967.4, y: -3415.8, d: 10.5, r: 44, a: 4, h: 1.8, fov: 42 }) },
    { n: "09-arcos", c: 9, l: 1, sub: 3, cam: va([[0, arco(5, 46, 7), arco(0, 0, 7), 50], [.55, arco(.4, 16, 3.4), arco(0, -30, 4.5), 54], [1, arco(0, -22, 3.4), arco(3, -90, 5), 54]], (t) => t * t * .45 + t * .55) },
    // Centro Zapopan y, enfrente, la Plaza de las Américas con sus puestos; la última toma sube hasta que se ve la Basílica
    { n: "10-centro-zapopan", c: 10, l: 1, sub: 3, cam: orb({ x: -4106, y: 5556, d: 46, r: -38, a: 1.5, h: 7.5, fov: 60 }, { x: -4108, y: 5558, d: 38, r: -14, a: 2.5, h: 8, fov: 60 }) },
    { n: "11-elotes", c: 11, l: .5, cam: orb({ x: -4478, y: 5623, d: 9.5, r: 4, a: 6, h: 1.3, fov: 48 }, { x: -4478, y: 5623, d: 8, r: 20, a: 5, h: 1.3, fov: 48 }) },
    { n: "11-toldos", c: 11.5, l: .5, cam: orb({ x: -4528, y: 5622, d: 23, r: 270, a: 6, h: 1.6, fov: 48 }, { x: -4530, y: 5622.6, d: 19, r: 284, a: 9, h: 1.2, fov: 48 }) },
    { n: "12-plaza", c: 12, l: 1, sub: 3, cam: orb({ x: -4490, y: 5617, d: 58, r: 288, a: 3, h: 3, fov: 50 }, { x: -4520, y: 5621, d: 70, r: 277, a: 14, h: 8, fov: 50 }, (t) => S(t)) },
    { n: "13-simi", c: 13, l: 1, cam: simi(58, { ...F, lado: -16, dist: 4.6 }, { ...F, lado: 6, dist: 4 }) },
    // el campo de agave: primero entre las matas, con los jimadores; luego desde arriba, con la ciudad detrás
    { n: "14-agave", c: 14, l: 1, cam: orb({ x: -8752, y: 7562, d: 13.5, r: 34, a: 5, h: 1.3, fov: 46 }, { x: -8752, y: 7562, d: 11, r: 8, a: 6.5, h: 1.2, fov: 46 }) },
    { n: "15-agave-campo", c: 15, l: 1, cam: orb({ x: -8752, y: 7560, d: 34, r: 12, a: 11, h: 2 }, { x: -8750, y: 7545, d: 92, r: 24, a: 15, h: 3 }, (t) => sale(t, 1.6)) },
    // las universidades del poniente, cada una en su compás
    { n: "16-iteso-ingreso", c: 16, l: .5, cam: orb({ x: -6796, y: -6856, d: 30, r: 178, a: 4, h: 3.2, fov: 58 }, { x: -6796, y: -6858, d: 24, r: 184, a: 4, h: 3, fov: 58 }) },
    { n: "16-iteso", c: 16.5, l: .5, cam: orb({ x: -6874, y: -7143, d: 43, r: 172, a: 11, h: 3, fov: 54 }, { x: -6874, y: -7143, d: 37, r: 170, a: 9, h: 3, fov: 54 }) },
    { n: "17-tec", c: 17, l: .5, cam: orb({ x: -11290, y: 6929, d: 62, r: 304, a: 13, h: 9, fov: 50 }, { x: -11290, y: 6929, d: 55, r: 320, a: 12, h: 9, fov: 50 }) },
    { n: "17-tec-congresos", c: 17.5, l: .5, cam: orb({ x: -11241, y: 6874, d: 62, r: 139, a: 5, h: 6, fov: 55 }, { x: -11241, y: 6874, d: 54, r: 131, a: 4, h: 6, fov: 55 }) },
    { n: "18-up", c: 18, l: 1, cam: orb({ x: -9786, y: 1214, d: 74, r: 64, a: 13, h: 6, fov: 52 }, { x: -9788, y: 1213, d: 50, r: 82, a: 7, h: 5.5, fov: 56 }, (t) => sale(t, 1.6)) },
    // cuatro templos del centro, a medio compás
    { n: "19-felipe", c: 19, l: .5, cam: orb({ x: -254, y: 1064, d: 62, r: 40, a: 2, h: 21, fov: 52 }, { x: -254, y: 1064, d: 56, r: 31, a: 2, h: 22, fov: 52 }) },
    { n: "19-agustin", c: 19.5, l: .5, cam: orb({ x: 411, y: 716, d: 68, r: 160, a: 2, h: 22, fov: 52 }, { x: 411, y: 716, d: 62, r: 169, a: 2, h: 22, fov: 52 }) },
    { n: "20-sanfrancisco", c: 20, l: .5, cam: orb({ x: 182, y: 258, d: 62, r: 130, a: 2, h: 16, fov: 52 }, { x: 182, y: 258, d: 56, r: 120, a: 2, h: 17, fov: 52 }) },
    { n: "20-sanjose", c: 20.5, l: .5, cam: orb({ x: 131, y: 1160, d: 72, r: 17, a: 2, h: 21, fov: 52 }, { x: 131, y: 1160, d: 65, r: 27, a: 2, h: 22, fov: 52 }) },
    { n: "21-simi", c: 21, l: 1, cam: simi(91, { ...F, lado: 10, dist: 4.6 }, { ...F, lado: -10, dist: 4 }) },
    { n: "22-mercado", c: 22, l: 1, cam: orb({ x: 937, y: 627, d: 25, r: 271, a: 19, h: 5.5, fov: 52 }, { x: 937, y: 627, d: 20, r: 279, a: 15, h: 5.6, fov: 56 }, (t) => S(t)) },
    // la fiesta: aquí la banda toca fuerte
    { n: "23-mariachis", c: 23, l: 1, cam: orb({ x: 766, y: 557.5, d: 9.6, r: -46, a: 5, h: 1.6, fov: 46 }, { x: 766, y: 557.5, d: 7.2, r: -24, a: 4, h: 1.5, fov: 46 }) },
    { n: "24-escaramuza", c: 24, l: 1, cam: orb({ x: 3411, y: -4978, d: 20.5, r: 226, a: 16, h: 1.4, fov: 52 }, { x: 3411, y: -4978, d: 17.5, r: 246, a: 11, h: 1.5, fov: 52 }) },
    { n: "25-tastoanes", c: 25, l: 1, cam: orb({ x: 11119.2, y: -4954.2, d: 7.6, r: 276, a: 5, h: 1.7, fov: 50 }, { x: 11119.2, y: -4954.2, d: 6.4, r: 292, a: 4, h: 1.6, fov: 50 }) },
    { n: "26-danza", c: 26, l: 1, cam: orb({ x: -4491.6, y: 5612.5, d: 9.6, r: 290, a: 6, h: 1.8, fov: 50 }, { x: -4491.6, y: 5612.5, d: 7.8, r: 277, a: 5, h: 1.7, fov: 50 }) },
    { n: "27-chivas", c: 27, l: 1, cam: orb({ x: -11864, y: 1182, d: 95, r: 114, a: 22, h: 2, fov: 50 }, { x: -11864, y: 1182, d: 76, r: 126, a: 18, h: 3, fov: 50 }) },
    // la Rectoría y, enfrente, el MUSA, con el Expiatorio detrás
    { n: "28-udg", c: 28, l: 1, cam: orb({ x: -1063, y: 566, d: 112, r: 325, a: 10, h: 20, fov: 52 }, { x: -1063, y: 566, d: 94, r: 337, a: 7, h: 21, fov: 52 }) },
    { n: "29-musa", c: 29, l: 1, sub: 3, cam: orb({ x: -1056, y: 486, d: 60, r: 204, a: 2, h: 9, fov: 52 }, { x: -1056, y: 480, d: 78, r: 192, a: 7, h: 15, fov: 52 }, (t) => S(t)) },
    // el Expiatorio: entero desde la plaza, de un mosaico al otro pasando por el rosetón, y las torres con el reloj
    { n: "30-expiatorio", c: 30, l: 1, sub: 3, cam: orb({ x: -1046, y: 385, d: 98, r: 26, a: -8, h: 21, fov: 54 }, { x: -1048, y: 385, d: 84, r: 8, a: 5, h: 26, fov: 54 }) },
    { n: "31-mosaicos", c: 31, l: 1, cam: orb({ x: -1054, y: 386, d: 25, r: 14, a: -6, h: 19.5 }, { x: -1036.5, y: 386, d: 25, r: 4, a: -6, h: 19.5 }, (t) => S(t)) },
    { n: "32-torres", c: 32, l: 1, cam: orb({ x: -1062, y: 388, d: 42, r: 66, a: -4, h: 43 }, { x: -1060, y: 388, d: 34, r: 36, a: 2, h: 45 }) },
    { n: "33-roja", c: 33, l: 1, noche: (u) => .0, cam: va([[0, P(-1779, 494, 3.4), P(-1789, 517, 6), 50], [1, P(-1784, 503.5, 2.6), P(-1789, 519, 5), 50]], (t) => sale(t, 1.6)) },
    { n: "34-francesa", c: 34, l: 1, cam: orb({ x: -1738, y: 517, d: 40, r: 26, a: 6, h: 7 }, { x: -1735, y: 517, d: 34, r: -6, a: 4, h: 7.5 }) },
    // el vocho va por Vallarta hacia Chapultepec; la cámara va con él y al fondo pasan las casonas
    { n: "35-coche", c: 35, l: 2, noche: (u) => .34 * S(u), coche: { tipo: "vocho", x: -1700, y: 499.1, r: -92.1, v: 14 }, cam: (u, A) => { const q = A || { x: -1700, y: 499.1, z: C.altura(-1700, 499.1) }, a = mez(128, 62, S(u)) * Math.PI / 180, d = mez(6.2, 8, S(u)), g = -92.1 * Math.PI / 180, h = g - a, m = mez(1.2, -.6, S(u)); return { ojo: [q.x + Math.sin(h) * d, q.y + Math.cos(h) * d, q.z + 1.25], mira: [q.x + Math.sin(g) * m, q.y + Math.cos(g) * m, q.z + 1.35], fov: 52 }; } },
    { n: "37-chapultepec", c: 37, l: 2, noche: (u) => .36 + .64 * S(lim(u * 1.15)), cam: va([[0, P(-2059.2, 30, 5.4), P(-2059.6, 0, 3.2), 52], [.5, P(-2059.3, 16, 2.5), P(-2059.9, -14, 2.4), 50], [1, P(-2059.9, 3, 1.9), P(-2060.2, -30, 2.3), 48]]) },
    { n: "39-chapultepec-noche", c: 39, l: 1, noche: 1, cam: orb({ x: -2059.9, y: 9, d: 7.6, r: 158, a: 6, h: 1.7 }, { x: -2059.9, y: 5, d: 9, r: 182, a: 7, h: 1.8 }) },
    { n: "40-expiatorio-noche", c: 40, l: 1, sub: 3, noche: 1, cam: orb({ x: -1048, y: 372, d: 112, r: -34, a: 13, h: 27 }, { x: -1048, y: 374, d: 92, r: -6, a: 7, h: 27 }) },
    { n: "41-portada-noche", c: 41, l: 1, noche: 1, cam: orb({ x: -1044, y: 388, d: 27, r: 22, a: -7, h: 6.5, fov: 52 }, { x: -1044, y: 388, d: 25, r: 8, a: -7, h: 12, fov: 52 }, (t) => S(t)) },
    { n: "42-roseton-noche", c: 42, l: 1, noche: 1, cam: orb({ x: -1048.8, y: 374, d: 12, r: -4, a: -4, h: 20.5, fov: 45 }, { x: -1048, y: 374, d: 33, r: 16, a: -6, h: 21.5, fov: 48 }, (t) => S(t)) },
    { n: "43-arbol", c: 43, l: 1, sub: 3, noche: 1, cam: orb({ x: 290, y: 789, d: 84, r: 266, a: 1, h: 6, fov: 50 }, { x: 280, y: 789, d: 58, r: 273, a: 1, h: 9, fov: 50 }, (t) => S(t)) },
    { n: "44-rueda", c: 44, l: 1 / 3, noche: 1, cam: orb({ x: 145.2, y: 632, d: 28, r: 184, a: -4, h: 6, fov: 52 }, { x: 145.2, y: 632, d: 25.5, r: 180, a: -4, h: 6.2, fov: 52 }) },
    { n: "44-palacio", c: 44 + 1 / 3, l: 1 / 3, noche: 1, cam: orb({ x: 240, y: 688, d: 56, r: 76, a: 5, h: 9.5, fov: 48 }, { x: 240, y: 688, d: 52, r: 71, a: 5, h: 9.5, fov: 48 }) },
    { n: "44-nacimiento", c: 44 + 2 / 3, l: 1 / 3, noche: 1, cam: orb({ x: 376, y: 780.4, d: 15.5, r: 84, a: 4, h: 2.4, fov: 52 }, { x: 376, y: 780.4, d: 13.5, r: 90, a: 4, h: 2.4, fov: 52 }) },
    ...[13, 63, 72].map((i, k) => corte(45, k, i, 1)),
    { n: "46-final", c: 46, l: 4, sub: 5, noche: 1, cam: null },
  ];
  // la grúa: sale de los pies del Simi del Centro y sube hasta ver la Catedral
  const sube = (A, K, e) => (u) => { const a = window.__toma.frente({ simi: 79, ...A }); return va([[0, a.ojo, a.mira, A.fov], ...K], e)(u); };
  T.find((t) => t.n === "02-grua").cam = sube(F2, [[.2, P(479, 592, 2.2), P(474, 600, 2.6), 42], [.55, P(500, 560, 58), P(330, 700, 22), 50], [1, P(420, 560, 105), P(165, 790, 30), 46]], (t) => t * t * (1.9 - .9 * t));
  T.find((t) => t.n === "46-final").cam = sube(F2, [[.12, P(480, 592, 2), P(475.5, 600, 2.2), 42], [.4, P(560, 480, 90), P(420, 680, 20), 48], [.75, P(900, -500, 900), P(100, 900, 0), 48], [1, P(900, -1500, 1900), P(-300, 1500, 0), 48]], (t) => S(lim(t / .72)) ** .9);
  for (const t of T) { const n = t.noche; t.no = typeof n === "function" ? n : () => n || 0; }
  return { T, BAILE, COMPAS: 2.5, COMPASES: 50 };
})();
