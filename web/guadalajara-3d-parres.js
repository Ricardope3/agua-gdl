// La plaza que está encima del túnel del Periférico Norte, junto al retorno de José Parres Arias: el piso rosa, el patio redondo y las pérgolas blancas en curva.
// Las formas se calcaron de la foto satelital de Esri; las alturas, los postes y las bancas son a ojo, y la página lo dice.
(() => {
  const { sin, cos, hypot, PI, round, max, min } = Math, G = PI / 180, BLANCO = [.93, .93, .91], CLARO = [.80, .765, .69], BORDE = [.74, .72, .68], MADERA = [.52, .39, .28];
  // los puntos se midieron en la foto: de sus pixeles a metros del mapa
  const m = (a, b) => [-3468.234 + a * .13966 + b * .00139, 7652.012 + a * .0014 - b * .13884], X = -3428, Y = 7597, K = .1394;
  const PLAZA = [[[178, 125], [351, 174], [400, 215], [400, 500], [330, 505], [75, 497], [94, 410]], [[400, 215], [428, 223], [453, 227], [483, 249], [505, 293], [483, 351], [450, 377], [400, 400]], [[400, 377], [450, 377], [458, 395], [450, 432], [432, 468], [400, 490]], [[238, 502], [330, 505], [303, 545]]];
  // la tierra: de la plaza al retorno, y la isla de adentro del retorno
  const TIERRA = [[[351, 172], [606, 247], [555, 285], [512, 336], [400, 336], [400, 200]], [[400, 336], [512, 336], [483, 395], [471, 440], [475, 484], [400, 484]], [[400, 484], [475, 484], [505, 541], [540, 630], [303, 562], [303, 484]], [[75, 495], [303, 495], [303, 562], [72, 499]], [[676, 322], [610, 574], [578, 562], [545, 512], [541, 446], [570, 388], [622, 340]]];
  // las pérgolas: centro, radio de adentro y de afuera, y de qué ángulo a cuál
  const ARCOS = [[240, 228, 38, 73, 31, 196], [433, 300, 38, 73, -77, 94], [322, 400, 57, 86, 25, 107], [337, 385, 84, 122, 202, 358]], RECTA = [[143, 300], [100, 412], [178, 315], [127, 432]], PATIO = [322, 413, 42], ALTO = 3;
  const POSTES = [], piezas = (f) => { for (const [cx, cy, r, R, a, b] of ARCOS) { const n = max(2, round((b - a) * G * R * K / 4.4)), o = m(cx, cy); f((t, q) => { const g = (a + (b - a) * t) * G, s = (r + (R - r) * q) * K; return [o[0] + s * cos(g), o[1] + s * sin(g)]; }, n, (b - a) * G * R * K); }
    const [A, B, C, D] = RECTA.map((p) => m(...p)); f((t, q) => [0, 1].map((i) => (A[i] + (B[i] - A[i]) * t) * (1 - q) + (C[i] + (D[i] - C[i]) * t) * q), 4, hypot(B[0] - A[0], B[1] - A[1])); };
  piezas((en, n) => { for (let i = 0; i <= n; i++) for (const q of [.12, .88]) POSTES.push(en(i / n, q)); });
  // los árboles que se ven en la foto
  const ARBOL = [[222, 474, 5.2, "laurel", 4.2], [408, 538, 5.0, "pluma", 3.6], [450, 526, 5.6, "laurel", 4.2], [478, 572, 4.6, "pluma", 3.2]].map(([a, b, ...r]) => [...m(a, b), ...r]);
  const FOCOS = []; piezas((en, n) => { for (const t of n > 6 ? [.2, .5, .8] : [.5]) FOCOS.push(en(t, .5)); });

  const corta = (P, i, v, s) => P.flatMap((a, k) => { const b = P[(k + 1) % P.length], d = (a[i] - v) * s, e = (b[i] - v) * s, t = d / (d - e); return [...(d >= 0 ? [a] : []), ...(d >= 0 !== e >= 0 ? [[a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]] : [])]; });
  let alto = () => 0; // qué tanto sube el suelo respecto a (X, Y): se sabe cuando ya cargó el terreno
  const dibuja = (h, det) => {
    const L = (p) => [p[0] - X, p[1] - Y], viga = (a, b, z, w, g, k) => { a = L(a); b = L(b); const d = hypot(b[0] - a[0], b[1] - a[1]) || 1, u = (b[0] - a[0]) / d * w / 2, v = (b[1] - a[1]) / d * w / 2, q = [[a[0] + v, a[1] - u], [b[0] + v, b[1] - u], [b[0] - v, b[1] + u], [a[0] - v, a[1] + u]]; h.prisma(q, q, z, z + g, k); };
    for (const p of POSTES) { const [x, y] = L(p), z = alto(...p); h.tubo(x, y, z - .1, ALTO, .075, .075, det ? 6 : 3, BLANCO); if (det) h.tubo(x, y, z - .05, z + .16, .2, .17, 8, BORDE); }
    piezas((en, n, largo) => { const s = det ? n * 4 : n * 2; for (const q of [.12, .88]) for (let i = 0; i < s; i++) viga(en(i / s, q), en((i + 1) / s, q), ALTO, .12, .16, BLANCO); const l = round(largo / (det ? .72 : 1.5)); for (let i = 0; i <= l; i++) viga(en(i / l, 0), en(i / l, 1), ALTO + .16, det ? .09 : .16, .13, BLANCO); });
    // el patio redondo y su banca corrida, abierta hacia el poniente
    const o = m(PATIO[0], PATIO[1]), r = PATIO[2] * K, n = det ? 40 : 18, z = max(...Array.from({ length: 13 }, (_, i) => alto(o[0] + (i && r * cos(i * PI / 6)), o[1] + (i && r * sin(i * PI / 6))))) + .08; h.tubo(...L(o), z - .5, z + .10, r, r, n, CLARO);
    const banca = (a) => [o[0] + (r - .3) * cos(a * G), o[1] + (r - .3) * sin(a * G)]; for (let a = -105; a < 75; a += 15) { viga(banca(a), banca(a + 15), z + .1, .36, .36, BORDE); if (det) viga(banca(a), banca(a + 15), z + .46, .42, .05, MADERA); }
    for (const p of FOCOS) h.bola(...L(p), ALTO + .02, .13, .13, .16, 0, [1, .93, .76], 3);
    // de lejos ya no se dibujan los pisos (guadalajara-3d-pisos.js): aquí van lisos, en cuadros de 6 m para seguir al terreno, y tapan la calle pintada
    if (!det) for (const [Q, k, z] of [...TIERRA.map((q) => [q, [.54, .47, .34], .12]), ...PLAZA.map((q) => [q, [.70, .59, .53], .16])]) { const P = Q.map((q) => m(...q)), X0 = P.map((p) => p[0]), Y0 = P.map((p) => p[1]), a = (p) => [p[0] - X, p[1] - Y, alto(...p) + z];
      for (let x = min(...X0); x < max(...X0); x += 6) for (let y = min(...Y0); y < max(...Y0); y += 6) { const c = [[0, x, 1], [0, x + 6, -1], [1, y, 1], [1, y + 6, -1]].reduce((R, q) => corta(R, ...q), P).reverse(); for (let i = 2; i < c.length; i++) h.tri(a(c[0]), a(c[i - 1]), a(c[i]), k); } }
    // la guarnición de la tierra junto al retorno
    for (const l of [[[606, 247], [555, 285], [512, 336], [483, 395], [471, 440], [475, 484], [505, 541], [540, 630]], [[622, 340], [570, 388], [541, 446], [545, 512], [578, 562], [610, 574]]]) for (let i = 1; i < l.length; i++) { const a = m(...l[i - 1]), b = m(...l[i]); viga(a, b, (alto(...a) + alto(...b)) / 2 - .1, .2, .27, BORDE); }
    return h; };

  const piso = (t, z) => (p) => ({ t, eje: .28, de: [X, Y], z, p: p.map((q) => m(...q)) });
  (window.__pisos ||= []).push(...TIERRA.map(piso(19, .05)), ...PLAZA.map(piso(13, .075)));
  (window.__figurasMas ||= []).push(({ FIG, hoja }) => { FIG.parres = () => dibuja(hoja(), 1); FIG.parresL = () => dibuja(hoja(), 0); return {}; });
  (window.__sinGente ||= []).push((x, y) => hypot(x - X, y - Y) < 60 && POSTES.some((p) => hypot(x - p[0], y - p[1]) < .5));
  (window.__puestos ||= []).push({ sitios: [[250, 262, 1.2, "trio"], [335, 232, 4, "pareja"], [252, 372, .4, "familia"], [262, 352, 2.2, "trio"], [402, 316, 5.1, "solo"], [150, 440, 3.1, "pareja"], [205, 290, .8, "solo"], [300, 470, 2.6, "pareja"]].map(([a, b, g, q], i) => [...m(a, b), g, q, 940 + i]) });
  (window.__vidaMas ||= []).push((V) => {
    const { C, chico, monton, mete, sube, obras, proyecta, cerca2 } = V, M = {}, z = C.altura(X, Y); alto = (x, y) => C.altura(x, y) - z;
    C.siembran?.push((q) => q.siembra("parres", ARBOL.map(([x, y, h, e, r], i) => [x, y, null, h, e, r, i * 1.7 + .4])));
    const una = (n) => { if (!M[n]) { M[n] = monton(n, C.gl.STATIC_DRAW); mete(M[n], X, Y, z, 1, 1, 0); sube(M[n]); } return M[n]; };
    obras.push((ojo) => { const d = hypot(ojo[0] - X, ojo[1] - Y, ojo[2] - z); return d < (chico ? 700 : 1500) && C.seVe(X - 38, Y - 28, X + 38, Y + 28, z - 1, z + 5) ? [una(d > (chico ? 90 : 190) ? "parresL" : "parres")] : []; });
    proyecta.push((ojo) => cerca2(X, Y, ojo, chico ? 200 : 400) ? [una("parres")] : []);
    C.solidos.push((x0, y0, x1, y1, pon) => { for (const [x, y] of POSTES) if (x >= x0 && x < x1 && y >= y0 && y < y1) pon(x, y, .1, .1, 1, 0, ALTO, 0); });
    C.luces.push({ c: FOCOS.map(([x, y]) => [x, y, 8, .6]), f: [] }); C.alumbra();
    return () => ({ parres: Object.values(M).reduce((n, q) => n + q.h.n * q.n / 3, 0) }); });
})();
