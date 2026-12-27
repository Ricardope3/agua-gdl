// Las piezas del Centro de /guadalajara-3d que se bajan aparte, cada una en su archivo de capas-3d/centro/, cuando la cámara se acerca.
// Cada renglón: [nombre, x, y, a cuántos metros se baja, versión]. El archivo se anota en window.__centro[nombre] y recibe lo mismo que los demás de la calle (guadalajara-3d-vida.js)
// 57: el chorro de una fuente. Cada hilo es una parábola que siempre da la cara a la cámara y avanza por pedazos (v.y dice en cuál punto del pedazo va y v.x de qué lado); de la parte 200 en adelante, las ondas que se abren en el agua
(window.__gestos ||= []).push(`if (m == 57) { if (b == 0) v.z *= 1. + .14 * sin(f * 3.1 + v.x * 23.); else if (b < 200) { float q = float((b - 1) / 4), a = q * 2.39996, w = q / 31., R = mix(.10, 1.05, w) + .14 * fract(q * .618), H = mix(2.30, 1.05, w) * (.90 + .20 * fract(q * .37)), u = clamp((float((b - 1) % 4) + fract(f / (.85 * sqrt(H)) + q * .381)) * .3125 - .25 + v.y, 0., 1.); vec3 c = vec3(cos(a) * (.04 + R * u), sin(a) * (.04 + R * u), 4. * H * u * (1. - u)), o = i.xyz - uOjo; o = vec3(k.x * o.x + k.y * o.y, k.x * o.y - k.y * o.x, o.z) + c * i.w; v = c + normalize(cross(o, vec3(cos(a) * R, sin(a) * R, 4. * H * (1. - 2. * u))) + vec3(0., 0., 1e-4)) * v.x * max(1., length(o) * .055); } else if (b < 210) { float q = float(b - 200), p = fract(f * .09 + q * .3333); v = vec3(v.xy * (.50 + 1.6 * p + v.z * .09 * (1. - p) * max(1., length(i.xyz - uOjo) * .12)), .012 + .001 * q - .05 * smoothstep(.70, .76, p)); } else { float q = float(b - 210) * 3., a = q * 2.39996, R = .14 + .95 * q / 31. + .14 * fract(q * .618), p = fract(f * .42 + q * .29); v = vec3(vec2(cos(a), sin(a)) * R + v.xy * (.03 + .24 * p + v.z * .035 * (1. - p)), .010); } }`);
// con qué se recortan las figuras, y el taxi del tránsito antes de que se vuelva puros números: los guardan para las piezas que se bajan después
(window.__figurasMas ||= []).push((V) => { window.__papel = V; });
(window.__vidaMas = window.__vidaMas || []).push((V) => {
  window.__papel.taxis = ["v_taxi", "v_taxi_m", "v_taxi2", "v_taxi2_m"].map((n) => V.FIG[n]);
  const PIEZAS = [["plaza-guadalajara", 95.95, 787.32, 900, 2], ["plaza-de-armas", 189.8, 692.9, 900, 3], ["calles", 440, 680, 1150, 1]], { C } = V, puestas = new Set();
  // el suelo lo dibujan sus piezas: las demás capas no ponen ahí árboles, faroles, bancas ni gente (C.libres). La Plaza Guadalajara y el andador hasta la Catedral:
  const g = 3.19 * Math.PI / 180, c = Math.cos(g), s = Math.sin(g);
  (C.libres ||= []).push([[-46.5, -57], [23.6, -57], [23.6, -66], [41, -66], [41, -46], [52, -46], [52, 28], [52.4, 41.4], [21.2, 41.4], [21.2, 48.5], [-46.5, 48.5]].map(([e, n]) => [95.95 + e * c - n * s, 787.32 + e * s + n * c]));
  // la Plaza de Armas y su tramo del Paseo Alcalde
  // el sitio de taxis junto a la plaza de San Juan de Dios: ahí no se estaciona nadie más
  C.libres.push([[846.1, 671], [848.9, 671], [837.4, 618], [834.6, 618]]);
  C.libres.push([[130.4, 645.6], [153.8, 644.8], [227.3, 649.5], [223.6, 739.6], [194.3, 738.2], [146.2, 736.4], [131.6, 736], [126.2, 725]]);
  const acerca = (ojo) => { for (const [n, x, y, r, v] of PIEZAS) if (!puestas.has(n) && Math.hypot(ojo[0] - x, ojo[1] - y, ojo[2] - C.altura(x, y)) < r) { puestas.add(n); C.trae(`/capas-3d/centro/${n}.js?v=${v}`).then(() => { window.__centro[n](V); C.sucia(); }).catch((e) => { console.warn(e.message); setTimeout(() => puestas.delete(n), 8000); }); } };
  C.capas.push({ avanza: () => false, pinta: ({ ojo }) => { if (puestas.size < PIEZAS.length) acerca(ojo); return false; } });
});

// ---- los faroles de dos explanadas, con la forma que tienen en sus fotos (Commons): en la Plaza de la Liberación, postes cuadrados altos con los reflectores en una canastilla y, junto a los árboles, faroles delgados; en la del Expiatorio, postes de cuatro brazos ----
// cuántos hay y en qué punto está cada uno, dibujo
(window.__figurasMas = window.__figurasMas || []).push(({ FIG, hoja, FIJO, LUZ }) => {
  const K = [.215, .225, .245], K2 = [.29, .30, .32], F = [.98, .98, .95];
  FIG.ex_alto = () => { const h = hoja(), z = 9.05, b = (x, y, z0, l, a, t) => h.caja(x, y, z0, l, a, t, K2, FIJO);
    h.caja(0, 0, 0, .62, .62, .10, [.52, .51, .50], FIJO); h.caja(0, 0, .10, .40, .40, .30, K, FIJO); h.caja(0, 0, .40, .25, .25, 9.85, K, FIJO); h.caja(0, 0, 10.25, .15, .15, .40, K, FIJO); h.caja(0, 0, 10.65, .06, .06, .28, K, FIJO);
    for (const s of [1, -1]) { for (const t of [0, .96]) { b(s * .52, 0, z + t, .05, 1.09, .05); b(0, s * .52, z + t, 1.09, .05, .05); } for (const r of [1, -1]) b(s * .52, r * .52, z, .05, .05, 1.0); b(s * .32, 0, z + .02, .42, .05, .05); b(0, s * .32, z + .02, .05, .42, .05); }
    for (const [x, y] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { h.caja(x * .34, y * .34, z + .34, .20 + .16 * Math.abs(y), .20 + .16 * Math.abs(x), .30, K, FIJO); h.caja(x * .45, y * .45, z + .36, .03 + .28 * Math.abs(y), .03 + .28 * Math.abs(x), .25, F, LUZ); } return h; };
  FIG.ex_brazos = () => { const h = hoja(); h.caja(0, 0, 0, .50, .50, .10, [.52, .51, .50], FIJO); h.tubo(0, 0, .10, .55, .15, .12, 8, K, FIJO); h.tubo(0, 0, .55, 8.6, .095, .060, 8, K, FIJO); h.bola(0, 0, 8.66, .09, .09, .12, 0, K, FIJO);
    for (const [x, y] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { h.caja(x * .55, y * .55, 8.22, .06 + 1.04 * Math.abs(x), .06 + 1.04 * Math.abs(y), .06, K, FIJO); h.caja(x * 1.14, y * 1.14, 8.12, .30 + .20 * Math.abs(x), .30 + .20 * Math.abs(y), .16, K2, FIJO); h.caja(x * 1.14, y * 1.14, 8.08, .24 + .18 * Math.abs(x), .24 + .18 * Math.abs(y), .045, F, LUZ); } return h; };
  FIG.ex_farol = () => { const h = hoja(); h.tubo(0, 0, 0, .34, .15, .11, 8, K, FIJO); h.tubo(0, 0, .34, 3.45, .055, .038, 7, K, FIJO); h.tubo(0, 0, 3.45, 3.55, .05, .14, 6, K, FIJO); h.tubo(0, 0, 3.55, 3.92, .12, .18, 6, [1, .93, .76], LUZ); h.tubo(0, 0, 3.92, 4.10, .22, .05, 6, K, FIJO); h.tubo(0, 0, 4.10, 4.24, .03, .01, 6, K, FIJO); return h; };
});
{
  // los postes altos dan luz blanca; los faroles, ámbar
  const P = window.__puestos ||= [], ALTOS = [], BRAZOS = [], FAROLES = [], g = 1.9 * Math.PI / 180, c = Math.cos(g), s = Math.sin(g), pon = (L, e, n) => L.push([245.6 + e * c - n * s, 777.3 + e * s + n * c]);
  for (const n of [18.2, -18.2]) { for (const e of [14, 38, 62, 86, 110]) pon(ALTOS, e, n); for (const e of [3, 26, 50, 74, 98, 120]) pon(FAROLES, e, n + Math.sign(n)); }
  for (const [x, y] of [[-1089, 298], [-1062, 299], [-1036, 300], [-1086, 330], [-1038, 331], [-1088, 362], [-1062, 363], [-1035, 363]]) BRAZOS.push([x, y]);
  const EN = FAROLES.length; for (const q of [[-1069, 345], [-1053.5, 345], [-1069, 327], [-1053, 327], [-1067, 309]]) FAROLES.push(q);
  for (const [k, n, alto] of [["ex_alto", ALTOS, 10.9], ["ex_brazos", BRAZOS, 8.7], ["ex_farol", FAROLES, 4.2]]) { P.push({ clase: k, ancho: .5, fondo: .5, alto, arma(d, pon) { pon(k, 0, 0, 0, null, null, { lejos: 1 }); } }); P.push({ sitios: n.map(([x, y], i) => [x, y, g, k, i]) }); }
  (window.__vidaMas = window.__vidaMas || []).push(({ C }) => { const f = [], h = []; for (const [n, z, r, a, R, k] of [[ALTOS, 9.5, 27, .74, .95, [.96, .97, 1]], [BRAZOS, 8.1, 20, .80, .85, [1, .93, .80]], [FAROLES, 3.74, 8, .5, .42, [1, .80, .50]]]) for (const [i, [x, y]] of n.entries()) { h.push(n === FAROLES && i >= EN ? [x, y, 13, .72] : [x, y, r, a]); f.push([x, y, C.altura(x, y) + z, R, ...k]); } C.luces.push({ c: h, f }); C.alumbra(); return () => ({}); });
}
