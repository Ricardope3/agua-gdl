// El piso de cerca de las plazas y paseos donde se ponen los puestos: losa, concreto y adoquín con sus juntas, el sol, la sombra y la luz de los faroles.
// Cada piso: { t: material, eje: hacia dónde corren las juntas, de: dónde empieza una, p: orilla, z: alto sobre el suelo, hueco: [x, y, radio] sin piso }
(window.__pisos = window.__pisos || []).push(
  // Plaza Guadalajara y la orilla del Paseo Alcalde: losa gris de 70 cm, una franja de concreto y el concreto crema del paseo
  { t: 1, eje: 1.621, de: [117.8, 733.2], z: .05, hueco: [97.4, 785.8, 12.9], p: [[56, 729], [118, 731.6], [114.8, 808.4], [54, 806]] },
  { t: 2, eje: 1.621, de: [117.8, 733.2], z: .056, p: [[118, 721], [121.4, 721], [117.8, 812], [114.6, 812]] },
  { t: 3, eje: 1.621, de: [121.2, 733.2], z: .062, p: [[121.4, 721], [132, 721], [126, 814], [117.8, 812]] });

(window.__vidaMas = window.__vidaMas || []).push((V) => {
  const { C, chico, fijo } = V, gl = C.gl, VER = chico ? 260 : 460, PISOS = window.__pisos, LADO = 6;
  const PI = C.compila(`layout(location=0) in vec3 p; layout(location=1) in vec3 u; layout(location=2) in vec3 h; uniform mat4 uVP; uniform vec3 uOjo; out vec3 vR; out vec2 vU; flat out float vT; flat out vec3 vH; void main() { vR = p - uOjo; vU = u.xy; vT = u.z; vH = h; gl_Position = uVP * vec4(p, 1.); }`, `${C.LUZ} ${C.SOMBRA} ${C.FAROL} in vec3 vR; in vec2 vU; flat in float vT; flat in vec3 vH; uniform float uVer; out vec4 sale;
    float junta(vec2 u, vec2 l, float w, float px) { vec2 d = (.5 - abs(fract(u / l) - .5)) * l; return clamp((w - min(d.x, d.y)) / px + .5, 0., 1.) * min(1., 2. * w / px); }
    void main() { vec3 w = vR + uCam, a; int t = int(vT + .5); float px = max(length(fwidth(vU)) * .7, 1e-4), al = 1. - smoothstep(uVer * .72, uVer, length(vR));
      if (vH.z > 0.) al *= clamp((distance(w.xy, vH.xy) - vH.z) / px + .5, 0., 1.);
      if (al <= 0.) discard;
      if (t == 1) { vec2 c = floor(vU / .7); float k = azar(c); a = vec3(.790, .795, .800) * (.975 + .05 * k * sube(.9, .2, px)); a = mix(a, a * .945, step(.95, azar(c + 31.))); if (vU.y > 0. && vU.y < .7) a = vec3(.875, .870, .860); a = mix(a, vec3(.47, .47, .48), junta(vU, vec2(.7), .008, px) * .8); }
      else if (t == 2) { vec2 l = vec2(2.8, 3.4), c = floor(vU / l); a = vec3(.700, .692, .680) * (.98 + .04 * azar(c)); a = mix(a, vec3(.47, .44, .42), junta(vU, l, .012, px) * .8); }
      else if (t == 4) { vec2 l = vec2(1.9, 1.45), c = floor(vU / l); float k = azar(c); a = mix(vec3(.690, .680, .665), vec3(.700, .665, .650), step(.6, azar(c + 11.))) * (.95 + .07 * k); a = mix(a, vec3(.27, .28, .30), junta(vU, l, .012, px) * .85); }
      else { vec2 l = vec2(3.6, 4.2), c = floor(vU / l), f = vU - (c + .5) * l; a = vec3(.820, .785, .725) * (.98 + .04 * azar(c)); a = mix(a, vec3(.58, .52, .46), junta(vU, l, .012, px) * .8);
        if (azar(c + 7.) > .86) { vec2 q = abs(f - (vec2(azar(c + 3.), azar(c + 5.)) - .5) * 1.6); float m = max(q.x, q.y); a = mix(a, vec3(.66, .63, .60), clamp((.34 - m) / px + .5, 0., 1.)); a = mix(a, vec3(.45, .42, .40), clamp((.012 - abs(m - .34)) / px + .5, 0., 1.) * min(1., .024 / px)); } }
      float nl = max(SOL.z, 0.); vec3 n = vec3(0., 0., 1.), s = noche(papel(a, nl, solea(w, n, 1.), 1.)); if (uN > 0.) s = mix(s, a * vec3(1., .82, .56), uN * min(1., farol(w.xy, .05)) * .78); sale = vec4(bruma(s, w), al); }`);
  // la orilla se parte en cuadros de 6 m para que el piso siga al terreno
  const corta = (P, i, v, s) => { const R = []; for (let k = 0; k < P.length; k++) { const a = P[k], b = P[(k + 1) % P.length], da = (a[i] - v) * s, db = (b[i] - v) * s; if (da >= 0) R.push(a); if (da >= 0 !== db >= 0) { const t = da / (da - db); R.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); } } return R; };
  const arma = (q) => { const c = Math.cos(q.eje), s = Math.sin(q.eje), v = [], h = q.hueco || [0, 0, 0]; let P = q.p.map(([x, y]) => { x -= q.de[0]; y -= q.de[1]; return [x * c + y * s, y * c - x * s]; }); const X = P.map((p) => p[0]), Y = P.map((p) => p[1]);
    for (let i = Math.floor(Math.min(...X) / LADO); i * LADO < Math.max(...X); i++) for (let j = Math.floor(Math.min(...Y) / LADO); j * LADO < Math.max(...Y); j++) { let K = corta(corta(corta(corta(P, 0, i * LADO, 1), 0, (i + 1) * LADO, -1), 1, j * LADO, 1), 1, (j + 1) * LADO, -1); if (K.length < 3) continue;
      K = K.map(([a, b]) => { const x = q.de[0] + a * c - b * s, y = q.de[1] + a * s + b * c; return [x, y, C.altura(x, y) + q.z, a, b, q.t, ...h]; }); for (let k = 2; k < K.length; k++) v.push(...K[0], ...K[k - 1], ...K[k]); }
    q.n = v.length / 9; q.va = gl.createVertexArray(); gl.bindVertexArray(q.va); q.b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, q.b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW); [0, 1, 2].forEach((i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, gl.FLOAT, false, 36, 12 * i); }); gl.bindVertexArray(null); };
  const suelta = (q) => { gl.deleteVertexArray(q.va); gl.deleteBuffer(q.b); q.va = null; };
  for (const q of PISOS) { const X = q.p.map((p) => p[0]), Y = q.p.map((p) => p[1]); q.k = [Math.min(...X), Math.min(...Y), Math.max(...X), Math.max(...Y)]; }
  // qué tan alto queda el piso en un punto; 0 si ahí no hay
  const dentro = (P, x, y) => { let si = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if (P[i][1] > y !== P[j][1] > y && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) si = !si; return si; };
  C.pisos = { alto: (x, y) => PISOS.reduce((m, q) => x > q.k[0] && y > q.k[1] && x < q.k[2] && y < q.k[3] && dentro(q.p, x, y) && !(q.hueco && Math.hypot(x - q.hueco[0], y - q.hueco[1]) < q.hueco[2]) ? Math.max(m, q.z) : m, 0) };
  fijo.push((ojo) => { let puesto = false; for (const q of PISOS) { const [x0, y0, x1, y1] = q.k, z = C.altura((x0 + x1) / 2, (y0 + y1) / 2), d = Math.hypot(Math.max(x0 - ojo[0], 0, ojo[0] - x1), Math.max(y0 - ojo[1], 0, ojo[1] - y1), ojo[2] - z); if (d > VER) { if (q.va && d > VER * 1.5) suelta(q); continue; } if (!C.seVe(x0, y0, x1, y1, z - 6, z + 6)) continue; if (!q.va) arma(q);
      if (!puesto) { puesto = true; const u = C.usa(PI); gl.uniform3fv(u.uOjo, ojo); gl.uniform1f(u.uVer, VER); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); } gl.bindVertexArray(q.va); gl.drawArrays(gl.TRIANGLES, 0, q.n); }
    if (puesto) { gl.disable(gl.BLEND); gl.bindVertexArray(null); } return []; });

  // ---- de noche, las luces que trae cada pieza (C.luces): el foco de un carrito, los faroles de una plaza ----
  // sus charcos se suman a la imagen de la luz de los faroles (C.FAROL), y así prenden el piso, a la gente y los árboles; los focos se pintan encima, con su resplandor
  const lista = (n, k) => { const va = gl.createVertexArray(), b = gl.createBuffer(); gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER, b); let o = 0; n.forEach((c, i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, c, gl.FLOAT, false, k * 4, o * 4); gl.vertexAttribDivisor(i, 1); o += c; }); gl.bindVertexArray(null);
    return { n: 0, pon(v) { this.n = v.length; gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v.flat()), gl.DYNAMIC_DRAW); }, pinta() { gl.bindVertexArray(va); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, this.n); gl.bindVertexArray(null); } }; };
  const charcos = lista([4], 4), focos = lista([4, 3], 7), ESQ = "vec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.;"; let van = 0;
  const junta = () => { if (van === C.nLuces) return; van = C.nLuces; charcos.pon(C.luces.flatMap((l) => l.c || [])); focos.pon(C.luces.flatMap((l) => l.f || [])); };
  const PC = C.compila(`layout(location=0) in vec4 i; uniform vec3 uD; out vec3 vU; void main() { ${ESQ} vU = vec3(q, i.w); gl_Position = vec4((i.xy - uD.xy + q * i.z) * uD.z, 0., 1.); }`, `in vec3 vU; out vec4 sale; void main() { float r = max(1. - dot(vU.xy, vU.xy), 0.); sale = vec4(r * r * vU.z); }`);
  // de lejos un foco nunca mide menos de dos puntos, y se apaga poco a poco
  const PB = C.compila(`layout(location=0) in vec4 i; layout(location=1) in vec3 c; uniform mat4 uVP; uniform vec3 uOjo, uX, uY; uniform float uPx; out vec2 vU; flat out vec4 vC; void main() { ${ESQ} vec3 r = i.xyz - uOjo; float d = length(r), t = max(i.w, d * uPx * 2.2); vU = q; vC = vec4(c, clamp(i.w / t * 1.4, .25, 1.) * exp(-d / 900.)); r *= 1. - .35 / max(d, 1.); gl_Position = uVP * vec4(r + uOjo + (uX * q.x + uY * q.y) * t, 1.); }`,
    `uniform float uN; in vec2 vU; flat in vec4 vC; out vec4 sale; void main() { float r = length(vU); if (r > 1.) discard; float h = 1. - r; sale = vec4(vC.rgb * (h * h * h * .55 + .9 * smoothstep(.20, .10, r)) * vC.a * uN, 1.); }`);
  C.charcos = ({ x, y, s }) => { junta(); if (!charcos.n) return; gl.uniform3f(C.usa(PC).uD, x, y, 2 / s); charcos.pinta(); };
  C.capas.push({ avanza: () => false, pinta: ({ vp, ojo, noche, pixel }) => { if (!(noche > 0)) return false; junta(); if (!focos.n) return false; const u = C.usa(PB), X = [vp[0], vp[4], vp[8]], Y = [vp[1], vp[5], vp[9]], lx = Math.hypot(...X), ly = Math.hypot(...Y); gl.uniform3fv(u.uOjo, ojo); gl.uniform3f(u.uX, ...X.map((v) => v / lx)); gl.uniform3f(u.uY, ...Y.map((v) => v / ly)); gl.uniform1f(u.uPx, pixel);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.depthMask(false); gl.disable(gl.CULL_FACE); focos.pinta(); gl.depthMask(true); gl.disable(gl.BLEND); return false; } });
  if (C.luces?.length) C.alumbra();
});
