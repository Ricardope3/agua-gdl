// Visor de /guadalajara-3d: la zona metropolitana en WebGL2, en losas de 2 km que se piden según dónde está la cámara.
// Los archivos de /ciudad los escribe experiments/ciudad-3d/hornea.py; aquí x va al este, y al norte y z arriba, en metros reales.
(() => {
  "use strict";
  const $ = (s) => document.querySelector(s);
  const lienzo = $("#lienzo"), escena = $("#escena"), aviso = $("#aviso"), rotulos = $("#rotulos");
  const gl = lienzo.getContext("webgl2", { antialias: true, alpha: false, powerPreference: "high-performance" });
  const falla = (t) => { aviso.textContent = t; aviso.hidden = false; escena.classList.add("sin-mapa"); };
  if (!gl || !window.DecompressionStream) { falla("Tu navegador no puede dibujar esta ciudad en 3D. Prueba con una versión reciente de Chrome, Safari, Firefox o Edge."); return; }
  const chico = matchMedia("(max-width: 760px), (pointer: coarse)").matches;
  const quieto = matchMedia("(prefers-reduced-motion: reduce)");
  // hasta dónde se piden edificios, suelo fino y árboles (m), y cuántas losas se guardan
  const Q = chico ? { ver: 6500, fino: 3000, arbol: 1500, entero: 2200, losas: 50, suelos: 22, dpr: 1.75, hito: 8, hitos: 3, talla: 1 }
                  : { ver: 15000, fino: 5500, arbol: 3200, entero: 4500, losas: 230, suelos: 80, dpr: 2, hito: 13, hitos: 6, talla: 2 };
  const LADO = 2000, OX0 = 645000, OY1 = 2303000;
  const lim = (x, a, b) => Math.min(b, Math.max(a, x)), mez = (a, b, t) => a + (b - a) * t, suave = (t) => t * t * (3 - 2 * t);

  // ---- programas ----
  const LUZ = `
    uniform float uN; uniform vec3 uCam;
    const vec3 SOL = vec3(-0.5693, -0.5126, 0.6428);
    vec3 lin(vec3 c) { return pow(c, vec3(2.2)); }
    vec3 tinta(vec3 x) { x *= .60; x = x * (1. + x * .1) / (1. + x * .42) * 1.22; x = pow(clamp(x, 0., 1.), vec3(1. / 2.2)); return mix(x, x * x * (3. - 2. * x), .45); }
    vec3 bruma(vec3 s, vec3 p) { float d = distance(p, uCam); float f = 1. - exp(-pow(d / 62000., 1.7)); return mix(s, mix(vec3(.86, .88, .85), vec3(.035, .05, .10), uN), f * .9); }
    vec3 noche(vec3 c) { return mix(c, c * vec3(.25, .30, .47), uN); }`;
  const compila = (v, f) => {
    const p = gl.createProgram();
    for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) {
      const o = gl.createShader(t); gl.shaderSource(o, "#version 300 es\nprecision highp float; precision highp int; precision highp sampler2D;\n" + s); gl.compileShader(o);
      if (!gl.getShaderParameter(o, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(o));
      gl.attachShader(p, o);
    }
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error(gl.getProgramInfoLog(p));
    const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) || 0;
    for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i).name; u[a] = gl.getUniformLocation(p, a); }
    return { p, u };
  };
  const PARED = `
    ${LUZ}
    in vec3 vP; in vec3 vN; in vec2 vW; flat in float vH, vT; out vec4 sale;
    float az(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    vec3 tono(float h, float q) { // los colores del mapa pintado (ciudad.h): inventados, no datos
      float m = fract(q * 17.3);
      if (h > 20.) return mix(vec3(.945, .953, .953), vec3(.725, .796, .847), m);
      if (h > 9.) return q < .5 ? mix(vec3(.98, .945, .867), vec3(.918, .859, .761), m) : mix(vec3(.941, .886, .824), vec3(.827, .839, .847), m);
      return q < .44 ? mix(vec3(.988, .957, .886), vec3(.949, .89, .784), m) : q < .62 ? mix(vec3(.875, .608, .478), vec3(.816, .514, .416), m)
        : q < .84 ? mix(vec3(.925, .824, .686), vec3(.886, .749, .596), m) : mix(vec3(.863, .847, .82), vec3(.761, .776, .792), m); }
    void main() {
      vec3 n = normalize(vN); bool techo = n.z > .5; vec3 a = lin(mix(tono(vH, vT), vec3(.96, .87, .74), .3));
      float d = distance(vP, uCam), cerca = 1. - smoothstep(900., 2600., d), luzV = 0.;
      if (!techo) {
        a *= vec3(.86, .82, .78);
        // ventanas dibujadas, una por cada 3.2 m de fachada y por piso de 3 m
        vec2 g = vec2(vW.x / 3.2, vW.y / 3.); vec2 f = fract(g), e = fwidth(g) + .001;
        float v = smoothstep(.24 - e.x, .24 + e.x, f.x) * smoothstep(.76 + e.x, .76 - e.x, f.x) * smoothstep(.3 - e.y, .3 + e.y, f.y) * smoothstep(.78 + e.y, .78 - e.y, f.y);
        v *= step(0., vW.y) * step(g.y - f.y + .9, vH / 3.) * smoothstep(.9, .35, max(e.x, e.y));
        a = mix(a, a * vec3(.42, .5, .6), v * cerca * .8);
        float on = step(.62, az(floor(g) + vT * 91.));
        luzV = mix(.10, v * on, smoothstep(1., .3, max(e.x, e.y))) * step(0., vW.y);
      }
      float nl = max(dot(n, SOL), 0.); float ao = techo ? 1.12 : .72 + .28 * clamp(vW.y / (vH + 1.), 0., 1.);
      vec3 s = a * (vec3(1.34, 1.14, .80) * nl * 1.32 + vec3(.40, .37, .46) * ao);
      s = noche(tinta(s)) + uN * luzV * vec3(1., .74, .40) * 1.1;
      sale = vec4(bruma(s, vP), 1.); }`;
  let P;
  try {
    P = {
      // caja: una esquina del cubo por vértice; lo demás, por edificio
      caja: compila(`
        layout(location=0) in vec3 esq; layout(location=1) in vec3 nor; layout(location=2) in float cx; layout(location=3) in float cy; layout(location=4) in float l; layout(location=5) in float w;
        layout(location=6) in float ang; layout(location=7) in float h8; layout(location=8) in float t8; layout(location=9) in float zb;
        uniform mat4 uVP; uniform vec2 uO; uniform float uS; out vec3 vP; out vec3 vN; out vec2 vW; flat out float vH, vT;
        void main() { float a = ang * 3.14159265 / 256., c = cos(a), s = sin(a), h = h8 * h8 / 256.; vec2 m = vec2(l, w) / 10., q = esq.xy * m; q = vec2(q.x * c - q.y * s, q.x * s + q.y * c);
          float z = esq.z > 0. ? h * uS : -5.; vP = vec3(uO + vec2(cx, -cy) / 32. + q, zb / 10. + z); vN = vec3(nor.x * c - nor.y * s, nor.x * s + nor.y * c, nor.z);
          vW = vec2(nor.x != 0. ? esq.y * m.y : esq.x * m.x, z); vH = h; vT = t8 / 255.; gl_Position = uVP * vec4(vP, 1.); }`, PARED),
      contorno: compila(`
        layout(location=0) in vec3 pos; layout(location=1) in vec4 dat; layout(location=2) in float av;
        uniform mat4 uVP; uniform vec2 uO; uniform float uS; out vec3 vP; out vec3 vN; out vec2 vW; flat out float vH, vT;
        void main() { float h = dat.x * dat.x / 256.; float arriba = step(128., dat.y), z = arriba > 0. ? h * uS : -5.; vT = (dat.y - 128. * arriba) / 128.; vec2 n = (dat.zw - 128.) / 127.;
          vN = dot(n, n) < .1 ? vec3(0., 0., 1.) : vec3(n, 0.); vP = vec3(uO + vec2(1000. + pos.x / 16., -1000. - pos.y / 16.), pos.z / 10. + z); vW = vec2(av / 10., z); vH = h; gl_Position = uVP * vec4(vP, 1.); }`, PARED),
      arbol: compila(`
        layout(location=0) in vec3 esq; layout(location=1) in vec4 dat;
        uniform mat4 uVP; uniform vec2 uO; uniform float uS; out vec3 vP; out vec3 vN; out float vC;
        void main() { float h = dat.w * uS, r = min(h * .42, 4.6); vP = vec3(uO + dat.xy + esq.xy * r, dat.z + h * .56 + esq.z * h * .46); vN = esq; vC = fract(dat.x * .37 + dat.y * .73); gl_Position = uVP * vec4(vP, 1.); }`, `
        ${LUZ} in vec3 vP; in vec3 vN; in float vC; out vec4 sale;
        void main() { vec3 a = lin(mix(vec3(.30, .47, .29), vec3(.50, .63, .33), vC)); float nl = max(dot(normalize(vN), SOL), 0.); vec3 s = a * (vec3(1.34, 1.14, .80) * nl * 1.5 + vec3(.40, .42, .46) * (.75 + .4 * vN.z)); sale = vec4(bruma(noche(tinta(s)), vP), 1.); }`),
      // suelo: la rejilla lee su altura de una textura; uF = 1 en el relieve de lejos, que deja el hueco de la ciudad
      suelo: compila(`
        layout(location=0) in vec3 ij; uniform mat4 uVP; uniform vec4 uR; uniform vec4 uM; uniform sampler2D uZ; uniform float uPiso; out vec3 vP; out vec2 vU;
        float z(vec2 p) { vec2 q = vec2(p.x - uM.x, uM.y - p.y) / uM.z; ivec2 t = textureSize(uZ, 0); q = clamp(q, vec2(0.), vec2(t) - 1.001); ivec2 i = ivec2(q); vec2 f = q - vec2(i);
          return mix(mix(texelFetch(uZ, i, 0).r, texelFetch(uZ, i + ivec2(1, 0), 0).r, f.x), mix(texelFetch(uZ, i + ivec2(0, 1), 0).r, texelFetch(uZ, i + ivec2(1, 1), 0).r, f.x), f.y); }
        void main() { vU = ij.xy; vec2 p = uR.xy + vec2(ij.x, -ij.y) * uR.zw; vP = vec3(p, z(p) - ij.z * uPiso); gl_Position = uVP * vec4(vP, 1.); }`, `
        ${LUZ} in vec3 vP; in vec2 vU; uniform sampler2D uT, uL; uniform vec4 uD, uH; uniform float uF; out vec4 sale;
        void main() { if (uF > .5 && vP.x > uH.x && vP.x < uH.z && vP.y > uH.y && vP.y < uH.w) discard;
          vec3 c = texture(uT, vec2(vP.x - uD.x, uD.y - vP.y) / uD.zw).rgb; vec3 s = noche(c);
          if (uN > 0. && uF < .5) { float b = c.b - c.r, via = smoothstep(-.02, .05, b) * (1. - smoothstep(.16, .3, b)) * smoothstep(.3, .5, c.r); float den = texture(uL, vec2(vP.x - uH.x, uH.w - vP.y) / vec2(48960., 48000.)).r;
            s += uN * vec3(1., .62, .27) * (den * (.4 + .6 * smoothstep(5000., 25000., distance(vP, uCam))) * smoothstep(.45, .95, c.g) + via * .55 * smoothstep(.02, .3, den)); }
          sale = vec4(bruma(s, vP), 1.); }`),
      // monumentos: la textura trae la luz y el color medio; las piedras, ladrillos y azulejos (tramas) se dibujan aquí, nítidos a cualquier distancia
      hito: compila(`
        layout(location=0) in vec3 pos; layout(location=1) in vec2 uv; layout(location=2) in vec2 m; layout(location=3) in float tr;
        uniform mat4 uVP; uniform vec3 uO; out vec3 vP; out vec3 vL; out vec2 vU, vM; flat out int vT;
        void main() { vL = pos * .01; vP = uO + vL; vU = vec2(uv.x, 1. - uv.y); vM = m * .01; vT = int(tr); gl_Position = uVP * vec4(vP, 1.); }`, `
        ${LUZ} in vec3 vP; in vec3 vL; in vec2 vU, vM; flat in int vT; uniform sampler2D uT, uE; uniform float uH; uniform vec4 uK[60]; out vec4 sale;
        float az(vec2 p) { vec3 q = fract(p.xyx * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
        float az3(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
        float ruido(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); vec2 o = vec2(0., 1.);
          return mix(mix(mix(az3(i), az3(i + o.yxx), f.x), mix(az3(i + o.xyx), az3(i + o.yyx), f.x), f.y), mix(mix(az3(i + o.xxy), az3(i + o.yxy), f.x), mix(az3(i + o.xyy), az3(i + 1.), f.x), f.y), f.z); }
        vec3 trama(vec2 m) {
          int i = (vT - 1) * 5; vec4 a = uK[i]; vec3 k1 = uK[i + 1].rgb, k2 = uK[i + 2].rgb, kj = uK[i + 3].rgb; vec2 w = fwidth(m) + 1e-5; float px = max(w.x, w.y), f = clamp(a.y / (px * 2.2) - .55, 0., 1.); if (f <= 0.) return vec3(1.);
          float j, h, g; vec3 k;
          if (a.w == 2.) { // mampostería: piedras sueltas
            vec2 p = m / a.xy, c = floor(p), q = p - c; float d1 = 9., d2 = 9.; vec2 id = c;
            for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 o = vec2(x, y), s = o + .15 + .7 * vec2(az(c + o), az(c + o + 57.)) - q; float d = length(s * a.xy) / a.y; if (d < d1) { d2 = d1; d1 = d; id = c + o; } else if (d < d2) d2 = d; }
            float b = (d2 - d1) * a.y * .5; j = clamp((a.z * .5 - b) / px + .5, 0., 1.); h = az(id + 3.); g = az(id + 19.); k = mix(k1, k2, h * h) * (.88 + .24 * g);
          } else {
            float r = floor(m.y / a.y), y = m.y - r * a.y, L = a.x, o = .5 * mod(r, 2.); if (a.w == 1. && a.x > .4) { L *= mix(.74, 1.28, az(vec2(r, 7.))); o = az(vec2(r, 3.)); }
            float x = m.x / L + o, n = floor(x); x = (x - n) * L; vec2 d = vec2(min(x, L - x), min(y, a.y - y)), q = clamp((a.z * .5 - d) / w + .5, 0., 1.); j = max(q.x, q.y); h = az(vec2(n, r)); g = az(vec2(n + 31., r + 5.));
            k = mix(k1, k2, a.w == 3. ? step(.5, h) : h) * (a.w == 3. ? .95 + .1 * g : .9 + .2 * g) * (a.w == 1. && g > .94 ? .8 : 1.); if (a.w == 3. && az(vec2(n + 7., r + 71.)) < uK[i + 1].a * smoothstep(.42, .62, ruido(vL * .35))) k = uK[i + 4].rgb;
            k *= 1. - .12 * smoothstep(.09 * a.y + .01, 0., min(d.x, d.y)) * step(px, a.y * .2);
          }
          return mix(vec3(1.), mix(k, kj, j), f); }
        void main() { vec3 c = texture(uT, vU).rgb; vec3 n = uH > .5 ? texture(uE, vU).rgb : noche(c); c = mix(c, n, uN); if (vT > 0) c *= trama(vM);
          float px = length(fwidth(vL)), g = clamp(1.3 - px * 9., 0., 1.); if (g > 0.) c *= 1. + ((ruido(vL * 7.) - .5) * .13 + (ruido(vL * 23.) - .5) * .12 * clamp(1.4 - px * 26., 0., 1.)) * g;
          sale = vec4(bruma(c, vP), 1.); }`),
      lejos: compila(`
        layout(location=0) in vec3 pos; layout(location=1) in vec3 dia; layout(location=2) in vec3 osc; uniform mat4 uVP; uniform vec3 uO; out vec3 vP; out vec3 vC; uniform float uN;
        void main() { vP = uO + pos * .01; vC = mix(dia, osc, uN); gl_Position = uVP * vec4(vP, 1.); }`, `${LUZ} in vec3 vP; in vec3 vC; out vec4 sale; void main() { sale = vec4(bruma(vC, vP), 1.); }`),
      // el suelo pintado a detalle alrededor de cada monumento; se desvanece en la orilla
      parche: compila(`
        layout(location=0) in vec3 pos; uniform mat4 uVP; uniform vec4 uD; out vec3 vP; out vec2 vU; void main() { vP = pos; vec2 d = pos.xy - uD.xy; vU = vec2(d.x * uD.z + d.y * uD.w, d.y * uD.z - d.x * uD.w); gl_Position = uVP * vec4(pos, 1.); }`, `
        ${LUZ} in vec3 vP; in vec2 vU; uniform sampler2D uT, uE; uniform float uH, uA; uniform vec2 uL; out vec4 sale;
        void main() { vec2 u = vU / uL + .5; vec3 c = texture(uT, vec2(u.x, 1. - u.y)).rgb, n = uH > .5 ? texture(uE, vec2(u.x, 1. - u.y)).rgb : noche(c); vec2 b = uL * .5 - abs(vU); sale = vec4(bruma(mix(c, n, uN), vP), uA * smoothstep(0., 16., min(b.x, b.y))); }`),
      cielo: compila(`out vec2 v; void main() { v = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2) * 2. - 1.; gl_Position = vec4(v, .99999, 1.); }`, `
        ${LUZ} in vec2 v; uniform mat3 uB; out vec4 sale;
        void main() { float z = normalize(uB * vec3(v, 1.)).z; sale = vec4(mix(mix(vec3(.86, .88, .85), vec3(.62, .77, .90), smoothstep(0., .35, z)), mix(vec3(.035, .05, .10), vec3(.012, .018, .045), smoothstep(0., .4, z)), uN), 1.); }`),
    };
  } catch (e) { console.error(e); falla("No se pudo preparar el dibujo en 3D en este equipo."); return; }

  // ---- geometrías fijas ----
  const bufer = (d, t = gl.ARRAY_BUFFER) => { const b = gl.createBuffer(); gl.bindBuffer(t, b); gl.bufferData(t, d, gl.STATIC_DRAW); return b; };
  const atr = (i, n, t, paso = 0, d = 0, div = 0) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, false, paso, d); if (div) gl.vertexAttribDivisor(i, div); };
  const cubo = (() => { const v = [], ix = []; const cara = (n, e) => { const b = v.length / 6; e.forEach((p) => v.push(...p, ...n)); ix.push(b, b + 1, b + 2, b, b + 2, b + 3); }; const m = .5;
    cara([0, 0, 1], [[-m, -m, 1], [m, -m, 1], [m, m, 1], [-m, m, 1]]); cara([1, 0, 0], [[m, -m, 0], [m, m, 0], [m, m, 1], [m, -m, 1]]); cara([-1, 0, 0], [[-m, m, 0], [-m, -m, 0], [-m, -m, 1], [-m, m, 1]]);
    cara([0, 1, 0], [[m, m, 0], [-m, m, 0], [-m, m, 1], [m, m, 1]]); cara([0, -1, 0], [[-m, -m, 0], [m, -m, 0], [m, -m, 1], [-m, -m, 1]]); return { v: bufer(new Float32Array(v)), i: bufer(new Uint8Array(ix), gl.ELEMENT_ARRAY_BUFFER) }; })();
  const copa = (() => { const v = [0, 0, 1, 0, 0, -1], ix = []; for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; v.push(Math.cos(a), Math.sin(a), 0); ix.push(0, 2 + k, 2 + (k + 1) % 6, 1, 2 + (k + 1) % 6, 2 + k); } return { v: bufer(new Float32Array(v)), i: bufer(new Uint8Array(ix), gl.ELEMENT_ARRAY_BUFFER) }; })();
  const rejilla = (nx, ny, pasos) => { const v = [], w = nx + 1; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) v.push(i, j, 0); const borde = v.length / 3; const id = new Map();
    const falda = (i, j) => { const k = j * w + i; if (!id.has(k)) { id.set(k, v.length / 3); v.push(i, j, 1); } return id.get(k); };
    const niveles = pasos.map((s) => { const ix = []; for (let j = 0; j < ny; j += s) for (let i = 0; i < nx; i += s) { const a = j * w + i, b = a + s, c = a + s * w, d = c + s; ix.push(a, c, b, b, c, d); }
      const pega = (i, j, i2, j2) => { const a = j * w + i, b = j2 * w + i2, c = falda(i, j), d = falda(i2, j2); ix.push(a, b, c, b, d, c); };
      for (let i = 0; i < nx; i += s) { pega(i, 0, i + s, 0); pega(i, ny, i + s, ny); } for (let j = 0; j < ny; j += s) { pega(0, j, 0, j + s); pega(nx, j, nx, j + s); } return ix; });
    const vao = gl.createVertexArray(); gl.bindVertexArray(vao); bufer(new Float32Array(v)); atr(0, 3, gl.FLOAT); const todo = niveles.flat(); bufer(new Uint32Array(todo), gl.ELEMENT_ARRAY_BUFFER); gl.bindVertexArray(null);
    let o = 0; return { vao, n: niveles.map((x) => { const r = [o * 4, x.length]; o += x.length; return r; }), borde }; };
  const RJ = rejilla(64, 64, [1, 2, 4, 8]), RF = rejilla(350, 475, [1]);

  // ---- datos ----
  let V = ""; // versión del horneado: así el navegador no mezcla losas viejas con nuevas
  const pide = async (u, o) => { const r = await fetch(u, o); if (!r.ok) throw new Error(u + " " + r.status); return r; };
  const abre = async (u) => { let b = await (await pide(u)).arrayBuffer(); const c = new Uint8Array(b, 0, 2); if (c[0] === 31 && c[1] === 139) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer(); return b; };
  const textura = async (u) => { const im = await createImageBitmap(await (await pide(u)).blob()); const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB8, gl.RGB, gl.UNSIGNED_BYTE, im); im.close(); gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    const af = gl.getExtension("EXT_texture_filter_anisotropic"); if (af) gl.texParameterf(gl.TEXTURE_2D, af.TEXTURE_MAX_ANISOTROPY_EXT, 8); return t; };
  let IDX, Zd, Tz, Tzf, Tl, Tbase, Tfuera; const losas = [];
  const altura = (x, y) => { const d = IDX.denso; let c = lim((x - d.x) / d.c, 0, d.w - 1.001), r = lim((d.y - y) / d.c, 0, d.h - 1.001); const i = c | 0, j = r | 0; c -= i; r -= j; const k = j * d.w + i; return mez(mez(Zd[k], Zd[k + 1], c), mez(Zd[k + d.w], Zd[k + d.w + 1], c), r); };

  // triangula un contorno por orejas; devuelve índices de sus vértices
  const orejas = (p, n) => { const id = [], sal = []; let A = 0; for (let i = 0, j = n - 1; i < n; j = i++) A += p[2 * j] * p[2 * i + 1] - p[2 * i] * p[2 * j + 1]; for (let i = 0; i < n; i++) id.push(A > 0 ? i : n - 1 - i);
    const X = (i) => p[2 * i], Y = (i) => p[2 * i + 1], giro = (a, b, c) => (X(b) - X(a)) * (Y(c) - Y(a)) - (Y(b) - Y(a)) * (X(c) - X(a)); let vueltas = 0, i = 0;
    while (id.length > 3 && vueltas < id.length) { const m = id.length, a = id[(i + m - 1) % m], b = id[i % m], c = id[(i + 1) % m]; let ok = giro(a, b, c) > 0;
      if (ok) for (const q of id) if (q !== a && q !== b && q !== c && giro(a, b, q) >= 0 && giro(b, c, q) >= 0 && giro(c, a, q) >= 0) { ok = false; break; }
      if (ok) { sal.push(a, b, c); id.splice(i % m, 1); vueltas = 0; } else { i++; vueltas++; } if (i >= id.length) i = 0; }
    for (let k = 1; k < id.length - 1; k++) sal.push(id[0], id[k], id[k + 1]); return sal; };

  const lee = (L, b) => {
    const [nc, np, nv, na] = new Uint32Array(b, 0, 4), g = { nc }; let o = 16; const u16 = (n) => { const r = new Uint16Array(b, o, n); o += 2 * n; return r; }, u8 = (n) => { const r = new Uint8Array(b, o, n); o += n; return r; };
    const cx = u16(nc), cy = u16(nc), l = u16(nc), w = u16(nc), an = u8(nc), h = u8(nc), t = u8(nc); if (o & 1) o++;
    const z = new Int16Array(nc); for (let i = 0; i < nc; i++) z[i] = altura(L.x + cx[i] / 32, L.y - cy[i] / 32) * 10;
    g.b = []; const B = (d, tg) => { const q = bufer(d, tg); g.b.push(q); return q; };
    if (nc) { g.caja = gl.createVertexArray(); gl.bindVertexArray(g.caja); gl.bindBuffer(gl.ARRAY_BUFFER, cubo.v); atr(0, 3, gl.FLOAT, 24, 0); atr(1, 3, gl.FLOAT, 24, 12);
      [cx, cy, l, w].forEach((d, i) => { B(d); atr(2 + i, 1, gl.UNSIGNED_SHORT, 0, 0, 1); }); [an, h, t].forEach((d, i) => { B(d); atr(6 + i, 1, gl.UNSIGNED_BYTE, 0, 0, 1); }); B(z); atr(9, 1, gl.SHORT, 0, 0, 1); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, cubo.i); }
    if (np) { const pn = u16(np), ph = u8(np), pt = u8(np), xy = new Int16Array(b, o, 2 * nv); o += 4 * nv; const V = new ArrayBuffer(nv * 5 * 12), vi = new Int16Array(V), vb = new Uint8Array(V), ix = []; let k = 0, s = 0; const corte = [0];
      for (let e = 0; e < np; e++) { const n = pn[e], p = xy.subarray(2 * s, 2 * (s + n)); let mx = 0, my = 0, A = 0; for (let i = 0, j = n - 1; i < n; j = i++) { mx += p[2 * i]; my += p[2 * i + 1]; A += p[2 * j] * p[2 * i + 1] - p[2 * i] * p[2 * j + 1]; }
        const zz = altura(L.x + 1000 + mx / n / 16, L.y - 1000 - my / n / 16) * 10, tt = pt[e] >> 1;
        const pon = (x, y, arriba, nx, ny, av) => { const q = k * 12; vi[k * 6] = x; vi[k * 6 + 1] = y; vi[k * 6 + 2] = zz; vb[q + 6] = ph[e]; vb[q + 7] = tt + (arriba ? 128 : 0); vb[q + 8] = nx; vb[q + 9] = ny; vi[k * 6 + 5] = av; return k++; };
        for (let i = 0, j = n - 1; i < n; j = i++) { const x0 = p[2 * j], y0 = p[2 * j + 1], x1 = p[2 * i], y1 = p[2 * i + 1], D = Math.hypot(x1 - x0, y1 - y0) || 1, sg = A > 0 ? 1 : -1, nx = 128 + 127 * sg * (y1 - y0) / D, ny = 128 + 127 * sg * (x1 - x0) / D, av = Math.min(32000, D / 1.6);
          const a = pon(x0, y0, 0, nx, ny, 0), c = pon(x1, y1, 0, nx, ny, av), d = pon(x1, y1, 1, nx, ny, av), f = pon(x0, y0, 1, nx, ny, 0); ix.push(a, c, d, a, d, f); }
        const base = k; for (let i = 0; i < n; i++) pon(p[2 * i], p[2 * i + 1], 1, 128, 128, 0); for (const q of orejas(p, n)) ix.push(base + q); s += n; corte.push(ix.length); }
      g.np = np; g.corte = corte; g.contorno = gl.createVertexArray(); gl.bindVertexArray(g.contorno); B(new Uint8Array(V)); atr(0, 3, gl.SHORT, 12, 0); atr(1, 4, gl.UNSIGNED_BYTE, 12, 6); atr(2, 1, gl.SHORT, 12, 10); B(new Uint32Array(ix), gl.ELEMENT_ARRAY_BUFFER); }
    if (na) { const a = u8(3 * na); g.arboles = () => { const d = new Float32Array(na * 4); for (let i = 0; i < na; i++) { const m = a[3 * i + 2], x = a[3 * i] * 10 + ((m & 3) + .5) * 2.5, y = -(a[3 * i + 1] * 10 + ((m >> 2 & 3) + .5) * 2.5); d.set([x, y, altura(L.x + x, L.y + y), 5 + (m >> 4) * 2], 4 * i); }
        g.na = na; g.arbol = gl.createVertexArray(); gl.bindVertexArray(g.arbol); gl.bindBuffer(gl.ARRAY_BUFFER, copa.v); atr(0, 3, gl.FLOAT); B(d); atr(1, 4, gl.FLOAT, 0, 0, 1); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, copa.i); gl.bindVertexArray(null); g.arboles = null; }; }
    gl.bindVertexArray(null); g.nace = performance.now(); return g; };
  const suelta = (g) => { for (const v of [g.caja, g.contorno, g.arbol]) if (v) gl.deleteVertexArray(v); g.b.forEach((b) => gl.deleteBuffer(b)); };

  // ---- monumentos: modelos aparte con la luz horneada (experiments/ciudad-3d/hitos); de lejos va una versión de pocas caras ----
  const hitos = [], parches = []; let VH = "";
  const suma = (b, o, T, n) => { const r = new T(b, o, n); for (let i = 1; i < n; i++) r[i] += r[i - 1]; return r; };
  const leeHito = (H, b) => { const [nv, ni] = new Uint32Array(b, 0, 2), vao = gl.createVertexArray(), bs = []; let o = 8; gl.bindVertexArray(vao); const toma = (T) => { const r = suma(b.slice(o, o + nv * T.BYTES_PER_ELEMENT), 0, T, nv); o += nv * T.BYTES_PER_ELEMENT; return r; };
    const junta = (T, k, n, i, tipo, norma) => { const cs = Array.from({ length: k }, () => toma(T)), d = new T(nv * n); for (let v = 0; v < nv; v++) for (let q = 0; q < k; q++) d[v * n + q] = cs[q][v]; bs.push(bufer(d)); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, k, tipo, norma, n * T.BYTES_PER_ELEMENT, 0); };
    junta(Int16Array, 3, 4, 0, gl.SHORT, false); junta(Uint16Array, 2, 2, 1, gl.UNSIGNED_SHORT, true); junta(Int16Array, 2, 2, 2, gl.SHORT, false); junta(Uint8Array, 1, 4, 3, gl.UNSIGNED_BYTE, false);
    bs.push(bufer(new Uint32Array(suma(b.slice(o, o + ni * 4), 0, Int32Array, ni).buffer), gl.ELEMENT_ARRAY_BUFFER)); gl.bindVertexArray(null); return { vao, n: ni, bs, nace: performance.now() }; };
  const leeLejos = (b) => { let o = 0; const toma = (T, n) => { const r = suma(b.slice(o, o + n * T.BYTES_PER_ELEMENT), 0, T, n); o += n * T.BYTES_PER_ELEMENT; return r; };
    for (const H of hitos) { const p = [0, 1, 2].map(() => toma(Int16Array, H.lv)), ix = toma(Uint16Array, H.lt * 3), c = [0, 1, 2, 3, 4, 5].map(() => toma(Uint8Array, H.lt)), n = H.lt * 3, P3 = new Int16Array(n * 4), C = new Uint8Array(n * 8);
      for (let v = 0; v < n; v++) { const i = ix[v], f = v / 3 | 0; for (let q = 0; q < 3; q++) { P3[v * 4 + q] = p[q][i]; C[v * 8 + q] = c[q][f]; C[v * 8 + 4 + q] = c[q + 3][f]; } }
      H.lejos = gl.createVertexArray(); gl.bindVertexArray(H.lejos); bufer(P3); atr(0, 3, gl.SHORT, 8, 0); bufer(C); for (const [i, d] of [[1, 0], [2, 4]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, gl.UNSIGNED_BYTE, true, 8, d); } gl.bindVertexArray(null); H.ln = n; } };
  const parche = (p) => { const n = 24, v = [], ix = [], a = p.g * Math.PI / 180, s = Math.sin(a), k = Math.cos(a); for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const u = (i / n - .5) * p.l, w = (j / n - .5) * p.w, x = p.x + u * k - w * s, y = p.y + u * s + w * k; v.push(x, y, altura(x, y) + .04); if (i < n && j < n) { const q = j * (n + 1) + i; ix.push(q, q + 1, q + n + 1, q + 1, q + n + 2, q + n + 1); } }
    const vao = gl.createVertexArray(); gl.bindVertexArray(vao); bufer(new Float32Array(v)); atr(0, 3, gl.FLOAT); bufer(new Uint16Array(ix), gl.ELEMENT_ARRAY_BUFFER); gl.bindVertexArray(null); return { vao, nx: ix.length, giro: [k, s] }; };
  const sueltaHito = (H) => { gl.deleteVertexArray(H.g.vao); H.g.bs.forEach((b) => gl.deleteBuffer(b)); for (const q of ["g", "d", "n"]) { if (q !== "g" && H[q]) gl.deleteTexture(H[q]); H[q] = null; } };

  // ---- cámara: mira un punto del suelo desde una distancia, un rumbo y una altura ----
  const cam = { x: 0, y: 0, d: 3200, r: 0, a: .6, h: 0 }, CERCA = 38; let ancho = 1, alto = 1, vp = new Float32Array(16), ojo = [0, 0, 0], ejes = null, sucio = true, noche = 0, nocheA = 0;
  const FOV = 45 * Math.PI / 180;
  const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; };
  const coloca = () => {
    cam.x = lim(cam.x, -26000, 21000); cam.y = lim(cam.y, -45000, 16000); cam.d = lim(cam.d, CERCA, 60000); cam.a = lim(cam.a, cam.h ? -.12 : .09, 1.55);
    const zt = altura(cam.x, cam.y) + cam.h, ca = Math.cos(cam.a), sa = Math.sin(cam.a), sr = Math.sin(cam.r), cr = Math.cos(cam.r);
    ojo = [cam.x - sr * ca * cam.d, cam.y - cr * ca * cam.d, zt + sa * cam.d]; ojo[2] = Math.max(ojo[2], altura(ojo[0], ojo[1]) + lim(cam.d * .06, 2.2, 18));
    let f = [cam.x - ojo[0], cam.y - ojo[1], zt - ojo[2]]; const m = Math.hypot(...f); f = f.map((v) => v / m); const R = [cr, -sr, 0], U = [R[1] * f[2] - 0, 0 - R[0] * f[2], R[0] * f[1] - R[1] * f[0]];
    const t = Math.tan(FOV / 2) * (alto > ancho ? 1.25 : 1), as = ancho / alto, n = lim(Math.min(cam.d, (ojo[2] - altura(ojo[0], ojo[1])) * 1.4) * .08, .6, 400), F = 190000;
    const p = new Float32Array([1 / (t * as), 0, 0, 0, 0, 1 / t, 0, 0, 0, 0, -(F + n) / (F - n), -1, 0, 0, -2 * F * n / (F - n), 0]), e = (v) => -(v[0] * ojo[0] + v[1] * ojo[1] + v[2] * ojo[2]);
    vp = mul(p, new Float32Array([R[0], U[0], -f[0], 0, R[1], U[1], -f[1], 0, R[2], U[2], -f[2], 0, e(R), e(U), -e(f), 1])); ejes = { f, R, U, t, as }; };
  const rayo = (px, py) => { const { f, R, U, t, as } = ejes, u = (px / ancho * 2 - 1) * t * as, v = (1 - py / alto * 2) * t; const d = [0, 1, 2].map((i) => f[i] + R[i] * u + U[i] * v), m = Math.hypot(...d); return d.map((x) => x / m); };
  // el punto del suelo bajo un pixel, sobre el plano a la altura del punto que se mira
  const enSuelo = (px, py, z = altura(cam.x, cam.y)) => { const d = rayo(px, py); if (d[2] > -.02) return null; const s = (z - ojo[2]) / d[2]; return s > 0 && s < cam.d * 12 ? [ojo[0] + d[0] * s, ojo[1] + d[1] * s] : null; };
  const pantalla = (x, y, z) => { const w = vp[3] * x + vp[7] * y + vp[11] * z + vp[15]; return w <= 0 ? null : [(1 + (vp[0] * x + vp[4] * y + vp[8] * z + vp[12]) / w) / 2 * ancho, (1 - (vp[1] * x + vp[5] * y + vp[9] * z + vp[13]) / w) / 2 * alto, w]; };
  const seVe = (x0, y0, x1, y1, z0, z1) => { let a = 1, b = 1, c = 1, d = 1, e = 1; for (let i = 0; i < 8; i++) { const x = i & 1 ? x1 : x0, y = i & 2 ? y1 : y0, z = i & 4 ? z1 : z0, X = vp[0] * x + vp[4] * y + vp[8] * z + vp[12], Y = vp[1] * x + vp[5] * y + vp[9] * z + vp[13], w = vp[3] * x + vp[7] * y + vp[11] * z + vp[15];
      a &= X < -w; b &= X > w; c &= Y < -w; d &= Y > w; e &= w < 0; } return !(a | b | c | d | e); };

  // ---- qué se pide y qué se suelta ----
  let vivos = 0, faltan = 0;
  const reparte = () => {
    const pend = []; faltan = 0;
    for (const L of losas) { const dx = Math.max(0, L.x - ojo[0], ojo[0] - L.x - LADO), dy = Math.max(0, L.y - LADO - ojo[1], ojo[1] - L.y); L.dist = Math.hypot(dx, dy, Math.max(0, ojo[2] - L.z)); L.vista = seVe(L.x, L.y - LADO, L.x + LADO, L.y, L.z - 400, L.z + 700);
      const pr = L.dist * (L.vista ? 1 : 4); if (L.n && !L.g && !L.pide && !(L.fallapide > 2) && L.dist < Q.ver && (L.vista || L.dist < 2500)) pend.push([pr, L, "pide"]); if (L.fino && !L.t && !L.pideT && !(L.fallapideT > 2) && L.dist < Q.fino && L.vista) pend.push([pr * 1.3 + 200, L, "pideT"]); }
    const oscuro = nocheA || noche; for (const H of hitos) { H.dist = Math.max(0, Math.hypot(H.x - ojo[0], H.y - ojo[1], H.z + H.alto / 2 - ojo[2]) - H.radio); H.vista = seVe(H.x - H.radio, H.y - H.radio, H.x + H.radio, H.y + H.radio, H.z - 5, H.z + H.alto); H.toca = H.dist < H.radio * Q.hito;
      const pr = H.dist * .5, quiere = (q, si) => { if (si && !H[q] && !H["p" + q] && !(H["fallap" + q] > 2)) pend.push([pr, H, "p" + q]); }; if (H.toca && (H.vista || H.dist < 400)) { quiere("g", true); quiere("d", true); quiere("n", oscuro); } }
    for (const S of parches) { S.dist = Math.max(0, Math.hypot(S.x - ojo[0], S.y - ojo[1], S.z - ojo[2]) - S.r); S.vista = seVe(S.x - S.r, S.y - S.r, S.x + S.r, S.y + S.r, S.z - 8, S.z + 8); const quiere = (q, si) => { if (si && !S[q] && !S["p" + q] && !(S["fallap" + q] > 2)) pend.push([S.dist * .4, S, "p" + q]); }; if (S.dist < S.r * Q.hito * .6 && S.vista) { quiere("d", true); quiere("n", oscuro); } }
    const mal = performance.now(); pend.sort((a, b) => a[0] - b[0]); faltan = pend.length + vivos;
    for (const [, L, c] of pend) { if (vivos >= 8) break; if (L["mal" + c] > mal) continue; vivos++; L[c] = true;
      (L.baja ? L.baja(c) : c === "pide" ? abre(`/ciudad/e${L.i}-${L.j}.gz${V}`).then((b) => { L.g = lee(L, b); }) : textura(`/ciudad/s${L.i}-${L.j}.jpg${V}`).then((t) => { L.t = t; }))
        .catch((e) => { L["mal" + c] = performance.now() + 5000; L["falla" + c] = (L["falla" + c] || 0) + 1; setTimeout(() => { sucio = true; }, 5100); console.warn(e.message); }).finally(() => { vivos--; L[c] = false; sucio = true; }); }
    const sobra = (cual, tope, fn) => { const h = losas.filter((L) => L[cual]); if (h.length > tope) h.sort((a, b) => b.dist * (b.vista ? 1 : 3) - a.dist * (a.vista ? 1 : 3)).slice(0, h.length - tope).forEach((L) => { fn(L[cual]); L[cual] = null; }); };
    sobra("g", Q.losas, suelta); sobra("t", Q.suelos, (t) => gl.deleteTexture(t));
    const lejanos = hitos.filter((H) => H.g && !H.toca).sort((a, b) => b.dist - a.dist); while (hitos.filter((H) => H.g).length > Q.hitos && lejanos.length) sueltaHito(lejanos.shift());
    const suelos = parches.filter((S) => S.d).sort((a, b) => b.dist - a.dist); while (suelos.length > Q.hitos) { const S = suelos.shift(); for (const q of ["d", "n"]) if (S[q]) { gl.deleteTexture(S[q]); S[q] = null; } } };

  // ---- dibujo ----
  const usa = (q) => { gl.useProgram(q.p); if (q.u.uVP) gl.uniformMatrix4fv(q.u.uVP, false, vp); gl.uniform1f(q.u.uN, noche); if (q.u.uCam) gl.uniform3fv(q.u.uCam, ojo); return q.u; };
  const pinta = (ahora) => {
    gl.viewport(0, 0, lienzo.width, lienzo.height); gl.clear(gl.DEPTH_BUFFER_BIT | gl.COLOR_BUFFER_BIT); let crece = false;
    const vis = losas.filter((L) => L.vista).sort((a, b) => a.dist - b.dist), S = (L) => { if (quieto.matches) return 1; const k = lim((ahora - L.g.nace) / 900, 0, 1); if (k < 1) crece = true; return 1 - (1 - k) ** 3; };
    // según la distancia, solo los edificios más grandes; los demás ya van pintados en el suelo
    const parte = (L) => L.dist < Q.entero ? 1 : lim((Q.entero / L.dist) ** 1.35, .02, 1);
    let u; const conDos = (t, n) => { gl.uniform1i(u.uT, 0); gl.uniform1i(u.uE, 3); gl.uniform1f(u.uH, n ? 1 : 0); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, n || t); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); };
    u = usa(P.hito); for (const H of hitos) if (H.vista && H.toca && H.g && H.d) { gl.uniform3f(u.uO, H.x, H.y, H.z); gl.uniform4fv(u["uK[0]"], H.k); conDos(H.d, H.n); gl.bindVertexArray(H.g.vao); gl.drawElements(gl.TRIANGLES, H.g.n, gl.UNSIGNED_INT, 0); }
    u = usa(P.lejos); for (const H of hitos) if (H.vista && H.lejos && !(H.toca && H.g && H.d)) { gl.uniform3f(u.uO, H.x, H.y, H.z); gl.bindVertexArray(H.lejos); gl.drawArrays(gl.TRIANGLES, 0, H.ln); }
    u = usa(P.caja); gl.enable(gl.CULL_FACE);
    for (const L of vis) if (L.g && L.g.caja && L.dist < Q.ver * 1.15) { gl.uniform2f(u.uO, L.x, L.y); gl.uniform1f(u.uS, S(L)); gl.bindVertexArray(L.g.caja); gl.drawElementsInstanced(gl.TRIANGLES, 30, gl.UNSIGNED_BYTE, 0, Math.ceil(L.g.nc * parte(L))); }
    gl.disable(gl.CULL_FACE); u = usa(P.contorno);
    for (const L of vis) if (L.g && L.g.contorno && L.dist < Q.ver * 1.15) { gl.uniform2f(u.uO, L.x, L.y); gl.uniform1f(u.uS, S(L)); gl.bindVertexArray(L.g.contorno); gl.drawElements(gl.TRIANGLES, L.g.corte[Math.ceil(L.g.np * parte(L))], gl.UNSIGNED_INT, 0); }
    u = usa(P.arbol); let hechos = 0;
    for (const L of vis) if (L.g && (L.g.arbol || L.g.arboles) && L.dist < Q.arbol) { if (L.g.arboles) { if (hechos++ > 1) { crece = true; continue; } L.g.arboles(); } gl.uniform2f(u.uO, L.x, L.y); gl.uniform1f(u.uS, S(L)); gl.bindVertexArray(L.g.arbol); gl.drawElementsInstanced(gl.TRIANGLES, 36, gl.UNSIGNED_BYTE, 0, Math.ceil(L.g.na * lim(1.25 - L.dist / Q.arbol, 0, 1))); }
    u = usa(P.suelo); gl.uniform1i(u.uZ, 1); gl.uniform1i(u.uT, 0); gl.uniform1i(u.uL, 2); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, Tl); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, Tz); gl.activeTexture(gl.TEXTURE0);
    const x0 = OX0 - IDX.origen[0], y1 = OY1 - IDX.origen[1], d = IDX.denso, f = IDX.fuera; gl.uniform4f(u.uH, x0, y1 - 48000, x0 + 49000, y1); gl.uniform4f(u.uM, d.x, d.y, d.c, 0); gl.uniform1f(u.uF, 0); gl.uniform1f(u.uPiso, 60); gl.bindVertexArray(RJ.vao); let puesta = null;
    for (const L of vis) { const t = L.t || Tbase; if (t !== puesta) { gl.bindTexture(gl.TEXTURE_2D, puesta = t); if (L.t) gl.uniform4f(u.uD, L.x, L.y, LADO, LADO); else gl.uniform4f(u.uD, x0, y1, 49000, 4013 * 49000 / 4096); } const an = L.ancho;
      gl.uniform4f(u.uR, L.x, L.y, an / 64, LADO / 64); const [o, n] = RJ.n[L.dist < 5000 ? 0 : L.dist < 12000 ? 1 : L.dist < 26000 ? 2 : 3]; gl.drawElements(gl.TRIANGLES, n, gl.UNSIGNED_INT, o); }
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, Tzf); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, Tfuera); gl.uniform1f(u.uF, 1); gl.uniform4f(u.uM, f.x, f.y, f.c, 0); gl.uniform4f(u.uD, 636000 - IDX.origen[0], 2326000 - IDX.origen[1], 84000, 114000); gl.uniform4f(u.uR, 636000 - IDX.origen[0], 2326000 - IDX.origen[1], 240, 240); gl.uniform1f(u.uPiso, 0);
    gl.bindVertexArray(RF.vao); gl.drawElements(gl.TRIANGLES, RF.n[0][1], gl.UNSIGNED_INT, 0);
    u = usa(P.parche); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-2, -8); gl.depthMask(false);
    for (const S of parches) if (S.vista && S.d) { const k = quieto.matches ? 1 : lim((ahora - S.nace) / 500, 0, 1); if (k < 1) crece = true; gl.uniform1f(u.uA, k * lim(1.3 - S.dist / (S.r * Q.hito * .6), 0, 1)); gl.uniform4f(u.uD, S.x, S.y, S.giro[0], S.giro[1]); gl.uniform2f(u.uL, S.l, S.w); conDos(S.d, S.n); gl.bindVertexArray(S.vao); gl.drawElements(gl.TRIANGLES, S.nx, gl.UNSIGNED_SHORT, 0); }
    gl.disable(gl.BLEND); gl.disable(gl.POLYGON_OFFSET_FILL); gl.depthMask(true);
    u = usa(P.cielo); const e = ejes; gl.uniformMatrix3fv(u.uB, false, [...e.R.map((v) => v * e.t * e.as), ...e.U.map((v) => v * e.t), ...e.f]); gl.depthFunc(gl.LEQUAL); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.depthFunc(gl.LESS); gl.bindVertexArray(null); return crece; };

  // ---- nombres ----
  // [lugar de lugares.py, texto, clase, hasta qué distancia de cámara]
  const NOMBRES = [["Lago de Chapala", "Lago de Chapala", "agua", 1e6], ["Guadalajara", "Guadalajara", "sitio", 60000], ["Zapopan", "Zapopan", "sitio", 45000], ["Tlaquepaque", "Tlaquepaque", "sitio", 40000], ["Tonalá", "Tonalá", "sitio", 40000],
    ["Potabilizadora 1, Miravalle", "Potabilizadora 1, Miravalle", "planta", 26000], ["Potabilizadora 2, Las Huertas", "Potabilizadora 2, Las Huertas", "planta", 26000], ["Potabilizadora 3, San Gaspar", "Potabilizadora 3, San Gaspar", "planta", 26000], ["Potabilizadora 4, Toluquilla", "Potabilizadora 4, Toluquilla", "planta", 26000],
    ["Tratadora El Ahogado", "Tratadora El Ahogado", "sucia", 26000], ["Tratadora Agua Prieta", "Tratadora Agua Prieta", "sucia", 26000], ["Presa El Ahogado", "Presa El Ahogado", "agua", 45000], ["Presa de las Pintas", "Presa de las Pintas", "agua", 32000], ["Laguna de Cajititlán", "Laguna de Cajititlán", "agua", 60000],
    ["Río Santiago", "Río Santiago", "agua", 50000], ["Río Atemajac", "Río Atemajac", "agua", 26000], ["San Juan de Dios", "San Juan de Dios", "agua", 26000], ["Canal Las Pintas", "Canal Las Pintas", "agua", 26000], ["Arroyo de Osorio", "Arroyo de Osorio", "agua", 14000], ["Arroyo Seco", "Arroyo Seco", "agua", 14000], ["Río Blanco", "Río Blanco", "agua", 18000],
    ["Los Colomos", "Los Colomos", "sitio", 16000], ["Andares", "Andares", "sitio", 16000], ["Barranca de Huentitán", "Barranca de Huentitán", "sitio", 30000]];
  const NOMBRE_HITO = { catedral: "Catedral", expiatorio: "Templo Expiatorio", basilica: "Basílica de Zapopan", puente: "Puente Matute Remus", cabanas: "Hospicio Cabañas", degollado: "Teatro Degollado", arcos: "Arcos Vallarta", minerva: "La Minerva", akron: "Estadio Akron", jalisco: "Estadio Jalisco" };
  let etiquetas = [], conNombres = true;
  const rotula = (t, c, x, y, z, lejos) => { const el = document.createElement("span"); el.className = "rot " + c; el.textContent = t; rotulos.append(el); return { el, x, y, z, lejos, w: el.offsetWidth }; };
  // un cerro o la orilla de la barranca lo tapa
  const tapado = (e) => { for (let i = 1; i < 24; i++) { const k = i / 24; if (altura(mez(ojo[0], e.x, k), mez(ojo[1], e.y, k)) > mez(ojo[2], e.z, k) + 12) return true; } return false; };
  const nombra = () => { const puestos = []; for (const e of etiquetas) { const p = conNombres && pantalla(e.x, e.y, e.z), d = p && Math.hypot(e.x - ojo[0], e.y - ojo[1], e.z - ojo[2]); let ok = p && d < e.lejos && p[0] > 8 && p[0] < ancho - e.w * .55 && p[1] > 24 && p[1] < alto - (chico ? 150 : 96);
      if (ok) ok = !tapado(e);
      if (ok) { const c = [p[0] - 12, p[1] - 15, p[0] + e.w + 6, p[1] + 13]; ok = c[2] < ancho - 4 && !puestos.some((q) => c[0] < q[2] && c[2] > q[0] && c[1] < q[3] && c[3] > q[1]); if (ok) puestos.push(c); }
      if (ok) e.el.style.transform = `translate(${p[0].toFixed(1)}px,${p[1].toFixed(1)}px)`; if (ok !== e.ok) { e.el.classList.toggle("ve", !!ok); e.ok = ok; } } };

  // ---- vuelos ----
  // lugar o [x, y], distancia, rumbo y altura en grados
  const VISTAS = { inicio: ["Guadalajara", 5200, -28, 27], ciudad: [[-1000, -6500], 33000, 180, 33], centro: ["Guadalajara", 1500, 25, 26], catedral: [[163, 789], 175, 68, 13, 24], andares: ["Andares", 1500, 60, 22], colomos: ["Los Colomos", 1700, -70, 26], barranca: ["Barranca de Huentitán", 4700, -140, 24],
    ahogado: ["Presa El Ahogado", 4200, 165, 22], pintas: ["Presa de las Pintas", 2300, -20, 26], pp1: ["Potabilizadora 1, Miravalle", 1100, -30, 32], pp2: ["Potabilizadora 2, Las Huertas", 1100, 20, 32], pp3: ["Potabilizadora 3, San Gaspar", 1300, 60, 28], pp4: ["Potabilizadora 4, Toluquilla", 1100, 160, 32] };
  const RUTA = ["barranca", "colomos", "andares", "centro", "pp1", "pintas", "ahogado", "ciudad"];
  let vuelo = null, paseo = -1; const gr = Math.PI / 180;
  const destino = (v) => { const [l, d, r, a, h = 0] = VISTAS[v], p = typeof l === "string" ? IDX.lugares[l] : l; return { x: p[0], y: p[1], d: d * (alto > ancho ? 1.15 : 1), r: r * gr, a: a * gr, h }; };
  const vuela = (v, s) => { const b = destino(v), a = { ...cam }; b.r = a.r + Math.atan2(Math.sin(b.r - a.r), Math.cos(b.r - a.r)); if (quieto.matches) { Object.assign(cam, b); vuelo = null; pausa = performance.now() + 6500; sucio = true; return; }
    const D = Math.hypot(b.x - a.x, b.y - a.y); vuelo = { a, b, t0: performance.now(), s: s || lim(1600 + D * .22, 1800, 5200), alto: Math.max(0, D * .55 - Math.max(a.d, b.d) * .5) }; sucio = true; };
  const marca = (v) => document.querySelectorAll("[data-vista]").forEach((b) => { const si = b.dataset.vista === v; b.setAttribute("aria-pressed", si); if (si) { const q = b.parentNode; q.scrollTo({ left: b.offsetLeft - (q.clientWidth - b.offsetWidth) / 2, behavior: quieto.matches ? "auto" : "smooth" }); } });
  const bPaseo = $("#paseo"), detiene = () => { if (paseo < 0 && !vuelo) return; vuelo = null; paseo = -1; bPaseo.setAttribute("aria-pressed", "false"); };
  const sigue = () => { if (paseo < 0) return; const v = RUTA[paseo % RUTA.length]; paseo++; marca(v); vuela(v, 6500); };

  let antes = 0, nReparte = 0, nCuadros = 0, lento = 0, DPR = Math.min(devicePixelRatio || 1, Q.dpr), pausa = 0;
  const mide = () => { escena.style.setProperty("--cab", Math.round(escena.getBoundingClientRect().top + scrollY) + "px"); ancho = escena.clientWidth; alto = escena.clientHeight; lienzo.width = Math.round(ancho * DPR); lienzo.height = Math.round(alto * DPR); sucio = true; };
  const cuadro = (t) => { requestAnimationFrame(cuadro); if (!IDX || document.hidden || gl.isContextLost()) return; const dt = Math.min(100, t - antes); antes = t; let mueve = false;
    if (vuelo) { const k = lim((t - vuelo.t0) / vuelo.s, 0, 1), e = suave(k); for (const c of ["x", "y", "r", "a", "h"]) cam[c] = mez(vuelo.a[c], vuelo.b[c], e); cam.d = Math.exp(mez(Math.log(vuelo.a.d), Math.log(vuelo.b.d), e)) + vuelo.alto * Math.sin(Math.PI * e); mueve = true; if (k >= 1) { vuelo = null; pausa = t + 3200; } }
    else if (paseo >= 0) { if (!quieto.matches) { cam.r += dt * .00005; mueve = true; } if (t > pausa) sigue(); }
    if (teclas.size) { const v = cam.d * dt * .0007, g = dt * .0012, s = Math.sin(cam.r), c = Math.cos(cam.r); const ir = (a, b) => { cam.x += (c * a + s * b) * v; cam.y += (-s * a + c * b) * v; };
      for (const q of teclas) { if (q === "ArrowUp") ir(0, 1); if (q === "ArrowDown") ir(0, -1); if (q === "ArrowLeft") ir(-1, 0); if (q === "ArrowRight") ir(1, 0); if (q === "q") cam.r -= g; if (q === "e") cam.r += g; if (q === "r") cam.a += g * .6; if (q === "f") cam.a -= g * .6; if (q === "+" || q === "=") cam.d *= 1 - g; if (q === "-") cam.d *= 1 + g; } mueve = true; }
    if (noche !== nocheA) { noche = quieto.matches ? nocheA : lim(noche + Math.sign(nocheA - noche) * dt / 900, 0, 1); mueve = true; }
    if (!mueve && !sucio) return; sucio = false; coloca(); if (t - nReparte > 140 || !mueve) { reparte(); nReparte = t; } else for (const L of losas) L.vista = seVe(L.x, L.y - LADO, L.x + LADO, L.y, L.z - 400, L.z + 700);
    if (pinta(t)) sucio = true; nombra(); aguja.style.transform = `rotate(${-cam.r}rad)`; estado.hidden = !faltan;
    // si el equipo no alcanza, se dibuja con menos pixeles
    if (mueve && ++nCuadros > 40) { lento = lento * .95 + dt * .05; if (lento > 40 && DPR > 1) { DPR = Math.max(1, DPR * .75); lento = 16; nCuadros = 0; mide(); } } };

  // ---- controles ----
  const aguja = $("#aguja"), estado = $("#estado"), teclas = new Set(), dedos = new Map(); let gira = false, junta = null, toma = null;
  const local = (e) => { const r = lienzo.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  const acerca = (k, p) => { const a = p && enSuelo(...p); const d = cam.d; cam.d = lim(cam.d * k, CERCA, 60000); if (a) { const q = 1 - cam.d / d; cam.x += (a[0] - cam.x) * q; cam.y += (a[1] - cam.y) * q; } sucio = true; };
  lienzo.addEventListener("pointerdown", (e) => { detiene(); marca(""); lienzo.setPointerCapture(e.pointerId); dedos.set(e.pointerId, local(e)); gira = e.button === 2 || e.ctrlKey || e.shiftKey; toma = null; junta = null; lienzo.focus({ preventScroll: true }); });
  lienzo.addEventListener("pointermove", (e) => { if (!dedos.has(e.pointerId)) return; const p = local(e), q = dedos.get(e.pointerId); dedos.set(e.pointerId, p);
    if (dedos.size === 1) { if (gira) { cam.r += (p[0] - q[0]) * .005; cam.a += (p[1] - q[1]) * .004; } else { toma = toma || enSuelo(...q); const b = toma && enSuelo(...p); if (b) { cam.x += lim(toma[0] - b[0], -cam.d, cam.d); cam.y += lim(toma[1] - b[1], -cam.d, cam.d); coloca(); } else { const s = cam.d * .0012, dx = (q[0] - p[0]) * s, dy = (p[1] - q[1]) * s; cam.x += Math.cos(cam.r) * dx + Math.sin(cam.r) * dy; cam.y += -Math.sin(cam.r) * dx + Math.cos(cam.r) * dy; } } }
    else if (dedos.size === 2) { const [a, b] = [...dedos.values()], n = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), g: Math.atan2(b[1] - a[1], b[0] - a[0]), x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2 };
      if (junta) { acerca(junta.d / Math.max(20, n.d), [n.x, n.y]); cam.r -= Math.atan2(Math.sin(n.g - junta.g), Math.cos(n.g - junta.g)); cam.a += (n.y - junta.y) * .005; } junta = n; } sucio = true; });
  for (const c of ["pointerup", "pointercancel", "lostpointercapture"]) lienzo.addEventListener(c, (e) => { dedos.delete(e.pointerId); junta = null; toma = null; });
  lienzo.addEventListener("contextmenu", (e) => e.preventDefault());
  lienzo.addEventListener("wheel", (e) => { e.preventDefault(); detiene(); marca(""); acerca(Math.exp(lim(e.deltaY * (e.deltaMode ? 24 : 1), -240, 240) * (e.ctrlKey ? .008 : .0016)), local(e)); }, { passive: false });
  lienzo.addEventListener("dblclick", (e) => acerca(.5, local(e)));
  lienzo.addEventListener("keydown", (e) => { const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; if (e.metaKey || e.ctrlKey || e.altKey || !["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "q", "e", "r", "f", "+", "=", "-"].includes(k)) return; e.preventDefault(); detiene(); teclas.add(k); });
  addEventListener("keyup", (e) => { const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; for (const q of k === "+" || k === "=" ? ["+", "="] : [k]) teclas.delete(q); }); addEventListener("blur", () => teclas.clear());
  const bNoche = $("#noche"); const ponNoche = (n) => { nocheA = n ? 1 : 0; bNoche.setAttribute("aria-pressed", !!n); escena.classList.toggle("de-noche", !!n); sucio = true; };
  bNoche.addEventListener("click", () => ponNoche(!nocheA));
  $("#nombres").addEventListener("click", (e) => { conNombres = !conNombres; e.currentTarget.setAttribute("aria-pressed", conNombres); sucio = true; });
  $("#mas").addEventListener("click", () => { detiene(); acerca(.6); }); $("#menos").addEventListener("click", () => { detiene(); acerca(1.6); });
  $("#norte").addEventListener("click", () => { detiene(); cam.r = 0; sucio = true; });
  bPaseo.addEventListener("click", () => { if (paseo >= 0) { detiene(); return; } paseo = 0; bPaseo.setAttribute("aria-pressed", "true"); sigue(); });
  document.querySelectorAll("[data-vista]").forEach((b) => b.addEventListener("click", () => { detiene(); marca(b.dataset.vista); vuela(b.dataset.vista); }));
  lienzo.addEventListener("webglcontextlost", (e) => { e.preventDefault(); falla("El dibujo se detuvo. Recarga la página para volver a verlo."); });
  new ResizeObserver(mide).observe(escena); document.addEventListener("visibilitychange", () => { sucio = true; antes = performance.now(); });

  // ---- arranque ----
  (async () => {
    IDX = null; const idx = await (await pide("/ciudad/indice.json", { cache: "no-cache" })).json(); V = "?v=" + idx.version; const [rel, tb, tf] = await Promise.all([abre("/ciudad/relieve.gz" + V), textura("/ciudad/base.jpg" + V), textura("/ciudad/fuera.jpg" + V)]);
    Tbase = tb; Tfuera = tf; const b = new Uint8Array(rel); let o = 0;
    const malla = ({ w, h }) => { const n = w * h, z = new Uint16Array(n), f = new Float32Array(n); for (let j = 0, k = 0; j < h; j++) for (let i = 0; i < w; i++, k++) { const d = b[o + k] | b[o + n + k] << 8; z[k] = d + (i ? z[k - 1] : j ? z[k - w] : 0); f[k] = z[k] / 10; } o += 2 * n; return f; };
    const sube = (d, w, h) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R32F, w, h, 0, gl.RED, gl.FLOAT, d); for (const p of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, p, gl.NEAREST); return t; };
    Zd = malla(idx.denso); Tz = sube(Zd, idx.denso.w, idx.denso.h); Tzf = sube(malla(idx.fuera), idx.fuera.w, idx.fuera.h);
    Tl = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, Tl); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 408, 400, 0, gl.RED, gl.UNSIGNED_BYTE, b.subarray(o)); for (const p of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, p, gl.LINEAR);
    IDX = idx; const hay = new Map(idx.losas.map((l) => [l[0] + "-" + l[1], l]));
    for (let j = 0; j < 24; j++) for (let i = 0; i < 25; i++) { const l = hay.get(i + "-" + j), x = OX0 + i * LADO - idx.origen[0], y = OY1 - j * LADO - idx.origen[1], an = i === 24 ? 1000 : LADO; losas.push({ i, j, x, y, ancho: an, z: altura(x + 1000, y - 1000), n: l ? l[2] : 0, fino: l ? l[3] : 0, dist: 1e9 }); }
    // los monumentos no detienen el arranque: si fallan, queda la ciudad sin ellos
    pide("/hitos/hitos.json", { cache: "no-cache" }).then((r) => r.json()).then(async (h) => { VH = "?v=" + h.version; const lj = await abre("/hitos/lejos.gz" + VH), s = Q.talla;
      for (const [k, H] of Object.entries(h.hitos)) hitos.push(Object.assign(H, { z: altura(H.x, H.y), k: new Float32Array(240), dist: 1e9, baja: (c) => c === "pg" ? abre(`/hitos/${k}.gz${VH}`).then((b) => { H.g = leeHito(H, b); }) : textura(`/hitos/${k}-${c[1]}${s}.webp${VH}`).then((t) => { H[c[1]] = t; }) }));
      for (const H of hitos) H.tramas.forEach((r, i) => { const [l, a, j, tipo, ...q] = r, o = i * 20, m = q.slice(9); H.k.set([l, a, j, tipo, q[0], q[1], q[2], m.length ? m[0] : 0, q[3], q[4], q[5], 0, q[6], q[7], q[8], 0, ...(m.length ? m.slice(1) : [1, 1, 1]), 0], o); });
      for (const [k, S] of Object.entries(h.parches)) parches.push(Object.assign(S, { z: altura(S.x, S.y), r: Math.hypot(S.l, S.w) / 2, dist: 1e9, baja: (c) => textura(`/hitos/${k}-${c[1] === "d" ? "s" : "z"}${s}.webp${VH}`).then((t) => { S[c[1]] = t; S.nace = S.nace || performance.now(); }) }, parche(S)));
      leeLejos(lj); for (const [k, H] of Object.entries(h.hitos)) etiquetas.unshift(rotula(NOMBRE_HITO[k], "sitio hito", H.x + (H.rx || 0), H.y + (H.ry || 0), H.z + H.alto + 5, 7000)); sucio = true; }).catch((e) => console.warn(e.message));
    etiquetas = NOMBRES.map(([k, t, c, lejos]) => { const [x, y] = idx.lugares[k]; return rotula(chico ? t.replace("Potabilizadora", "Planta") : t, c, x, y, altura(x, y) + (c === "sitio" ? 60 : 8), lejos); });
    gl.enable(gl.DEPTH_TEST); gl.clearColor(.86, .88, .85, 1); const h = decodeURIComponent(location.hash.slice(1)); Object.assign(cam, destino(VISTAS[h] ? h : "inicio")); if (VISTAS[h]) marca(h);
    mide(); if (gl.isContextLost()) return; aviso.hidden = true; escena.classList.add("lista"); requestAnimationFrame(cuadro);
    // para revisar la página: scripts y capturas
    window.__ciudad = { cam, hitos, parches, vuela, ponNoche, pinta: () => { sucio = true; }, estado: () => ({ faltan, vivos, losas: losas.filter((L) => L.g).length, suelos: losas.filter((L) => L.t).length, lento, DPR, error: gl.getError(), cam: { ...cam } }) };
  })().catch((e) => { console.error(e); falla("No se pudo cargar la ciudad. Revisa tu conexión y recarga la página."); });
})();
