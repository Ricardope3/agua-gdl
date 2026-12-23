const PALETAS = {
 "talavera": {"nombre":"Talavera: cobalto y crema","pinta":0.94,"luz":[0,15,40,70,100,130,160,190,215,255],"color":[[9,11,17],[11,21,54],[14,38,116],[32,70,169],[50,102,222],[86,135,222],[126,166,216],[188,194,178],[224,213,171],[242,236,217]]},
};
/* El grano de experiments/animacion/filtro-grano/film.html. Si cambias el filtro allá, cámbialo aquí.
   Los números de arranque son el ajuste «Talavera suave» que Ricardo guardó en el taller (21 dic 2026). */
const GRANO = { fuerza: .71, punto: 6, angulo: 30, ruido: 1.35, grumo: 1, orilla: 1.18, luces: 1.75, sombras: .38, motas: .078, semilla: 23 };
const LUZ = { contraste: 1.37, brillo: -.9, recorte: 1.2, desenfoque: 1.5, tope: 3.45 };
const COLOR = { paleta: "talavera", cubre: .47, intensidad: 1, sombras: 1, medios: 1, luces: 1, giro: 0 };
const $cv = document.getElementById("cv"), N = 1024, gl = $cv.getContext("webgl2", { alpha: false, antialias: false, preserveDrawingBuffer: true });
const VERT = `#version 300 es
void main() { gl_Position = vec4(vec2(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1.), 0., 1.); }`;
const CABEZA = `#version 300 es
precision highp float; precision highp sampler2D; out vec4 o; const vec3 LUM = vec3(.299, .587, .114);
`;
const BLUR = CABEZA + `uniform sampler2D foto; uniform vec2 paso; uniform float s; uniform bool voltea;
void main() { ivec2 z = textureSize(foto, 0), p = ivec2(gl_FragCoord.xy); if (voltea) p.y = z.y - 1 - p.y; vec3 c = vec3(0.); float w = 0.; int R = s > .01 ? int(ceil(3.5 * s)) : 0;
  for (int i = -R; i <= R; i++) { float k = R == 0 ? 1. : exp(-float(i * i) / (2. * s * s)); c += k * texelFetch(foto, clamp(p + i * ivec2(paso), ivec2(0), z - 1), 0).rgb; w += k; } o = vec4(c / w, 1.); }`;
const FINAL = CABEZA + `uniform sampler2D foto, ruidos, cortes, rampa; uniform vec2 tam; uniform float k, F, ang, N, lo, hi; uniform bool hay, crudo;
uniform float fuerza, ruido, orilla, luces, sombras, motas, contraste, brillo, tope, cubre, intensidad, cs, cm, cl, giro;
vec3 lg(vec3 a) { a = clamp(a, .004, .996); return log(a / (1. - a)); } float lg(float a) { a = clamp(a, .004, .996); return log(a / (1. - a)); }
vec3 sg(vec3 x) { return 1. / (1. + exp(-x)); } float sg(float x) { return 1. / (1. + exp(-x)); }
void main() { vec2 p = vec2(gl_FragCoord.x, tam.y * k - gl_FragCoord.y) / k, x = p - .5; vec3 a = texture(foto, vec2(p.x, tam.y - p.y) / tam).rgb;
  if (crudo) { o = vec4(a, 1.); return; }
  a = clamp((a - lo) / max(hi - lo, .2), 0., 1.); a = sg(min(lg(a) * contraste + brillo, vec3(tope)));
  /* los puntos oscuros crecen conforme la foto se oscurece */
  vec4 n = texture(ruidos, (x + .5) / N); vec2 u = vec2(cos(ang), sin(ang)) * F; float g = cos(6.2831853 * dot(u, x)) + cos(6.2831853 * dot(vec2(u.y, -u.x), x)) + ruido * n.a;
  float L = lg(dot(a, LUM)), claro = clamp(sg(L > 0. ? L * luces : L * sombras), .004, .985), corte = texture(cortes, vec2((claro * 256. + .5) / 257., .5)).r, tinta = sg((g - corte) / orilla);
  a = sg(lg(a) + fuerza * ((1. - claro) - tinta)); float Y = dot(a, LUM);
  vec3 c = mix(vec3(10., 11., 12.), vec3(228., 236., 238.), a) / 255.; if (hay) c = mix(c, texture(rampa, vec2((Y * 255. + .5) / 256., .5)).rgb, cubre);
  float s = 1. - smoothstep(.12, .45, Y), l = smoothstep(.5, .85, Y), y = dot(c, LUM); vec3 d = (c - y) * intensidad * (s * cs + l * cl + (1. - s - l) * cm);
  if (giro != 0.) { float I = dot(d, vec3(.596, -.274, -.322)), Q = dot(d, vec3(.211, -.523, .312)), C = cos(giro), S = sin(giro), i = I * C - Q * S, j = I * S + Q * C; d = vec3(.956 * i + .621 * j, -.272 * i - .647 * j, -1.106 * i + 1.703 * j); }
  o = vec4(y + d + motas * n.rgb, 1.); }`;

/* ---------- la tarjeta de video ---------- */
function programa(f) { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, f]]) { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); gl.attachShader(p, x); }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const l = {}; return { p, u: n => l[n] ??= gl.getUniformLocation(p, n) }; }
function textura(filtro = gl.LINEAR, orilla = gl.CLAMP_TO_EDGE) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, filtro], [gl.TEXTURE_MAG_FILTER, filtro], [gl.TEXTURE_WRAP_S, orilla], [gl.TEXTURE_WRAP_T, orilla]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return t; }
const llena = (t, w, h, d) => { gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.FLOAT, d); };
const usa = (P, texs) => { gl.useProgram(P.p); Object.entries(texs).forEach(([n, t], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(P.u(n), i); }); gl.activeTexture(gl.TEXTURE0); };

/* ---------- el ruido: un mosaico de N × N que se repite sin costura ---------- */
const azar = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const COS = new Float32Array(N / 2).map((_, i) => Math.cos(2 * Math.PI * i / N)), SEN = COS.map((_, i) => Math.sin(2 * Math.PI * i / N)), REV = new Uint16Array(N).map((_, i) => { let r = 0; for (let b = 1; b < N; b <<= 1) { r = r << 1 | i & 1; i >>= 1; } return r; });
const fr = new Float32Array(N), fi = new Float32Array(N);
function fft(R, I, de, salto) { for (let i = 0; i < N; i++) { const j = de + REV[i] * salto; fr[i] = R[j]; fi[i] = I[j]; }
  for (let m = 1; m < N; m <<= 1) { const e = N / (2 * m); for (let k = 0; k < m; k++) { const c = COS[k * e], s = SEN[k * e]; for (let i = k; i < N; i += 2 * m) { const j = i + m, x = fr[j] * c - fi[j] * s, y = fr[j] * s + fi[j] * c; fr[j] = fr[i] - x; fi[j] = fi[i] - y; fr[i] += x; fi[i] += y; } } }
  for (let i = 0; i < N; i++) { const j = de + i * salto; R[j] = fr[i]; I[j] = fi[i]; } }
/* Dos ruidos de una vez (la parte real y la imaginaria), con las frecuencias que pide respuesta(f) y desviación 1. */
function ruido2(semilla, respuesta) { const r = azar(semilla), R = new Float32Array(N * N), I = new Float32Array(N * N); let e = 0;
  for (let y = 0; y < N; y++) { const fy = Math.min(y, N - y) / N; for (let x = 0; x < N; x++) { const fx = Math.min(x, N - x) / N, a = respuesta(Math.sqrt(fx * fx + fy * fy)); if (a < 1e-4) continue; const m = a * Math.sqrt(-2 * Math.log(1 - r())), g = 2 * Math.PI * r(), i = y * N + x; R[i] = m * Math.cos(g); I[i] = m * Math.sin(g); e += a * a; } }
  R[0] = I[0] = 0; for (let i = 0; i < N; i++) fft(R, I, i * N, 1); for (let i = 0; i < N; i++) fft(R, I, i, N); const d = 1 / Math.sqrt(e); for (let i = 0; i < N * N; i++) { R[i] *= d; I[i] *= d; } return [R, I]; }

/* ---------- lo que se calcula solo cuando cambia algo suyo ---------- */
const hecho = {}, si = (k, v, f) => { v = JSON.stringify(v); if (hecho[k] !== v) { f(); hecho[k] = v; } };
let W = 1080, H = 1920, K = 1, blur, final, T = {}, fb, mosaico, limites = [0, 1], histo;
const MOTA = 1.8 * .5493;   // 1.8 por la desviación que le queda a un ruido parejo tras un desenfoque de medio pixel, como en filtro.py
function prepara() {
  if (!gl) throw new Error("Este navegador no tiene WebGL 2.");
  if (!gl.getExtension("EXT_color_buffer_float")) throw new Error("Esta tarjeta de video no puede con el filtro.");
  blur = programa(BLUR); final = programa(FINAL); fb = gl.createFramebuffer(); gl.bindVertexArray(gl.createVertexArray());
  T.foto = textura(gl.NEAREST); T.a = textura(); T.b = textura(); llena(T.a, W, H, null); llena(T.b, W, H, null); T.ruidos = textura(gl.LINEAR, gl.REPEAT); T.cortes = textura(); T.rampa = textura();
  mosaico = new Float32Array(N * N * 4); const s = f => Math.exp(-2 * (Math.PI * .5 * f) ** 2), [r, g] = ruido2(3, s), [b] = ruido2(4, s); for (let i = 0; i < N * N; i++) { mosaico[4 * i] = r[i] * MOTA; mosaico[4 * i + 1] = g[i] * MOTA; mosaico[4 * i + 2] = b[i] * MOTA; } }
function pasa(P, a, w, h) { gl.bindFramebuffer(gl.FRAMEBUFFER, a ? fb : null); if (a) gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, a, 0); gl.viewport(0, 0, w, h); gl.drawArrays(gl.TRIANGLES, 0, 3); }
/* La foto desenfocada queda en T.b, de cabeza como le gusta a WebGL. */
function desenfoca(s) { usa(blur, { foto: T.foto }); gl.uniform1f(blur.u("s"), s); gl.uniform2f(blur.u("paso"), 1, 0); gl.uniform1i(blur.u("voltea"), 1); pasa(blur, T.a, W, H); usa(blur, { foto: T.a }); gl.uniform2f(blur.u("paso"), 0, 1); gl.uniform1i(blur.u("voltea"), 0); pasa(blur, T.b, W, H); }
/* El histograma de lo que quedó en T.b, en histo. Tarda: hay que traerse el cuadro entero de la tarjeta. */
function mideLuz() { gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, T.b, 0);
  const d = new Float32Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.FLOAT, d); histo = new Uint32Array(4096); for (let i = 0; i < d.length; i += 4) histo[Math.max(0, Math.min(4095, Math.round((.299 * d[i] + .587 * d[i + 1] + .114 * d[i + 2]) * 4095)))]++; }
function percentil(p) { const m = W * H * p / 100; let s = 0; for (let i = 0; i < 4096; i++) if ((s += histo[i]) >= m) return i / 4095; return 1; }
const F = () => 1 / Math.max(2, GRANO.punto);
function ruidos() { const f0 = .133 / .149 * F() / Math.max(.1, GRANO.grumo), bw = .11 / .149 * F() / Math.max(.1, GRANO.grumo), [n] = ruido2(Math.round(GRANO.semilla) * 7919, f => Math.exp(-(((f - f0) / bw) ** 2) / 2)); for (let i = 0; i < N * N; i++) mosaico[4 * i + 3] = n[i]; llena(T.ruidos, N, N, mosaico); }
/* Dónde cortar la trama para que quede sin tinta la parte que se pide: sus cuantiles. */
function cortes() { const m = 131072, r = azar(11), g = new Float32Array(m), u = F(), a = GRANO.angulo * Math.PI / 180, c = Math.cos(a) * u, s = Math.sin(a) * u; for (let i = 0; i < m; i++) { const x = r() * N | 0, y = r() * N | 0; g[i] = Math.cos(2 * Math.PI * (c * x + s * y)) + Math.cos(2 * Math.PI * (s * x - c * y)) + GRANO.ruido * mosaico[4 * (y * N + x) + 3]; } g.sort();
  const d = new Float32Array(257 * 4); for (let i = 0; i < 257; i++) d[4 * i] = g[Math.round(i / 256 * (m - 1))]; llena(T.cortes, 257, 1, d); }
function rampa(p) { const d = new Float32Array(256 * 4); for (let i = 0, j = 0; i < 256; i++) { while (j < p.luz.length - 2 && i > p.luz[j + 1]) j++; const t = Math.max(0, Math.min(1, (i - p.luz[j]) / (p.luz[j + 1] - p.luz[j]))); for (let c = 0; c < 3; c++) d[4 * i + c] = (p.color[j][c] + (p.color[j + 1][c] - p.color[j][c]) * t) / 255; } llena(T.rampa, 256, 1, d); }

/* Pinta en #cv una foto (un lienzo de W × H). llave: cambia cuando cambia la foto o su encuadre.
   luz: los cuadros de un video, y los de una foto que se acerca, llevan la misma, y se quedan con la del primero que se pintó: medida en cada uno, parpadearía. */
function pintaGrano(foto, llave, luz = llave) { const G = GRANO, p = PALETAS[COLOR.paleta] || PALETAS.natural, hay = p.luz.length > 1;
  si("foto", llave, () => { gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.bindTexture(gl.TEXTURE_2D, T.foto); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, foto()); });
  si("desenfoque", [llave, LUZ.desenfoque], () => desenfoca(LUZ.desenfoque)); si("limites", [luz, LUZ.desenfoque, LUZ.recorte], () => { mideLuz(); limites = [percentil(LUZ.recorte), percentil(100 - LUZ.recorte)]; });
  si("ruidos", [G.punto, G.grumo, G.semilla], ruidos); si("cortes", [G.punto, G.grumo, G.semilla, G.angulo, G.ruido], cortes); if (hay) si("rampa", [p.luz, p.color], () => rampa(p));
  usa(final, { foto: T.b, ruidos: T.ruidos, cortes: T.cortes, rampa: T.rampa }); gl.uniform2f(final.u("tam"), W, H); gl.uniform1i(final.u("hay"), hay); gl.uniform1i(final.u("crudo"), 0);
  const v = { k: K, F: F(), ang: G.angulo * Math.PI / 180, N, lo: limites[0], hi: limites[1], fuerza: G.fuerza, ruido: G.ruido, orilla: Math.max(.02, G.orilla), luces: G.luces, sombras: G.sombras, motas: G.motas, contraste: LUZ.contraste, brillo: LUZ.brillo, tope: LUZ.tope,
    cubre: Math.min(1, COLOR.cubre * p.pinta), intensidad: COLOR.intensidad, cs: COLOR.sombras, cm: COLOR.medios, cl: COLOR.luces, giro: COLOR.giro * Math.PI / 180 };
  for (const n in v) gl.uniform1f(final.u(n), v[n]); pasa(final, null, $cv.width, $cv.height); }
