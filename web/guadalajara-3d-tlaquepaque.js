// Andador Independencia, en el centro de Tlaquepaque: el piso, los paraguas de 2019 y los focos, con sus cables; los árboles, la gente que pasa y qué es sólido. Las fachadas son un monumento (experiments/ciudad-3d/hitos/andador.py).
// La cuenta de `paraguas` está repetida allá, porque la sombra que dan en los muros va horneada: si cambia una, cambia la otra (hitos/andador_prueba.mjs las compara)
window.__paraguas = () => {
  let s = 2019; const r = () => (s = s * 16807 % 2147483647) / 2147483647, L = [], R = 35, C = 6;
  // cuántas veces sale cada color: más de un tercio, rosas
  const bolsa = [0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 3, 3, 3, 4, 4, 5, 5, 6, 6, 7, 8, 8, 9];
  for (let i = 0; i < R; i++) for (let j = 0; j < C; j++) {
    const x = 3809.9 + i * 1.06 + (r() - .5) * .34, u = (j + .5 + (i % 2 ? .22 : -.22) + (r() - .5) * .24) / C, y = -3355.05 - 6.95 * u, v = (-3353.6 - y) / 8.8;
    const z = 7.3 - 1.15 * v - 2 * v * (1 - v) + (r() - .5) * .16; let c = 0; for (let k = 0; k < 6; k++) { c = bolsa[Math.floor(r() * 24)]; if (!L.some((p) => p[7] === c && Math.hypot(p[0] - x, p[1] - y) < 1.75)) break; }
    L.push([x, y, z, .98 + r() * .16, r() * 6.2832, (r() - .5) * .3, (r() - .5) * .3, c, i]);
  }
  return L;
};
(() => {
"use strict";
(window.__vidaMas ||= []).push((V) => { try { return andador(V); } catch (e) { console.warn("andador: " + e.message); return () => ({}); } });
function andador(V) {
  const { C } = V, { gl, cam, altura } = C, X = 3802, Y = -3358, Z = altura(X, Y), TELA = [[.87, .24, .50], [.91, .52, .64], [.97, .82, .36], [.94, .60, .20], [.20, .54, .53], [.62, .79, .85], [.23, .42, .68], [.52, .36, .62], [.44, .66, .36], [.84, .28, .24]];
  const P = window.__paraguas(), F32 = (a) => new Float32Array(a);

  // ---- un paraguas: ocho gajos de tela con la orilla en ondas, varillas y mango; cuelga de la punta, que es su origen ----
  const tela = [], fierro = [], g8 = Math.PI / 8, pt = (k, d, z) => [Math.cos(k * g8) * d, Math.sin(k * g8) * d, z];
  const t3 = (L, a, b, c, p) => { for (const q of [a, b, c]) L.push(q[0], q[1], q[2], p, q[3] ?? 0, q[4] ?? 0); };
  for (let k = 0; k < 16; k += 2) {
    const o = [0, 0, 0, 1, 0], a = [...pt(k, .29, -.072), 1, .58], m = [...pt(k + 1, .268, -.094), 0, .58], b = [...pt(k + 2, .29, -.072), 1, .58], A = [...pt(k, .5, -.262), 1, 1], M = [...pt(k + 1, .435, -.232), 0, 1], B = [...pt(k + 2, .5, -.262), 1, 1];
    t3(tela, o, a, m, 0); t3(tela, [0, 0, 0, 1, 0], m, b, 0); t3(tela, a, A, M, 0); t3(tela, a, M, m, 0); t3(tela, m, M, B, 0); t3(tela, m, B, b, 0);
    // la varilla que abre el gajo, del casquillo a media tela
    const c = pt(k, .012, -.36), d = pt(k, .3, -.085), n = pt(k + 4, .0035, 0), e = (p, s) => [p[0] + n[0] * s, p[1] + n[1] * s, p[2]]; t3(fierro, e(c, 1), e(d, 1), e(d, -1), 1); t3(fierro, e(c, 1), e(d, -1), e(c, -1), 1);
  }
  const curva = (pp, r, p) => { for (let i = 1; i < pp.length; i++) for (let k = 0; k < 4; k++) { const q = (o, j) => [o[0] + Math.cos(j * Math.PI / 2) * o[3], o[1] + Math.sin(j * Math.PI / 2) * o[3] * (o[4] ?? 1), o[2] + Math.cos(j * Math.PI / 2) * o[3] * (o[5] ?? 0)], [a, b] = [pp[i - 1], pp[i]]; t3(fierro, q(a, k), q(b, k), q(b, k + 1), p); t3(fierro, q(a, k), q(b, k + 1), q(a, k + 1), p); } };
  curva([[0, 0, .07, .004], [0, 0, -.62, .006]], 0, 1); curva([[0, 0, -.6, .011], [0, 0, -.74, .012], [.012, 0, -.785, .012, 1, .5], [.045, 0, -.805, .012, 1, 1], [.078, 0, -.785, .012, 1, .5], [.088, 0, -.745, .01]], 0, 2);

  // ---- cables: uno por hilera de paraguas y, entre ellas, los de los focos (hitos/andador.py lleva la misma cuenta de `cable` en su `paraguas`) ----
  const cable = (v) => 7.3 - 1.15 * v - 2 * v * (1 - v), foco = (v) => 6.75 - .75 * v - 3 * v * (1 - v), hilos = [], focos = [];
  const tiende = (x0, x1, f, n = 10) => { for (let k = 0; k < n; k++) { const a = k / n, b = (k + 1) / n; hilos.push(x0 + (x1 - x0) * a, -3353.6 - 8.8 * a, Z + f(a) + .02, x0 + (x1 - x0) * b, -3353.6 - 8.8 * b, Z + f(b) + .02); } };
  for (let i = 0; i < 35; i++) tiende(3809.9 + i * 1.06, 3809.9 + i * 1.06, cable);
  for (let i = 0; i < 9; i++) { const a = 3811 + i * 4.2, b = a + (i % 2 ? -1.1 : 1.1); tiende(a, b, foco); for (let k = 1; k < 12; k++) focos.push([a + (b - a) * k / 12, -3353.6 - 8.8 * k / 12, Z + foco(k / 12) - .09]); }
  // luces que dan en el piso y en la tela: dos por cada hilo de focos
  const LUCES = []; for (let i = 0; i < 9; i++) LUCES.push([3811 + i * 4.2, -3356, Z + 5.6, 1], [3811 + i * 4.2, -3360, Z + 5.4, 1]);

  // ---- programas ----
  const NL = 18, KL = "const vec3 KL = vec3(1., .67, .34);", LAMP = `uniform vec4 uL[${NL}]; float lampara(vec3 p, float a) { float f = 0.; for (int i = 0; i < ${NL}; i++) { vec3 d = (uL[i].xyz - p) / a; float q = 1. + dot(d, d); f += uL[i].w / (q * q); } return f; }`;
  const cuelga = `layout(location=0) in vec4 q; layout(location=1) in vec2 e; layout(location=2) in vec4 a; layout(location=3) in vec4 b; layout(location=4) in vec3 c; uniform mat4 uVP; uniform vec2 uT;
    vec3 cuelga(vec3 p) { float t = uT.y * sin(uT.x * 1.1 + b.w), s = uT.y * sin(uT.x * .83 + b.w * 1.7); p *= a.w; float x = cos(b.x), y = sin(b.x); p.xy = vec2(p.x * x - p.y * y, p.x * y + p.y * x); x = cos(b.y + t); y = sin(b.y + t); p.yz = vec2(p.y * x - p.z * y, p.y * y + p.z * x); x = cos(b.z + s); y = sin(b.z + s); p.xz = vec2(p.x * x + p.z * y, p.z * x - p.x * y); return p; }`;
  const PP = C.compila(`${cuelga} uniform vec3 uCam; uniform float uN; ${LAMP} out vec3 w, r, n; out vec2 k; flat out vec3 col; flat out float pz; out float lz;
    void main() { vec3 p = cuelga(q.xyz); w = a.xyz + p; r = (a.xyz - uCam) + p; n = cuelga(vec3(q.xy, .3)); k = e; col = c; pz = q.w; lz = uN > 0. ? lampara(w, 1.5) : 0.; gl_Position = uVP * vec4(w, 1.); }`,
    `${C.LUZ} ${C.SOMBRA} ${KL} in vec3 w, r, n; in vec2 k; flat in vec3 col; flat in float pz; in float lz; out vec4 sale;
    void main() { vec3 N = normalize(cross(dFdx(r), dFdy(r))), s; if (dot(N, n) < 0.) N = -N; bool dentro = dot(r, N) > 0.; float nl = dot(N, SOL);
      if (pz > .5) { vec3 m = pz < 1.5 ? vec3(.36, .35, .38) : vec3(.20, .15, .14); s = noche(papel(m, abs(nl), .35, 1.)) + uN * KL * m * lz * .8; }
      else { float luz = solea(w, N, 1.), t = sube(.0, .55, nl) * luz, d = (1. - abs(k.x)) * k.y * .207, px = fwidth(d) + 1e-5, h = (1. - k.y) * .5;
        // por dentro, la luz atraviesa la tela y la enciende; donde otro paraguas la tapa, se queda honda
        s = dentro ? pow(col, vec3(1.25)) * mix(vec3(.74, .64, .72), vec3(1.30, 1.17, 1.02), t) : papel(col, nl, luz, 1.);
        s *= 1. - (dentro ? .42 : .16) * (1. - sube(.003, .003 + px * 1.4, d)) * (1. - sube(.008, .03, px)); s *= 1. - .14 * (1. - sube(.010, .010 + px, h)) * (1. - sube(.008, .03, px));
        s = noche(s) + uN * KL * col * lz * (dentro ? 1.15 : .3); }
      sale = vec4(bruma(s, w), 1.); }`);
  const PS = C.compila(`${cuelga} void main() { gl_Position = uVP * vec4(a.xyz + cuelga(q.xyz), 1.) + 0. * vec4(e, c.xy); }`, "void main() {}");
  const PH = C.compila(`layout(location=0) in vec2 q; layout(location=1) in vec3 a; layout(location=2) in vec3 b; uniform mat4 uVP; uniform vec3 uR; out float f; out vec3 w; void main() { w = mix(a, b, q.x); vec4 A = uVP * vec4(a, 1.), B = uVP * vec4(b, 1.), P = q.x < .5 ? A : B; if (A.w < .05 || B.w < .05) { gl_Position = vec4(2., 2., 2., 1.); return; }
      vec2 d = (B.xy / B.w - A.xy / A.w) * uR.xy; float l = length(d), g = .007 * uR.z / P.w; d = l > .01 ? d / l : vec2(1., 0.); f = clamp(g, .28, 1.); P.xy += vec2(-d.y, d.x) * q.y * max(g, 1.) * .5 / uR.xy * 2. * P.w * .5; gl_Position = P; }`,
    `${C.LUZ} in float f; in vec3 w; out vec4 sale; void main() { sale = vec4(bruma(noche(vec3(.24, .22, .25)), w), 1.) * f; }`);
  const PF = C.compila(`layout(location=0) in vec2 q; layout(location=1) in vec3 a; uniform mat4 uVP; uniform vec3 uR; uniform float uH; out vec2 k; out float f; void main() { vec4 p = uVP * vec4(a, 1.); float g = uH * uR.z / p.w, m = max(g, uH > .1 ? 3. : 1.2); f = min(1., g * g / (m * m) * 2.); p.xy += q * m / uR.xy * p.w; gl_Position = p; k = q; }`,
    `uniform float uN, uH; in vec2 k; in float f; out vec4 sale; void main() { float d = length(k); if (d > 1.) discard; if (uH > .1) { float h = (1. - d) * (1. - d); sale = vec4(vec3(1., .67, .34) * h * f * uN * .5, 0.); } else { vec3 c = mix(vec3(.93, .90, .80) * (1. - .25 * d), vec3(1., .90, .66), uN); sale = vec4(c, 1.) * max(f, .3); } }`);

  // el piso: franjas a lo ancho que se repiten cada 5.8 m (abanicos, sillares, adoquín chico), una hilera de losas a cada lado y adoquín hasta los muros.
  // La calle que cruza es de concreto rojizo con pétalos de piedra clara y se recorre 4.4 m entre una cuadra y otra; en las bocas del andador el adoquín va en ruedas alrededor de un registro
  const PV = C.compila(`layout(location=0) in vec3 q; uniform mat4 uVP; uniform vec3 uO; out vec3 w; out vec2 p; void main() { p = q.xy; w = uO + q; gl_Position = uVP * vec4(w, 1.); }`,
    `${C.LUZ} ${C.SOMBRA} ${C.FAROL} ${KL} ${LAMP} uniform sampler2D uTela; in vec3 w; in vec2 p; out vec4 sale; vec2 px;
    // hiladas de piedra de t.x por t.y con junta j: x, cuánto es piedra; y, el número de la piedra. De lejos se funden
    vec2 hilada(vec2 q, vec2 t, float j, float corre, vec2 e) { float f = floor(q.y / t.y); q.x += t.x * corre * (.5 * mod(f, 2.) + .4 * azar(vec2(f, 7.))); vec2 c = vec2(floor(q.x / t.x), f), d = .5 * t - abs(q - (c + .5) * t), m = vec2(sube(j * .5 - e.x * .6, j * .5 + e.x * .6 + .008, d.x), sube(j * .5 - e.y * .6, j * .5 + e.y * .6 + .008, d.y));
      m = mix(m, 1. - j / t, vec2(sube(.25, .8, e.x / t.x), sube(.25, .8, e.y / t.y))); return vec2(m.x * m.y, azar(c + vec2(t.x * 91., 3.))); }
    // piedras en ruedas de t.y, de t.x cada una
    vec2 rueda(vec2 q, vec2 t, float j, float e) { float r = length(q), n = floor(r / t.y), m = max(5., floor(6.2832 * (n + .5) * t.y / t.x)); return hilada(vec2(atan(q.y, q.x) / 6.2832 * m * t.x, r), t, j, 0., vec2(e)); }
    float muro(vec2 d) { return length(max(d, 0.)); }
    void main() { px = fwidth(p); float e = max(px.x, px.y), cy = p.y - sube(-46., -80., p.x), ay = abs(cy), u = p.x - mix(-2.4, 2., sube(4.6, -4.6, p.y)), au = abs(u); vec2 h, g = vec2(mod(p.x + .35, 5.8), cy); vec3 A = vec3(.665, .545, .485), B = vec3(.585, .535, .535), D = vec3(.725, .645, .55), a;
      bool cruza = p.x > -6.2 && p.x < 6.6, brazo = cruza && (p.y > 4.6 || p.y < -5.4);
      if (p.x > 49. || p.x < -104.4) { h = hilada(p.yx, vec2(.9, .6), .02, 0., px.yx); a = vec3(.70, .66, .62); }
      else if (p.y > 24. || p.y < -30.4) { h = hilada(p, vec2(.9, .6), .02, 0., px); a = vec3(.70, .66, .62); }
      else if (cruza && au < 2.4) { float k = mod(p.y + .7, 5.4) - 2.7, r = length(vec2(u, k)), z = .7854, t = mod(atan(k, u), z) - .5 * z, c = max(.54 * sube(.3, 1.5, r) * sqrt(max(0., 1. - pow(max(0., r - 1.5) / .7, 2.))) - r * abs(sin(t)), max(.26 - r, .68 - length(vec2(au - 1.42, abs(k) - 2.7)))), l = min(min(abs(c), abs(abs(k) - 2.7) + step(-.05, c)), min(abs(au - 2.27), abs(r - 2.3) + step(-.02, c)));
        a = mix(vec3(.640, .455, .425), vec3(.690, .610, .565), sube(-e, e, c)); h = vec2(1. - .36 * (1. - sube(.006, .012 + e, l)) * (1. - sube(.02, .16, e)), .5); }
      else if (brazo) { if (au < 2.56) { h = hilada(vec2(p.y, au - 2.4), vec2(.9, .16), .016, 0., px.yx); a = vec3(.725, .69, .65); } else { h = hilada(p, vec2(.48, .48), .016, 0., px); a = vec3(.690, .625, .565); } }
      else if (abs(p.x) < 9.2) { vec2 q = p - (u > 0. ? vec2(5.75, .6) : vec2(-6.2, -.5)); float r = length(q); if (r < .36) { a = mix(vec3(.40, .37, .37), vec3(.30, .28, .29), sube(.02 + e, .02, abs(r - .25)) + sube(.012 + e, .0, abs(r - .12))); h = vec2(1., .5); } else { h = rueda(q, vec2(.21, .17), .022, e); a = mix(B, D, r < .72 ? .75 : .22 + .22 * step(mod(floor(r / .17), 8.), .5)); } }
      else if (ay > 3.45) { h = hilada(p, vec2(.15, .13), .018, 1., px); a = mix(B, D, .35); }
      else if (ay > 2.95) { h = hilada(vec2(p.x, cy), vec2(.62, .5), .022, 0., px); a = vec3(.655, .625, .60); }
      else if (g.x < 1.7) { vec2 q = vec2(g.x - .85, mod(cy + 1.1, 2.2) - 1.1); float r = length(q), n = floor(r / .165); if (r < .82) { h = n < .5 ? vec2(sube(0., .02 + e, .15 - r), .5) : rueda(q, vec2(.2, .165), .02, e); a = mod(n, 2.) < .5 ? A : B; h.x *= sube(0., .012 + e, abs(r - .82)); } else { h = hilada(vec2(p.y, g.x), vec2(.42, .283), .02, 1., px.yx); a = D; } }
      else if (g.x < 2.72) { h = hilada(vec2(p.y, g.x - 1.7), vec2(.46, .34), .02, 1., px.yx); a = A; }
      else if (g.x < 4.36) { h = hilada(vec2(p.y, g.x - 2.72), vec2(.126, .126), .017, .0, px.yx); a = B; }
      else { h = hilada(vec2(p.y, g.x - 4.36), vec2(.46, .36), .02, 1., px.yx); a = mix(A, D, .3); }
      a *= 1. + (h.y - .5) * .20 * (1. - sube(.05, .22, e)); a = mix(a, vec3(.80, .755, .685), (1. - h.x) * .85); a *= .97 + .06 * grano(w.xy * .35);
      // la sombra de los muros en la orilla, la del sol y el color que deja pasar la tela
      float ao = mix(.35, 1., sube(-.1, 1.5, min(min(muro(vec2(p.x + 6., 4.42 - cy)), muro(vec2(1.2 - p.x, 4.42 - cy))), min(muro(vec2(p.x + 2., cy + 4.42)), muro(vec2(6. - p.x, cy + 4.42)))))), luz = solea(w, vec3(0., 0., 1.), 1.); vec3 s = papel(a, SOL.z, luz, ao); vec2 c = (w.xy + SOL.xy / SOL.z * 6. - vec2(3809.37, -3355.05)) / vec2(37.1, -6.95); float d = sube(-.02, .02, c.x) * sube(1.02, .98, c.x) * sube(-.05, .05, c.y) * sube(1.05, .95, c.y);
      vec3 t = textureLod(uTela, c, 0.).rgb; s = mix(s, s * mix(vec3(1.), t * 1.55, .62), d * (1. - luz)); s = noche(s); if (uN > 0.) s += uN * a * (KF * farol(w.xy, .05) * .55 + KL * lampara(w, 2.6) * 2.4) * mix(.6, 1., ao); sale = vec4(bruma(s, w), 1.); }`);

  // ---- a la tarjeta: se arma al acercarse y se suelta al irse ----
  let G = null; const LEJOS = 1100, atr = (i, n, paso, de, div) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, paso, de); if (div) gl.vertexAttribDivisor(i, 1); };
  const arma = () => { const B = [], V = [], buf = (d) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, F32(d), gl.STATIC_DRAW); B.push(b); return b; }, vao = (f) => { const v = gl.createVertexArray(); gl.bindVertexArray(v); f(); gl.bindVertexArray(null); V.push(v); return v; };
    const inst = buf(P.flatMap(([x, y, z, t, ...g]) => [x, y, Z + z, t, g[0], g[1], g[2], x * 3.1 + y, ...TELA[g[3]]])), de = (geo) => vao(() => { buf(geo); atr(0, 4, 24, 0); atr(1, 2, 24, 16); gl.bindBuffer(gl.ARRAY_BUFFER, inst); atr(2, 4, 44, 0, 1); atr(3, 4, 44, 16, 1); atr(4, 3, 44, 32, 1); });
    const T = gl.createTexture(); { const h = 35, d = new Uint8Array(h * 6 * 4); P.forEach((p, i) => d.set([...TELA[p[7]].map((v) => v * 255), 255], (i % 6 * h + p[8]) * 4)); gl.activeTexture(gl.TEXTURE12); gl.bindTexture(gl.TEXTURE_2D, T); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, h, 6, 0, gl.RGBA, gl.UNSIGNED_BYTE, d); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.activeTexture(gl.TEXTURE0); }
    // hacia el poniente, hasta la otra calle; en cuadros, para seguir el terreno
    const piso = [[-105, -3.3, -45, 5.3], [-45, -4.6, -6.2, 4.6], [-6.2, -5.4, 6.6, 4.6], [-6.2, 4.6, 1.4, 24.6], [-2.2, -31, 6.4, -5.4], [6.6, -5.4, 49.6, 4.6]].flatMap(([a, b, c, d]) => { const n = Math.ceil((c - a) / 8), m = Math.ceil((d - b) / 8), r = [], v = (i, j) => { const x = a + (c - a) * i / n, y = b + (d - b) * j / m; return [x, y, altura(X + x, Y + y) - Z]; }; for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) r.push(v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j), v(i + 1, j + 1), v(i, j + 1)); return r.flat(); });
    return { B, V, T, tela: de(tela), fierro: de(fierro), piso: vao(() => { buf(piso); atr(0, 3, 0, 0); }), np: piso.length / 3, hilos: vao(() => { buf([0, -1, 1, -1, 0, 1, 1, 1]); atr(0, 2, 0, 0); buf(hilos); atr(1, 3, 24, 0, 1); atr(2, 3, 24, 12, 1); }), nh: hilos.length / 6, focos: vao(() => { buf([-1, -1, 1, -1, -1, 1, 1, 1]); atr(0, 2, 0, 0); buf(focos.flat()); atr(1, 3, 0, 0, 1); }), nf: focos.length }; };
  const suelta = () => { G.B.forEach((b) => gl.deleteBuffer(b)); G.V.forEach((v) => gl.deleteVertexArray(v)); gl.deleteTexture(G.T); G = null; };

  const aqui = (m) => C.seVe(X - 105, Y - 31, X + 50, Y + 25, Z - 6, Z + 9, m), L4 = F32(LUCES.flat()); let dist = 1e9, bien = false;
  const capa = {
    avanza: () => {
      // el piso va antes que la gente: esta capa se pone hasta delante cuando vida ya está en la lista
      if (!bien && C.capas.length > 1 && C.capas.includes(capa)) { bien = C.capas[0] === capa; if (!bien) queueMicrotask(() => { C.capas.splice(C.capas.indexOf(capa), 1); C.capas.unshift(capa); }); }
      return false; },
    pinta: ({ vp, ojo, noche }) => {
      dist = Math.hypot(ojo[0] - X, ojo[1] - Y, ojo[2] - Z); if (dist > LEJOS) { if (G && dist > LEJOS * 1.6) { suelta(); C.echa(); } return false; } if (!G) { G = arma(); C.echa(); } if (!aqui()) return false;
      const cerca = Math.max(0, Math.hypot(Math.max(0, Math.abs(ojo[0] - X - 25) - 22), Math.max(0, Math.abs(ojo[1] - Y) - 5), Math.max(0, ojo[2] - Z - 7))), mueve = V.anda() && cerca < 60 ? .045 : 0, alto = C.lienzo.height, m = [C.lienzo.width / 2, alto / 2, vp && alto / 2 * Math.hypot(vp[1], vp[5], vp[9])];
      gl.disable(gl.CULL_FACE); let u = C.usa(PV); gl.uniform3f(u.uO, X, Y, Z + .035); gl.uniform4fv(u["uL[0]"], L4); gl.uniform1i(u.uTela, 12); gl.activeTexture(gl.TEXTURE12); gl.bindTexture(gl.TEXTURE_2D, G.T); gl.activeTexture(gl.TEXTURE0); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-1, -3); gl.bindVertexArray(G.piso); gl.drawArrays(gl.TRIANGLES, 0, G.np); gl.disable(gl.POLYGON_OFFSET_FILL);
      gl.disable(gl.BLEND); gl.depthMask(true);   // la página pinta los suelos sin guardar su hondura
      u = C.usa(PP); gl.uniform2f(u.uT, V.reloj(), mueve); if (u["uL[0]"]) gl.uniform4fv(u["uL[0]"], L4); gl.bindVertexArray(G.tela); gl.drawArraysInstanced(gl.TRIANGLES, 0, tela.length / 6, P.length); if (cerca < 70) { gl.bindVertexArray(G.fierro); gl.drawArraysInstanced(gl.TRIANGLES, 0, fierro.length / 6, P.length); }
      if (cerca < 260) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); u = C.usa(PH); gl.uniform3f(u.uR, ...m); gl.bindVertexArray(G.hilos); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, G.nh);
        u = C.usa(PF); gl.uniform3f(u.uR, ...m); gl.bindVertexArray(G.focos); if (noche > .02) { gl.uniform1f(u.uH, .5); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, G.nf); } gl.uniform1f(u.uH, .032); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, G.nf); gl.disable(gl.BLEND); gl.depthMask(true); }
      gl.bindVertexArray(null); return false; } };
  C.sombrean.push((m) => { if (!G || !aqui(m)) return; const u = C.usa(PS, m); gl.uniform2f(u.uT, 0, 0); gl.bindVertexArray(G.tela); gl.drawArraysInstanced(gl.TRIANGLES, 0, tela.length / 6, P.length); gl.bindVertexArray(null); });
  C.capas.push(capa); C.echa();

  // ---- los árboles que salen del piso, la gente que va y viene, y lo que detiene a un coche ----
  // el laurel encalado de la casa blanca y el de la casa del reloj, el grande del poniente y los dos naranjos; van sobre el adoquín, que tapa el suelo
  const S = Z + .045; C.siembran.push((q) => q.siembra("tlaquepaque", [[3824.8, -3361, S, 5.9, "laurel", 2.5, 2.4], [3839, -3361.7, S, 4.7, "laurel", 1.7, .9], [3756.7, -3360.8, S, 6.2, "laurel", 2.3, 1.3], [3784.5, -3354.7, S, 3.3, "naranjo", 1.1, .2], [3782.6, -3361.35, S, 3.2, "naranjo", 1.0, 1.1], [3817.2, -3380.9, S, 8.3, "laurel", 2.3, 2.9], [3773.6, -3374.9, S, 7.6, "laurel", 2.7, .4], [3833.8, -3354.38, S, 3.5, "bugambilia", 1.15, .4], [3835.38, -3354.34, S, 2.7, "bugambilia", .9, 2.6]]));
  // de noche, la luz de los focos en el piso, en la gente y en las plantas: un charco por hilo de focos, el del crucero y los de la otra cuadra
  (C.luces ||= []).push({ c: [...Array.from({ length: 9 }, (_, i) => [3811 + i * 4.2, -3358, 6, .55]), [3801, -3358, 7.5, .6], ...[3790, 3781, 3772, 3763].map((x) => [x, -3357.5, 6, .5])] }); C.alumbra?.();
  // las hojas de las macetas, los ficus y las enredaderas: x, y, z, alto y radio en cm desde (X, Y, Z), y el giro. Las imprime experiments/ciudad-3d/hitos/matas.py; el modelo sólo lleva su sombra de adentro
  const MATAS = "320,380,438,59,30,0.0 500,380,438,59,30,1.7 850,380,438,39,26,3.4 2040,380,438,39,26,5.1 2310,380,438,59,30,0.5 321,348,395,156,54,2.2 399,348,395,156,54,3.2 460,342,355,146,48,3.9 90,740,461,31,21,5.6 311,470,862,98,44,1.0 507,470,872,77,44,2.7 685,470,870,81,44,4.4 946,470,877,68,44,6.1 1135,470,858,105,44,1.6 1420,470,873,75,44,3.3 1623,470,859,104,44,5.0 1895,470,861,99,44,0.4 2069,470,868,86,44,2.1 2323,470,877,69,44,3.8 2536,470,873,77,44,5.5 2793,470,877,69,44,0.9 2998,470,861,100,44,2.6 3178,470,860,101,44,4.3 3467,470,878,67,44,6.0 3676,470,878,66,44,1.4 3880,470,869,83,44,3.1 257,428,790,98,33,4.8 303,428,790,98,33,5.8 932,428,790,98,33,0.2 978,428,790,98,33,1.2 1157,428,790,98,33,1.9 1203,428,790,98,33,2.9 2057,428,790,98,33,3.6 2103,428,790,98,33,4.6 2957,428,790,98,33,5.3 3003,428,790,98,33,0.1 3632,428,790,98,33,0.8 3678,428,790,98,33,1.8 -4430,378,437,33,22,2.5 -3810,378,437,33,22,4.2 -3210,378,437,33,22,5.9 330,368,128,125,72,1.3 330,368,177,84,60,3.3 690,368,142,139,80,3.0 690,368,197,94,67,5.0 1575,368,135,132,76,4.7 1575,368,187,89,64,0.4 2250,368,128,125,72,0.1 2250,368,177,84,60,2.1 2990,368,142,139,80,1.8 2990,368,197,94,67,3.8 3890,368,135,132,76,3.5 3890,368,187,89,64,5.5 835,430,20,64,33,5.2 1695,405,26,39,26,0.6 2530,440,22,39,26,2.3 3475,470,21,70,36,4.0 3745,480,26,70,36,5.7 1451,384,88,20,16,1.1 3085,380,24,64,33,2.8 100,1080,50,82,45,4.5 4100,465,135,132,76,6.2 4100,465,187,89,64,2.0 4730,810,128,125,72,1.7 4730,810,177,84,60,3.7 4695,1230,54,87,48,3.4 -2735,405,23,76,39,5.1 -3020,410,29,76,39,0.5 -2010,340,7,25,15,2.2 -1945,378,7,25,15,3.9 -1950,335,7,25,15,5.6 -4145,398,50,82,45,1.0 -3475,398,50,82,45,2.7 -3190,398,50,82,45,4.4 3755,-470,614,33,22,6.1 3245,-470,611,33,22,1.5 3670,-485,580,29,20,3.2 3615,-460,580,44,22,4.9 5791,-503,408,47,23,0.3 5757,-503,408,47,23,1.3 5723,-503,408,47,23,2.3 5689,-503,408,47,23,3.3 5231,-503,408,47,23,2.0 5197,-503,408,47,23,3.0 5163,-503,408,47,23,4.0 5129,-503,408,47,23,5.0 -2625,-358,458,82,34,3.7 -2675,-358,458,82,34,4.7 -2725,-358,458,82,34,5.7 -2775,-358,458,82,34,0.5 -2825,-358,458,82,34,1.5 -2875,-358,458,82,34,2.5 -2925,-358,458,82,34,3.5 -2975,-358,458,82,34,4.5 -3025,-358,458,82,34,5.5 -3075,-358,458,82,34,0.2 -3125,-358,458,82,34,1.2 -3175,-358,458,82,34,2.2 -2535,-405,470,67,34,5.4 -2535,-405,517,67,34,0.2 -2535,-405,564,67,34,1.2 -2535,-405,612,67,34,2.2 -2535,-405,659,67,34,3.2 -2535,-405,706,67,34,4.2 -2534,-388,515,39,16,0.9 -2550,-388,515,39,16,1.9 -2514,-388,570,39,16,2.6 -2530,-388,570,39,16,3.6 -2534,-388,625,39,16,4.3 -2550,-388,625,39,16,5.3 670,-398,57,93,51,6.0 1500,-404,28,51,34,1.4 1020,-404,28,51,34,3.1 3775,-470,26,70,36,4.8 3545,-470,26,47,31,0.2 4350,-400,54,87,48,1.9 4690,-400,54,87,48,3.6 5330,-380,142,139,80,5.3 5330,-380,197,94,67,1.0 -620,-405,31,47,31,0.7 -2145,-400,28,51,34,2.4 -3540,-390,57,93,51,4.1 -2600,-395,57,93,51,5.8".split(" ").map((t) => t.split(",").map(Number));
  C.siembran.push((q) => q.siembra("tlaquepaque-matas", MATAS.map(([x, y, z, h, r, g]) => [X + x / 100, Y + y / 100, Z + z / 100, h / 100, "arbusto", r / 100, g])));
  const eje = V.traza([3698, -3356.8, 3757, -3357.4, 3795, -3358, 3842, -3358.5]); V.paseosMas.push(() => [{ k: "andador", r: eje, an: 2.1, por: 330 }]);
  // las casas, por acera: centro, medio largo, medio ancho y alto. Lo de pie: x, y, medio largo, medio ancho y giro desde (3802, -3358), alto y qué es, en centímetros y grados (la lista sale de hitos/andador.py)
  const MUROS = [[3760.4, -3417.7, 3.4, 27.7, 4.9], [3825.75, -3346.5, 22.55, 7.1, 8.8], [3776.5, -3343.35, 19.5, 10.25, 5], [3834.6, -3374.7, 26.6, 12.3, 6], [3778.5, -3376.15, 21.5, 13.75, 5.5]];
  const DE_PIE = "-538,605,42,42,90,125,3 330,368,72,31,0,60,0 690,368,72,31,0,60,0 1575,368,72,31,0,60,0 2250,368,72,31,0,60,0 2990,368,72,31,0,60,0 3890,368,72,31,0,60,0 150,420,22,22,0,40,3 550,442,24,24,0,42,3 835,430,22,22,0,36,3 1270,430,24,24,0,44,3 1235,390,17,17,0,28,3 1695,405,20,20,0,34,3 1845,440,23,23,0,42,3 2155,430,22,22,0,40,3 2530,440,20,20,0,36,3 2855,442,23,23,0,42,3 3475,470,24,24,0,50,3 3745,480,24,24,0,50,3 1395,378,80,16,6,100,0 1030,340,22,22,0,200,3 935,365,30,22,0,120,0 1995,365,34,28,14,120,0 2650,385,75,22,0,160,0 2800,345,50,22,20,150,0 3422,380,20,20,0,42,3 3085,380,22,22,0,34,3 3895,491,75,22,0,85,0 4500,385,85,33,0,80,0 4775,570,85,33,90,80,0 4775,1050,85,33,92,80,0 4775,1400,85,33,88,80,0 4100,465,60,31,0,60,0 4730,810,60,31,90,60,0 4695,1230,32,32,0,66,3 -1455,342,85,33,5,80,0 -1110,342,85,33,174,80,0 -795,342,85,33,3,80,0 -645,385,40,40,0,200,3 -2342,368,40,40,0,200,3 -2735,405,26,26,0,50,3 -3020,410,26,26,0,50,3 -4145,398,30,30,0,72,3 -3810,398,30,30,0,72,3 -3475,398,30,30,0,72,3 -3190,398,30,30,0,72,3 -4200,340,34,28,160,120,0 -3600,335,65,22,0,160,0 -4420,411,60,22,0,85,0 2940,-345,20,20,0,410,3 2845,-407,80,22,0,85,0 1100,-345,20,20,0,410,3 1965,-398,34,34,0,78,3 1630,-398,34,34,0,78,3 670,-398,34,34,0,78,3 1500,-404,26,26,0,46,3 1160,-404,26,26,0,46,3 1020,-404,26,26,0,46,3 1320,-407,75,22,0,85,0 4060,-325,45,45,0,160,3 3130,-450,22,22,0,90,3 3075,-450,22,22,0,90,3 3965,-470,24,24,0,44,3 3775,-470,24,24,0,44,3 3545,-470,24,24,0,44,3 4350,-400,32,32,0,70,3 4690,-400,32,32,0,70,3 5160,-400,32,32,0,70,3 5500,-400,32,32,0,70,3 4940,-345,85,33,176,80,0 5720,-345,85,33,6,80,0 5330,-380,60,31,0,60,0 -800,-400,22,22,0,90,3 -955,-345,20,20,0,410,3 -1075,-407,70,22,0,85,0 -320,-395,28,28,0,50,3 -620,-405,24,24,0,40,3 -1300,-365,55,22,0,160,0 -2145,-400,26,26,0,46,3 -2435,-400,24,24,0,44,3 -3910,-378,320,30,0,90,0 -3235,-390,34,34,0,74,3 -3540,-390,34,34,0,74,3 -2600,-395,34,34,0,74,3 -3140,-340,34,28,12,120,0 -4360,-385,36,36,0,80,3 660,-262,34,34,0,300,3 660,262,34,34,0,300,3 3340,-430,35,35,0,230,0 -1940,-335,55,55,0,50,3 -1855,395,17,17,0,195,3 -1980,360,55,45,0,50,0".split(" ").map((t) => t.split(",").map(Number));
  // donde nadie más levanta bardas ni estaciona coches: las casas con sus patios, y la calle al poniente
  (C.libres ||= []).push([[3756, -3412], [3852, -3412], [3852, -3331], [3756, -3331]], [[3698, -3363.5], [3756, -3363.5], [3756, -3352], [3698, -3352]]);
  C.solidos.push((x0, y0, x1, y1, pon) => { for (const [x, y, l, a, h] of MUROS) if (x + l > x0 && x - l < x1 && y + a > y0 && y - a < y1) pon(x, y, l, a, 1, 0, h, 0);
    for (const [a, b, l, n, g, h, k] of DE_PIE) { const x = X + a / 100, y = Y + b / 100, t = g * Math.PI / 180; if (x > x0 && x < x1 && y > y0 && y < y1) pon(x, y, l / 100, n / 100, Math.cos(t), Math.sin(t), h / 100, k); } });
  return () => ({ paraguas: P.length });
}
})();
