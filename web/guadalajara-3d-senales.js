// La calle pintada y las señales de /guadalajara-3d: carriles, altos, pasos de cebra, flechas, semáforos y señales de ALTO. Usa la misma red que mueve a los coches (guadalajara-3d-flujo.js), así que la raya está donde se paran.
// La forma del semáforo sale de fotos de la ciudad: poste blanco del otro lado del cruce, brazo de dos tubos, cuatro luces acostadas y placa verde.
window.__senales = (V, F) => {
  "use strict";
  const { C, Q, chico, FIG, monton, mete, sube, borra, tinte } = V, { gl, altura } = C, { max, min, abs, hypot, cos, sin, floor, PI } = Math, ANCHO = [0, 0, 0, 0, 0, 2, 4.4, 3.6, 5.25, 5.4, 5.55, 5.7];

  // ---- lo pintado: rectángulos orientados (x, y, rumbo, medio largo, medio ancho, qué es, dato) ----
  // qué es: 0 blanco, 1 amarillo, 2 cebra, 3 flecha (dato: 1 derecha, 2 de frente, 4 izquierda), 4 tope, 5 adoquín rojo (dato 1: con franjas de concreto)
  const PR = C.compila(`layout(location=0) in vec2 p; layout(location=1) in vec4 a; layout(location=2) in vec4 b; uniform vec3 uC; out vec2 vU; flat out vec4 vB; void main() { vec2 q = p * (b.xy + .3); vU = q; vB = b; vec2 w = a.xy - uC.xy + vec2(a.z * q.x - a.w * q.y, a.w * q.x + a.z * q.y); gl_Position = vec4(w * uC.z, .7, 1.); }`,
    `uniform float uX; in vec2 vU; flat in vec4 vB; out vec4 sale; float c(float d) { return clamp(d / uX + .5, 0., 1.); } float caja(vec2 p, vec2 m) { return c(m.x - abs(p.x)) * c(m.y - abs(p.y)); }
    float punta(vec2 p) { return c(p.x) * c((.95 - p.x) * .40 - abs(p.y)); }
    void main() { int t = int(vB.z + .5), d = int(vB.w + .5); vec3 k = vec3(.92, .91, .87); float o = caja(vU, vB.xy) * .88;
      if (t == 1) k = vec3(.93, .70, .20); if (t == 2) o *= mix(.5, c(.25 - abs(fract(vU.y / 1.) - .5)), smoothstep(.7, .3, uX));
      if (t == 3) { float s = 0.; if ((d & 2) > 0) s = max(caja(vU + vec2(.4, 0.), vec2(1.5, .08)), punta(vU - vec2(1.05, 0.))); for (int i = 0; i < 2; i++) if ((d & (i == 0 ? 4 : 1)) > 0) { float g = i == 0 ? 1. : -1.; vec2 q = vec2(vU.x, vU.y * g); s = max(s, max(caja(q + vec2(1.1, 0.), vec2(.8, .08)), max(caja(q - vec2(-.3, .22), vec2(.08, .30)), punta(vec2(q.y - .45, q.x + .3) * 1.35)))); } o = s * .85; }
      if (t == 4) { k = vec3(.95, .74, .20); o = caja(vU, vB.xy) * mix(.6, c((.25 - abs(fract((vU.y + vU.x * .8) / 1.1) - .5)) * 1.1), smoothstep(.6, .2, uX)); }
      if (t == 5) { vec2 q = vU / vec2(.24, .12); q.x += .5 * mod(floor(q.y), 2.); vec2 j = abs(fract(q) - .5); float n = fract(sin(dot(floor(q), vec2(12.9, 78.2))) * 43758.5), f = smoothstep(.10, .03, uX); k = vec3(.53, .35, .32) * (1. + (n - .5) * .16 * f); k *= 1. - .22 * f * max(step(.45, j.x), step(.42, j.y));
        if (d == 1 && abs(fract(vU.x / 15.) - .5) < .10) k = vec3(.58, .57, .55); o = caja(vU, vB.xy + .05); }
      sale = vec4(k, o); }`);
  const va = gl.createVertexArray(), bi = gl.createBuffer(); { gl.bindVertexArray(va); const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, bi); for (const i of [1, 2]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 32, 16 * (i - 1)); gl.vertexAttribDivisor(i, 1); } gl.bindVertexArray(null); }
  const A = [0, 0], B = [0, 0], azarDe = (n) => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - floor(s); };
  const pinta = (e) => { const v = [], [ida, vuelta] = e.D, D = ida || vuelta, W = e.w * (e.n[0] + e.n[1]); if (e.niv < 0) return e.pinta = v;
    // s corre en el sentido del trazo; o, a su derecha
    const G = { g: 1, e }, raya = (s0, s1, o, m, t, x = 0) => { F.enCalle(G, s0, o, A); F.enCalle(G, s1, o, B); const dx = B[0] - A[0], dy = B[1] - A[1], l = hypot(dx, dy) || 1; v.push((A[0] + B[0]) / 2, (A[1] + B[1]) / 2, dx / l, dy / l, l / 2, m, t, x); };
    const seguida = (a, b, o, m, t) => { let s = a; for (const q of e.S) if (q > a + .5 && q < b - .5) { raya(s, q, o, m, t); s = q; } raya(s, b, o, m, t); }, cortada = (a, b, o, m, t, largo, hueco) => { const n = floor((b - a) / (largo + hueco)); if (n < 1) return; const j = (b - a) / n; for (let i = 0; i < n; i++) raya(a + i * j + (j - largo) / 2, a + i * j + (j + largo) / 2, o, m, t); };
    if (roja(e)) { const l = v; e.rojo = []; raya(0, e.L, 0, max(ANCHO[e.cl], W / 2) + .05, 5, 1); e.rojo = new Float32Array(l.splice(0)); }
    const a = max(ida ? ida.s0 : 0, vuelta ? e.L - vuelta.s1 : 0), b = min(ida ? ida.s1 : e.L, vuelta ? e.L - vuelta.s0 : e.L); if (e.cl > 6 && b - a > 4) {
      if (ida && vuelta) { const o = -W / 2 + e.w * e.n[1]; if (e.n[0] + e.n[1] > 3) { seguida(a, b, o - .12, .06, 1); seguida(a, b, o + .12, .06, 1); } else cortada(a, b, o, .06, 1, 3, 4.5); }
      for (const d of e.D) if (d) { const alto = (d.J1 && d.J1.br[d.b1].ctl) === 3 ? min(16, (b - a) * .4) : 0; for (let i = 1; i < d.n; i++) { const o = d.g * (d.F[i].o - e.w / 2), [p, q] = d.g > 0 ? [a, b - alto] : [a + alto, b]; cortada(p, q, o, .06, 0, 2.5, 5); if (alto) d.g > 0 ? seguida(b - alto, b, o, .06, 0) : seguida(a, a + alto, o, .06, 0); } }
      if (e.cl > 9) { seguida(a, b, W / 2 + .1, .07, 0); seguida(a, b, -W / 2 - .1, .07, ida && vuelta ? 0 : 1); } }
    // guarnición amarilla: en las esquinas y, en las avenidas, a todo lo largo de unas cuadras sí y otras no
    if (e.cl > 6 && b - a > 8) for (const o of [1, -1]) { const m = o * (max(ANCHO[e.cl], W / 2) + .02), toda = e.cl > 7 && azarDe(e.id * 7 + o) < .55, u = min(9, (b - a) / 2 - 1); if (toda) seguida(a, b, m, .11, 1); else { seguida(a, a + u, m, .11, 1); seguida(b - u, b, m, .11, 1); } }
    // en cada punta: raya de alto, cebra y flechas
    for (const d of e.D) if (d && d.J1) { const J = d.J1, B = J.br[d.b1]; if (B.ctl === 0 || B.ctl > 4 || J.br.length < 3) continue; const u = (s) => d.g > 0 ? s : e.L - s, m = d.g * (d.F[0].o + d.F[d.n - 1].o) / 2; if (e.cl > 6 || B.ctl === 3 || B.ctl === 1 && J.br.some((q) => (q.ent || q.sale)?.e.cl > 7)) raya(u(d.s1 + .25), u(d.s1 + .65), m, d.n * e.w / 2 - .1, 0);
      if (e.cl > 6 && J.K) for (const f of d.F) { let x = 0; for (const K of f.sal) x |= K.lado > 0 ? 4 : K.lado < 0 ? 1 : 2; if (x && d.s1 - d.s0 > 16 && (d.n > 1 || x !== 7) && x !== 7) { F.enCalle(d, d.s1 - 7, f.o, A); const h = F.rumbo(d, d.s1 - 7); v.push(A[0], A[1], cos(h), sin(h), 2.1, 1.25, 3, x); } } }
    for (const [z, y] of pasos(e)) raya(z, y, 0, max(ANCHO[e.cl], W / 2) - .25, 2);
    return e.pinta = new Float32Array(v); };
  // avenida Chapultepec es de adoquín rojo, con franjas de concreto; sus cruces, rojos completos (fotos de 2018 a 2025)
  const roja = (e) => /Chapultepec/.test(e.nom || "") && e.cl > 6;
  const cruceRojo = (J) => { const v = []; if (J.K && J.br.some((B) => { const D = B.ent || B.sale; return D && roja(D.e); })) for (const K of J.K) if (K.niv === 0 || K.niv === undefined) { const P = K.P, m = K.G.D.e.w / 2 + .12; for (let i = 2; i < P.length; i += 2) { const dx = P[i] - P[i - 2], dy = P[i + 1] - P[i - 1], l = hypot(dx, dy); if (l > .01) v.push((P[i] + P[i - 2]) / 2, (P[i + 1] + P[i - 1]) / 2, dx / l, dy / l, l / 2 + .15, m, 5, 0); } } return J.rojo = new Float32Array(v); };
  // donde un andador o una banqueta cruza la calle y no hay cebra, se le pinta la suya, derecha con la calle
  let extras = [];
  const deGente = (G) => { const v = [], hay = (x, y) => { for (let i = 0; i < v.length; i += 8) { const a = x - v[i], b = y - v[i + 1]; if (abs(a * v[i + 2] + b * v[i + 3]) < v[i + 4] + .8 && abs(-a * v[i + 3] + b * v[i + 2]) < v[i + 5] + .8) return true; } return false; };
    for (const z of G.zonas()) { if (z.nada || !z.g) continue; const t = z.t.find((t) => (t.p.carril ? t.p.D.e.cl : t.p.G.D.e.cl) > 6); if (!z.J && !t) continue; const [x0, y0, x1, y1, an] = z.g, x = (x0 + x1) / 2, y = (y0 + y1) / 2; let c, s;
      // el rumbo de la calle que cruza: el del carril o camino más atravesado
      let me = 2; const wl = hypot(x1 - x0, y1 - y0) || 1, wx = (x1 - x0) / wl, wy = (y1 - y0) / wl; for (const t of z.t) { let dx, dy; if (t.p.carril) { const h = F.rumbo(t.p.D, (t.ca + t.cb) / 2); dx = cos(h); dy = sin(h); } else { const P = t.p.P, n = P.length / 2 - 1, i = max(0, min(n - 1, floor((t.ca + t.cb) / 2 / t.p.L * n))); dx = P[2 * i + 2] - P[2 * i]; dy = P[2 * i + 3] - P[2 * i + 1]; const l = hypot(dx, dy) || 1; dx /= l; dy /= l; } const d = abs(dx * wx + dy * wy); if (d < me) { me = d; c = dx; s = dy; } } if (me > .6) continue;
      if (hay(x, y)) continue; let ya = false; const Z = cebras(x - 9, y - 9, x + 9, y + 9) || []; for (const q of Z) { const a = x - q[0], b = y - q[1]; if (abs(a * q[2] + b * q[3]) < q[5] / 2 + 2 && abs(-a * q[3] + b * q[2]) < q[4]) ya = true; } if (ya) continue;
      v.push(x, y, c, s, min(4, 1.5 + max(0, an - .7) + me * wl / 2), wl / 2 * Math.sqrt(1 - me * me) - .35, 2, 0); }
    extras = new Float32Array(v); };
  // los pasos de cebra de una calle: de qué metro a qué metro, en el sentido del trazo
  const pasos = (e) => { const l = []; for (const [J, k, p] of [[e.JA, e.ba, 0], [e.JB, e.bb, 1]]) { if (!J || J.br.length < 3 || J.tipo & 2 && !(J.tipo & 5)) continue; const sem = J.tipo & 5; if (!(sem || e.cl > 7 && J.br.some((q) => (q.ent || q.sale)?.e.cl > 6 && (q.ent || q.sale).e !== e))) continue; const br = J.br[k], ent = br.ent, sal = br.sale;
      const z = ent ? (ent.g > 0 ? ent.s1 + .95 : e.L - ent.s1 - .95) : sal.g > 0 ? sal.s0 - .3 : e.L - sal.s0 + .3, y = z + (p ? 3 : -3); if (p ? y > e.L - 1 : y < 1) continue; l.push([z, y]); } return l; };
  // los que hay en un cuadro: [x, y, ux, uy, medio arroyo de banqueta a banqueta, cuánto mide a lo largo de la calle]; null mientras falten calles por llegar
  const cebras = (x0, y0, x1, y1) => { const l = [], G = { g: 1, e: null }; let falta = false; F.cercaDe((x0 + x1) / 2, (y0 + y1) / 2, hypot(x1 - x0, y1 - y0) / 2, (e) => { if (!e.D || e.niv < 0) return; if (!lista(e)) { falta = true; return; } G.e = e; for (const [z, y] of pasos(e)) { F.enCalle(G, z, 0, A); F.enCalle(G, y, 0, B); const x = (A[0] + B[0]) / 2, q = (A[1] + B[1]) / 2; if (x < x0 || x > x1 || q < y0 || q > y1) continue; const dx = B[0] - A[0], dy = B[1] - A[1], n = hypot(dx, dy) || 1; l.push([x, q, dx / n, dy / n, max(ANCHO[e.cl], e.w * (e.n[0] + e.n[1]) / 2), n]); } }); return falta || F.tareas.length && !l.length ? null : l; };
  let junta = new Float32Array(8 * 4096);
  const lista = (e) => { for (const J of [e.JA, e.JB]) if (J && F.activos.has(J) && !J.K) return false; return true; };
  C.raya = ({ x, y, s, tx, e }) => { const R = s / 2 + 40; let n = 0; const echa = (P) => { if (!P || !P.length) return; if (n + P.length > junta.length) { const g = new Float32Array((n + P.length) * 2); g.set(junta); junta = g; } junta.set(P, n); n += P.length; }; F.cercaDe(x, y, R, (q) => { if (q.D) echa(q.rojo); }); for (const J of F.activos) if (J.rojo && abs(J.x - x) < R + 40 && abs(J.y - y) < R + 40) echa(J.rojo); F.cercaDe(x, y, R, (q) => { if (q.D) echa(q.pinta); }); echa(extras); if (!n) return;
    const u = C.usa(PR); gl.uniform3f(u.uC, x, y, e); gl.uniform1f(u.uX, tx); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); gl.disable(gl.DEPTH_TEST); gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER, bi); gl.bufferData(gl.ARRAY_BUFFER, junta.subarray(0, n), gl.DYNAMIC_DRAW); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n / 8); gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.bindVertexArray(null); };

  // ---- los postes ----
  const { hoja } = V, BL = [.90, .90, .87], GR = [.42, .46, .50], NE = [.13, .14, .15], VE = [.10, .45, .33], RO = [.80, .13, .12];
  // hacia +x va el tráfico, +y es el lado de la calle: el poste queda a la derecha y las luces ven a -x
  const semaforo = (largo) => () => { const h = hoja(), z = 5.35; h.tubo(0, 0, 0, 2.3, .11, .11, 6, GR); h.tubo(0, 0, 2.3, 6.1, .10, .09, 6, BL); for (const q of [z, z + .52]) h.caja(0, largo / 2, q, .09, largo, .09, BL); for (let y = 1.4; y < largo - 1.6; y += 1.5) h.caja(0, y, z, .07, .08, .55, BL); h.caja(0, largo, z, .09, .09, .61, BL);
    h.caja(-.06, largo - .85, z + .04, .22, 1.62, .52, NE); for (let i = 0; i < 4; i++) h.caja(-.27, largo - 1.40 + i * .37, z + .48, .22, .34, .03, NE); for (let i = 0; i < 4; i++) h.tubo(0, 0, 0, 0, 0, 0, 3, NE); if (largo > 4) { h.caja(-.05, largo - 2.75, z + .07, .04, 1.9, .44, VE); h.caja(-.075, largo - 2.75, z + .24, .01, 1.5, .10, BL); }
    h.caja(-.14, .1, 2.45, .2, .28, .55, NE); h.caja(0, 0, 0, .34, .34, .12, GR); return h; };
  FIG.semaforo = semaforo(3.6); FIG.semaforo_largo = semaforo(6.2);
  const foco = (h, x, y, z, r, m) => { const n = 8, P = Array.from({ length: n }, (_, i) => [x, y + r * cos(2 * PI * i / n), z + r * sin(2 * PI * i / n)]); for (let i = 2; i < n; i++) h.tri(P[0], P[i - 1], P[i], [1, 1, 1], m); };
  FIG.foco = () => { const h = hoja(); foco(h, -.02, 0, 0, .178, 9); h.v.forEach((q) => { q[3] = [1, 1, 1]; }); return h; };
  FIG.apagados = () => { const h = hoja(); for (let i = 0; i < 4; i++) foco(h, 0, i * .37, 0, .14, 0); h.v.forEach((q, i) => { q[3] = [[.12, .25, .20], [.22, .20, .14], [.28, .23, .12], [.30, .13, .12]][floor(i / 18)]; }); return h; };
  FIG.alto = () => { const h = hoja(), R = (r) => Array.from({ length: 8 }, (_, i) => [r * cos(PI / 8 + PI / 4 * i), 2.35 + r * sin(PI / 8 + PI / 4 * i)]), cara = (r, x, k) => { const p = R(r); for (let i = 2; i < 8; i++) h.tri([x, ...p[0]], [x, ...p[i - 1]], [x, ...p[i]], k); }, t = (y, z, a, b) => h.cuad([-.075, -y, z], [-.075, -y - a, z], [-.075, -y - a, z + b], [-.075, -y, z + b], BL);
    h.caja(0, 0, 0, .06, .06, 2.7, GR); cara(.38, -.045, [.94, .93, .90]); cara(.345, -.06, RO); cara(.38, -.04, [.62, .63, .64]);
    // A L T O, con rectángulos: y crece hacia la derecha de quien lee
    const z = 2.26, a = .19, g = .032; t(-.25, z, g, a); t(-.16, z, g, a); t(-.25, z + a - g, .122, g); t(-.25, z + .07, .122, g); t(-.105, z, g, a); t(-.105, z, .09, g); t(.00, z + a - g, .115, g); t(.042, z, g, a); t(.135, z, g, a); t(.225, z, g, a); t(.135, z, .122, g); t(.135, z + a - g, .122, g); return h; };
  // no estacionarse: placa blanca cuadrada, aro rojo, la E negra y la raya que la cruza
  FIG.noe = () => { const h = hoja(), z = 2.45, X = -.05, aro = (r0, r1, x, k) => { for (let i = 0; i < 14; i++) { const P = (t, r) => [x, -r * cos(2 * PI * t / 14), z + r * sin(2 * PI * t / 14)]; h.cuad(P(i, r0), P(i + 1, r0), P(i + 1, r1), P(i, r1), k); } }, t = (y, q, a, b) => h.cuad([X - .02, y, q], [X - .02, y - a, q], [X - .02, y - a, q + b], [X - .02, y, q + b], NE);
    h.caja(0, 0, 0, .05, .05, 2.8, GR); h.caja(-.035, 0, z - .30, .02, .60, .60, [.95, .95, .93]); t(.10, z - .15, .045, .30); for (const q of [-.15, -.022, .105]) t(.10, z + q, .19, .045); aro(.205, .26, X - .025, RO); const c = .7071, r = .21, g = .024; h.cuad([X - .03, r * c + g, z + r * c - g], [X - .03, r * c - g, z + r * c + g], [X - .03, -r * c - g, z - r * c + g], [X - .03, -r * c + g, z - r * c - g], RO); return h; };
  FIG.bolardo = () => { const h = hoja(), k = [.15, .18, .23]; h.tubo(0, 0, 0, .62, .085, .085, 8, k); h.tubo(0, 0, .62, .70, .088, .088, 8, BL); h.tubo(0, 0, .70, .80, .085, .075, 8, k); return h; };
  FIG.bolardo_acero = () => { const h = hoja(), k = [.70, .71, .70]; h.tubo(0, 0, 0, .92, .057, .057, 8, k); h.tubo(0, 0, .92, .95, .057, .03, 8, [.82, .83, .82]); return h; };
  const ROJO = tinte([1, .16, .12]), AMBAR = tinte([1, .72, .15]), VERDE = tinte([.12, .95, .55]);
  let puestos = null, cabezas = [], postes = []; const luces = monton("foco", gl.DYNAMIC_DRAW);
  const arma = () => { const m = {}, pon = (f, ...r) => mete(m[f] ||= monton(f, gl.STATIC_DRAW), ...r); cabezas = []; postes = [];
    for (const J of F.activos) if (J.K) J.br.forEach((B, j) => { const D = B.ent; if (!D || D.e.niv < 0) return; const M = max(ANCHO[D.e.cl], D.e.w * (D.e.n[0] + D.e.n[1]) / 2);
      if (B.ctl === 3) { let K = null; for (const k of J.K) if (k.j === j && k.lado === 0 && k.G.D.e.niv === 0) K = k; const h = F.rumbo(D, D.s1); let q; if (K && abs(K.giro) < .5) { const E = K.G.D, w = max(ANCHO[E.e.cl], E.e.w * (E.e.n[0] + E.e.n[1]) / 2); q = F.enCalle(E, E.s0 + .2, w + .75, [0, 0]); } else q = F.enCalle(D, D.s1 + .3, M + .75, [0, 0]);
        const c = cos(h), s = sin(h), largo = D.n > 2 || D.e.cl > 8 ? 6.2 : 3.6, z = altura(q[0], q[1]); pon(largo > 4 ? "semaforo_largo" : "semaforo", q[0], q[1], z, 1, c, s); postes.push([q[0], q[1], .12, 6]);
        const hx = q[0] - s * (largo - 1.40) - c * .185, hy = q[1] + c * (largo - 1.40) - s * .185; pon("apagados", hx, hy, z + 5.65, 1, c, s); cabezas.push({ J, fase: B.fase, x: hx, y: hy, z: z + 5.65, c, s }); }
      else if (B.ctl === 1 && D.e.cl < 9) { const q = F.enCalle(D, D.s1 + .1, M + .55, [0, 0]), h = F.rumbo(D, D.s1); pon("alto", q[0], q[1], altura(q[0], q[1]), 1, cos(h), sin(h)); postes.push([q[0], q[1], .05, 2.7]); } });
    // bolardos junto a las cebras de los cruces grandes, sin tapar el paso; y las señales de no estacionarse
    const G = { g: 1, e: null }, vistas = new Set(); for (const D of F.vias) { const e = D.e; if (vistas.has(e) || e.niv < 0 || e.cl < 7) continue; vistas.add(e); G.e = e; const M = max(ANCHO[e.cl], e.w * (e.n[0] + e.n[1]) / 2), pone = (f, s, o, giro = 0) => { F.enCalle(G, s, o, A); const h = F.rumbo(G, s) + giro; pon(f, A[0], A[1], altura(A[0], A[1]) + .02, 1, cos(h), sin(h)); postes.push([A[0], A[1], .06, f === "noe" ? 2.8 : .9]); };
      if (lista(e)) for (const [z, y] of pasos(e)) { const g = Math.sign(y - z); for (const o of [1, -1]) for (const d of [1, 2.5, 4]) { const s = z - g * d; if (s > 2 && s < e.L - 2) pone(roja(e) ? "bolardo_acero" : "bolardo", s, o * (M + .45)); } }
      if (e.cl > 7) for (const Q of e.D) if (Q) for (let u = 26 + azarDe(e.id) * 14; u < e.L - 18; u += 58) pone("noe", Q.g > 0 ? u : e.L - u, Q.g * (M + .6), Q.g > 0 ? 0 : PI); }
    const l = Object.values(m); l.forEach(sube); puestos?.forEach(borra); puestos = l; };
  // focos prendidos: 0 rojo (los dos de la izquierda), 1 ámbar, 2 verde
  const enciende = (ojo) => { luces.n = 0; const r = chico ? 260 : 520, p = (h, i, k) => mete(luces, h.x - h.s * i * .37 - h.c * .012, h.y + h.c * i * .37 - h.s * .012, h.z, 1, h.c, h.s, 0, 0, k); for (const h of cabezas) { if (hypot(h.x - ojo[0], h.y - ojo[1]) > r) continue; const e = F.estado(h.J, h.fase); if (e === 0) { p(h, 3, ROJO); p(h, 2, ROJO); } else p(h, e === 1 ? 1 : 0, e === 1 ? AMBAR : VERDE); } sube(luces); };
  const colgado = (ojo) => { if (!puestos) return []; enciende(ojo); return puestos; };
  C.V.fijo.push(colgado); C.V.proyecta.push(() => (puestos || []).filter((m) => m.fig !== "apagados")); C.solidos.push((x0, y0, x1, y1, pon) => { for (const [x, y, r, h] of postes) if (x > x0 && x < x1 && y > y0 && y < y1) pon(x, y, r, r, 1, 0, h, 3); });

  // de a poco: calcula lo que falta pintar y, cuando ya no hay más, repinta el suelo una vez
  let cola = [], visto = -1, nuevo = false;
  let zv = -1; return { avanza(ms, G) { const t = performance.now(); let n = 0; for (const J of F.activos) if (J.K) n++; const clave = n * 1000 + F.activos.size + F.vias.size * .001;
    if (clave !== visto && !F.tareas.length) { visto = clave; arma(); cola = []; for (const D of F.vias) if (!D.e.pinta && lista(D.e) && !cola.includes(D.e)) cola.push(D.e); }
    if (G && zv !== G.hechos.n && !cola.length && !F.tareas.length) { zv = G.hechos.n; for (const J of F.activos) if (J.K && !J.rojo) cruceRojo(J); deGente(G); nuevo = true; }
    while (cola.length && performance.now() - t < ms) { pinta(cola.pop()); nuevo = true; } if (nuevo && !cola.length) { nuevo = false; C.repinta(); } }, luces, cebras, datos: () => ({ semaforos: cabezas.length, postes: postes.length }) };
};
