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
  // via: una línea por varios puntos, suavizada y medida cada metro. s0: dónde va el coche cuando empieza la toma; lado: metros a la derecha
  const via = (K, s0, lado = 0) => { let L = []; for (let i = 0; i < K.length - 1; i++) { const [a, b] = K[i], [c, d] = K[i + 1], n = Math.max(1, Math.round(Math.hypot(c - a, d - b))); for (let j = 0; j < n; j++) L.push([mez(a, c, j / n), mez(b, d, j / n)]); } L.push(K.at(-1));
    for (let k = 0; k < 60; k++) L = L.map((p, i) => (i && i < L.length - 1 ? [(L[i - 1][0] + 2 * p[0] + L[i + 1][0]) / 4, (L[i - 1][1] + 2 * p[1] + L[i + 1][1]) / 4] : p)); const D = [0]; for (let i = 1; i < L.length; i++) D.push(D[i - 1] + Math.hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1]));
    const en = (s) => { let i = 1; while (i < L.length - 1 && D[i] < s) i++; const a = L[Math.max(0, i - 4)], b = L[Math.min(L.length - 1, i + 3)], g = Math.atan2(b[0] - a[0], b[1] - a[1]), w = (s - D[i - 1]) / (D[i] - D[i - 1]); return { s, g, x: mez(L[i - 1][0], L[i][0], w) + Math.cos(g) * lado, y: mez(L[i - 1][1], L[i][1], w) - Math.sin(g) * lado }; };
    const donde = (x, y) => { let m = 1e9, k = 0; for (let i = 0; i < L.length; i++) { const d = Math.hypot(L[i][0] - x, L[i][1] - y); if (d < m) { m = d; k = i; } } const g = en(D[k]); return D[k] + (x - g.x) * Math.sin(g.g) + (y - g.y) * Math.cos(g.g); };
    return { en, donde, s0, largo: D.at(-1) }; };
  // junto: la cámara va con el coche, de enfrente hacia atrás. a, grados desde la cola (con signo menos, del lado derecho); d, metros; h, alto; m, hacia dónde mira a lo largo del coche
  const junto = (K, { a = [128, 62], d = [6.2, 8], h = 1.25, z = 1.35, m = [1.2, -.6], fov = 52 } = {}) => (u, A) => { const g0 = K.via ? K.via.en(A ? K.via.donde(A.x, A.y) : K.via.s0 + u * 40) : { x: K.x, y: K.y, g: K.r * Math.PI / 180 }, q = A || { x: g0.x, y: g0.y, z: C.altura(g0.x, g0.y) + (K.alto || 0) }, s = S(u), g = g0.g, e = g - mez(...a, s) * Math.PI / 180, D = mez(...d, s), M = mez(...m, s); return { ojo: [q.x + Math.sin(e) * D, q.y + Math.cos(e) * D, q.z + h], mira: [q.x + Math.sin(g) * M, q.y + Math.cos(g) * M, q.z + z], fov }; };
  const enCoche = (coche, c) => ({ coche, cam: junto(coche, c) });
  // camina: la cámara va a pie de K[0] a K[1], un paso por golpe de la música; voltea tantito a un lado y al otro. piso: la altura del suelo, donde no es el terreno
  const nave = (u, v) => [846.6 + u * Math.cos(-.2089) - v * Math.sin(-.2089), 591 + u * Math.sin(-.2089) + v * Math.cos(-.2089)];
  const camina = (K, { piso, gira = .3, alto = 1.58, fov = 58, ve = .04 } = {}) => (u, _, l = 3) => { const [a, b] = K, x = mez(a[0], b[0], u), y = mez(a[1], b[1], u), g = Math.atan2(b[0] - a[0], b[1] - a[1]), k = u * l * 6 * Math.PI, z = (piso ?? C.altura(x, y)) + alto + .022 * Math.abs(Math.sin(k)), w = .028 * Math.sin(k), e = g + gira * Math.sin(u * 2 * Math.PI) + .006 * Math.sin(k), ox = x + Math.cos(g) * w, oy = y - Math.sin(g) * w; return { ojo: [ox, oy, z], mira: [ox + Math.sin(e) * 6, oy + Math.cos(e) * 6, z - 6 * ve], fov, cerca: .15 }; };
  // los pasos: cada uno dura ocho golpes del jarabe (3.33 s) y empieza a contar en el cuadro cero
  const BAILE = ["manos", "brinco", "vuelta", "saluda", "cadera", "cadera", "cadera", "cadera", "cadera", "vuelta", "trompo", "cadera", "cadera", "cadera", "cadera", "cadera", "patadas", "saluda", "cadera", "cadera", "cadera", "cadera", "cadera", "cadera", "cadera", "vuelta", "trompo", "brinco", "cadera", "cadera", "cadera", "cadera", "cadera", "aplaude", "cadera", "cadera", "vuelta", "trompo", "cadera", "cadera", "cadera", "cadera", "cadera", "patadas", "saluda", "cadera", "cadera", "cadera", "cadera", "cadera", "cadera", "cadera", "vuelta", "trompo", "brinco", "cadera", "cadera", "cadera", "cadera", "cadera", "aplaude", "brinco", "saluda", "aplaude", "saluda"];
  // Arcos de Zapopan: del lado de la fuente (v positiva) al andador
  const G = -120.8 * Math.PI / 180, arco = (u, v, h) => P(-4131.4 + u * Math.cos(G) - v * Math.sin(G), 5534.6 + u * Math.sin(G) + v * Math.cos(G), h);
  const corte = (c, k, i, noche, n = 1 / 3) => ({ n: `simi-${i}`, c: c + k * n, l: n, t: noche ? "" : "El Simi baila por la ciudad", noche, cam: (u) => simi(i, F, F2)((k + u) * n) });
  const T = [
    // Centro
    { n: "simi", c: 0, l: 1, t: "El Simi baila por la ciudad", cam: simi(6, { ...F, dist: 3.5, lado: -20 }, { ...F, dist: 4.4, lado: -12 }, (t) => sale(t, 2)) },
    ...[10, 11, 50].map((i, k) => corte(1, k, i, 0)),
    { n: "grua", c: 2, l: 2, sub: 10, cam: null },
    { n: "catedral", c: 4, l: 1, t: "Catedral", cam: orb({ x: 118, y: 787.5, d: 96, r: 74, a: 3, h: 27 }, { x: 130, y: 787.5, d: 84, r: 92, a: 5, h: 27 }) },
    { n: "plazadearmas", c: 5, l: .5, t: "Plaza de Armas", cam: orb({ x: 177.4, y: 672.2, d: 54.8, r: 51, a: 15, h: 9.7, fov: 45 }, { x: 177.4, y: 672.2, d: 48.6, r: 61, a: 15, h: 9.7, fov: 45 }) },
    { n: "palacio", c: 5.5, l: .5, t: "Palacio de Gobierno", cam: orb({ x: 240, y: 688, d: 63.6, r: 67, a: 9, h: 8.6, fov: 45 }, { x: 240, y: 688, d: 56.4, r: 57, a: 9, h: 8.6, fov: 45 }) },
    { n: "tejuino", c: 6, l: 1, t: "Tejuino", cam: orb({ x: 122.2, y: 743.6, d: 15, r: 40, a: 6, h: 1.7 }, { x: 123.6, y: 741.6, d: 8, r: 58, a: 5, h: 1.45 }, (t) => sale(t, 1.5)) },
    { n: "degollado", c: 7, l: .5, t: "Teatro Degollado", cam: orb({ x: 398, y: 782, d: 137.8, r: 78, a: 9, h: 9, fov: 45 }, { x: 398, y: 782, d: 122.2, r: 88, a: 9, h: 9, fov: 45 }) },
    { n: "liberacion", c: 7.5, l: .5, t: "Plaza de la Liberación", cam: orb({ x: 340, y: 783, d: 40.28, r: 254, a: 15, h: 2.4, fov: 45 }, { x: 340, y: 783, d: 35.72, r: 262, a: 15, h: 2.4, fov: 45 }) },
    { n: "calandrias", c: 8, l: .5, t: "Calandrias", cam: orb({ x: 304.2, y: 813.2, d: 7.13, r: 140, a: 6, h: 1.5, fov: 50 }, { x: 304.2, y: 813.2, d: 6.07, r: 156, a: 6, h: 1.5, fov: 50 }) },
    { n: "regional", c: 8.5, l: .5, t: "Museo Regional", cam: orb({ x: 238, y: 846, d: 61.48, r: 67, a: 22, h: 3, fov: 45 }, { x: 238, y: 846, d: 54.52, r: 57, a: 22, h: 3, fov: 45 }) },
    { n: "jarabe", c: 9, l: 1, t: "Jarabe tapatío", cam: orb({ x: 176.8, y: 841.2, d: 5.2, r: -26, a: 6, h: 1.3, fov: 54 }, { x: 176.8, y: 841.2, d: 4.4, r: 10, a: 4, h: 1.2, fov: 54 }) },
    { n: "municipal", c: 10, l: .5, t: "Palacio Municipal", cam: orb({ x: 93, y: 856, d: 72.08, r: 313, a: 21, h: 5, fov: 45 }, { x: 93, y: 856, d: 63.92, r: 323, a: 21, h: 5, fov: 45 }) },
    { n: "corona", c: 10.5, l: .5, t: "Mercado Corona", cam: orb({ x: -71, y: 834, d: 57.24, r: 352, a: 28, h: 6, fov: 45 }, { x: -71, y: 834, d: 50.76, r: 340, a: 28, h: 6, fov: 45 }) },
    { n: "perros", c: 11, l: .5, t: "Casa de los Perros", cam: orb({ x: 99.9, y: 1107.9, d: 31.8, r: 263, a: -2, h: 10.6, fov: 45 }, { x: 99.9, y: 1107.9, d: 28.2, r: 273, a: -2, h: 10.6, fov: 45 }) },
    { n: "mulbar", c: 11.5, l: .5, t: "Edificio Mulbar", cam: orb({ x: 256, y: 416, d: 31.8, r: 56, a: -14, h: 15.5, fov: 45 }, { x: 256, y: 416, d: 28.2, r: 44, a: -14, h: 15.5, fov: 45 }) },
    { n: "biblioteca", c: 12, l: .5, t: "Biblioteca Octavio Paz", cam: orb({ x: 42.5, y: 626.6, d: 25.5, r: 266, a: -13, h: 9.4 }, { x: 42.5, y: 626.6, d: 23.5, r: 272, a: -13, h: 9.4 }) },
    { n: "diana", c: 12.5, l: .5, t: "Teatro Diana", cam: orb({ x: -24, y: -504, d: 48.5, r: 315, a: -8, h: 11 }, { x: -24, y: -504, d: 45, r: 308, a: -8, h: 11 }) },
    { n: "tapatia", c: 13, l: .5, t: "Plaza Tapatía", cam: orb({ x: 815, y: 781, d: 42.4, r: 33, a: 2, h: 8.5, fov: 45 }, { x: 815, y: 781, d: 37.6, r: 47, a: 2, h: 8.5, fov: 45 }) },
    { n: "cabanas", c: 13.5, l: .5, t: "Hospicio Cabañas", cam: orb({ x: 1120, y: 770, d: 178, r: 69, a: 25, h: 5 }, { x: 1120, y: 770, d: 158, r: 80, a: 24, h: 5 }) },
    // el mercado: desde arriba y luego a pie, por el pasillo de la fruta. Al final de la caminata entran, de una en una, las tres columnas de los templos
    { n: "mercado", c: 14, l: 1, t: "Mercado San Juan de Dios", cam: orb({ x: 937, y: 627, d: 25, r: 271, a: 19, h: 5.5, fov: 52 }, { x: 937, y: 627, d: 20, r: 279, a: 15, h: 5.6, fov: 56 }, (t) => S(t)) },
    { n: "mercado-a-pie", c: 15, l: 3 + 1 / 3, t: "Mercado San Juan de Dios", cam: camina([nave(97, 45.52), nave(82, 45.52)], { piso: 1530.12, gira: .25 }) },
    { n: "sjdedios", c: 18, l: 1, col: 0, t: "San Juan de Dios", cam: orb({ x: 770, y: 573, d: 88.2, r: 132, a: 4, h: 13, fov: 45 }, { x: 770, y: 573, d: 79.8, r: 120, a: 4, h: 13, fov: 45 }) },
    { n: "sanfrancisco", c: 18 + 1 / 6, l: 1, col: 1, t: "San Francisco", cam: orb({ x: 182, y: 258, d: 94.5, r: 128, a: 3, h: 17, fov: 45 }, { x: 182, y: 258, d: 85.5, r: 116, a: 3, h: 17, fov: 45 }) },
    { n: "aranzazu", c: 18 + 1 / 3, l: 1, col: 2, t: "Aránzazu", cam: orb({ x: 134, y: 255, d: 71.4, r: 218, a: 7, h: 12, fov: 45 }, { x: 134, y: 255, d: 64.6, r: 206, a: 7, h: 12, fov: 45 }) },
    { n: "agustin", c: 19, l: 1, col: 0, t: "San Agustín", cam: orb({ x: 411, y: 716, d: 88.2, r: 157, a: 3, h: 26, fov: 45 }, { x: 411, y: 716, d: 79.8, r: 169, a: 3, h: 26, fov: 45 }) },
    { n: "sanjose", c: 19 + 1 / 6, l: 1, col: 1, t: "San José de Gracia", cam: orb({ x: 131, y: 1160, d: 100.8, r: 18, a: 3, h: 22, fov: 45 }, { x: 131, y: 1160, d: 91.2, r: 30, a: 3, h: 22, fov: 45 }) },
    { n: "merced", c: 19 + 1 / 3, l: 1, col: 2, t: "La Merced", cam: orb({ x: 43, y: 844, d: 56.7, r: 340, a: 7, h: 12, fov: 45 }, { x: 43, y: 844, d: 51.3, r: 352, a: 7, h: 12, fov: 45 }) },
    { n: "gracia", c: 20, l: 1, col: 0, t: "Santa María de Gracia", cam: orb({ x: 492, y: 838, d: 81.9, r: 73, a: 8, h: 11, fov: 45 }, { x: 492, y: 838, d: 74.1, r: 61, a: 8, h: 11, fov: 45 }) },
    { n: "felipe", c: 20 + 1 / 6, l: 1, col: 1, t: "San Felipe Neri", cam: orb({ x: -254, y: 1064, d: 84, r: 39, a: 3, h: 18, fov: 45 }, { x: -254, y: 1064, d: 76, r: 27, a: 3, h: 18, fov: 45 }) },
    { n: "capuchinas", c: 20 + 1 / 3, l: 1, col: 2, t: "Las Capuchinas", cam: orb({ x: -284.6, y: 958.3, d: 65.1, r: 241, a: 22, h: 8, fov: 45 }, { x: -284.6, y: 958.3, d: 58.9, r: 229, a: 22, h: 8, fov: 45 }) },
    { n: "santuario", c: 21, l: 1, col: 0, t: "Santuario de Guadalupe", cam: orb({ x: 40, y: 1624, d: 97.12, r: 330, a: 6, h: 15, fov: 45 }, { x: 40, y: 1624, d: 87.88, r: 342, a: 6, h: 15, fov: 45 }) },
    { n: "monica", c: 21 + 1 / 6, l: 1, col: 1, t: "Santa Mónica", cam: orb({ x: -52, y: 1129, d: 26.25, r: 197, a: 0, h: 9, fov: 45 }, { x: -52, y: 1129, d: 23.75, r: 209, a: 0, h: 9, fov: 45 }) },
    { n: "carmen", c: 21 + 1 / 3, l: 1, col: 2, t: "El Carmen", cam: orb({ x: -452, y: 516.6, d: 41.58, r: 257, a: -2, h: 13, fov: 45 }, { x: -452, y: 516.6, d: 37.62, r: 269, a: -2, h: 13, fov: 45 }) },
    { n: "jesusmaria", c: 22, l: 1, col: 0, t: "Jesús María", cam: orb({ x: -300, y: 729, d: 92.4, r: 331, a: 26, h: 11, fov: 45 }, { x: -300, y: 729, d: 83.6, r: 319, a: 26, h: 11, fov: 45 }) },
    { n: "sansebastian", c: 22 + 1 / 6, l: 5 / 6, col: 1, t: "San Sebastián de Analco", cam: orb({ x: 592, y: -352, d: 48.3, r: 213, a: 15, h: 7, fov: 45 }, { x: 592, y: -352, d: 43.7, r: 201, a: 15, h: 7, fov: 45 }) },
    { n: "analco", c: 22 + 1 / 3, l: 2 / 3, col: 2, t: "San José de Analco", cam: orb({ x: 849, y: -241, d: 86.1, r: 122, a: 4, h: 13, fov: 45 }, { x: 849, y: -241, d: 77.9, r: 110, a: 4, h: 13, fov: 45 }) },
    { n: "simi-2", c: 23, l: 1, cam: simi(91, { ...F, lado: 10, dist: 4.6 }, { ...F, lado: -10, dist: 4 }) },
    { n: "panteonbelen", c: 24, l: .5, t: "Panteón de Belén", cam: orb({ x: 388, y: 1941, d: 63.6, r: 125, a: 18, h: 6, fov: 45 }, { x: 388, y: 1941, d: 56.4, r: 135, a: 18, h: 6, fov: 45 }) },
    { n: "parquerojo", c: 24.5, l: .5, t: "Parque Rojo", cam: orb({ x: -709, y: 531, d: 120.84, r: 342, a: 27, h: 3, fov: 45 }, { x: -709, y: 531, d: 107.16, r: 332, a: 27, h: 3, fov: 45 }) },
    { n: "aguaazul", c: 25, l: .5, t: "Parque Agua Azul", cam: orb({ x: -81, y: -1087, d: 29.68, r: 176, a: 7, h: 4, fov: 45 }, { x: -81, y: -1087, d: 26.32, r: 184, a: 7, h: 4, fov: 45 }) },
    { n: "concha", c: 25.5, l: .5, t: "Concha Acústica", cam: orb({ x: -13, y: -1170, d: 53, r: 14, a: 14, h: 3, fov: 45 }, { x: -13, y: -1170, d: 47, r: 2, a: 14, h: 3, fov: 45 }) },
    { n: "coche-mercado", c: 26, l: 2, t: "Avenida Javier Mina", ...enCoche({ tipo: "combi", tinte: [.86, .72, .38], v: 11, via: via([[1074, 526], [859, 576], [778, 593]], 82, 2.6) }, { d: [6.8, 7.6] }) },
    // Tlaquepaque y Tonalá, con su tianguis a pie; luego tres tianguis más, en columnas
    { n: "paraguas", c: 28, l: 1, t: "Tlaquepaque", cam: va([[0, P(3862, -3357.2, 2.4), P(3842, -3357.6, 6.4), 58], [.45, P(3852, -3357.4, 2.3), P(3830, -3357.8, 4.6), 54], [1, P(3838, -3357.8, 2.2), P(3812, -3358.4, 2.6), 48]]) },
    { n: "parian", c: 29, l: 1, t: "El Parián, Tlaquepaque", cam: orb({ x: 3967.4, y: -3415.8, d: 12, r: 36, a: 6, h: 2.1, fov: 45 }, { x: 3967.4, y: -3415.8, d: 10.5, r: 44, a: 4, h: 1.8, fov: 42 }) },
    { n: "tonala", c: 30, l: 1, t: "Plaza de Tonalá", cam: orb({ x: 11118, y: -4948, d: 85.8, r: -65, a: 12, h: 7, fov: 45 }, { x: 11118, y: -4948, d: 70.2, r: -83, a: 12, h: 7, fov: 45 }) },
    { n: "tianguis-a-pie", c: 31, l: 3 + 1 / 3, t: "Tianguis de Tonalá", cam: camina([[10682.3, -5033], [10682.3 + 14 * Math.sin(.2618), -5033 + 14 * Math.cos(.2618)]]) },
    { n: "baratillo", c: 34, l: 1, col: 0, t: "El Baratillo", cam: orb({ x: 2982, y: 1203, d: 7.28, r: 15, a: 3, h: 1.5, fov: 50 }, { x: 2982, y: 1203, d: 5.72, r: 19, a: 3, h: 1.5, fov: 50 }) },
    { n: "teresita", c: 34 + 1 / 6, l: 5 / 6, col: 1, t: "Santa Teresita", cam: orb({ x: -2032, y: 1590, d: 7.28, r: 0, a: 3, h: 1.5, fov: 50 }, { x: -2032, y: 1590, d: 5.72, r: 4, a: 3, h: 1.5, fov: 50 }) },
    { n: "talpita", c: 34 + 1 / 3, l: 2 / 3, col: 2, t: "Talpita", cam: orb({ x: 4850, y: 2788.8, d: 7.28, r: 245, a: 3, h: 1.5, fov: 50 }, { x: 4850, y: 2788.8, d: 5.72, r: 249, a: 3, h: 1.5, fov: 50 }) },
    // el poniente, en coche
    { n: "coche-puente", c: 35, l: 2, t: "Puente Matute Remus", ...enCoche({ tipo: "viejo", v: 17, alto: 6, via: via([[-4967, -463], [-4402, -782]], 262, -3.2) }, { a: [-128, -70], d: [6.2, 6.6] }) },
    { n: "coche-milenio", c: 37, l: 1.5, t: "Arcos del Milenio", ...enCoche({ tipo: "redilas", tinte: [.20, .42, .50], v: 10, via: via([[-3833, -1337], [-3714, -1263], [-3697, -1256], [-3672, -1257], [-3634, -1266], [-3612, -1262], [-3597, -1250], [-3586, -1236], [-3580, -1202], [-3572, -1180]], 196) }, { a: [-124, -52], d: [6.8, 7.6], fov: 56 }) },
    { n: "estampida", c: 38.5, l: .5, t: "La Estampida", cam: orb({ x: -4601, y: -459.5, d: 28.62, r: 124, a: 8, h: 3.2, fov: 45 }, { x: -4601, y: -459.5, d: 25.38, r: 136, a: 8, h: 3.2, fov: 45 }) },
    { n: "chapalita", c: 39, l: .5, t: "Glorieta Chapalita", cam: orb({ x: -5658.1, y: -479.6, d: 12.96, r: 45, a: 8, h: 0.73, fov: 45 }, { x: -5658.1, y: -479.6, d: 11.04, r: 59, a: 8, h: 0.73, fov: 45 }) },
    { n: "coche-minerva", c: 39.5, l: 1.5, t: "La Minerva", ...enCoche({ tipo: "taxi", v: 11, via: via(Array.from({ length: 28 }, (_, i) => { const w = (90 + i * 9) * Math.PI / 180; return [-4022 + 45 * Math.cos(w), 452 + 45 * Math.sin(w)]; }), 70) }, { a: [-128, -62] }) },
    { n: "arcos", c: 41, l: .5, t: "Arcos Vallarta", cam: orb({ x: -3759, y: 454, d: 74.2, r: 94, a: 8, h: 8, fov: 45 }, { x: -3759, y: 454, d: 65.8, r: 86, a: 8, h: 8, fov: 45 }) },
    { n: "ninosheroes", c: 41.5, l: .5, t: "Glorieta de los Niños Héroes", cam: orb({ x: -2045, y: -364, d: 86.92, r: 190, a: 7, h: 18, fov: 45 }, { x: -2045, y: -364, d: 77.08, r: 202, a: 7, h: 18, fov: 45 }) },
    { n: "coche-linea3", c: 42, l: 1, t: "Viaducto de la Línea 3", ...enCoche({ tipo: "camion", v: 11, via: via([[-947, 3422], [-856, 3360], [-765, 3298], [-666, 3234], [-577, 3173]], 271, 1.6) }, { a: [-128, -78], d: [8.6, 9.2], h: 1.7, z: 3, fov: 70 }) },
    // Zapopan
    { n: "arcos-zapopan", c: 43, l: 1, t: "Arcos de Zapopan", sub: 3, cam: va([[0, arco(5, 46, 7), arco(0, 0, 7), 50], [.55, arco(.4, 16, 3.4), arco(0, -30, 4.5), 54], [1, arco(0, -22, 3.4), arco(3, -90, 5), 54]], (t) => t * t * .45 + t * .55) },
    { n: "centro-zapopan", c: 44, l: 1, t: "Centro de Zapopan", sub: 3, cam: orb({ x: -4106, y: 5556, d: 46, r: -38, a: 1.5, h: 7.5, fov: 60 }, { x: -4108, y: 5558, d: 38, r: -14, a: 2.5, h: 8, fov: 60 }) },
    { n: "basilica", c: 45, l: 1, t: "Basílica de Zapopan", cam: orb({ x: -4560, y: 5629, d: 151.2, r: -84, a: 13, h: 13, fov: 45 }, { x: -4560, y: 5629, d: 118.8, r: -72, a: 13, h: 13, fov: 45 }) },
    { n: "elotes", c: 46, l: .5, t: "Plaza de las Américas", cam: orb({ x: -4478, y: 5623, d: 9.5, r: 4, a: 6, h: 1.3, fov: 48 }, { x: -4478, y: 5623, d: 8, r: 20, a: 5, h: 1.3, fov: 48 }) },
    { n: "toldos", c: 46.5, l: .5, t: "Plaza de las Américas", cam: orb({ x: -4528, y: 5622, d: 23, r: 270, a: 6, h: 1.6, fov: 48 }, { x: -4530, y: 5622.6, d: 19, r: 284, a: 9, h: 1.2, fov: 48 }) },
    { n: "plaza-americas", c: 47, l: 1, t: "Plaza de las Américas", sub: 3, cam: orb({ x: -4490, y: 5617, d: 58, r: 288, a: 3, h: 3, fov: 50 }, { x: -4520, y: 5621, d: 70, r: 277, a: 14, h: 8, fov: 50 }, (t) => S(t)) },
    // el campo de agave y las universidades del poniente
    { n: "agave", c: 48, l: 1, t: "Campos de agave", cam: orb({ x: -8752, y: 7562, d: 13.5, r: 34, a: 5, h: 1.3, fov: 46 }, { x: -8752, y: 7562, d: 11, r: 8, a: 6.5, h: 1.2, fov: 46 }) },
    { n: "agave-campo", c: 49, l: 1, t: "Campos de agave", cam: orb({ x: -8752, y: 7560, d: 34, r: 12, a: 11, h: 2 }, { x: -8750, y: 7545, d: 92, r: 24, a: 15, h: 3 }, (t) => sale(t, 1.6)) },
    { n: "iteso-ingreso", c: 50, l: .5, t: "ITESO", cam: orb({ x: -6796, y: -6856, d: 30, r: 178, a: 4, h: 3.2, fov: 58 }, { x: -6796, y: -6858, d: 24, r: 184, a: 4, h: 3, fov: 58 }) },
    { n: "iteso", c: 50.5, l: .5, t: "ITESO", cam: orb({ x: -6874, y: -7143, d: 43, r: 172, a: 11, h: 3, fov: 54 }, { x: -6874, y: -7143, d: 37, r: 170, a: 9, h: 3, fov: 54 }) },
    { n: "tec", c: 51, l: .5, t: "Tec de Monterrey", cam: orb({ x: -11290, y: 6929, d: 62, r: 304, a: 13, h: 9, fov: 50 }, { x: -11290, y: 6929, d: 55, r: 320, a: 12, h: 9, fov: 50 }) },
    { n: "tec-congresos", c: 51.5, l: .5, t: "Tec de Monterrey", cam: orb({ x: -11241, y: 6874, d: 62, r: 139, a: 5, h: 6, fov: 55 }, { x: -11241, y: 6874, d: 54, r: 131, a: 4, h: 6, fov: 55 }) },
    { n: "up", c: 52, l: 1, t: "Universidad Panamericana", cam: orb({ x: -9786, y: 1214, d: 74, r: 64, a: 13, h: 6, fov: 52 }, { x: -9788, y: 1213, d: 50, r: 82, a: 7, h: 5.5, fov: 56 }, (t) => sale(t, 1.6)) },
    { n: "andares", c: 53, l: .5, t: "Andares", cam: orb({ x: -6585, y: 4422, d: 551.2, r: 125, a: 7, h: 50, fov: 45 }, { x: -6585, y: 4422, d: 488.8, r: 135, a: 7, h: 50, fov: 45 }) },
    { n: "colomos", c: 53.5, l: .5, t: "Los Colomos", cam: orb({ x: -4476, y: 3845, d: 742, r: -65, a: 13, h: 0, fov: 45 }, { x: -4476, y: 3845, d: 658, r: -75, a: 13, h: 0, fov: 45 }) },
    { n: "barranca", c: 54, l: .5, t: "Barranca de Huentitán", cam: orb({ x: 5546, y: 8400, d: 1944, r: -65, a: 11, h: 0, fov: 45 }, { x: 5546, y: 8400, d: 1656, r: -55, a: 11, h: 0, fov: 45 }) },
    { n: "ahogado", c: 54.5, l: .5, t: "Presa El Ahogado", cam: orb({ x: 9120, y: -15959, d: 1836, r: 170, a: 12, h: 0, fov: 45 }, { x: 9120, y: -15959, d: 1564, r: 160, a: 12, h: 0, fov: 45 }) },
    { n: "miravalle", c: 55, l: .5, t: "Potabilizadora de Miravalle", cam: orb({ x: 662, y: -5779, d: 402.8, r: -36, a: 20, h: 0, fov: 45 }, { x: 662, y: -5779, d: 357.2, r: -24, a: 20, h: 0, fov: 45 }) },
    { n: "marcha", c: 55.5, l: .5, t: "Marcha del 11 de octubre", cam: orb({ x: -3540, y: 1596, d: 53, r: -29, a: 17, h: 2, fov: 45 }, { x: -3540, y: 1596, d: 47, r: -19, a: 17, h: 2, fov: 45 }) },
    { n: "udg", c: 56, l: 1, t: "Rectoría de la UdG", cam: orb({ x: -1063, y: 566, d: 112, r: 325, a: 10, h: 20, fov: 52 }, { x: -1063, y: 566, d: 94, r: 337, a: 7, h: 21, fov: 52 }) },
    { n: "musa", c: 57, l: 1, t: "MUSA, antigua Rectoría", sub: 3, cam: orb({ x: -1056, y: 486, d: 60, r: 204, a: 2, h: 9, fov: 52 }, { x: -1056, y: 480, d: 78, r: 192, a: 7, h: 15, fov: 52 }, (t) => S(t)) },
    { n: "tortas", c: 58, l: 1, t: "Torta ahogada", cam: orb({ x: -1053.8, y: 360.8, d: 5.82, r: 5, a: 12, h: 1.3, fov: 50 }, { x: -1053.8, y: 360.8, d: 4.58, r: 23, a: 12, h: 1.3, fov: 50 }) },
    // la fiesta: aquí la banda toca fuerte
    { n: "mariachis", c: 59, l: 1, t: "Mariachis", cam: orb({ x: 766, y: 557.5, d: 9.6, r: -46, a: 5, h: 1.6, fov: 46 }, { x: 766, y: 557.5, d: 7.2, r: -24, a: 4, h: 1.5, fov: 46 }) },
    { n: "escaramuza", c: 60, l: 1, t: "Escaramuza charra", cam: orb({ x: 3411, y: -4978, d: 20.5, r: 226, a: 16, h: 1.4, fov: 52 }, { x: 3411, y: -4978, d: 17.5, r: 246, a: 11, h: 1.5, fov: 52 }) },
    { n: "tastoanes", c: 61, l: 1, t: "Tastoanes de Tonalá", cam: orb({ x: 11119.2, y: -4954.2, d: 7.6, r: 276, a: 5, h: 1.7, fov: 50 }, { x: 11119.2, y: -4954.2, d: 6.4, r: 292, a: 4, h: 1.6, fov: 50 }) },
    { n: "danza", c: 62, l: 1, t: "Danzantes en Zapopan", cam: orb({ x: -4491.6, y: 5612.5, d: 9.6, r: 290, a: 6, h: 1.8, fov: 50 }, { x: -4491.6, y: 5612.5, d: 7.8, r: 277, a: 5, h: 1.7, fov: 50 }) },
    { n: "jalisco", c: 63, l: .5, t: "Estadio Jalisco", cam: orb({ x: 2113, y: 3899, d: 356.4, r: 109, a: 20, h: 10, fov: 45 }, { x: 2113, y: 3899, d: 303.6, r: 121, a: 20, h: 10, fov: 45 }) },
    { n: "akron", c: 63.5, l: .5, t: "Estadio Akron", cam: orb({ x: -12040, y: 1290, d: 356.4, r: 125, a: 9.5, h: 8, fov: 45 }, { x: -12040, y: 1290, d: 303.6, r: 113, a: 9.5, h: 8, fov: 45 }) },
    { n: "chivas", c: 64, l: 1, t: "Afición de las Chivas", cam: orb({ x: -11864, y: 1182, d: 95, r: 114, a: 22, h: 2, fov: 50 }, { x: -11864, y: 1182, d: 76, r: 126, a: 18, h: 3, fov: 50 }) },
    // el Expiatorio: entero desde la plaza, de un mosaico al otro pasando por el rosetón, y las torres con el reloj
    { n: "expiatorio", c: 65, l: 1, t: "Templo Expiatorio", sub: 3, cam: orb({ x: -1046, y: 385, d: 98, r: 26, a: -8, h: 21, fov: 54 }, { x: -1048, y: 385, d: 84, r: 8, a: 5, h: 26, fov: 54 }) },
    { n: "mosaicos", c: 66, l: 1, t: "Templo Expiatorio", cam: orb({ x: -1054, y: 386, d: 25, r: 14, a: -6, h: 19.5 }, { x: -1036.5, y: 386, d: 25, r: 4, a: -6, h: 19.5 }, (t) => S(t)) },
    { n: "torres", c: 67, l: 1, t: "Templo Expiatorio", cam: orb({ x: -1062, y: 388, d: 42, r: 66, a: -4, h: 43 }, { x: -1060, y: 388, d: 34, r: 36, a: 2, h: 45 }) },
    { n: "roja", c: 68, l: 1, t: "Casonas como las de antes", noche: (u) => .0, cam: va([[0, P(-1779, 494, 3.4), P(-1789, 517, 6), 50], [1, P(-1784, 503.5, 2.6), P(-1789, 519, 5), 50]], (t) => sale(t, 1.6)) },
    { n: "francesa", c: 69, l: 1, t: "Casonas como las de antes", cam: orb({ x: -1738, y: 517, d: 40, r: 26, a: 6, h: 7 }, { x: -1735, y: 517, d: 34, r: -6, a: 4, h: 7.5 }) },
    // el vocho va por Vallarta hacia Chapultepec; la cámara va con él y al fondo pasan las casonas
    { n: "coche-vallarta", c: 70, l: 2, t: "Avenida Vallarta", noche: (u) => .34 * S(u), coche: { tipo: "vocho", x: -1700, y: 499.1, r: -92.1, v: 14 }, cam: (u, A) => { const q = A || { x: -1700, y: 499.1, z: C.altura(-1700, 499.1) }, a = mez(128, 62, S(u)) * Math.PI / 180, d = mez(6.2, 8, S(u)), g = -92.1 * Math.PI / 180, h = g - a, m = mez(1.2, -.6, S(u)); return { ojo: [q.x + Math.sin(h) * d, q.y + Math.cos(h) * d, q.z + 1.25], mira: [q.x + Math.sin(g) * m, q.y + Math.cos(g) * m, q.z + 1.35], fov: 52 }; } },
    { n: "chapultepec", c: 72, l: 2, t: "Avenida Chapultepec", noche: (u) => .36 + .64 * S(lim(u * 1.15)), cam: va([[0, P(-2059.2, 30, 5.4), P(-2059.6, 0, 3.2), 52], [.5, P(-2059.3, 16, 2.5), P(-2059.9, -14, 2.4), 50], [1, P(-2059.9, 3, 1.9), P(-2060.2, -30, 2.3), 48]]) },
    { n: "chapultepec-noche", c: 74, l: 1, t: "Avenida Chapultepec", noche: 1, cam: orb({ x: -2059.9, y: 9, d: 7.6, r: 158, a: 6, h: 1.7 }, { x: -2059.9, y: 5, d: 9, r: 182, a: 7, h: 1.8 }) },
    { n: "expiatorio-noche", c: 75, l: 1, t: "El Expiatorio, de noche", sub: 3, noche: 1, cam: orb({ x: -1048, y: 372, d: 112, r: -34, a: 13, h: 27 }, { x: -1048, y: 374, d: 92, r: -6, a: 7, h: 27 }) },
    { n: "portada-noche", c: 76, l: 1, t: "El Expiatorio, de noche", noche: 1, cam: orb({ x: -1044, y: 388, d: 27, r: 22, a: -7, h: 6.5, fov: 52 }, { x: -1044, y: 388, d: 25, r: 8, a: -7, h: 12, fov: 52 }, (t) => S(t)) },
    { n: "roseton-noche", c: 77, l: 1, t: "El Expiatorio, de noche", noche: 1, cam: orb({ x: -1048.8, y: 374, d: 12, r: -4, a: -4, h: 20.5, fov: 45 }, { x: -1048, y: 374, d: 33, r: 16, a: -6, h: 21.5, fov: 48 }, (t) => S(t)) },
    { n: "arbol", c: 78, l: 1, t: "Navidad en el centro", sub: 3, noche: 1, cam: orb({ x: 290, y: 789, d: 84, r: 266, a: 1, h: 6, fov: 50 }, { x: 280, y: 789, d: 58, r: 273, a: 1, h: 9, fov: 50 }, (t) => S(t)) },
    { n: "rueda", c: 79, l: 1 / 3, t: "Navidad en el centro", noche: 1, cam: orb({ x: 145.2, y: 632, d: 28, r: 184, a: -4, h: 6, fov: 52 }, { x: 145.2, y: 632, d: 25.5, r: 180, a: -4, h: 6.2, fov: 52 }) },
    { n: "palacio-noche", c: 79 + 1 / 3, l: 1 / 3, t: "Navidad en el centro", noche: 1, cam: orb({ x: 240, y: 688, d: 56, r: 76, a: 5, h: 9.5, fov: 48 }, { x: 240, y: 688, d: 52, r: 71, a: 5, h: 9.5, fov: 48 }) },
    { n: "nacimiento", c: 79 + 2 / 3, l: 1 / 3, t: "Navidad en el centro", noche: 1, cam: orb({ x: 376, y: 780.4, d: 15.5, r: 84, a: 4, h: 2.4, fov: 52 }, { x: 376, y: 780.4, d: 13.5, r: 90, a: 4, h: 2.4, fov: 52 }) },
    { n: "navidadrotonda", c: 80, l: .5, t: "Navidad en el centro", noche: 1, cam: orb({ x: 177, y: 863, d: 33.92, r: 13, a: 5, h: 4, fov: 45 }, { x: 177, y: 863, d: 30.08, r: 27, a: 5, h: 4, fov: 45 }) },
    { n: "posada", c: 80.5, l: .5, t: "Posada en Miravalle", noche: 1, cam: orb({ x: 463, y: -6762.6, d: 9.2, r: -12, a: 5, h: 2.7, fov: 48 }, { x: 463, y: -6762.6, d: 7.6, r: 3, a: 4, h: 2.7, fov: 48 }) },
    ...[13, 63, 72].map((i, k) => corte(81, k, i, 1)),
    { n: "final", c: 82, l: 4, sub: 5, noche: 1, cam: null },
  ];
  // la grúa: sale de los pies del Simi del Centro y sube hasta ver la Catedral
  const sube = (A, K, e) => (u) => { const a = window.__toma.frente({ simi: 79, ...A }); return va([[0, a.ojo, a.mira, A.fov], ...K], e)(u); };
  T.find((t) => t.n === "grua").cam = sube(F2, [[.2, P(479, 592, 2.2), P(474, 600, 2.6), 42], [.55, P(500, 560, 58), P(330, 700, 22), 50], [1, P(420, 560, 105), P(165, 790, 30), 46]], (t) => t * t * (1.9 - .9 * t));
  T.find((t) => t.n === "final").cam = sube(F2, [[.12, P(480, 592, 2), P(475.5, 600, 2.2), 42], [.4, P(560, 480, 90), P(420, 680, 20), 48], [.75, P(900, -500, 900), P(100, 900, 0), 48], [1, P(900, -1500, 1900), P(-300, 1500, 0), 48]], (t) => S(lim(t / .72)) ** .9);
  for (const t of T) { const n = t.noche; t.no = typeof n === "function" ? n : () => n || 0; }
  return { T, BAILE, COMPAS: 2.5, COMPASES: 86 };
})();
