// Lo que enseña el camino dentro de la ciudad: gotas pintadas en el carril y, en la meta, un rehilete con su flor de luz en el piso.
(window.__juegoMisiones ||= {}).guia = (J) => {
  const { C, yo } = J, { gl } = C, quieto = C.quieto.matches, { sin, cos, atan2, hypot, max, min, floor, ceil, PI } = Math;
  const FLOR = `
    float gota(vec2 p, float r1, float r2, float h) { p.x = abs(p.x); float b = (r1 - r2) / h, a = sqrt(1. - b * b), k = dot(p, vec2(-b, a)); if (k < 0.) return length(p) - r1; if (k > a * h) return length(p - vec2(0., h)) - r2; return dot(p, vec2(a, b)) - r1; }
    float flor(vec2 p, float g) { p = abs(vec2(p.x * cos(g) - p.y * sin(g), p.x * sin(g) + p.y * cos(g))); return gota(vec2(p.y - p.x, 1.01 - p.x - p.y) * .70711, .286, .02, .56); }`;
  const buf = (datos, uso) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, datos, uso); return b; }, dato = (P, n, k, paso, de) => { const l = gl.getAttribLocation(P.p, n); if (l < 0) return; gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, k, gl.FLOAT, false, paso, de); };

  // ---- las gotas del carril: una tira de N cortes, cada PASO metros, que se va llenando adelante conforme se avanza ----
  const PASO = 3, N = 60, ANCHO = 1, F = new Float32Array((N + 1) * 10), tiene = new Int32Array(N).fill(-1), piso = new Float32Array(N); let via = null, i0 = 0;
  const PR = C.compila("in vec3 aP; in vec2 aS; uniform mat4 uVP; out vec3 vP; out vec2 vS; void main() { vP = aP; vS = aS; gl_Position = uVP * vec4(aP, 1.); }", `${C.LUZ} ${C.SOMBRA} ${FLOR} in vec3 vP; in vec2 vS; uniform vec4 uQ; out vec4 sale;
    void main() { float D = 9., q = vS.x - uQ.x, w = fwidth(vS.x), y = (fract(vS.x / D) - .5) * D, e = fwidth(vS.y), d = gota(vec2(vS.y, y * .5 + .62), .74, .02, 1.5), a = max(max(fwidth(vS.x) * .5, e) * .7, .012), l = smoothstep(.12, .45, w / D);
      float f = mix(smoothstep(a, -a, d), .62 * max(0., 1. - abs(vS.y) / .76), l), o = mix(smoothstep(-.12 - a, -.12 + a, d), .12, l), hilo = smoothstep(.17 + e, .17 - e, abs(vS.y)) * .55; if (hilo > f) { f = hilo; o = 0.; }
      float ola = uQ.y < 0. ? 0. : pow(.5 + .5 * cos((vS.x - uQ.y) * .14), 12.); vec3 c = mix(vec3(.957, .784, .286), vec3(.114, .247, .62), o * .9); c += ola * vec3(.28, .30, .34) * (1. - o);
      c *= mix(mix(.80, 1., solea(vP, vec3(0., 0., 1.), 1.)), .92, uN); f *= smoothstep(5., 12., q) * smoothstep(165., 120., q) * smoothstep(0., 7., uQ.z - vS.x) * .96; sale = vec4(bruma(c, vP) * f, f); }`);
  const vr = gl.createVertexArray(); gl.bindVertexArray(vr); const br = buf(F, gl.DYNAMIC_DRAW); dato(PR, "aP", 3, 20, 0); dato(PR, "aS", 2, 20, 12); gl.bindVertexArray(null);
  // punto de la ruta a s metros del principio
  const Q = [0, 0, false], en = (s) => { const { p, s: S, puentes } = via, n = S.length; while (i0 > 0 && S[i0] > s) i0--; while (i0 < n - 2 && S[i0 + 1] < s) i0++; const u = min(1, max(0, (s - S[i0]) / (S[i0 + 1] - S[i0] || 1))); Q[0] = p[2 * i0] + (p[2 * i0 + 2] - p[2 * i0]) * u; Q[1] = p[2 * i0 + 1] + (p[2 * i0 + 3] - p[2 * i0 + 1]) * u; Q[2] = puentes.some(([a, b]) => i0 >= a - 1 && i0 <= b); return Q; };
  // cada corte sigue el piso del anterior, y el primero el del coche: así la tira baja con la rampa de un paso cavado
  const corta = (k) => { const h = k % N; if (tiene[h] === k) return false; tiene[h] = k; const s = min(k * PASO, via.largo), [ax, ay] = en(max(0, s - 1.6)), [bx, by] = en(min(via.largo, s + 1.6)), l = hypot(bx - ax, by - ay) || 1, nx = (by - ay) / l * ANCHO, ny = (ax - bx) / l * ANCHO, [x, y, arriba] = en(s), g = (h || N) - 1, c = piso[h] = J.mundo.piso(x, y, arriba ? 1e4 : k && tiene[g] === k - 1 ? piso[g] : J.yo.z), z = (X, Y) => { const v = J.mundo.piso(X, Y, arriba ? 1e4 : c); return (Math.abs(v - c) < .6 ? v : c) + .035; };
    F.set([x - nx, y - ny, z(x - nx, y - ny), s, -ANCHO, x + nx, y + ny, z(x + nx, y + ny), s, ANCHO], h * 10); if (!h) F.copyWithin(N * 10, 0, 10); return true; };
  let ka = 0, kb = -1, andado = 0; const alarga = () => { ka = ceil(max(0, andado + 3) / PASO); kb = min(ka + N - 4, floor(via.largo / PASO) + 1); let a = N, b = -1; for (let k = ka; k <= kb; k++) if (corta(k)) { const h = k % N; a = min(a, h); b = max(b, h ? h : N); if (!h) a = 0; } if (b < 0) return; gl.bindBuffer(gl.ARRAY_BUFFER, br); gl.bufferSubData(gl.ARRAY_BUFFER, a * 40, F, a * 10, (b - a + 1) * 10); };
  const rastro = () => { if (!via || kb <= ka) return; const u = C.usa(PR); gl.uniform4f(u.uQ, andado, quieto ? -1 : reloj * 26 % 5000, via.largo, 0); gl.bindVertexArray(vr); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-2, -4); const h = ka % N, n = kb - ka; if (h + n <= N) gl.drawArrays(gl.TRIANGLE_STRIP, 2 * h, 2 * n + 2); else { gl.drawArrays(gl.TRIANGLE_STRIP, 2 * h, 2 * (N - h) + 2); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 2 * (h + n - N) + 2); } gl.disable(gl.POLYGON_OFFSET_FILL); };

  // ---- la flor de luz, sobre el piso donde hay que pararse; y la misma flor, plana, para que el rehilete se adivine detrás de las casas ----
  const G = 8, R = 5.2, PF = C.compila("in vec3 aP; in vec2 aS; uniform mat4 uVP; out vec3 vP; out vec2 vS; void main() { vP = aP; vS = aS; gl_Position = uVP * vec4(aP, 1.); }", `${C.LUZ} ${FLOR} in vec3 vP; in vec2 vS; uniform vec4 uQ; uniform float uO; out vec4 sale;
    void main() { vec2 p = vS; float r = length(p), d = uQ.w > 0. ? flor(p, uQ.x) : flor(p / .8, uQ.x) * .8, w = max(fwidth(d), .004); if (uQ.w > 0.) { float f = smoothstep(w, -w, d), b = smoothstep(w, -w, r - .19), o = smoothstep(-.045 - w, -.045 + w, d); vec3 c = mix(mix(vec3(.95, .78, .29), vec3(.98, .97, .94), uO), vec3(.114, .247, .62), o); c = mix(c, mix(vec3(.98), vec3(.95, .78, .29), uO), b); f = max(f, b) * uQ.w; sale = vec4(c * f, f); return; }
      float an = smoothstep(.024 + w, .012, abs(r - .93 + .02 * uQ.y)), f = smoothstep(w, -w, d) * (.52 + .16 * uQ.y), h = exp(-max(d, 0.) * 22.) * .22 + .10 * smoothstep(.93, .5, r); f = max(max(f, h), an * .8) * uQ.z; vec3 c = mix(mix(vec3(1., .80, .27), vec3(1., .93, .70), an * .6 + .25 * uQ.y), vec3(.86, .92, 1.), uO); sale = vec4(bruma(c, vP) * f, f * mix(.86, .55, uN)); }`);
  const IL = new Uint16Array(G * G * 6); for (let j = 0, k = 0; j < G; j++) for (let i = 0; i < G; i++) { const a = j * (G + 1) + i, b = a + G + 1; IL.set([a, a + 1, b, b, a + 1, b + 1], k); k += 6; }
  gl.bindVertexArray(null); const bi = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, bi); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, IL, gl.STATIC_DRAW);
  const QD = (G + 1) ** 2;

  // ---- papel picado al entregar ----
  const NP = 110, PP = C.compila(`uniform mat4 uVP; uniform vec4 uO; out vec3 vP, vN; flat out vec3 vC; float h(float n) { return fract(sin(n * 91.7) * 43758.55); }
    void main() { float i = float(gl_InstanceID), t = uO.w, a = h(i) * 6.283, v = 1.6 + 3.2 * h(i + .3), k = 1.6; vec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1) - .5; float s = (1. - exp(-k * t)) / k; vec3 p = uO.xyz + vec3(cos(a) * v * s, sin(a) * v * s, (3.4 + 4.2 * h(i + .7)) * s - 1.05 * max(0., t - .25)); p.xy += .16 * vec2(sin(t * 3.1 + i), cos(t * 2.7 + i * 1.7)) * t;
      float g = t * (4. + 5. * h(i + .1)) + i, b = i * 2.4; vec3 X = vec3(cos(b), sin(b), 0.), Y = vec3(-sin(b) * cos(g), cos(b) * cos(g), sin(g)); vP = p + (X * q.x * .17 + Y * q.y * .12) * smoothstep(3.6, 3., t); vN = cross(X, Y); int c = gl_InstanceID % 5; vC = c == 0 ? vec3(.95, .78, .29) : c == 1 ? vec3(.114, .247, .62) : c == 2 ? vec3(.98, .97, .94) : c == 3 ? vec3(.76, .25, .05) : vec3(.33, .60, .60); gl_Position = uVP * vec4(vP, 1.); }`,
    `${C.LUZ} ${C.SOMBRA} in vec3 vP, vN; flat in vec3 vC; out vec4 sale; void main() { vec3 n = normalize(vN); if (dot(n, uCam - vP) < 0.) n = -n; float nl = max(dot(n, SOL), 0.); vec3 s = noche(papel(vC, nl, nl > 0. ? solea(vP, n, 1.) : 0., 1.)); s = mix(s, vC * .8, uN * .7); sale = vec4(bruma(s, vP), 1.); }`), vp0 = gl.createVertexArray(); let fiesta = null;

  // ---- los rehiletes: uno en la meta, amarillo, y otros blancos donde también se puede ir; cada uno en la orilla, junto a donde hay que pararse ----
  const cosas = window.__juegoMisiones.cosas(C), RADIO = 1.15, ALTO = 2.62, puestos = new Map(); let reloj = 0;
  const libre = (x, y) => { let ok = true; const z = C.altura(x, y); J.mundo.contra(x, y, .75, z + .1, z + 3.4, () => { ok = false; }); return ok; };
  // junto a la puerta, no enfrente
  const tapa = (q, x, y) => q && Math.abs((x - q.x) * q.ny - (y - q.y) * q.nx) < 2.2;
  const planta = (m) => { const dx = m.dx ?? 0, dy = m.dy ?? 1, w = (m.medio ?? 3) + .9, lados = [w, w + 1.2, -w]; let sitio = null; for (const l of m.solo ? [] : lados) { for (const a of [0, 2, -2, 4, -4, 6, -6]) { const o = l - (m.fuera ?? 0), x = m.x + dy * o + dx * a, y = m.y - dx * o + dy * a; if (libre(x, y) && !tapa(m.puerta, x, y)) { sitio = [x, y, C.altura(x, y)]; break; } } if (sitio) break; } sitio ||= [m.x, m.y, C.altura(m.x, m.y)];
    const FL = new Float32Array(QD * 5 + 20); let k = 0; for (let j = 0; j <= G; j++) for (let i = 0; i <= G; i++) { const u = 2 * i / G - 1, v = 2 * j / G - 1, x = m.x + u * R, y = m.y + v * R; FL.set([x, y, C.altura(x, y) + .045, u, v], k); k += 5; }
    const v = gl.createVertexArray(); gl.bindVertexArray(v); const b = buf(FL, gl.DYNAMIC_DRAW); dato(PF, "aP", 3, 20, 0); dato(PF, "aS", 2, 20, 12); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, bi); gl.bindVertexArray(null); C.echa(); return { m, n: m.n, sitio, FL, v, b, giro: 0, brio: 1, aire: puestos.size * 2, otra: false, rumbo: atan2(yo.x - sitio[0], yo.y - sitio[1]) }; };
  const lugares = ({ sitio, rumbo: a, giro }) => { const d = hypot(sitio[0] - J.camara.ojo[0], sitio[1] - J.camara.ojo[1]), e = max(1, d / 60), z = sitio[2] + ALTO * e; return { d, e, palo: cosas.lugar(sitio[0], sitio[1], sitio[2], a), flor: cosas.lugar(sitio[0] + sin(a) * .17 * e, sitio[1] + cos(a) * .17 * e, z, a + PI, RADIO * e, 0, giro), c: [sitio[0], sitio[1], z] }; };
  // lo que los recados dejan suelto en la calle
  let sueltas = []; const pintaSueltas = (lejos, o) => { for (const c of sueltas) if (!(c.abordo && !o) && hypot(c.x - J.camara.ojo[0], c.y - J.camara.ojo[1]) < lejos) cosas.pinta(c.que, c.m || cosas.lugar(c.x, c.y, c.z, c.r, 1, c.lx), o && c.luz ? { luz: c.luz * C.noche } : o); };   // lo que va a bordo no echa sombra aparte: se quedaría atrás
  C.sombrean.push((m) => { if (!J.marcha || !puestos.size && !sueltas.length) return; cosas.empieza(m); pintaSueltas(70); for (const P of puestos.values()) { const L = lugares(P); if (L.d > 60) continue; cosas.pinta("palo", L.palo); cosas.pinta("flor", L.flor); } });

  C.capas.push({ avanza: () => false, pinta: ({ ojo }) => { if (!J.marcha) return false; const n = C.noche, late = quieto ? .5 : .5 + .5 * sin(reloj * 3.2);
    if (sueltas.length) { cosas.empieza(); pintaSueltas(260, { luz: .12 * n }); if (sueltas.some((c) => !c.quieta)) C.echa(); }
    if (puestos.size) { const T = [...puestos.values()].map((P) => [P, lugares(P)]); cosas.empieza(); for (const [P, L] of T) { if (L.e < 1.05) cosas.pinta("palo", L.palo, { luz: .25 * n }); cosas.pinta(P.otra ? "otra" : "flor", L.flor, { luz: L.d > 60 ? max(.35, .85 * n) : .85 * n }); }
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
      rastro();
      const u = C.usa(PF); for (const [P, L] of T) { gl.bindVertexArray(P.v); gl.uniform1f(u.uO, +P.otra); if (L.d < 260) { gl.uniform4f(u.uQ, quieto ? 0 : reloj * .25, late, .95 * (1 - max(0, L.d - 160) / 100), 0); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-3, -6); gl.drawElements(gl.TRIANGLES, IL.length, gl.UNSIGNED_SHORT, 0); gl.disable(gl.POLYGON_OFFSET_FILL); }
        // detrás de una casa: la flor plana, de frente a la cámara
        if (L.d > 14) { const { FL } = P, f = [L.c[0] - ojo[0], L.c[1] - ojo[1], L.c[2] - ojo[2]], l = hypot(f[0], f[1]) || 1, m = hypot(...f) || 1, X = [f[1] / l, -f[0] / l, 0], Y = [-f[0] / l * f[2] / m, -f[1] / l * f[2] / m, l / m], r = RADIO * L.e, k = QD * 5; [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([a, b], i) => { for (let j = 0; j < 3; j++) FL[k + 5 * i + j] = L.c[j] + (X[j] * a + Y[j] * b) * r; FL[k + 5 * i + 3] = a; FL[k + 5 * i + 4] = b; }); gl.bindBuffer(gl.ARRAY_BUFFER, P.b); gl.bufferSubData(gl.ARRAY_BUFFER, k * 4, FL, k, 20); gl.uniform4f(u.uQ, P.giro, 0, 0, .42 * min(1, (L.d - 14) / 20)); gl.depthFunc(gl.GREATER); gl.drawArrays(gl.TRIANGLE_STRIP, QD, 4); gl.depthFunc(gl.LESS); } }
      gl.depthMask(true); gl.disable(gl.BLEND); }
    if (fiesta) { const u = C.usa(PP); gl.uniform4f(u.uO, fiesta.x, fiesta.y, fiesta.z, fiesta.t); gl.bindVertexArray(vp0); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, NP); }
    gl.bindVertexArray(null); return true; } });

  return {
    traza: (r) => { via = r; i0 = 0; tiene.fill(-1); ka = 0; kb = -1; },
    // papel picado desde donde está el rehilete
    celebra: (m) => { const p = puestos.get(m)?.sitio || [m.x, m.y, C.altura(m.x, m.y)]; if (!quieto) fiesta = { x: p[0], y: p[1], z: p[2] + 2.2, t: 0 }; },
    // meta: a dónde se va; otras: a dónde también se puede ir
    cuadro: (dt, meta, s, otras) => { reloj += dt; andado = s; const hay = new Set(otras); if (meta) hay.add(meta); for (const [m, P] of puestos) if (!hay.has(m) || P.n !== m.n) { gl.deleteBuffer(P.b); gl.deleteVertexArray(P.v); puestos.delete(m); C.echa(); } for (const m of hay) if (!puestos.has(m)) puestos.set(m, planta(m)); if (fiesta && (fiesta.t += dt) > 3.6) fiesta = null; if (via) alarga();
      for (const P of puestos.values()) { const { sitio } = P, d = hypot(sitio[0] - yo.x, sitio[1] - yo.y); P.otra = P.m !== meta; if (d > 22) { let g = atan2(yo.x - sitio[0], yo.y - sitio[1]) - P.rumbo; g -= 2 * PI * Math.round(g / 2 / PI); P.rumbo += g * min(1, dt * 2); } P.brio += ((d < 14 ? 7 : 1.1 + .5 * sin(P.aire += dt * .7)) - P.brio) * min(1, dt * 1.6); if (!quieto) P.giro = (P.giro + P.brio * dt) % (2 * PI); } },
    pon: (l) => { sueltas = l; }, sitio: (m) => puestos.get(m)?.sitio };
};
