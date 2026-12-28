// Los coches de /guadalajara-3d como tráfico de verdad: cada uno sigue su carril y al de adelante, se para en rojo y en el alto, cede el paso, se cambia de carril y da vuelta en curva.
// No dibuja nada: guadalajara-3d-trafico.js le da las losas de capas-3d/trafico (experiments/ciudad-3d/trafico.py, que explica el formato) y pinta lo que sale de aquí. Quién circula y los tiempos de los semáforos son inventados, y la página lo dice.
// Nombres: J cruce, D una calle en un sentido, F un carril de D, K el camino de un carril a otro dentro de un cruce. Las distancias de un coche se miden en su odómetro (d, la defensa de enfrente).
window.__flujo = (opciones) => {
  "use strict"; const { trae, indice, paradas, dado = Math.random, tope = 600, elige: vehiculo, hora = () => 0, estorbos = [], otroPiso = () => false } = opciones;
  const { min, max, abs, hypot, sqrt, floor, ceil, sin, cos, atan2, tan, PI } = Math, lim = (x, a, b) => x < a ? a : x > b ? b : x, X0 = indice.x0, Y1 = indice.y1, LADO = indice.lado;
  // cuántos metros de carril le tocan a cada coche, por clase de calle: [de día, de noche]. Es inventado; se ajustó a ojo contra fotos de avenida Vallarta
  const CADA = { 5: [420, 800], 6: [210, 480], 7: [100, 230], 8: [54, 150], 9: [48, 120], 10: [46, 110], 11: [34, 90] }, cada = (cl) => { const [a, b] = CADA[cl]; return a + (b - a) * hora(); };
  const PASO = .05, HOLGURA = 2.2, HOLGURA_LARGA = 3.1, base = new Map(indice.losas.map(([i, j, b]) => [i + "," + j, b]));
  const cruces = new Map(), pend = new Map(), losas = new Map(), tareas = [], reja = new Map(), CEL = 60; let T = 0, turno = 0, ids = 0, coches = [], activos = new Set(), vias = new Set(), cx = 0, cy = 0, R = 0, factor = 1;
  const por = new Map(); // id -> coche
  const giro = (a, b) => { let g = (b - a) % (2 * PI); return g > PI ? g - 2 * PI : g < -PI ? g + 2 * PI : g; };

  // ---- losas ----
  function* lee(b, li, lj, b0) {
    let p = 0; const v = () => { let n = 0, k = 1, c; do { c = b[p++]; n += (c & 127) * k; k *= 128; } while (c > 127); return n; }, z = () => { const n = v(); return n & 1 ? -(n + 1) / 2 : n / 2; };
    const ox = X0 + li * LADO, oy = Y1 - (lj + 1) * LADO, nc = v(), mios = []; let x = 0, y = 0;
    for (let k = 0; k < nc; k++) { x += z(); y += z(); const J = { id: b0 + k, x: ox + x / 8, y: oy + y / 8, az: suelo(ox + x / 8, oy + y / 8), tipo: v(), br: [], ok: [], K: null, prim: null, fases: 1 }; for (let n = v(); n--;) { const d = v() / 4, c = v(), sal = v(); J.br.push({ d, ctl: c >> 3, fase: c & 7, sal, ent: null, sale: null, rod: null }); if (c >> 3 === 3) J.fases = max(J.fases, (c & 7) + 1); } mios.push(J); if (k % 200 === 199) yield; }
    const nl = v(), noms = new TextDecoder().decode(b.subarray(p, p + nl)).split("\n"); p += nl; const calles = []; let u = 0;
    for (let n = v(), q = 0; q < n; q++) { u += v(); const A = b0 + u, B = A + z(), br = v(), fl = v(), ca = v(), w = v() / 20, vel = v() * 5 / 3.6, nom = noms[v()], e = { id: ids++, A, B, ba: br & 15, bb: br >> 4, cl: (fl & 7) + 5, uno: !!(fl & 8), lig: !!(fl & 16), ring: !!(fl & 32), priv: !!(fl & 64), niv: ((fl >> 7 & 3) - 1) * (fl & 2048 ? 2 : 1), w, vel, nom, n: [ca & 7, ca >> 3], fle: [null, null] };
      for (const i of [0, 1]) if (fl & 512 << i) e.fle[i] = Array.from({ length: e.n[i] }, ((m) => (_, k) => m / 2 ** (3 * k) & 7)(v()));
      const P = []; let a = 0, h = 0; for (let k = v(); k--;) { a += z(); h += z(); P.push([ox + a / 8, oy + h / 8]); } traza(e, P); calles.push(e); if (q % 60 === 59) yield; }
    const rod = []; u = 0; for (let n = v(); n--;) { u += v(); const bo = v(), P = []; let a = 0, h = 0; for (let k = v(); k--;) { a += z(); h += z(); P.push([ox + a / 8, oy + h / 8]); } rod.push([u, bo, P]); }
    for (const [c, bo, P] of rod) { const q = mios[c].br[bo & 15]; (q.rod || (q.rod = {}))[bo >> 4] = P; }
    yield; for (const J of mios) { cruces.set(J.id, J); for (const [e, fin] of pend.get(J.id) || []) pone(e, J, fin); pend.delete(J.id); }
    let k = 0; for (const e of calles) { liga(e); if (++k % 100 === 0) yield; }
    losas.set(li + "," + lj, { mios, calles });
  }
  // la suerte de cada calle y de cada cruce sale de dónde está: la misma en cada visita, sin importar en qué orden lleguen las losas
  function suelo(...v) { return v.reduce((t, q, i) => (t * 31 + abs(Math.round(q * 8)) * (i + 3)) % 99991, 7); }
  // redondea las esquinas del trazo y guarda, por punto, la distancia, la normal a la derecha y la velocidad que aguanta la curva
  function traza(e, P) {
    const Q = [P[0]]; for (let i = 1; i < P.length - 1; i++) { const [a, b, c] = [P[i - 1], P[i], P[i + 1]], u = hypot(b[0] - a[0], b[1] - a[1]), v = hypot(c[0] - b[0], c[1] - b[1]); if (u < .05 || v < .05) continue; const g = abs(giro(atan2(b[1] - a[1], b[0] - a[0]), atan2(c[1] - b[1], c[0] - b[0]))); if (g < .12) { Q.push(b); continue; } const r = min(u * .48, v * .48, 3 + g * 4), p = [b[0] + (a[0] - b[0]) * r / u, b[1] + (a[1] - b[1]) * r / u], q = [b[0] + (c[0] - b[0]) * r / v, b[1] + (c[1] - b[1]) * r / v], m = g > .5 ? 6 : 3; for (let k = 0; k <= m; k++) { const t = k / m, s = 1 - t; Q.push([p[0] * s * s + 2 * b[0] * s * t + q[0] * t * t, p[1] * s * s + 2 * b[1] * s * t + q[1] * t * t]); } }
    Q.push(P[P.length - 1]); const n = Q.length, X = e.X = new Float32Array(n), Y = e.Y = new Float32Array(n), S = e.S = new Float32Array(n), N = e.N = new Float32Array(2 * n); for (let i = 0; i < n; i++) { X[i] = Q[i][0]; Y[i] = Q[i][1]; if (i) S[i] = S[i - 1] + hypot(X[i] - X[i - 1], Y[i] - Y[i - 1]); } e.L = S[n - 1]; e.az = suelo(P[0][0], P[0][1], P[P.length - 1][0], P[P.length - 1][1]);
    const rum = []; for (let i = 0; i < n - 1; i++) rum.push(atan2(Y[i + 1] - Y[i], X[i + 1] - X[i])); e.lento = [];
    for (let i = 0; i < n; i++) { const a = rum[max(0, i - 1)], b = rum[min(n - 2, i)], g = giro(a, b), m = a + g / 2, k = (e.cl < 7 && !e.uno ? 1 + min(.17, abs(g) * .5) : 1) / max(.5, cos(g / 2)); N[2 * i] = sin(m) * k; N[2 * i + 1] = -cos(m) * k; if (i && i < n - 1) { const l = max(2.5, (S[i + 1] - S[i - 1]) / 2), v = sqrt(2.3 * l / max(1e-4, abs(g))); if (v < e.vel * 1.2) e.lento.push([S[i], max(2.6, v)]); } }
  }
  // amarra una punta de la calle a su cruce, o la deja esperando a que llegue
  const pone = (e, J, fin) => { const k = fin ? e.bb : e.ba, br = J.br[k], [ida, vuelta] = e.D; if (J.tipo & 5 && J.br.length > 2 && e.L > 30) br.d = max(br.d, 5.3); // con semáforo, la cebra cabe detrás de la raya
    if (fin) { e.JB = J; if (ida) { ida.J1 = J; ida.b1 = k; ida.s1 = e.L - br.d; br.ent = ida; } if (vuelta) { vuelta.J0 = J; vuelta.b0 = k; vuelta.s0 = br.d; br.sale = vuelta; } } else { e.JA = J; if (ida) { ida.J0 = J; ida.b0 = k; ida.s0 = br.d; br.sale = ida; } if (vuelta) { vuelta.J1 = J; vuelta.b1 = k; vuelta.s1 = e.L - br.d; br.ent = vuelta; } } for (const D of e.D) if (D) for (const F of D.F) { F.a = D.s0; F.b = max(D.s1, D.s0 + .5); } };
  const une = (e, fin) => { const id = fin ? e.B : e.A, J = cruces.get(id); if (J) pone(e, J, fin); else pend.has(id) ? pend.get(id).push([e, fin]) : pend.set(id, [[e, fin]]); };
  function liga(e) {
    e.D = [null, null]; if (e.cl === 6 && e.n[0] && e.n[1]) e.w = 2.35; const W = e.w * (e.n[0] + e.n[1]);
    for (const i of [0, 1]) if (e.n[i]) { const D = e.D[i] = { id: 2 * e.id + i, e, g: i ? -1 : 1, n: e.n[i], J0: null, J1: null, s0: 0, s1: e.L, F: [], vivo: false, L: e.L }; for (let k = 0; k < D.n; k++) D.F.push({ D, i: k, o: W / 2 - e.w * (D.n - k) + e.w / 2, a: 0, b: e.L, l: [], est: null, sal: [], carril: true }); }
    une(e, false); une(e, true);
    // la reja: en qué cuadros de 60 m cae la calle, todos. Se camina de a poco y por cada quiebre, y si el paso cambia de columna y de renglón a la vez se apuntan los dos de en medio: si falta uno, quien pregunte ahí por las calles de junto no la encuentra
    let u = 0, w = 0; const en = (i, j) => { const k = i + "," + j; if (!reja.has(k)) reja.set(k, new Set()); reja.get(k).add(e); };
    for (let i = 0; i < e.S.length; i++) { const q = i ? max(1, Math.ceil((e.S[i] - e.S[i - 1]) / CEL)) : 1; for (let k = 1; k <= q; k++) { const t = k / q, h = max(0, i - 1), a = floor((e.X[h] + (e.X[i] - e.X[h]) * t) / CEL), b = floor((e.Y[h] + (e.Y[i] - e.Y[h]) * t) / CEL); if (i && a !== u && b !== w) { en(a, w); en(u, b); } en(a, b); u = a; w = b; } }
  }
  // el punto de una calle a s metros de donde empieza su sentido, corrido o metros a la derecha
  const enCalle = (D, s, o, q) => { const e = D.e, S = e.S, u = D.g > 0 ? s : e.L - s; let a = 0, b = S.length - 2; while (a < b) { const m = a + b + 1 >> 1; if (S[m] <= u) a = m; else b = m - 1; } const t = lim((u - S[a]) / max(.001, S[a + 1] - S[a]), -9, 9), h = lim(t, 0, 1), X = e.X, Y = e.Y, N = e.N; o *= D.g; q[0] = X[a] + (X[a + 1] - X[a]) * t + (N[2 * a] + (N[2 * a + 2] - N[2 * a]) * h) * o; q[1] = Y[a] + (Y[a + 1] - Y[a]) * t + (N[2 * a + 1] + (N[2 * a + 3] - N[2 * a + 1]) * h) * o; return q; };
  const enPaso = (K, s, q) => { const P = K.P, n = P.length / 2 - 1, t = lim(s / K.L, 0, 1) * n, i = min(n - 1, floor(t)), f = t - i; q[0] = P[2 * i] + (P[2 * i + 2] - P[2 * i]) * f; q[1] = P[2 * i + 1] + (P[2 * i + 3] - P[2 * i + 1]) * f; return q; };
  const rumbo = (() => { const a = [0, 0], b = [0, 0]; return (D, s) => { enCalle(D, s - .6, 0, a); enCalle(D, s + .6, 0, b); return atan2(b[1] - a[1], b[0] - a[0]); }; })();

  // ---- cruces: los caminos de carril a carril y dónde se estorban ----
  function* arma(J) {
    let Ks = []; J.armando = true; for (let ronda = 0; ; ronda++) { Ks = [];
    for (let j = 0; j < J.br.length; j++) { const B = J.br[j], D = B.ent; if (!D || !B.sal) continue; const h0 = rumbo(D, D.s1), ex = []; for (let o = 0; o < J.br.length; o++) if (B.sal >> o & 1 && J.br[o].sale) ex.push([o, J.br[o].sale, giro(h0, rumbo(J.br[o].sale, J.br[o].sale.s0))]);
      if (!ex.length) continue; ex.sort((a, b) => b[2] - a[2]); let rec = ex.reduce((a, b) => abs(b[2]) < abs(a[2]) ? b : a); if (abs(rec[2]) > .75) rec = null; const n = D.n, fle = D.e.fle[D.g > 0 ? 0 : 1], pares = [];
      for (const x of ex) { const m = x[1].n, izq = x !== rec && (rec ? x[2] > rec[2] : x[2] > 0); let ls = [];
        if (fle && fle.some(Boolean)) { const bit = x === rec ? 2 : izq ? 4 : 1; for (let i = 0; i < n; i++) if (fle[i] & bit || !fle[i] && x === rec) ls.push(i); }
        if (!ls.length) { if (x === rec) for (let i = 0; i < n; i++) ls.push(i); else if (rec || n === 1) ls = [izq ? 0 : n - 1]; else { const mitad = ex.some((y) => (y[2] > 0) !== (x[2] > 0)); for (let i = 0; i < n; i++) if (!mitad || (izq ? i < n / 2 : i >= n / 2)) ls.push(i); if (!ls.length) ls = [izq ? 0 : n - 1]; } }
        // de frente y con carriles de sobra, cada uno sigue en el suyo: van juntos, corridos a donde menos se desvían, y dejan libre el lado por donde se incorpora el enlace; el enlace toma ese carril y no el de en medio
        const de = (A) => { const q = enCalle(D, D.s1, 0, [0, 0]), p = enCalle(A, max(A.s0, A.s1 - 25), 0, [0, 0]); return (p[0] - q[0]) * -sin(h0) + (p[1] - q[1]) * cos(h0); }, con = x === rec && m > ls.length ? J.br.filter((b) => b !== B && b.ent && !b.ent.cerrada && b.ent !== D && b.sal >> x[0] & 1 && b.ent.e.lig !== D.e.lig).map((b) => de(b.ent)) : []; let corre = -1;
        if (x === rec && m > ls.length) { if (con.length) corre = con[0] > 0 ? m - ls.length : 0; else if (ls.length > 1) { const p = [0, 0], q = [0, 0]; let me = 1e9; for (let c = 0; c <= m - ls.length; c++) { let t = 0; ls.forEach((i, k) => { enCalle(D, D.s1, D.F[i].o, q); enCalle(x[1], x[1].s0, x[1].F[c + k].o, p); t += abs((p[0] - q[0]) * -sin(h0) + (p[1] - q[1]) * cos(h0)); }); if (t < me - .1) { me = t; corre = c; } } } }
        ls.forEach((i, k) => { let ol; if (corre >= 0) ol = corre + k; else if (x === rec) { const q = enCalle(D, D.s1, D.F[i].o, [0, 0]), p = [0, 0]; let me = 1e9; for (let c = 0; c < m; c++) { enCalle(x[1], x[1].s0, x[1].F[c].o, p); const d = abs((p[0] - q[0]) * -sin(h0) + (p[1] - q[1]) * cos(h0)); if (d < me) { me = d; ol = c; } } } else ol = izq ? min(k, m - 1) : max(0, m - ls.length + k); pares.push([i, x, ol, x === rec ? 0 : izq ? 1 : -1]); }); }
      for (let i = 0; i < n; i++) if (!pares.some((p) => p[0] === i)) { const x = rec || ex[i < n / 2 ? 0 : ex.length - 1]; pares.push([i, x, min(i, x[1].n - 1), x === rec ? 0 : x[2] > 0 ? 1 : -1]); }
      for (const [i, x, ol, lado] of pares) { const F = D.F[i], G = x[1].F[ol], K = camino(J, F, G, B.rod && B.rod[x[0]]); Object.assign(K, { J, F, G, j, o: x[0], lado, giro: x[2], l: [], est: null, conf: new Map(), rango: B.ctl === 0 || B.ctl === 3 ? 3 - (lado ? lado > 0 ? .6 : .3 : 0) : B.ctl === 4 ? 1 : 0 }); Ks.push(K); }
      yield; }
    if (ronda === 2 || !aparta(J, Ks)) break; yield; }
    for (let a = 0; a < Ks.length; a++) { for (let b = a + 1; b < Ks.length; b++) choca(Ks[a], Ks[b]); if (a % 4 === 3) yield; }
    // hasta qué largo de coche cabe por cada camino: ni vueltas cerradas ni barrer a quien espera en otro brazo
    { const q = [0, 0]; for (const K of Ks) { const v = K.V.reduce((a, b) => min(a, b)); K.cabe = v < 2.9 ? 6 : v < 3.6 ? 9 : 99; K.aire = 9; for (let j = 0; j < J.br.length; j++) { const D = J.br[j].ent; if (!D || j === K.j) continue; for (const F of D.F) for (let m = 0; m < 6; m += 1.5) { enCalle(D, D.s1 - m, F.o, q); for (let i = 0; i < K.P.length; i += 2) { const d = hypot(K.P[i] - q[0], K.P[i + 1] - q[1]); if (d < K.aire) K.aire = d; if (d < 3) K.cabe = min(K.cabe, 6); else if (d < 4.1) K.cabe = min(K.cabe, 7); } } } } }
    // los carriles de junto cuyo primer coche rozaría un camión al dar la vuelta
    { const a = [0, 0], b = [0, 0], q = [0, 0, 0, 0], M = { l: 10.6, a: 2.5, e: 5.51, v: 2.33 }; for (const K of Ks) { K.roza = null; const D = K.F.D; if (D.n < 2) continue; const pt = (s, o) => s < 0 ? enCalle(D, K.F.b + s, K.F.o, o) : enPaso(K, min(s, K.L), o);
      for (const f of D.F) if (f !== K.F) { enCalle(D, f.b - 2.3, f.o, a); enCalle(D, f.b - 3.3, f.o, b); const l = hypot(a[0] - b[0], a[1] - b[1]) || 1, g = { m: { l: 4.6, a: 1.9 }, x: a[0], y: a[1], dx: (a[0] - b[0]) / l, dy: (a[1] - b[1]) / l };
        for (let s = 1; s < min(K.L, 24); s++) { pt(s - M.v, a); pt(s - M.v - M.e, b); let dx = a[0] - b[0], dy = a[1] - b[1]; const h = hypot(dx, dy) || 1; dx /= h; dy /= h; if (encima(a[0] + dx * (M.v - M.l / 2), a[1] + dy * (M.v - M.l / 2), dx, dy, M.l / 2, M.a / 2, g, .1)) { (K.roza || (K.roza = [])).push(f); (f.barre || (f.barre = [])).push(K); break; } } } } }
    for (const B of J.br) if (B.ent) for (const F of B.ent.F) F.sal = []; for (const K of Ks) { K.F.sal.push(K); K.niv = F0(K.F.D.e.niv, K.G.D.e.niv); } J.caja = [1e9, 1e9, -1e9, -1e9]; for (const K of Ks) for (const i of [0, 1]) { J.caja[i] = min(J.caja[i], K.caja[i]); J.caja[i + 2] = max(J.caja[i + 2], K.caja[i + 2]); } J.K = Ks; J.armando = false;
    // dos tiempos del semáforo que no se estorban (los dos sentidos de una avenida) van juntos
    for (let a = 0; J.fases > 2 && a < J.fases - 1; a++) for (let b = a + 1; J.fases > 2 && b < J.fases; b++) { const fa = (j) => J.br[j].ctl === 3 ? J.br[j].fase : -1; if (Ks.some((K) => fa(K.j) === a && [...K.conf].some(([Q, q]) => q.t !== 1 && fa(Q.j) === b && !(K.lado > 0) && !(Q.lado > 0)))) continue; for (const B of J.br) if (B.ctl === 3) { if (B.fase === b) B.fase = a; else if (B.fase > b) B.fase--; } J.fases--; b--; }
    for (const B of J.br) if (B.ent && !B.ent.cerrada && sinSalida(B.ent)) cierra(B.ent, porQuien(B.ent));
  }
  // si un camino pasa rozando a quien espera (o a quien ya salió) en otro brazo, la raya de ese brazo se recorre hacia afuera
  function aparta(J, Ks) {
    const q = [0, 0]; let algo = false; for (let j = 0; j < J.br.length; j++) for (const D of [J.br[j].ent, J.br[j].sale]) if (D) { const ent = D === J.br[j].ent; let mas = 0; for (const F of D.F) for (const K of Ks) { if (ent ? K.j === j : K.o === j) continue; const n = K.P.length / 2, H = K.o !== j && K.j !== j && K.F.D.e.cl > 6 && K.G.D.e.cl > 6 ? 3.4 : ent ? 2.05 : 2.3; for (let m = ent ? 0 : .5; m < (H > 3 ? 11 : 8); m += .5) { enCalle(D, ent ? D.s1 - m : D.s0 + m, F.o, q); const B = K.caja; if (q[0] < B[0] - H || q[0] > B[2] + H || q[1] < B[1] - H || q[1] > B[3] + H) continue; for (let i = 0; i < n; i++) if (abs(K.P[2 * i] - q[0]) < H && hypot(K.P[2 * i] - q[0], K.P[2 * i + 1] - q[1]) < H) { mas = max(mas, m + .5); break; } } }
      if (mas) { const u = min(mas, D.s1 - D.s0 - 7); if (u > .2) { algo = true; if (ent) D.s1 -= u; else D.s0 += u; for (const F of D.F) { F.a = D.s0; F.b = D.s1; } } } }
    return algo;
  }
  // a pasos iguales, de unos 60 cm
  const parejo = (pts) => { const M = [0]; for (let i = 1; i < pts.length; i++) M.push(M[i - 1] + hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); const L = max(.5, M[M.length - 1]), n = max(4, ceil(L / .6)), r = []; let i = 0; for (let c = 0; c <= n; c++) { const s = L * c / n; while (i < pts.length - 2 && M[i + 1] < s) i++; const t = lim((s - M[i]) / max(.001, M[i + 1] - M[i]), 0, 1); r.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t]); } r.L = L; return r; };
  // el radio en un punto de esa línea, el menor de toda, y cuánto se aparta un punto de otra
  const radio = (p, i) => { const a = p[i - 2], b = p[i], c = p[i + 2]; return (hypot(b[0] - a[0], b[1] - a[1]) + hypot(c[0] - b[0], c[1] - b[1])) / 2 / max(1e-4, abs(giro(atan2(b[1] - a[1], b[0] - a[0]), atan2(c[1] - b[1], c[0] - b[0])))); }, cerrada = (p) => { let m = 1e9; for (let i = 2; i < p.length - 2; i++) m = min(m, radio(p, i)); return m; };
  const seVa = (q, p) => { let m = 1e9; for (let i = 1; i < p.length; i++) { const a = p[i - 1], ux = p[i][0] - a[0], uy = p[i][1] - a[1], t = lim(((q[0] - a[0]) * ux + (q[1] - a[1]) * uy) / max(1e-6, ux * ux + uy * uy), 0, 1); m = min(m, hypot(q[0] - a[0] - ux * t, q[1] - a[1] - uy * t)); } return m; };
  // cuánto queda un punto fuera de la calle: más allá de la orilla de la más cercana y, por una calle de adentro, más lejos de su trazo que el carril
  const orillas = (p, rod, o) => { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [x, y] of p) { x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y); } const S = [], mete = (ax, ay, bx, by, w) => { if (max(ax, bx) > x0 - 12 && min(ax, bx) < x1 + 12 && max(ay, by) > y0 - 12 && min(ay, by) < y1 + 12) { const ux = bx - ax, uy = by - ay; S.push(ax, ay, ux, uy, 1 / max(1e-6, ux * ux + uy * uy), w); } };
    cercaDe((x0 + x1) / 2, (y0 + y1) / 2, hypot(x1 - x0, y1 - y0) / 2 + 12, (e) => { for (let i = 1; i < e.S.length; i++) mete(e.X[i - 1], e.Y[i - 1], e.X[i], e.Y[i], e.w * (e.n[0] + e.n[1]) / 2); }); if (rod) for (let i = 1; i < rod.length; i++) mete(rod[i - 1][0], rod[i - 1][1], rod[i][0], rod[i][1], o);
    return (q) => { let m = 1e9; for (let i = 0; i < S.length; i += 6) { const x = q[0] - S[i], y = q[1] - S[i + 1], t = lim((x * S[i + 2] + y * S[i + 3]) * S[i + 4], 0, 1), u = x - S[i + 2] * t, v = y - S[i + 3] * t, d = sqrt(u * u + v * v) - S[i + 5]; if (d < m) { m = d; if (m <= 0) return 0; } } return m > 12 ? 12 : m; }; };
  // una línea doblada (menos de 1 m de radio) hace girar al coche parado: se cambia por la más abierta que salga de alisarla ahí nomás, sin mover las puntas ni sacarla de la calle más que hoy
  const desdobla = (hoy, otra, rod, o) => { let va = hoy, r = cerrada(hoy); if (r >= 1) return hoy; const sale = orillas(hoy, rod, o), cabe = (q) => { const f = sale(q); if (f <= .15) return true; let d = 1e9, k; for (const h of hoy) { const x = (h[0] - q[0]) ** 2 + (h[1] - q[1]) ** 2; if (x < d) { d = x; k = h; } } return f <= sale(k) + .15; };
    for (const base of otra ? [parejo(otra()), hoy] : [hoy]) { if (base !== hoy && !base.every(cabe)) continue; let p = base, x = cerrada(p); for (let v = 0; ; v++) { if (x > r + .05) { if (p !== base && !p.every(cabe)) break; r = x; va = p; } if (r >= 1.6 || v === 40) break; const n = p.length - 1, m = new Uint8Array(n + 1); for (let i = 2; i < n - 1; i++) if (radio(p, i) < 1.6) for (let k = max(2, i - 5 - v / 4 | 0); k <= min(n - 2, i + 5 + v / 4); k++) m[k] = 1; for (let w = 0; w < 4; w++) { const c = p; p = c.slice(); for (let i = 2; i < n - 1; i++) if (m[i]) p[i] = [(c[i - 1][0] + 2 * c[i][0] + c[i + 1][0]) / 4, (c[i - 1][1] + 2 * c[i][1] + c[i + 1][1]) / 4]; } if (p.some((q, i) => m[i] && seVa(q, base) > 1.2)) break; p = parejo(p); x = cerrada(p); } if (r >= 1.6) break; }
    return va; };
  function camino(J, F, G, rod) {
    const A = F.D, B = G.D, p = enCalle(A, A.s1, F.o, [0, 0]), q = enCalle(B, B.s0, G.o, [0, 0]), h = rumbo(A, A.s1), k = rumbo(B, B.s0), hx = cos(h), hy = sin(h), kx = cos(k), ky = sin(k), dx = q[0] - p[0], dy = q[1] - p[1], d = max(.5, hypot(dx, dy)); let pts = [], otra = null;
    if (rod) { // por una glorieta o una calle de adentro: los puntos del trazo, corridos según el carril y suavizados
      const c0 = enCalle(A, A.s1, 0, [0, 0]), c1 = enCalle(B, B.s0, 0, [0, 0]), den = rod.filter(([x, y]) => (x - c0[0]) * hx + (y - c0[1]) * hy > 1 || hypot(x - c0[0], y - c0[1]) > 9).filter(([x, y]) => (c1[0] - x) * kx + (c1[1] - y) * ky > 1 || hypot(x - c1[0], y - c1[1]) > 9), L = [c0, [c0[0] + hx * 2, c0[1] + hy * 2], ...den, [c1[0] - kx * 2, c1[1] - ky * 2], c1], M = [0]; for (let i = 1; i < L.length; i++) M.push(M[i - 1] + hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1]));
      const T = M[M.length - 1], n = max(8, ceil(T)); let i = 0; for (let c = 0; c <= n; c++) { const s = T * c / n; while (i < L.length - 2 && M[i + 1] < s) i++; const t = (s - M[i]) / max(.01, M[i + 1] - M[i]); pts.push([L[i][0] + (L[i + 1][0] - L[i][0]) * t, L[i][1] + (L[i + 1][1] - L[i][1]) * t]); }
      const alisa = (k) => { for (let v = 0; v < k; v++) { const c = pts.slice(); for (let i = 2; i < n - 1; i++) pts[i] = [(c[i - 1][0] + 2 * c[i][0] + c[i + 1][0]) / 4, (c[i - 1][1] + 2 * c[i][1] + c[i + 1][1]) / 4]; } }; alisa(30);
      const c = pts.slice(), O = c.map((_, i) => { const t = i / n; return F.o + (G.o - F.o) * t * t * (3 - 2 * t); }), corre = (Q) => { pts = c.slice(); for (let i = 0; i <= n; i++) { const a = c[max(0, i - 1)], b = c[min(n, i + 1)], l = hypot(b[0] - a[0], b[1] - a[1]) || 1, o = O[i] * (Q ? Q[i] : 1), ux = i ? i === n ? kx : (b[0] - a[0]) / l : hx, uy = i ? i === n ? ky : (b[1] - a[1]) / l : hy; pts[i] = [c[i][0] + uy * o, c[i][1] - ux * o]; } alisa(4); return pts; }; corre(); void d;
      // la misma línea, arrimada al trazo donde la curva va por dentro y es más cerrada que lo que el carril se aparta
      otra = () => { const K = O.map((o, i) => { if (i < 2 || i > n - 2) return 1; const a = c[i - 2], b = c[i], d = c[i + 2], g = giro(atan2(b[1] - a[1], b[0] - a[0]), atan2(d[1] - b[1], d[0] - b[0])); return g * o < 0 ? lim((hypot(d[0] - a[0], d[1] - a[1]) / 2 / abs(g) - 2) / abs(o), 0, 1) : 1; }); return corre(K.map((_, i) => { let m = 1; for (let j = max(0, i - 6); j <= min(n, i + 6); j++) m = min(m, K[j] + abs(j - i) / 6); return i && i < n ? m : 1; })); };
    } else { const g = abs(giro(h, k)), cr = hx * ky - hy * kx; let a, b; if (abs(cr) > .25) { a = (dx * ky - dy * kx) / cr; b = (hx * dy - hy * dx) / cr; b = -(-b); } if (!(a > .5 && b > .5 && a < 3 * d && b < 3 * d) || g > 2.6) { a = b = d * (g < .02 ? 1 / 3 : 2 / 3 * tan(g / 4) / sin(max(.02, g / 2))); if (g > 2.6) a = b = d * .7; } else { a *= .56; b *= .56; }
      const u = [p[0] + hx * a, p[1] + hy * a], v = [q[0] - kx * b, q[1] - ky * b], n = max(8, ceil(d * 1.4)); for (let i = 0; i <= n; i++) { const t = i / n, s = 1 - t, c0 = s * s * s, c1 = 3 * s * s * t, c2 = 3 * s * t * t, c3 = t * t * t; pts.push([p[0] * c0 + u[0] * c1 + v[0] * c2 + q[0] * c3, p[1] * c0 + u[1] * c1 + v[1] * c2 + q[1] * c3]); } }
    const l = desdobla(parejo(pts), otra, rod, max(abs(F.o), abs(G.o)) + .1), L = l.L, n = l.length - 1, P = new Float32Array(2 * n + 2); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (let c = 0; c <= n; c++) { const [x, y] = l[c]; P[2 * c] = x; P[2 * c + 1] = y; x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y); }
    // cuánto aguanta cada pedazo de la curva; hacia atrás, lo que alcanza a frenar
    const V = new Float32Array(n + 1).fill(30), m = max(1, Math.round(1.8 / (L / n))), ds = L / n; for (let c = m; c <= n - m; c++) { const a = atan2(P[2 * c + 1] - P[2 * (c - m) + 1], P[2 * c] - P[2 * (c - m)]), b = atan2(P[2 * (c + m) + 1] - P[2 * c + 1], P[2 * (c + m)] - P[2 * c]); V[c] = max(2.6, sqrt(2.3 * m * ds / max(1e-4, abs(giro(a, b))))); } let t = 0; for (let c = n - 1; c >= 0; c--) { V[c] = min(V[c], sqrt(V[c + 1] ** 2 + 3.4 * ds)); t += ds / min(V[c], 16); }
    return { P, L, V, v: L / t, caja: [x0, y0, x1, y1] };
  }
  // tramo de cada camino en que se estorban. t: 0 se cruzan, 1 salen del mismo carril, 2 llegan al mismo carril
  function choca(A, B) {
    const H = HOLGURA_LARGA, a = A.caja, b = B.caja; if (a[0] > b[2] + H || b[0] > a[2] + H || a[1] > b[3] + H || b[1] > a[3] + H) return; const t = A.F === B.F ? 1 : A.G === B.G ? 2 : 0;
    const P = A.P, Q = B.P, n = P.length / 2, m = Q.length / 2, z = [[1e9, -1, 1e9, -1], [1e9, -1, 1e9, -1]], h2 = [HOLGURA * HOLGURA, H * H];
    for (let i = 0; i < n; i++) { const x = P[2 * i], y = P[2 * i + 1]; for (let j = 0; j < m; j++) { const u = Q[2 * j] - x, w = Q[2 * j + 1] - y, d = u * u + w * w; if (d < h2[1]) for (const k of d < h2[0] ? [0, 1] : [1]) { const e = z[k]; if (i < e[0]) e[0] = i; if (i > e[1]) e[1] = i; if (j < e[2]) e[2] = j; if (j > e[3]) e[3] = j; } } }
    const da = A.L / (n - 1), db = B.L / (m - 1), hace = (e, inv) => e[1] < 0 ? null : inv ? [e[2] * db, e[3] * db, e[0] * da, e[1] * da] : [e[0] * da, e[1] * da, e[2] * db, e[3] * db]; if (z[1][1] < 0) return; A.conf.set(B, { t, z: [hace(z[0]), hace(z[1])] }); B.conf.set(A, { t, z: [hace(z[0], 1), hace(z[1], 1)] });
  }
  const zona = (A, B, largo) => { const c = A.conf.get(B); return c && c.z[largo ? 1 : 0] && { t: c.t, z: c.z[largo ? 1 : 0] }; };

  // ---- semáforos ----
  // toda la ciudad lleva el mismo ciclo: así los cruces vecinos no se desfasan y nadie arranca hacia una cuadra llena
  const CICLO = 56, AMBAR = 3, TODOS = 1.6, VERDE = [0, 42, 2, 3, 4, 5, 6].map((n) => n > 40 || !n ? n : CICLO / n - AMBAR - TODOS), ciclo = () => CICLO;
  // 0 rojo, 1 ámbar, 2 verde; q: segundos que faltan para que cambie
  const estado = (J, fase, t = T) => { const C = ciclo(J), f = ((t + (J.x * .8 + J.y * .6) / 13) % C + C) % C, g = VERDE[J.fases], u = J.fases === 1 ? f : f - fase * (g + AMBAR + TODOS); return u < 0 || u >= g + AMBAR ? 0 : u < g ? 2 : 1; };

  // segundos desde que se puso el verde
  const verdeHace = (J, fase) => { const C = ciclo(J), f = ((T + (J.x * .8 + J.y * .6) / 13) % C + C) % C; return J.fases === 1 ? f : f - fase * (VERDE[J.fases] + AMBAR + TODOS); };

  // ---- coches ----
  const DE = { l: 4.2, a: 1.72, e: 2.5, v: .8 }; // largo, ancho, entre ejes, volado de enfrente
  const nuevo = (F, s, v) => { const m = (vehiculo && vehiculo(F.D, dado, F)) || DE, c = { id: ++ids, m, L: m.l, d: 0, v, a: 0, F, r: [{ p: F, o: -s }], K: null, o: -1, ok: null, atras: [], esp: 0, paro: false, lleg: 1e9, cs: 0, cd: 0, co: 0, G0: null, gana: .86 + dado() * .28, av: 0, x: 0, y: 0, dx: 1, dy: 0, px: 0, py: 0, pdx: 1, pdy: 0, frena: false, lado: 0, quieto: 0, sig: dado() * 2, gq: .8 + dado() * dado() * 2.2, tarde: dado() < .15 ? 1.2 + dado() * 1.8 : .3 + dado() * .6, nace: T, fuera: false }; c.o = -1; pon(c); c.px = c.x; c.py = c.y; c.pdx = c.dx; c.pdy = c.dy; por.set(c.id, c); coches.push(c); return c; };
  // presa: en esa calle hay una fila detrás de algo parado que no se va a mover (el coche del jugador, un choque). Sólo ahí cambian las reglas; sin eso el tráfico anda como siempre
  const presa = (D) => T - (D.presa ?? -9) < 5;
  // al cambiar de carril: metros en que lo hace desde parado, y si con h metros libres su defensa ya pasa junto a lo que está adelante
  const vuelta = (c) => c.L > 7 ? 16 : 10, junto = (c, h, l, co, a) => { const t = lim(h / l, 0, 1); return abs(co) * t * t * (3 - 2 * t) > (c.m.a + a) / 2 + .25; };
  const desvio = (c, s) => { if (!c.cd) return c.orilla || 0; const t = lim((s - c.cs) / c.cd, 0, 1); return c.co * (1 - t * t * (3 - 2 * t)) + (c.orilla || 0); };
  const enRuta = (c, q, out) => { const r = c.r; let i = r.length - 1; while (i && q < r[i].o + r[i].a) i--; const { p, o } = r[i]; if (p.carril) return enCalle(p.D, q - o, p.o + (p.D === c.F.D || c.cD === p.D ? desvio(c, q) : 0), out); return enPaso(p, q - o, out); };
  const e1 = [0, 0], e2 = [0, 0];
  function pon(c) { const m = c.m; for (const t of c.r) if (t.a === undefined) t.a = t.p.carril ? t.p.a : 0; const d = c.d; enRuta(c, d - m.v, e1); enRuta(c, d - m.v - m.e, e2); let x = e1[0] - e2[0], y = e1[1] - e2[1]; const l = hypot(x, y) || 1; x /= l; y /= l; c.dx = x; c.dy = y; c.x = e1[0] + x * (m.v - m.l / 2); c.y = e1[1] + y * (m.v - m.l / 2); }
  const cabe = (D, c) => D.s1 - D.s0 > c.L + 1.5;
  // en la glorieta nadie da más de una vuelta: seguir pesa menos cuanto más lleva dado
  const sigue = (K, c) => { const e = K.F.D.e; lleno(e); return .6 * max(.01, 1 - (c.ronda || 0) / (e.anillo.m / K.F.D.n * .8)); };
  // qué salida toma: más probable hacia las calles que llevan más coches
  const PESO = { 5: .25, 6: 1, 7: 4, 8: 12, 9: 20, 10: 24, 11: 26 }, peso = (K, c) => { const D = K.G.D; return (cabe(D, c) && c.L < K.cabe ? 1 : c.L > 7 ? 1e-9 * 10 ** (2 * K.aire) / (cabe(D, c) ? 1 : 1e4) : 1e-6) * PESO[D.e.cl] * D.n * (D.e.priv && !K.F.D.e.priv ? .15 : 1) * (K.lado ? 1 : 1.6) * (c.m.solo && D.e.cl < c.m.solo ? 1e-3 : 1) * (c.L > 7 && K.lado ? K.roza ? 1e-4 : .01 : 1) * (D.e.cl < 6 && c.m.a > 1.78 ? 1e-4 : 1) * (D.cerrada ? 1e-9 : 1) * (D.e.ring && K.F.D.e.ring ? sigue(K, c) : 1); };
  const sortea = (l, c) => { l = l.filter((K) => !K.G.D.cerrada); if (!l.length) return null; let s = 0; for (const K of l) s += peso(K, c); let u = dado() * s; for (const K of l) if ((u -= peso(K, c)) <= 0) return K; return l[l.length - 1]; };
  function decide(c, F) { const D = F.D; if (!D.J1 || !D.J1.K) return; const l = []; for (const f of D.F) for (const K of f.sal) l.push(K); const K = sortea(l, c); if (!K) { c.o = -2; return; } c.o = K.o; c.K = F.sal.find((k) => k.o === K.o) || null; }
  const quita = (l, c) => { const i = l.indexOf(c); if (i >= 0) l.splice(i, 1); };
  const borraCoche = (c) => { c.fuera = true; por.delete(c.id); for (const t of c.r) quita(t.p.l, c); if (c.G0) quita(c.G0.l, c); if (c.ok) quita(c.ok.K.J.ok, c.ok); for (const P of c.atras) quita(P.K.J.ok, P); };
  // en qué punto del camino K va la defensa de un coche con permiso (negativo: todavía no entra)
  const vaEn = (P) => { const { c, K } = P; for (let i = c.r.length - 1; i >= 0; i--) if (c.r[i].p === K) return c.d - c.r[i].o; const t = c.r[c.r.length - 1]; return c.d - t.o - K.F.b; };
  const sEn = (c, p) => { for (let i = c.r.length - 1; i >= 0; i--) if (c.r[i].p === p) return c.d - c.r[i].o; if (c.G0 === p) return c.d - c.r.find((t) => t.p.D === p.D).o; return null; };
  // segundos en recorrer x metros acelerando desde v hasta vm
  const tarda = (x, v, vm, a = 1.7) => { if (x <= 0) return 0; vm = max(vm, .5); if (v >= vm) return x / v; const xa = (vm * vm - v * v) / (2 * a); return x < xa ? (sqrt(v * v + 2 * a * x) - v) / a : (vm - v) / a + (x - xa) / vm; };

  // ---- el permiso para entrar a un cruce ----
  const largo = (a, b) => a.L > 7 || b.L > 7;
  const no = (c, k) => { c.no = k; return false; };
  // quien lleva rato esperando pasa primero, salvo que lo que le falte sea lugar al salir; quien ya va en la glorieta no le cede
  const SIN = { 4: 1, 5: 1, 10: 1, 11: 1 };
  // qué parte de una glorieta va ocupada
  const lleno = (e) => { let A = e.anillo; if (!A || A.n !== vias.size) { A = { n: vias.size, F: [], m: 0, T: -1, u: 0 }; const l = [e], ya = new Set(l); while (l.length) { const q = l.pop(); q.anillo = A; for (const D of q.D) if (D) for (const F of D.F) { A.F.push(F); A.m += F.b - F.a; } for (const J of [q.JA, q.JB]) if (J) for (const B of J.br) for (const D of [B.ent, B.sale]) if (D && D.e.ring && !ya.has(D.e)) { ya.add(D.e); l.push(D.e); } } } if (A.T !== T) { A.T = T; A.u = 0; for (const F of A.F) for (const c of F.l) A.u += c.L + 2; } return A.u / A.m; };
  // preso: no puede seguir porque c le estorba, o porque espera a otro que está así; espera_a: Q espera, directo o por otros, a quien lleva el permiso P
  const preso = (g, c, n = 0) => { if (n > 9 || g.quieto < 3 || g === c) return false; if (g.topo === c) return true; const l = g.r[g.r.length - 1].p.l, d = l[l.indexOf(g) - 1]; return !!d && preso(d, c, n + 1) || !!g.ok && g.ok.tras.some((P) => !P.muerto && preso(P.c, c, n + 3)); };
  const espera_a = (Q, P, n = 0) => Q === P || n < 6 && Q.tras.some((X) => !X.muerto && espera_a(X, P, n + 1));
  function puede(c, falta) {
    const traba = T - (c.traba || -9) < .5; // alguien no puede pasar por él: le toca salir aunque no sea su turno
    const K = c.K, J = K.J; if (c.apura === K) { if (c.no !== 10 && c.no !== 11) { J.res = c; J.resT = T; } } else c.apura = null; const B = J.br[K.j], D = K.F.D, sem = B.ctl === 3, vk = min(K.v, D.e.vel * c.gana); if (sem) { const h = verdeHace(J, B.fase), g = VERDE[J.fases]; // quien espera en la raya para dar vuelta termina de darla en el ámbar, cuando ya se paró el de enfrente
      if (!(estado(J, B.fase) === 2 ? c.v >= .3 || h >= c.tarde : K.lado && c.quieto > 12 && h >= g && h < g + AMBAR + 1)) return no(c, 1); }
    if (B.ctl === 4 && c.quieto > 40) c.apura = K; // a la glorieta también se entra de uno y uno
    if ((B.ctl === 1 || B.ctl === 2) && !c.paro) return no(c, 2); if (J.prim && (J.prim.fuera || J.prim.ok || !J.prim.K || J.prim.K.J !== J)) J.prim = null; if (J.prim && J.br[J.prim.K.j].ctl === 3 && estado(J, J.br[J.prim.K.j].fase) !== 2) J.prim = null; if (J.prim && T - J.primT > 15 + J.prim.quieto / 5) { J.prim.esp = J.prim.quieto > 45 ? 18 : 0; J.prim = null; } if (J.prim && J.prim !== c && J.prim.F === c.F && c.F.l.indexOf(J.prim) > c.F.l.indexOf(c)) J.prim = c; if (!traba && J.prim && J.prim !== c && !SIN[J.prim.no] && !D.e.ring && (J.br[J.prim.K.j].ctl !== 3 || estado(J, J.br[J.prim.K.j].fase) === 2) && zona(K, J.prim.K, largo(c, J.prim))) return no(c, 3);
    { const q = J.prim; if (!traba && q && q !== c && !(D.e.ring && (q.quieto < 40 || c.quieto > 8 && q.quieto < 55)) && (q.no === 4 || q.no === 9) && q.K.G === K.G && (J.br[q.K.j].ctl !== 3 || estado(J, J.br[q.K.j].fase) === 2)) return no(c, 3); }
    // un camión que abriría la cola sobre quien espera junto a él, lo deja irse antes
    if (K.roza && c.L > 6 && c.quieto < 40) for (const f of K.roza) for (const g of f.l) if (g.v < .5 && !g.ok && !(g.L > 7 && g.id > c.id && g.K && g.K.roza && g.K.roza.includes(c.F)) && g.r[g.r.length - 1].p === f && f.b - sEn(g, f) < 9) { if (c.quieto > 20) { const l = c.F.sal.filter((k) => !k.roza && c.L < k.cabe && cabe(k.G.D, c) && !k.G.D.cerrada); if (l.length) { c.K = sortea(l, c); c.o = c.K.o; if (J.prim === c) J.prim = null; } } return no(c, 6); }
    // lugar al salir
    const G = K.G, R = J.res; if (!traba && R && R !== c && T - J.resT < 1 && !R.fuera && !R.ok && R.apura && !(D.e.ring && (!G.D.e.ring && R.quieto < 80 || R.quieto < 40 || c.quieto > 8 && R.quieto < 55)) && c.quieto < 45 && (R.apura.G === G || J.br[R.apura.j].ctl === 4 && zona(K, R.apura, largo(c, R)))) return no(c, 3); let u = 1e9; if (G.l.length) { const g = G.l[G.l.length - 1]; u = sEn(g, G) - g.L + g.v * g.v / 9 - G.a; let i = 0, w = G.b - G.a; while (i < G.l.length && (G.l[i].ok || G.l[i].r[G.l[i].r.length - 1].p !== G)) i++; if (i < G.l.length && G.D.J1) { for (; i < G.l.length; i++) w -= G.l[i].L + 1.2; u = min(u, w + 1.2); } } for (const P of J.ok) if (P.K.G === G && !G.l.includes(P.c)) u = min(u, G.b - G.a) - P.c.L - 1.6; const entra = G.D.e.ring && !D.e.ring; if (u < c.L + .8 + (c.quieto > 15 ? .4 : c.gq) + (entra ? 7 * max(0, 1 - c.quieto / 20) : 0)) { if (c.quieto > 45) c.apura = K; return no(c, 4); } if (entra && lleno(G.D.e) > .26) return no(c, 11); if (G.est && !libreEst(G, G.a, c.L + 3)) return no(c, 5);
    const tras = [], F0 = c.F.l; let antes = null, presos = null;
    for (const P of J.ok) { const g = P.c, q = g !== c && zona(K, P.K, largo(c, g)); if (q && traba && preso(g, c)) { (presos || (presos = [])).push(P); continue; } if (!q || g.F === c.F && g.r[g.r.length - 1].p === c.F && F0.indexOf(g) > F0.indexOf(c)) continue; const sg = vaEn(P), z = q.z; if (sg - g.L > z[3] + .3) continue; if (q.t === 1) { tras.push(P); continue; }
      const ta = tarda(falta + z[0], c.v, vk), tb = tarda(falta + z[1] + c.L, c.v, vk), ga = tarda(max(0, z[2] - sg), g.v, P.K.v), gb = tarda(z[3] + g.L - sg, g.v, P.K.v); if (q.t === 2 ? gb < tb && ga + .8 < ta : gb + .4 < ta) tras.push(P); else if (sg < 0 && tb + 1.6 < ga) (antes || (antes = [])).push(P); else return no(c, 6); }
    if (antes && tras.length) return no(c, 7);
    // los que vienen con preferencia
    if (J.prim !== c) for (const [Q, conf] of K.conf) { if (conf.t === 1) continue; const Bq = J.br[Q.j], igual = K.rango === 0 && Q.rango === 0; if (Q.rango <= K.rango && !igual) continue; if (Bq.ctl === 3 && estado(J, Bq.fase) === 0) continue; const l = Q.F.l; let n = 0;
      for (const g of l) { if (g.ok || g.r[g.r.length - 1].p !== Q.F) continue; if (++n > 3) break; if (g.K !== Q) continue; const q = zona(K, Q, largo(c, g)); if (!q) continue; const fg = Q.F.b - sEn(g, Q.F); if (igual) { if (g.paro && g.lleg < c.lleg && fg < 3) return no(c, 8); continue; } if (g.v < .6 && g.quieto > 1.5) { if (!traba && B.ctl === 4 && Q.F.D.e.ring && fg < 1.5 && (g.no === 6 || g.no === 7)) return no(c, 9); continue; } if (Bq.ctl === 3 && estado(J, Bq.fase) === 1) continue;
        const tb = tarda(falta + q.z[1] + c.L, c.v, vk), ga = tarda(fg + q.z[2], g.v, min(Q.v, Q.F.D.e.vel)); if (ga < tb + 1.1) return no(c, 9); } }
    if (K.est && K.est.some((e) => e.pie && (e.a < c.L + 3 || c.quieto < 15))) return no(c, 10);
    const P = { c, K, n: ++turno, t: T, tras }; if (antes) for (const g of antes) g.tras.push(P); if (presos) for (const g of presos) if (g.c.topo !== c && !tras.some((X) => espera_a(X, g))) g.tras.push(P); c.ok = P; J.ok.push(P); if (J.prim === c) J.prim = null; return true;
  }
  let aparte = null, visto = null; const libreEst = (p, s, l) => p.est.every((e) => e.a > s + l || e.b < s || e.v > 3);
  // quien pierde el permiso se lo quita también a los que venían atrás en su carril: si no, los esperaría a ellos y ellos a él
  const suelta = (c) => { quita(c.ok.K.J.ok, c.ok); c.ok.muerto = true; c.ok = null; }, revoca = (c) => { suelta(c); const l = c.F.l; for (let i = l.indexOf(c) + 1; i > 0 && i < l.length; i++) { const g = l[i]; if (g.ok && g.r[g.r.length - 1].p === c.F && c.r[c.r.length - 1].p === c.F) suelta(g); } };

  // ---- un paso ----
  let hueco, vl, tope0; const cerca = (h, v, t = 1) => { // el más exigente: hueco libre y velocidad de lo que está adelante
    const a = h - t, k = v + sqrt(max(0, a) * 7) , k0 = vl + sqrt(max(0, hueco - tope0) * 7); if (k < k0 || hueco > 1e8) { hueco = h; vl = v; tope0 = t; } };
  // quien cruza a pie ya contó con el coche que no alcanza a parar: ese sigue
  const pisa = (e, h, c) => e.pie && h < max(.15, c.v * c.v / 11);
  // el reparto se para en doble fila, con las intermitentes: uno por cuadra, en el carril de la derecha de las avenidas de tres o más
  function descarga(c, F, s) { const D = F.D;
    if (c.para === undefined) { c.para = -1; if (D.n < 3 || D.e.cl < 8 || D.e.ring || F.i !== D.n - 1 || D.desc && !D.desc.fuera && D.desc.para > 0 || F.b - s < 75 || dado() > .5) { if (D.n >= 3) c.pasa = F; return; } c.para = s + 22 + dado() * min(40, F.b - s - 72); c.paraF = F; D.desc = c; }
    if (c.para < 0) { if (c.pasa !== F && F.b - s > 75) c.para = undefined; return; } if (c.paraF !== F || s > c.para + 3) { c.para = -1; c.pasa = F; c.parado = 0; return; }
    if (c.para - s < .8 && c.v < .15) { c.parado = (c.parado || 0) + PASO; c.quieto = 0; if (c.parado > 28 + c.id % 14) { c.para = -1; c.pasa = F; c.parado = 0; return; } } cerca(c.para - s, 0, .1); }
  // las paradas de camión de cada calle: las que le quedan a la derecha a menos de 14 metros
  const PAR = new Map(), paradasDe = (D) => { if (D.par) return D.par; const l = D.par = [], e = D.e; if (!paradas || e.niv !== 0 || e.ring) return l; if (!PAR.size) for (let i = 0; i < paradas.length; i += 3) { const k = floor(paradas[i] / 200) + "," + floor(paradas[i + 1] / 200); PAR.has(k) ? PAR.get(k).push(i) : PAR.set(k, [i]); }
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (let i = 0; i < e.X.length; i++) { x0 = min(x0, e.X[i]); x1 = max(x1, e.X[i]); y0 = min(y0, e.Y[i]); y1 = max(y1, e.Y[i]); }
    for (let i = floor((x0 - 14) / 200); i <= floor((x1 + 14) / 200); i++) for (let j = floor((y0 - 14) / 200); j <= floor((y1 + 14) / 200); j++) for (const k of PAR.get(i + "," + j) || []) { const [m, s, o] = proyecta(e, paradas[k], paradas[k + 1]); if (m > 14 || o * D.g < 1 || s <= 0 || s >= e.L) continue; const u = D.g > 0 ? s : e.L - s; if (u > D.s0 + 14 && !l.some((q) => abs(q.s - u) < 18)) l.push({ s: min(u, D.s1 - 3), t: paradas[k + 2] }); } return l.sort((a, b) => a.s - b.s); };
  // el camión se para en su parada, tapa el carril y sigue
  function sube(c, F, s) { for (const q of paradasDe(F.D)) { if (c.hizo === q || q.s < s - .5) continue; if (q.s - s < .8 && c.v < .15) { if (c.en !== q) { c.en = q; c.llego = T; } if (T - c.llego > 9 + c.id % 10) { c.hizo = q; continue; } c.baja = true; c.quieto = 0; } return cerca(q.s - s, 0, .1); } }
  function anda(c) { c.estorbo = c.baja = false; c.tapa = 0;
    const cur = c.r[c.r.length - 1], p = cur.p, s = c.d - cur.o; let vm; hueco = 1e9; vl = 0; tope0 = 1; const mira = c.v * c.v / 4 + c.v * 1.6 + 12;
    // lo que está parado en su carril y no se va a mover: le deja lugar para rodearlo; ante el rojo, espera como todos
    const aire = c.L > 7 ? 13 : 7.6, tapa = (h, falta) => { if (h > aire + 3 || p.D.n < 2 || c.tapa) return; const K = p.sal[0], B = K && K.J.br[K.j]; if (falta < 25 && B && B.ctl === 3 && estado(K.J, B.fase) !== 2) return; c.tapa = max(.1, h); };
    const lista = (q, s0) => { // el de adelante en una pieza que empieza a s0 metros de mi defensa
      const l = q.l, i = l.indexOf(c); if (i > 0) { const g = l[i - 1], h = sEn(g, q) - g.L - s; if (g.varado) tapa(h, q.b - s - h); cerca(h, g.v, g.varado ? aire : c.gq); return true; } if (i < 0 && l.length) { const g = l[l.length - 1]; cerca(s0 + sEn(g, q) - g.L - (q.carril ? q.a : 0), g.v, c.gq); return true; } return false; };
    const estorba = (q, base) => { if (q.est) for (const e of q.est) if (e.b > base - .5 && !pisa(e, e.a - base, c)) { const h = e.a - base; if (!e.pie && h < 14) c.estorbo = true; if (!e.pie && e.v < .3) { q.D.presa = T; tapa(h, q.b - e.b); } cerca(h, e.v, e.pie ? .7 : q.D.n > 1 ? aire : 1.4); } };
    if (p.carril) {
      const F = p, D = F.D; vm = D.e.vel * c.gana; const u = D.g > 0 ? 1 : -1; for (const [q, v] of D.e.lento) { const x = (u > 0 ? q : D.L - q) - s; if (x > -c.L * .6 && x < mira) vm = min(vm, sqrt(v * v + 3.6 * max(0, x))); }
      if (c.m.entrega && !c.cd) descarga(c, F, s); if (c.m.l > 9 && F.i === D.n - 1 && !c.cd && !c.ok) sube(c, F, s); lista(F, 0); if (c.G0) { const l = c.G0.l, i = l.indexOf(c); if (i > 0) { const g = l[i - 1], h = sEn(g, c.G0) - g.L - s; if (!presa(p.D) || !junto(c, c.d + h - c.cs, c.cd, c.co, g.m.a)) cerca(h, g.v); } if (c.d - c.L > c.cs + c.cd * .8) { quita(l, c); c.G0 = null; } } estorba(F, s);
      const falta = F.b - s; if (c.o === -1) decide(c, F);
      if (c.o >= 0 && !c.K && !c.cd) cambia(c, F, s, falta, true); if (c.o >= 0 && !c.K && falta < max(14, c.v * 2.2)) { const l = F.sal; c.K = sortea(l, c); c.o = c.K ? c.K.o : -2; }
      const del = F.l[F.l.indexOf(c) - 1]; if (F.limpia && del && del.v < 2) { const r = sEn(del, F) - del.L; for (const [a, b] of F.limpia) if (s < a && r > a && r < b + c.L + 1) cerca(a - s, 0, .3); }
      // si un camión va a barrer este carril al dar la vuelta, no se le arrima
      if (F.barre && !c.ok && falta > 9) for (const K of F.barre) for (const P of K.J.ok) if (P.K === K && P.c.L > 6 && P.c.r.some((q) => q.p === K.F)) cerca(falta - 9, 0, .3);
      // sólo pide paso el primero que de veras sigue en el carril: el que ya se pasa al de junto está en la lista hasta que libra la cola, pero no cuenta; el que acaba de llegar pregunta en el paso que sigue
      let k = c.F === F ? F.l.indexOf(c) - 1 : -2; while (k >= 0 && F.l[k].r[F.l[k].r.length - 1].p !== F) k--;
      const primero = k === -1 || k >= 0 && !!F.l[k].ok;
      // a quien lleva rato detrás de algo parado, el carril de junto le da el paso: de uno en uno
      if (F.cede && T - F.cedeT < .5 && F.cede !== c && !c.tapa) { const g = F.cede, h = sEn(g, F.cedeA) - g.L - 2.4 - s; if (g.F === F.cedeA && h > c.v * c.v / 5 + .5 && h < 45) cerca(h, 0, .3); }
      if (c.K && !c.ok && !c.baja) { const f = falta; if (f < 2.2 && c.v < 1.2 && !c.paro) { c.paro = true; c.lleg = T; } if (primero && !(c.cd && c.d + f < c.cs + c.cd) && f < c.v * c.v / 4 + c.v * .7 + 5 && puede(c, f)) {} if (f < 4 && c.v < .5) { c.esp += PASO; if (c.quieto > 50 && c.no === 4 && primero && F.sal.length > 1 && (c.otra || 0) < T) { c.otra = T + 12; const K = sortea(F.sal.filter((k) => k !== c.K), c); if (K) { c.K = K; c.o = K.o; if (c.K.J.prim === c) c.K.J.prim = null; } } if (c.esp > 22 && primero) { const J = c.K.J, q = J.prim, ve = (g) => { const b = J.br[g.K.j]; return b.ctl !== 3 || estado(J, b.fase) === 2; }; if (ve(c) && !q || q !== c && ve(c) && (!q.K || q.K.J !== J || !ve(q) || c.quieto > q.quieto + 25)) { J.prim = c; J.primT = T; } } } }
      else if (c.ok) { const B = c.K.J.br[c.K.j]; if (falta > 0 && ((B.ctl === 3 && estado(c.K.J, B.fase) !== 2 && falta > c.v * c.v / 6 + 2.3) || (c.quieto > 1.2 && c.v < .3 && T - c.ok.t > 1.2))) revoca(c); }
      if (!c.ok && c.o !== -2 && !(c.o === -1 && (!D.J1 || !activos.has(D.J1)))) cerca(falta, 0, .25);
      if (c.ok) paso(c, c.K, -falta, mira, falta);
      if (D.n > 1 && !c.cd && !c.ok && (c.sig -= PASO) < 0) { c.sig = 1.5 + dado() * 2; if (c.v < vm * .7 && hueco < 40 && falta > 40) cambia(c, F, s, falta, false); }
      c.harto = c.tapa && c.v < .3 ? (c.harto || 0) + PASO : 0; c.varado = c.harto > 1 && !junto(c, c.tapa, vuelta(c), D.F[1].o - D.F[0].o, 1.9); if (c.harto > 6 && !c.cd && !c.ok) cambia(c, F, s, falta, false, true);
    } else { const D = p.G.D; vm = min(p.V[min(p.V.length - 1, ceil(s / p.L * (p.V.length - 1)) + 1)] * c.gana, D.e.vel); paso(c, p, s, mira, 0); }
    // velocidad: modelo de seguimiento con freno de emergencia
    const v = c.v; let a = 2 * (1 - (v / max(.3, vm)) ** 4); if (v > vm) a = max(a, -3.2); if (hueco < 1e8) { const h = max(.05, hueco - tope0 + .05), q = max(0, v * 1.05 + v * (v - vl) / 4.4); a = min(a, 2 * (1 - (v / max(.3, vm)) ** 4 - (q / h) ** 2)); if (hueco < tope0 + .06) a = min(a, -4); }
    a = lim(a, -8, 2.2); let n = max(0, v + a * PASO); if (hueco < 1e8) { n = min(n, sqrt(vl * vl * .9 + 2 * 6.5 * max(0, hueco - tope0 * .5))); if (n * PASO > hueco - .25) n = max(0, (hueco - .25) / PASO); } c.a = (n - v) / PASO; c.nv = n;
  }
  // dentro de un cruce (o por entrar): detrás de quien va en el mismo camino, y sin meterse donde pasa alguien con permiso anterior
  function paso(c, K, s, mira, falta) {
    if (falta > 0 && falta < mira) { const w = K.V[0] * c.gana, x = sqrt(w * w + 3.6 * falta); if (c.v > x) cerca(max(.3, falta), w, 0); }
    const l = K.l, i = l.indexOf(c); if (i > 0) { const g = l[i - 1]; cerca(sEn(g, K) - g.L - s, g.v); } else if (i < 0 && l.length) { const g = l[l.length - 1]; cerca(sEn(g, K) - g.L - s, g.v); }
    const G = K.G, resta = K.L - s; if (resta < mira) { const m = G.l; if (m.length) { const j = m.indexOf(c), g = j < 0 ? m[m.length - 1] : m[j - 1]; if (g) cerca(resta + sEn(g, G) - G.a - g.L, g.v); } if (G.est) for (const e of G.est) if (e.b > G.a - .5 && !pisa(e, resta + e.a - G.a, c)) cerca(resta + e.a - G.a, e.v, e.pie ? .7 : 1.4); }
    if (K.est) for (const e of K.est) if (e.b > s - .5 && !pisa(e, e.a - s, c)) cerca(e.a - s, e.v, e.pie ? .7 : 1.4);
    const tras = c.ok ? c.ok.tras : []; for (let k = tras.length - 1; k >= 0; k--) { const P = tras[k], g = P.c, q = !g.fuera && !P.muerto && zona(K, P.K, largo(c, g)); if (!q) { tras.splice(k, 1); continue; } const sg = vaEn(P), z = q.z, cola = sg - g.L; if (cola > z[3] + .2) { tras.splice(k, 1); continue; }
      // si el que va antes no cabe porque éste le estorba, se cambian el turno: si no, se esperan los dos para siempre
      if (g.topo === c && g.quieto > 3 && g.ok === P) { const l = g.r[g.r.length - 1].p.l, i = l.indexOf(g), van = tras.filter((X) => X === P || l.indexOf(X.c) > i); if (!tras.some((X) => !van.includes(X) && van.some((Y) => espera_a(X, Y)))) { for (const X of van) { tras.splice(tras.indexOf(X), 1); if (!X.tras.includes(c.ok)) X.tras.push(c.ok); } k = min(k, tras.length); continue; } }
      if (q.t === 1) cerca(cola - s, g.v); else if (q.t === 2) { const h = (K.L - s) - (P.K.L - sg) - g.L; if (s < z[0] && h < z[0] - s) cerca(max(h, z[0] - s), h > z[0] - s ? g.v : 0, .6); else cerca(h, g.v); } else if (s < z[0] + .3) cerca(z[0] - s, 0, .5); }
  }
  function cambia(c, F, s, falta, debe, rodea = false) {
    const D = F.D, alto = presa(D) && hueco < 40 && vl < 2, l = alto && c.v < 3 ? vuelta(c) : max(13, c.v * 2.6) + (c.L > 7 ? 8 : 0); if (falta < l + 3 || s - c.L < F.a + 1) return; const van = debe ? D.F.filter((f) => f.sal.some((K) => K.o === c.o)).map((f) => f.i) : [F.i - 1, F.i + 1].filter((i) => i >= 0 && i < D.n); if (!van.length) return; const meta = debe ? van.reduce((a, b) => abs(b - F.i) < abs(a - F.i) ? b : a) : van[floor(dado() * van.length)], i = F.i + Math.sign(meta - F.i), G = D.F[i]; if (i === F.i) return;
    // sin lugar para librar a quien está parado adelante se quedaría a medias, tapando los dos carriles
    if (alto && !junto(c, hueco, l, F.o - G.o, 1.9)) return;
    let k = G.l.findIndex((g) => (sEn(g, G) ?? -1e9) < s); if (k < 0) k = G.l.length; const ad = G.l[k - 1], at = G.l[k], ha = ad ? sEn(ad, G) - ad.L - s : 1e9, hb = at ? s - c.L - sEn(at, G) : 1e9; if (rodea && c.harto > 14) { G.cede = c; G.cedeT = T; G.cedeA = F; }
    if (ha < 1.8 + max(0, c.v - (ad ? ad.v : 0)) * 1.4 + c.v * .35 || hb < 1.8 + max(0, (at ? at.v : 0) - c.v) * 1.8 + (at ? at.v : 0) * .45) return; if (rodea ? ha < l * .7 : !debe && ha < hueco + 12) return; if (G.est && G.est.some((e) => e.b > s - c.L && e.a < s + max(14, c.v * c.v / 4 + c.v * 1.5 + 4))) return;
    // ni se le mete enfrente a quien ya tiene permiso de cruzar: esperaría a los que lo esperan a él, y nadie pasaría
    if (at && at.ok && at.r[at.r.length - 1].p === G) return;
    // no hay lugar si alguien de dos carriles más allá viene al mismo
    if (at && at.cd && at.G0 || ad && ad.G0 && ad.G0 !== F && ha < 6) return;
    G.l.splice(k, 0, c); c.G0 = F; c.F = G; const t = c.r[c.r.length - 1]; t.p = G; c.cs = c.d; c.cd = l; c.co = F.o - G.o; c.cD = D; c.lado = Math.sign(i - F.i) < 0 ? 1 : -1; if (!debe) { c.o = -1; c.K = null; } if (c.o >= 0) c.K = G.sal.find((K) => K.o === c.o) || null;
  }
  // la caja de cada coche contra las de junto: quien daría un paso que toca a otro, no lo da
  let fila = []; const formados = () => { fila = fila.filter((c) => !c.fuera); if (fila.length !== coches.length) { const y = new Set(fila); for (const c of coches) if (!y.has(c)) fila.push(c); } for (let i = 1; i < fila.length; i++) { const c = fila[i]; let j = i - 1; while (j >= 0 && fila[j].x > c.x) { fila[j + 1] = fila[j]; j--; } fila[j + 1] = c; } };
  const encima = (x, y, dx, dy, l, a, g, m) => { const ux = g.x - x, uy = g.y - y, L = g.m.l / 2, A = g.m.a / 2, c = abs(dx * g.dx + dy * g.dy), s = abs(dx * g.dy - dy * g.dx); l += m; a += min(m, .05); return abs(ux * dx + uy * dy) < l + L * c + A * s && abs(uy * dx - ux * dy) < a + L * s + A * c && abs(ux * g.dx + uy * g.dy) < L + l * c + a * s && abs(uy * g.dx - ux * g.dy) < A + l * s + a * c; };
  const nivel = (c) => { const p = c.r[c.r.length - 1].p; return p.carril ? p.D.e.niv : p.niv; }, n1 = [0, 0], n2 = [0, 0], caja = { m: { l: 0, a: 0 }, x: 0, y: 0, dx: 1, dy: 0 };
  function topa(c) { const M = c.quieto > 6 ? .02 : .12;
    const m = c.m, d = c.d + c.nv * PASO; enRuta(c, d - m.v, n1); enRuta(c, d - m.v - m.e, n2); let dx = n1[0] - n2[0], dy = n1[1] - n2[1]; const h = hypot(dx, dy) || 1; dx /= h; dy /= h; const x = n1[0] + dx * (m.v - m.l / 2), y = n1[1] + dy * (m.v - m.l / 2), l = m.l / 2, a = m.a / 2, R = l + 5.8, N = nivel(c);
    let i = 0, j = fila.length; while (i < j) { const k = i + j >> 1; if (fila[k].x < x - R) i = k + 1; else j = k; }
    for (; i < fila.length && fila[i].x < x + R; i++) { const g = fila[i]; if (g === c || g.fuera || abs(g.y - y) > R || !encima(x, y, dx, dy, l, a, g, c.libra === g ? -.3 : M) || nivel(g) !== N) continue; if (c.libra === g) { if (encima(c.x, c.y, c.dx, c.dy, l, a, g, -.32)) continue; return g; } if (!encima(c.x, c.y, c.dx, c.dy, l, a, g, M) || encima(x, y, dx, dy, l, a, g, .01) && !encima(c.x, c.y, c.dx, c.dy, l, a, g, 0)) return g; }
    // ni entra en lo que estorba, aunque se le haya atravesado de lado
    for (const o of estorbos) { if (abs(o.x - x) > 14 || abs(o.y - y) > 14) continue; { const p = c.r[c.r.length - 1].p; if (p.carril ? otroPiso(o, p.D, lim(sEn(c, p), 0, p.D.e.L)) : otroPiso(o, p.F.D, p.F.D.s1)) continue; } caja.m.l = o.largo || 4.5; caja.m.a = o.ancho || 1.8; caja.x = o.x; caja.y = o.y; caja.dx = o.dx; caja.dy = o.dy; if (encima(x, y, dx, dy, l, a, caja, .12) && (!encima(c.x, c.y, c.dx, c.dy, l, a, caja, .12) || encima(x, y, dx, dy, l, a, caja, .01) && !encima(c.x, c.y, c.dx, c.dy, l, a, caja, 0))) return caja; } return null; }
  function avanza(c) {
    // dos que se tocan pueden esperarse para siempre: de frente en una vuelta cerrada, o de lado al meterse al mismo carril. A los 8 s pasa uno (de lado, el que va adelante), y mientras lo libra se le perdonan 30 cm de roce; si ni así cabe, le toca al otro
    if (c.libra && (c.libra.fuera || hypot(c.libra.x - c.x, c.libra.y - c.y) > (c.L + c.libra.L) / 2 + 1)) c.libra = null;
    if (c.nv > 0 && (c.topo = topa(c))) { const g = c.topo; if (c.quieto > 3) g.traba = T; c.nv = 0; c.a = -4; if (c.libra === g) { c.libra = null; if (c.cedio !== g.id) { c.cedio = g.id; g.cedio = 0; if (g.topo === c) g.libra = c; } } else if (c.quieto > 8 && g.topo === c && c.cedio !== g.id && g.libra !== c && (c.dx * g.dx + c.dy * g.dy < -.5 ? c.id < g.id : (c.dx + g.dx) * (g.x - c.x) + (c.dy + g.dy) * (g.y - c.y) < 0)) c.libra = g; if (c.quieto > 60 && c.topo !== caja && !(visto && visto(c))) { c.fin = true; atorados++; } } else c.topo = null;
    c.v = c.nv; c.d += c.v * PASO; c.frena = c.a < -.6 || c.v < .15; c.quieto = c.v < .12 ? c.quieto + PASO : 0; let t = c.r[c.r.length - 1];
    if (c.cd && c.d - c.L > c.cs + c.cd) { c.cd = 0; if (c.G0) { quita(c.G0.l, c); c.G0 = null; } }
    if (t.p.carril) { const F = t.p; if (c.d - t.o > F.b) { if (c.ok && c.K) { c.r.push({ p: c.K, o: t.o + F.b, a: 0 }); c.K.l.push(c); if (c.G0) { quita(c.G0.l, c); c.G0 = null; } } else if (c.o === -1 || c.o === -2) c.fin = true; } }
    t = c.r[c.r.length - 1]; if (!t.p.carril && c.d - t.o > t.p.L) { const K = t.p, G = K.G; c.r.push({ p: G, o: t.o + K.L - G.a, a: G.a }); G.l.push(c); c.ronda = G.D.e.ring && K.F.D.e.ring ? (c.ronda || 0) + G.b - G.a + K.L : 0; c.F = G; c.atras.push(c.ok); c.ok = null; c.K = null; c.o = -1; c.paro = false; c.lleg = 1e9; c.esp = 0; }
    // suelta lo que ya dejó atrás
    while (c.r.length > 1) { const p = c.r[0].p, fin = p.carril ? p.b : p.L; if (c.d - c.r[0].o - c.L > fin + .05) { quita(p.l, c); c.r.shift(); } else break; }
    while (c.atras.length && !c.r.some((q) => q.p === c.atras[0].K)) { const P = c.atras.shift(); quita(P.K.J.ok, P); P.muerto = true; }
    c.px = c.x; c.py = c.y; c.pdx = c.dx; c.pdy = c.dy; pon(c);
    const w = c.v * PASO; if (w > .01) c.gira = (c.gira || 0) * .8 + .2 * atan2((c.pdx * c.dy - c.pdy * c.dx) * c.m.e, w); const p = t.p; c.dir = !p.carril ? p.lado : c.K && p.b - c.d + t.o < 35 && c.K.lado ? c.K.lado : c.cd && c.d < c.cs + c.cd ? c.lado : 0;
  }

  // ---- qué parte de la ciudad está viva ----
  let espera = 0, restos = 0, atorados = 0, hecho = true, borde = [], fallo = 0;
  const cola = (g) => tareas.push(g), da = (ms) => { const t = performance.now(); while (tareas.length) { if (tareas[0].next().done) tareas.shift(); if (performance.now() - t > ms) break; } return tareas.length; };
  const pide = (i, j) => { const k = i + "," + j; if (losas.has(k) || !base.has(k)) return; losas.set(k, null); trae(i, j).then((b) => { cola(lee(b, i, j, base.get(k))); cola((function* () { hecho = false; })()); }, () => { losas.delete(k); fallo = performance.now(); }); };
  // las losas que tocan un círculo; faltan dice cuántas de ésas siguen en camino
  const cadaLosa = (x, y, r, fn) => { for (let i = floor((x - r - X0) / LADO); i <= floor((x + r - X0) / LADO); i++) for (let j = floor((Y1 - y - r) / LADO); j <= floor((Y1 - y + r) / LADO); j++) fn(i, j); };
  const adelanta = (x, y, r) => cadaLosa(x, y, r, pide), faltan = (x, y, r) => { let n = 0; cadaLosa(x, y, r, (i, j) => { const k = i + "," + j; if (base.has(k) && !losas.get(k)) n++; }); return n; };
  function centra(x, y, r) { cx = x; cy = y; R = r; fallo = 0; adelanta(x, y, r); hecho = false; }
  // las glorietas: su centro, de su centro a la orilla de adentro del arroyo (r) y a la de afuera (R). Solo las redondas y ya completas: con media glorieta el centro saldría corrido
  let rondas = []; const redondea = () => { const de = new Map(), ya = new Set(); rondas = []; for (const D of vias) if (D.e.ring) for (const J of [D.J0, D.J1]) if (J) (de.get(J) || de.set(J, []).get(J)).push(D.e);
    for (const D of vias) if (D.e.ring && !ya.has(D.e)) { const l = [D.e]; ya.add(D.e); for (let i = 0; i < l.length; i++) for (const J of [l[i].JA, l[i].JB]) for (const e of de.get(J) || []) if (!ya.has(e)) { ya.add(e); l.push(e); } const en = new Map(); let n = 0, x = 0, y = 0, r = 1e9, R = 0, an = 0; for (const e of l) for (const J of [e.JA, e.JB]) en.set(J, (en.get(J) || 0) + 1); if (en.has(null) || en.has(undefined) || [...en.values()].some((k) => k < 2)) continue; for (const e of l) for (let i = 0; i < e.S.length - 1; i++) { const m = e.S[i + 1] - e.S[i]; n += m; x += m * (e.X[i] + e.X[i + 1]) / 2; y += m * (e.Y[i] + e.Y[i + 1]) / 2; } x /= n; y /= n; for (const e of l) { const w = e.w * (e.n[0] + e.n[1]) / 2; an = max(an, w); for (let i = 0; i < e.S.length; i++) { const d = hypot(e.X[i] - x, e.Y[i] - y); r = min(r, d - w); R = max(R, d + w); } } if (r > 3 && n > 5 * r && R - r < 3 * an + 4) rondas.push({ x, y, r, R, e: l[0].id }); } };
  const dentro = (x, y, m = 0) => rondas.some((q) => hypot(x - q.x, y - q.y) < q.R + m);
  const mide = (D) => D.cerrada ? 0 : (D.s1 - D.s0) * D.n / cada(D.e.cl) * (D.e.priv ? .3 : 1);
  // cada calle viene en la losa del cruce donde empieza: a un cruce de la orilla le puede faltar la que le llega de la losa vecina, y sin ella nadie sube al puente que sigue. Se pide esa losa, y el cruce no se arma hasta que llega
  const coja = (J) => { while (J.br.some((B) => !B.ent && !B.sale)) { let n = 0; if (J.busca) cadaLosa(J.x, J.y, J.busca, (i, j) => { if (losas.get(i + "," + j) === null) n++; }); if (n) return true; if (J.busca === 1000) return false; J.busca = J.busca ? 1000 : 250; adelanta(J.x, J.y, J.busca); } return false; };
  // las losas lejos de la cámara se sueltan enteras: sus cruces, sus calles y lo que otros archivos les colgaron. Lo que queda vecino vuelve a esperar la otra mitad
  const LEJOS = 3500;
  let sobra = false, viene = [0, 0, -1e9]; function olvida() {
    sobra = false; const van = [], C = new Set(), E = new Set();
    for (const [k, l] of losas) { if (!l) continue; const [i, j] = k.split(","), x = X0 + i * LADO, y = Y1 - j * LADO; const lejos = (px, py, r) => hypot(max(x - px, 0, px - x - LADO), max(y - LADO - py, 0, py - y)) > r + LEJOS; if (lejos(cx, cy, R) && lejos(...viene) && !l.mios.some((J) => activos.has(J)) && !l.calles.some((e) => e.D.some((D) => D && vias.has(D)))) van.push([k, l]); }
    if (!van.length) return; for (const [k, l] of van) { losas.delete(k); for (const J of l.mios) { C.add(J); cruces.delete(J.id); } for (const e of l.calles) E.add(e); }
    for (const [k, q] of reja) { for (const e of q) if (E.has(e)) q.delete(e); if (!q.size) reja.delete(k); }
    for (const [id, q] of pend) { const v = q.filter(([e]) => !E.has(e)); if (v.length) pend.set(id, v); else pend.delete(id); }
    for (const l of losas.values()) if (l) {
      for (const J of l.mios) for (const B of J.br) for (const k of ["ent", "sale"]) if (B[k] && E.has(B[k].e)) { B[k] = null; J.K = null; J.armando = false; J.busca = 0; for (const b of J.br) for (const D of [b.ent, b.sale]) if (D) for (const F of D.F) { if (D === b.ent) F.sal = []; if (F.barre) F.barre = F.barre.filter((K) => K.J !== J); } }
      for (const e of l.calles) for (const fin of [false, true]) { const k = fin ? "JB" : "JA"; if (!C.has(e[k])) continue; e[k] = null; for (const [i, D] of e.D.entries()) if (D) { const u = !!i !== fin ? "1" : "0"; D["J" + u] = null; for (const F of D.F) { if (u === "1") F.sal = []; if (F.barre) F.barre = F.barre.filter((K) => !C.has(K.J)); } } une(e, fin); } }
  }
  function reune() {
    hecho = true; sobra = true; const A = new Set(), V = new Set(); for (const l of losas.values()) if (l) for (const J of l.mios) { const d = hypot(J.x - cx, J.y - cy); if (d < R || activos.has(J) && d < R + 50) A.add(J); }
    // un puente o un túnel largo tiene sus dos cruces lejos de su mitad: si pasa por aquí, viven también, y el de antes si la calle que los alimenta es tan corta que no cabe quien llega
    for (const l of losas.values()) if (l) for (const e of l.largas ||= l.calles.filter((e) => e.L > 200)) if ((!A.has(e.JA) || !A.has(e.JB)) && proyecta(e, cx, cy)[0] < R - 20) for (const J of [e.JA, e.JB]) { if (!J) { adelanta(e.X[e.X.length - 1], e.Y[e.Y.length - 1], 60); continue; } A.add(J); for (const B of J.br) if (B.ent && B.ent.J0 && B.ent.F[0].b - B.ent.F[0].a < 40) A.add(B.ent.J0); }
    for (const J of A) for (const B of J.br) { if (B.ent) V.add(B.ent); if (B.sale) V.add(B.sale); } let t = 0; for (const D of V) t += mide(D); factor = min(1, tope / max(1, t)); espera = t * factor;
    activos = A; const nuevas = [...V].filter((D) => !vias.has(D)), viejas = vias; vias = V; for (const D of viejas) if (!V.has(D)) D.vivo = false; redondea();
    for (const c of coches) { const p = c.r[c.r.length - 1].p; if (p.carril ? !V.has(p.D) : !A.has(p.J)) c.fin = true; }
    const q = [...A].filter((J) => !J.K && !J.armando && !coja(J)).sort((a, b) => hypot(a.x - cx, a.y - cy) - hypot(b.x - cx, b.y - cy)); for (const J of q) { J.armando = true; cola(arma(J)); } cola(puebla(nuevas)); borde = [...V].filter((D) => !D.J0 || !A.has(D.J0));
  }
  function* puebla(ds) { let k = 0; for (const D of ds) { if (!vias.has(D) || D.vivo || D.cerrada) continue; D.vivo = true; const mide = cada(D.e.cl) / factor * (D.e.priv ? 3.3 : 1); for (const F of D.F) { let s = F.b - 1.5 - dado() * mide; while (s > F.a + 1) { const c = nuevo(F, s, min(D.e.vel * .7, sqrt(3 * max(.1, F.b - s)))); if (s - c.L < F.a + .5) { borraCoche(c); coches.pop(); break; } F.l.push(c); s -= c.L + 3 + dado() * 2 * (mide - c.L); } F.av = 0; } if (++k % 25 === 0) yield; } }
  // si ya hay muchos parados, no llegan más coches hasta que se desahogue
  let llegan = true; function entra() { let n = 0; for (const c of coches) if (c.quieto > 40) n++; if (n > coches.length * .08) llegan = false; else if (n < coches.length * .04) llegan = true; if (!llegan) return; for (const D of borde) if (D.vivo && D.J1 && D.J1.K) for (const F of D.F) { if (F.l.length && F.l[0].quieto > 30) continue; const u = F.l[F.l.length - 1]; if (!F.av) F.av = (.15 + dado() * 1.7) * cada(D.e.cl) / factor * (D.e.priv ? 3.3 : 1); F.va = (F.va || 0) + D.e.vel * .75 * PASO; if (F.va < F.av || coches.length > min(tope * 1.15, 1.4 * espera + 8)) continue; if (u && sEn(u, F) - u.L < F.a + 16) continue; if (F.b - F.a < 16 || F.est && !libreEst(F, F.a, 45)) continue; F.va = 0; F.av = 0; const c = nuevo(F, F.a + 6, 0); c.d += c.L > 6 ? c.L - 5 : 0; pon(c); c.v = u ? min(D.e.vel * .7, u.v + 2) : min(D.e.vel * .7, sqrt(3 * (F.b - F.a - 6))); F.l.push(c); } }

  // calle cerrada: nadie la escoge y se va quien estaba
  const F0 = (a, b) => a < 0 || b < 0 ? min(a, b) : max(a, b), sinSalida = (D) => D.F.every((F) => F.sal.every((K) => K.G.D.cerrada)), porQuien = (D) => { for (const F of D.F) for (const K of F.sal) if (K.G.D.de) return K.G.D.de; return null; };
  const cierra = (D, de = null) => { if (D.cerrada) return; D.cerrada = true; D.de = de; D.vivo = false; for (const F of D.F) for (const c of F.l) if (c.r[c.r.length - 1].p === F) c.fin = true; for (const c of coches) if (c.K && c.K.G.D === D) { if (c.ok) c.fin = true; else { c.K = null; c.o = -1; } } const J = D.J0; if (J && J.K) for (const B of J.br) if (B.ent && !B.ent.cerrada && sinSalida(B.ent)) cierra(B.ent, de); };
  // y se vuelve a abrir lo que cerró `de`; resto cierra otra vez lo que otra línea también tapa
  const abre = (de, resto) => { const van = []; for (const l of losas.values()) if (l) for (const e of l.calles) for (const D of e.D || []) if (D && D.cerrada && D.de === de) { D.cerrada = false; D.de = null; van.push(D); } if (!van.length) return; resto?.(van); for (const J of activos) if (J.K) for (const B of J.br) if (B.ent && !B.ent.cerrada && sinSalida(B.ent)) cierra(B.ent, porQuien(B.ent)); cola(puebla(van)); hecho = false; };

  // ---- lo que estorba y no es del tráfico: el jugador, un coche chocado, una patrulla ----
  let tocados = [], hora0 = hora();
  const cercaDe = (x, y, r, fn) => { const v = new Set(); for (let i = floor((x - r) / CEL); i <= floor((x + r) / CEL); i++) for (let j = floor((y - r) / CEL); j <= floor((y + r) / CEL); j++) for (const e of reja.get(i + "," + j) || []) if (!v.has(e)) { v.add(e); fn(e); } };
  const proyecta = (e, x, y) => { let m = 1e9, s = 0, l = 0; for (let i = 0; i < e.S.length - 1; i++) { const ax = e.X[i], ay = e.Y[i], ux = e.X[i + 1] - ax, uy = e.Y[i + 1] - ay, L = hypot(ux, uy) || .001, t = lim(((x - ax) * ux + (y - ay) * uy) / L / L, 0, 1), qx = x - ax - ux * t, qy = y - ay - uy * t, d = hypot(qx, qy); if (d < m) { m = d; s = e.S[i] + t * L; l = (qx * uy - qy * ux) / L; } } return [m, s, l]; };
  function estorba() {
    for (const p of tocados) p.est = null; tocados = []; const mete = (p, e) => { if (!p.est) { p.est = []; tocados.push(p); } p.est.push(e); };
    for (const o of estorbos) { const L = (o.largo || 4.5) / 2, A = (o.ancho || 1.8) / 2; cercaDe(o.x, o.y, 12, (e) => { const [m, s, l] = proyecta(e, o.x, o.y); if (m > 14 || s <= 0 || s >= e.L || otroPiso(o, e.D[0] || e.D[1], (e.D[0] || e.D[1]).g > 0 ? s : e.L - s)) return; for (const D of e.D) if (D && vias.has(D)) { const h = rumbo(D, D.g > 0 ? s : e.L - s), c = abs(cos(h) * o.dx + sin(h) * o.dy), n = abs(sin(h) * o.dx - cos(h) * o.dy), al = c * L + n * A, tr = c * A + n * L, u = D.g > 0 ? s : e.L - s; for (const F of D.F) if (abs(l * D.g - F.o) < tr + 1.1) mete(F, { a: u - al, b: u + al, v: max(0, (o.v || 0) * (cos(h) * o.dx + sin(h) * o.dy)) }); } });
      for (const J of activos) if (J.K && abs(J.x - o.x) < 60 && abs(J.y - o.y) < 60) for (const K of J.K) { const B = K.caja, r = L + 1; if (o.x < B[0] - r || o.x > B[2] + r || o.y < B[1] - r || o.y > B[3] + r || otroPiso(o, K.F.D, K.F.D.s1)) continue; const n = K.P.length / 2 - 1; let a = 1e9, b = -1; for (let i = 0; i <= n; i++) { const x = K.P[2 * i] - o.x, y = K.P[2 * i + 1] - o.y; if (abs(x * o.dx + y * o.dy) < L + 1 && abs(x * o.dy - y * o.dx) < A + 1) { a = min(a, i); b = i; } } if (b >= 0) { const i = min(n - 1, a), hx = K.P[2 * i + 2] - K.P[2 * i], hy = K.P[2 * i + 3] - K.P[2 * i + 1]; mete(K, { a: a * K.L / n, b: b * K.L / n, v: max(0, (o.v || 0) * (hx * o.dx + hy * o.dy) / (hypot(hx, hy) || 1)) }); } } }
    if (aparte) aparte(mete);
  }
  function corre(dt) { if (abs(hora() - hora0) > .2) { hora0 = hora(); hecho = false; } if (!hecho) reune(); if (sobra && !tareas.length) olvida(); restos = min(restos + dt, PASO * 4); while (restos >= PASO) { restos -= PASO; T += PASO; estorba(); entra(); for (const c of coches) anda(c); formados(); for (const c of coches) avanza(c); let n = 0; for (const c of coches) if (c.fin) borraCoche(c); else coches[n++] = c; coches.length = n; } if (!dt && coches.some((c) => c.fin)) { let n = 0; for (const c of coches) if (c.fin) borraCoche(c); else coches[n++] = c; coches.length = n; } return restos / PASO; }
  return { get rondas() { return rondas; }, dentro, adelanta: (x, y, r) => { viene = [x, y, r]; adelanta(x, y, r); }, faltan, get hecho() { return hecho; }, get fallo() { return fallo; }, get atorados() { return atorados; }, mira1: (c) => { anda(c); return { hueco, vl, tope0 }; }, verdeHace, cruces, losas, tareas, da, centra, corre, estorbos, estado, ciclo, arma, enCalle, enPaso, rumbo, proyecta, cercaDe, por, vaEn, sEn, cierra, abre, set aparte(f) { aparte = f; }, set visto(f) { visto = f; }, saca: (c) => { c.fin = true; }, get T() { return T; }, get coches() { return coches; }, get activos() { return activos; }, get vias() { return vias; }, get factor() { return factor; } };
};
