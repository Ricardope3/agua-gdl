// Los Arcos del Milenio, de Sebastián, en la glorieta de Lázaro Cárdenas y Mariano Otero: cuatro arcos de acero amarillo.
// Cada arco son tres cantos (norte, lomo y sur) que van de pie a pie; entre canto y canto, una cara de placas. Las medidas salen de ocho fotos y de la imagen de satélite de Esri; la página los carga al acercarse.
window.__milenio = async (C) => {
  "use strict"; const { gl } = C, { hypot, cos, sin, abs, sign, min, max, PI } = Math;
  // por arco: lo que el pie sube derecho, qué tan cuadrada es la curva y, por canto, [x, y del pie poniente, x, y del pie oriente, altura, comba, giro], en metros desde O
  const O = [-3632, -1222], ARCOS = [
    [4.9, 2.21, [[-27.2, -5.4, 18.8, 22.6, 33.8, -.8, -1.2], [-17.2, -16.6, 24.1, 24.4, 38.4, 3.6, -1.3], [-15.9, -15.2, 26.4, 14.5, 35, 1.2, -.9]]],
    [2.7, 2.16, [[-3.9, -2.6, 22.5, -18.1, 31.4, -1.5, -2.3], [-17.4, -12.6, 25.1, -22.2, 32.3, 2.8, .4], [-15, -13.9, 24.4, -25.9, 28.7, .2, -.3]]],
    [1.1, 2.23, [[-8.2, -7, 17.8, -26, 21.1, 0, 0], [-11.3, -15.3, 20.5, -29.3, 25.5, 2.2, -.2], [-9.4, -15.2, 12, -34.2, 22.7, 1.2, .6]]],
    [.9, 1.87, [[-1.7, -12.1, 2.5, -34.4, 13.2, .1, 1.1], [-8.1, -15.6, 2, -35.8, 19.8, 5.3, -2.3], [-6.1, -16.4, -2.5, -38.8, 16.4, -1.1, 3.1]]]];
  const Z = C.altura(O[0], O[1]), NT = 58, V = [], I = [], pies = [];
  const canto = ([x0, y0, x1, y1, h, p, g], zb, n, t) => { const c = cos(t), w = (1 - sign(c) * abs(c) ** (2 / n)) / 2, s = max(0, sin(t)) ** (2 / n), u = x1 - x0, v = y1 - y0, m = (p * s + g * s * c * 1.6) / hypot(u, v); return [x0 + u * w - v * m, y0 + v * w + u * m, zb + (h - zb) * s]; };
  const resta = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], largo = (a) => hypot(...a), punto = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  ARCOS.forEach(([zb, n, K], ia) => {
    // estaciones parejas a lo largo del lomo, y las dos del pie derecho, que baja un metro más que el pasto
    const fino = [], N = 500; let s = 0, p = canto(K[1], zb, n, 0); for (let i = 0; i <= N; i++) { const q = canto(K[1], zb, n, PI * i / N); s += largo(resta(q, p)); fino.push(s); p = q; }
    const ts = []; for (let j = 0, i = 0; j <= NT; j++) { const d = s * j / NT; while (i < N && fino[i + 1] < d) i++; ts.push(PI * min(1, (i + (d - fino[i]) / max(1e-6, fino[min(N, i + 1)] - fino[i])) / N)); }
    const F = ts.map((t) => K.map((k) => canto(k, zb, n, t))), baja = (f) => f.map(([x, y]) => [x, y, -1]); F.unshift(baja(F[0])); F.push(baja(F[F.length - 1])); const U = [0]; for (let i = 1; i < F.length; i++) U.push(U[i - 1] + largo(resta(F[i][1], F[i - 1][1])));
    const m = F.length >> 1, centro = [0, 1, 2].map((k) => (F[m][0][k] + F[m][1][k] + F[m][2][k]) / 3);
    for (const [a, b, cara] of [[0, 1, 0], [1, 2, 0], [2, 0, 1]]) {
      const normal = (i, e) => { const i0 = max(0, i - 1), i1 = min(F.length - 1, i + 1); return cruz(resta(F[i1][e], F[i0][e]), resta(F[i][b], F[i][a])); };
      const g = sign(punto(normal(m, a), resta([0, 1, 2].map((k) => (F[m][a][k] + F[m][b][k]) / 2), centro))), o = V.length / 10; let antes = [0, 0, 1];
      F.forEach((f, i) => { const an = hypot(...resta(f[b], f[a])); for (const e of [a, b]) { let q = normal(i, e); const l = largo(q) * g; if (an > .12 && abs(l) > 1e-6) antes = q.map((v) => v / l); q = antes; V.push(...f[e], ...q, U[i] - U[m], e === a ? 0 : an, an, cara + 2 * ia); } if (i) { const k = o + 2 * i; I.push(k - 2, k, k - 1, k - 1, k, k + 1); } }); }
    // el pie de concreto: una caja apenas más grande que el arranque
    for (const f of [F[0], F[F.length - 1]]) { const [A, B, D] = f, l = hypot(D[0] - A[0], D[1] - A[1]), u = [(D[0] - A[0]) / l, (D[1] - A[1]) / l], h = (B[0] - A[0]) * -u[1] + (B[1] - A[1]) * u[0], g = (B[0] - A[0]) * u[0] + (B[1] - A[1]) * u[1], a0 = min(0, g) - .55, a1 = max(l, g) + .55, b0 = min(0, h) - .55, b1 = max(0, h) + .55; pies.push([A[0] + u[0] * (a0 + a1) / 2 - u[1] * (b0 + b1) / 2, A[1] + u[1] * (a0 + a1) / 2 + u[0] * (b0 + b1) / 2, (a1 - a0) / 2, (b1 - b0) / 2, u[0], u[1]]); }
  });
  pies.forEach(([x, y, a, b, c, s], ip) => { const T = .46 + .012 * ip, e = (i, j, z, d = 0) => [x + c * i * (a - d) - s * j * (b - d), y + s * i * (a - d) + c * j * (b - d), z], cara = (n, ...q) => { const o = V.length / 10; for (const p of q) V.push(...p, ...n, 0, 0, 1, 9); I.push(o, o + 1, o + 2, o, o + 2, o + 3); }, Q = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
    cara([0, 0, 1], ...Q.map(([i, j]) => e(i, j, T, .07))); Q.forEach(([i, j], k) => { const [i2, j2] = Q[(k + 1) % 4], nx = (i + i2) / 2, ny = (j + j2) / 2, n = [c * nx - s * ny, s * nx + c * ny]; cara([...n, 0], e(i, j, -1), e(i2, j2, -1), e(i2, j2, T - .07), e(i, j, T - .07)); cara([n[0] * .7, n[1] * .7, .7], e(i, j, T - .07), e(i2, j2, T - .07), e(i2, j2, T, .07), e(i, j, T, .07)); }); });

  const P = C.compila(`layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec4 d; uniform mat4 uVP; uniform vec3 uO; out vec3 vP, vN; out vec4 vD; void main() { vP = p + uO; vN = n; vD = d; gl_Position = uVP * vec4(vP, 1.); }`,
    `${C.LUZ}${C.SOMBRA}${C.FAROL} in vec3 vP, vN; in vec4 vD; uniform vec3 uO; out vec4 sale;
    void main() { vec3 n = normalize(vN), a; float z = vP.z - uO.z, t = vD.w, ao = 1., den = 0.;
      if (t > 8.5) a = vec3(.80, .78, .735) * (.97 + .06 * azar(floor(vP.xy * 1.7)));
      else { den = mod(floor(t + .5), 2.);
        // placas de 2.44 m, contadas desde la corona: una junta soldada delgada, un tono y una abolladura apenas distintos en cada una
        float L = abs(vD.x) / 2.44, w = fwidth(L), i = floor(L), b = L - i, e = .5 - abs(b - .5), j = (1. - smoothstep(0., .007 + w, e)) * clamp(.012 / (.007 + w), 0., 1.); vec2 q = vec2(i + (vD.x < 0. ? 57. : 0.) + 31. * t, floor(t + .5));
        n = normalize(n + (vec3(azar(q + 3.1), azar(q + 7.7), azar(q + 5.3)) - .5) * .05);
        // amarillo claro al sol, ocre de lado, café dorado por dentro
        a = mix(mix(vec3(.84, .62, .185), vec3(.89, .745, .315), sube(.12, .72, dot(n, SOL))), vec3(.83, .575, .115), den) * (.975 + .04 * azar(q)) * (1. - .30 * j);
        // el polvo que escurre bajo cada junta y el que se junta en los pies
        float u = vD.y * 5. + 13. * azar(q), k = floor(u), h = u - k, r = mix(azar(vec2(k, q.x)), azar(vec2(k + 1., q.x)), h * h * (3. - 2. * h)), l = mix(azar(vec2(k, q.x + 9.)), azar(vec2(k + 1., q.x + 9.)), h), v = clamp(1.5 - fwidth(u), 0., 1.);
        a = mix(a, vec3(.50, .435, .31), min(.5, (.20 * mix(.30, smoothstep(.35, 1., r), v) * exp(-b * mix(6., 1.6, l * v)) + .32 * exp(-max(z, 0.) / 1.5) * mix(.7, .4 + .6 * r, v)) * (1. - .4 * den)));
        ao = den > .5 ? .60 + .44 * sube(0., 22., z) : .70 + .30 * sube(0., 10., z); }
      float nl = dot(n, SOL); vec3 c = noche(papel(a, nl, nl > 0. ? solea(vP, n, 1.) : 0., ao));
      // de noche, los reflectores del pasto: de abajo hacia arriba, más por dentro
      if (uN > 0.) { float h = max(z, 0.), luz = (den > .5 ? 1.05 * exp(-h / 13.) + .22 : .86 * exp(-h / 8.) + .10) * (1. - .28 * exp(-h / 9.) * cos(12.566 * vD.y / max(vD.z, 1.))); c += uN * uN * a * (vec3(1., .70, .36) * luz + KF * farol(vP.xy + n.xy * 2., .05) * .25 * exp(-h * .2)); }
      sale = vec4(bruma(c, vP), 1.); }`);
  const PS = C.compila(`layout(location=0) in vec3 p; uniform mat4 uVP; uniform vec3 uO; void main() { gl_Position = uVP * vec4(p + uO, 1.); }`, "void main() {}");
  const va = gl.createVertexArray(); gl.bindVertexArray(va); C.bufer(new Float32Array(V)); C.atr(0, 3, gl.FLOAT, 40, 0); C.atr(1, 3, gl.FLOAT, 40, 12); C.atr(2, 4, gl.FLOAT, 40, 24); C.bufer(new Uint16Array(I), gl.ELEMENT_ARRAY_BUFFER); gl.bindVertexArray(null);
  const pinta = (u) => { gl.uniform3f(u.uO, O[0], O[1], Z); gl.bindVertexArray(va); gl.drawElements(gl.TRIANGLES, I.length, gl.UNSIGNED_SHORT, 0); gl.bindVertexArray(null); }, seVe = (...m) => C.seVe(O[0] - 32, O[1] - 42, O[0] + 36, O[1] + 32, Z - 1, Z + 40, ...m);
  // solo los pies detienen: por debajo se pasa
  C.solidos.push((x0, y0, x1, y1, pon) => { for (const [x, y, a, b, c, s] of pies) { const X = O[0] + x, Y = O[1] + y; if (X > x0 && X <= x1 && Y > y0 && Y <= y1) pon(X, Y, a, b, c, s, 6, 0); } }); C.solidos.olvida?.(O[0] - 40, O[1] - 40, O[0] + 40, O[1] + 40);
  // los dos pastos son de esta pieza: sus árboles son los de las fotos, no los que reparte la ciudad
  C.libres.push([[-3656, -1222], [-3648, -1212], [-3606, -1239], [-3600, -1247], [-3612, -1261], [-3640, -1267], [-3662, -1258], [-3672, -1240]], [[-3615, -1203], [-3601, -1212], [-3586, -1205], [-3584, -1188], [-3597, -1184], [-3613, -1194]]);
  C.siembran.push((A) => A.siembra("milenio", [[-3654.4, -1247.5, null, 8.6, "laurel", 4.2, .4], [-3664.3, -1250.4, null, 6.4, "rosamorada", 2.8, 1.9], [-3594.8, -1198, null, 7.8, "laurel", 3.4, 2.2], [-3591.2, -1190.6, null, 6.9, "laurel", 3, .9], [-3599, -1190.2, null, 6.2, "laurel", 2.6, 3.1]]));
  // los reflectores, dos por pie
  const focos = pies.flatMap(([x, y, a, , c, s]) => [-1, 1].map((k) => [O[0] + x + c * k * (a + .6), O[1] + y + s * k * (a + .6)])); C.luces.push({ c: focos.map(([x, y]) => [x, y, 9, .9]), f: focos.map(([x, y]) => [x, y, Z + .35, .34, 1, .80, .50]) }); C.alumbra();
  return { datos: () => ({ triangulos: I.length / 3, pies: pies.length, Z }), avanza: () => false, sombra: (m) => { if (!seVe(m)) return; pinta(C.usa(PS, m)); },
    pinta: ({ ojo }) => { if (hypot(ojo[0] - O[0], ojo[1] - O[1]) > 16000 || !seVe()) return false; gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); pinta(C.usa(P)); return false; } };
};
