// Visor de /guadalajara-3d: la zona metropolitana en WebGL2, en losas de 2 km que se piden según dónde está la cámara.
// Los archivos de /ciudad los escribe experiments/ciudad-3d/hornea.py; aquí x va al este, y al norte y z arriba, en metros reales.
(() => {
  "use strict";
  const $ = (s) => document.querySelector(s);
  const lienzo = $("#lienzo"), escena = $("#escena"), aviso = $("#aviso"), rotulos = $("#rotulos");
  const gl = lienzo.getContext("webgl2", { antialias: true, alpha: false, stencil: true, powerPreference: "high-performance" });
  const falla = (t) => { aviso.textContent = t; aviso.hidden = false; escena.classList.add("sin-mapa"); };
  addEventListener("error", (e) => { if (/guadalajara-3d\.js/.test(e.filename) && !escena.classList.contains("lista")) falla("No se pudo dibujar la ciudad en este navegador. Actualízalo o prueba con otro."); });
  if (!gl || !window.DecompressionStream) { falla("Tu navegador no puede dibujar esta ciudad en 3D. Prueba con una versión reciente de Chrome, Safari, Firefox o Edge."); return; }
  const chico = matchMedia("(max-width: 760px), (pointer: coarse)").matches;
  const quieto = matchMedia("(prefers-reduced-motion: reduce)"); let andan = !quieto.matches; // lo que se mueve solo: el botón «Movimiento»
  // hasta dónde se piden edificios, suelo fino, calles y árboles (m), cuántas losas se guardan, y el tamaño del tapete y de las sombras
  // fino no debe pasar de entero: el suelo fino no trae pintados los techos de las casas que ya no se dibujan
  const Q = chico ? { ver: 6500, fino: 2100, entero: 2200, trazo: 2400, arbol: 1500, copa: 320, hoja: 90, trasto: 300, faro: 2400, losas: 50, suelos: 22, trazos: 26, dpr: 1.75, hito: 8, hitos: 3, talla: 1, tapete: 1024, charco: 512, sombra: 1024, sol: 1000 }
                  : { ver: 15000, fino: 4300, entero: 4500, trazo: 5000, arbol: 3200, copa: 650, hoja: 150, trasto: 650, faro: 5000, losas: 200, suelos: 56, trazos: 60, dpr: 2, hito: 13, hitos: 4, talla: 2, tapete: 2048, charco: 1024, sombra: 2048, sol: 2700 };
  const LADO = 2000, OX0 = 645000, OY1 = 2303000;
  const lim = (x, a, b) => Math.min(b, Math.max(a, x)), mez = (a, b, t) => a + (b - a) * t, suave = (t) => t * t * (3 - 2 * t);

  // ---- programas ----
  // La luz es la misma con que se hornean los monumentos (hitos/estudio.py): sol del suroeste a 40 grados y un cielo parejo
  const LUZ = `
    uniform float uN; uniform vec3 uCam;
    const vec3 SOL = vec3(-0.5693, -0.5126, 0.6428), KS = vec3(1.80, 1.62, 1.341), KC = vec3(.47, .46, .53);
    vec3 lin(vec3 c) { return pow(c, vec3(2.2)); }
    // todo es papel recortado: caras planas, dos tonos (al sol y en la sombra) y la fibra apenas marcada. nl, luz del sol en la cara; w, 1 si le da; ao, cielo que ve
    vec3 papel(vec3 a, float nl, float w, float ao) { float s = smoothstep(.02, .42, nl) * w; return a * mix(vec3(.72, .655, .685), vec3(1.03, 1.005, .965), s) * mix(.80, 1., ao); }
    float sube(float a, float b, float x) { x = clamp((x - a) / (b - a), 0., 1.); return x * x * (3. - 2. * x); }
    vec3 cielo(vec3 d) { float z = max(d.z, -d.z * uN); vec3 a = mix(vec3(.957, .922, .838), vec3(.905, .905, .862), 1. - exp(-z * 2.2)), t = mix(vec3(.96, .80, .64), vec3(.70, .62, .70), 1. - exp(-z * 3.)), n = mix(vec3(.300, .235, .300), vec3(.085, .095, .195), 1. - exp(-z * 6.)); return uN < .5 ? mix(a, t, uN * 2.) : mix(t, n, uN * 2. - 1.); }
    vec3 grado(vec3 c) { return clamp(c, 0., 1.); }
    vec3 bruma(vec3 s, vec3 p) { vec3 v = p - uCam; float d = length(v), f = 1. - exp(-pow(d / max(26000., uCam.z * 4.2), 1.25)); return grado(mix(s, cielo(vec3(v.xy / d, .015 + uN * .35 * max(0., -v.z / d))), f * .93)); }
    vec3 recorte(vec3 c) { float f = sube(-.01, .05, c.b - c.r), l; c = pow(max(c, 0.), vec3(.62)) * .97 + .02; l = dot(c, vec3(.30, .59, .11)); c = mix(vec3(l), c, 1.22) * vec3(1.05, 1., .92); return clamp(mix(c, mix(vec3(.13, .42, .47), vec3(.72, .88, .86), l), f * .75), 0., 1.); }
    vec3 hora(vec3 dia, vec3 osc) { const vec3 T = vec3(1., .80, .70); return uN < .5 ? dia * mix(vec3(1.), T, uN * 2.) : mix(dia * T, osc, uN * 2. - 1.); }
    vec3 noche(vec3 c) { return hora(c, c * vec3(.27, .29, .47)); }
    // los reflectores: lo que el horneado dejó alumbrado de noche brilla en ámbar, como en las fotos; lo oscuro sigue oscuro. t: lo más frío que puede quedar
    vec3 foco(vec3 n, float t) { return mix(n, 1.06 * (1. - exp(-n * mix(vec3(2.7), vec3(3.9, 2.45, 1.05), max(t, sube(.0, .09, n.r - n.b))))), sube(.03, .27, dot(n, vec3(.35, .5, .15)))); }
    float azar(vec2 p) { vec3 q = fract(p.xyx * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
    float grano(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(azar(i), azar(i + vec2(1., 0.)), f.x), mix(azar(i + vec2(0., 1.)), azar(i + 1.), f.x), f.y); }`;
  // sombras: dos mapas de profundidad vistos desde el sol, uno cerca de la cámara y otro alrededor
  const SOMBRA = `
    uniform highp sampler2D uS0, uS1; uniform mat4 uM0, uM1; uniform vec4 uSk;
    // se compara a mano, con nueve muestras: con sampler2DShadow, en Safari de iPhone todo salía en sombra
    float prueba(highp sampler2D t, vec3 q, float e) { vec2 p = q.xy / e, b = floor(p), f = p - b; vec3 x = vec3(1. - f.x, 1., f.x), y = vec3(1. - f.y, 1., f.y); float s = 0.;
      for (int j = 0; j < 3; j++) for (int i = 0; i < 3; i++) s += x[i] * y[j] * step(q.z, textureLod(t, (b + vec2(i, j) - .5) * e, 0.).r); return s * .25; }
    // 1 al sol y 0 en la sombra; fuera de los mapas, lo que diga w
    float solea(vec3 p, vec3 n, float w) { vec3 q = (uM0 * vec4(p + n * uSk.x, 1.)).xyz, r = (uM1 * vec4(p + n * uSk.y, 1.)).xyz; float f = sube(1., .9, max(abs(q.x), abs(q.y))), g = sube(1., .86, max(abs(r.x), abs(r.y)));
      if (g > 0. && f < 1.) w = mix(w, prueba(uS1, r * .5 + .5, uSk.w), g); if (f > 0.) w = mix(w, prueba(uS0, q * .5 + .5, uSk.z), f); return w; }`;
  // luz de los faroles en el piso, de noche: una imagen por cada nivel del tapete
  const FAROL = `
    uniform sampler2D uF0, uF1, uF2; uniform vec3 uGc[3]; const vec3 KF = vec3(1., .86, .65);
    float farol(vec2 p, float w) { vec2 q = (p - uGc[0].xy) * uGc[0].z, r = (p - uGc[1].xy) * uGc[1].z, t = (p - uGc[2].xy) * uGc[2].z; float f = sube(.5, .46, max(abs(q.x), abs(q.y))), g = sube(.5, .46, max(abs(r.x), abs(r.y))), h = sube(.5, .44, max(abs(t.x), abs(t.y)));
      if (h > 0. && g < 1.) w = mix(w, textureLod(uF2, t + .5, 0.).r, h); if (g > 0. && f < 1.) w = mix(w, textureLod(uF1, r + .5, 0.).r, g); if (f > 0.) w = mix(w, textureLod(uF0, q + .5, 0.).r, f); return w; }`;
  const FIJOS = { uT: 0, uZ: 1, uL: 2, uE: 3, uK: 3, uS0: 4, uS1: 5, uG0: 6, uG1: 7, uG2: 8, uF0: 9, uF1: 10, uF2: 11, uC: 15, uBa: 12, uHu: 13 };
  // en dos tiempos, para que un programa largo se haga aparte mientras se sigue dibujando
  const encarga = (v, f) => { const p = gl.createProgram(), o = [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]].map(([t, s]) => { const o = gl.createShader(t); gl.shaderSource(o, "#version 300 es\nprecision highp float; precision highp int; precision highp sampler2D;\n" + s); gl.compileShader(o); gl.attachShader(p, o); return o; }); gl.linkProgram(p); return { p, o }; };
  const acaba = ({ p, o }) => {
    if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error(o.map((k) => gl.getShaderInfoLog(k)).join("") || gl.getProgramInfoLog(p));
    const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) || 0; gl.useProgram(p);
    for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i), k = a.name; u[k] = gl.getUniformLocation(p, k); if (k in FIJOS && [gl.SAMPLER_2D, gl.SAMPLER_2D_SHADOW, gl.UNSIGNED_INT_SAMPLER_2D].includes(a.type)) gl.uniform1i(u[k], FIJOS[k]); }
    return { p, u };
  };
  const compila = (v, f) => acaba(encarga(v, f));
  // ---- frentes ----
  // El plan de cada edificio, igual de lejos y de cerca: familia, crujías, pisos, tamaño del hueco típico y colores. La familia la reparte guadalajara-3d-fachadas.js losa por losa; antes de eso, sale de la altura
  // 1 centro, 2 portal, 3 moderno, 4 departamentos, 5 oficinas, 6 vidrio, 7 nave, 8 casa, 9 de tres pisos hecha por sus dueños, 10 comercio
  const PLAN = `
    uint revuelve(uint x) { x ^= x >> 16; x *= 0x7feb352du; x ^= x >> 15; x *= 0x846ca68bu; return x ^ (x >> 16); }
    float suerte(uint s, uint i) { return float(revuelve(s + i * 0x9e3779b9u) >> 8) / 16777216.; }
    float cubre(float x, float m, float e) { return clamp((min(x + .5 * e, m) - max(x - .5 * e, -m)) / e, 0., 1.); }
    float cubre2(vec2 x, vec2 m, vec2 e) { return cubre(x.x, m.x, e.x) * cubre(x.y, m.y, e.y); }
    vec3 muro(float q, float m, float h) {
      if (h > 26.) return q < .34 ? mix(vec3(.93, .89, .80), vec3(.84, .77, .66), m) : q < .56 ? mix(vec3(.60, .69, .69), vec3(.45, .58, .61), m) : q < .74 ? mix(vec3(.58, .57, .60), vec3(.46, .48, .54), m) : q < .90 ? mix(vec3(.76, .60, .48), vec3(.67, .48, .38), m) : vec3(.36, .42, .50);
      if (q < .34) return mix(vec3(.965, .93, .85), vec3(.91, .86, .755), m); if (q < .50) return mix(vec3(.89, .80, .655), vec3(.82, .71, .555), m); if (q < .60) return mix(vec3(.76, .705, .645), vec3(.655, .605, .565), m);
      if (q < .74) return mix(vec3(.83, .56, .43), vec3(.745, .455, .35), m); if (q < .81) return mix(vec3(.915, .755, .475), vec3(.865, .665, .385), m); if (q < .89) return mix(vec3(.89, .715, .615), vec3(.82, .615, .525), m);
      if (q < .93) return mix(vec3(.56, .70, .69), vec3(.41, .585, .60), m); if (q < .96) return mix(vec3(.70, .735, .55), vec3(.595, .66, .46), m); return mix(vec3(.46, .50, .56), vec3(.62, .33, .28), step(.5, m)); }
    // colores que van juntos, de cinco en cinco: muro, cantera oscura, cantera clara, acento y madera o fierro
    const vec3 JC[50] = vec3[50](vec3(.955, .925, .865), vec3(.60, .52, .45), vec3(.83, .76, .66), vec3(.60, .24, .215), vec3(.45, .28, .20), vec3(.945, .87, .72), vec3(.56, .46, .37), vec3(.80, .70, .56), vec3(.68, .43, .29), vec3(.37, .25, .19),
      vec3(.875, .665, .375), vec3(.78, .69, .56), vec3(.96, .92, .84), vec3(.62, .27, .21), vec3(.26, .38, .32), vec3(.66, .79, .805), vec3(.55, .42, .33), vec3(.82, .72, .60), vec3(.93, .88, .77), vec3(.45, .29, .21),
      vec3(.935, .74, .595), vec3(.62, .53, .44), vec3(.86, .78, .66), vec3(.72, .35, .25), vec3(.38, .26, .21), vec3(.64, .31, .27), vec3(.86, .79, .69), vec3(.965, .935, .875), vec3(.93, .80, .55), vec3(.93, .90, .83),
      vec3(.72, .82, .71), vec3(.80, .76, .66), vec3(.965, .94, .88), vec3(.36, .52, .42), vec3(.45, .31, .23), vec3(.915, .71, .65), vec3(.80, .71, .62), vec3(.965, .925, .86), vec3(.60, .28, .28), vec3(.40, .27, .22),
      vec3(.95, .80, .50), vec3(.63, .53, .43), vec3(.93, .87, .76), vec3(.70, .36, .24), vec3(.30, .37, .33), vec3(.82, .785, .745), vec3(.52, .47, .43), vec3(.73, .67, .60), vec3(.35, .46, .50), vec3(.32, .26, .23));
    const vec3 JM[40] = vec3[40](vec3(.945, .925, .885), vec3(.44, .42, .42), vec3(.975, .96, .93), vec3(.36, .60, .61), vec3(.27, .27, .29), vec3(.92, .85, .72), vec3(.48, .34, .27), vec3(.97, .93, .85), vec3(.76, .44, .32), vec3(.26, .24, .24),
      vec3(.66, .73, .64), vec3(.42, .49, .43), vec3(.93, .92, .86), vec3(.90, .63, .53), vec3(.24, .29, .27), vec3(.80, .785, .765), vec3(.46, .46, .48), vec3(.94, .93, .90), vec3(.93, .73, .38), vec3(.28, .29, .32),
      vec3(.84, .66, .45), vec3(.54, .39, .30), vec3(.95, .88, .77), vec3(.37, .49, .52), vec3(.30, .24, .21), vec3(.90, .69, .59), vec3(.56, .38, .33), vec3(.96, .92, .85), vec3(.44, .59, .56), vec3(.31, .27, .27),
      vec3(.74, .55, .45), vec3(.42, .33, .29), vec3(.93, .86, .76), vec3(.88, .79, .60), vec3(.25, .25, .27), vec3(.70, .76, .76), vec3(.36, .44, .48), vec3(.95, .945, .91), vec3(.85, .47, .33), vec3(.24, .29, .33));
    // gH, techo; gT, orilla de la pared; gL, largo; gNb crujías de gBw; planta baja de gFb y pisos de gFh, gNp en total; huecos típicos (medio tamaño y centro) arriba y abajo; gCa, 0 colinda, .5 da a un patio, 1 a la calle
    int gF; float gH, gT, gL, gBw, gNb, gFb, gFh, gNp, gCa; vec2 gVe, gVc, gBe, gBc; uint gSe; vec3 cM, cP, cP2, cX, cD;
    // ---- torres (más de 26 m): cada cara es un cuerpo grande cortado por una tira, entre un zócalo y un remate; vale igual de lejos y de cerca
    // qué es cada cuerpo: 0 muro con ventanas de a dos, 1 franjas, 2 aletas, 3 vidrio, 4 balcones, 5 retícula de dos pisos, 6 ranura con costillas, 7 celosía, 8 liso, 9 liso de color
    int hA, hB, zT; float hN, hW, hU, hC, hP, hQ, hG, zA, zB, zW, zN; bool hD, hM, gLa; vec3 cG, hV, hL;
    void cuerpo(float x) { float k = clamp(floor(x / hW), 0., hN - 1.), f = clamp(x - k * hW, 0., hW); if (hM) { zA = k * hW; zB = zA + hW; f = suerte(gSe + uint(int(k)) * 313u, 8u); zT = f < .26 ? 8 : f < .42 ? 7 : f < .62 ? 3 : f < .76 ? 9 : f < .90 ? 2 : 1; return; } float a = (hC - .5 * hU) * hW, b = a + hU * hW, l = b, r = hW; bool im = mod(k, 2.) > .5; if (im) f = hW - f; zT = hA; if (f < a) { l = 0.; r = a; } else if (f < b) { l = a; r = b; zT = hB; } zA = k * hW + (im ? hW - r : l); zB = k * hW + (im ? hW - l : r); }
    void crujias(float b) { zN = max(1., floor((zB - zA) / b + .5)); zW = (zB - zA) / zN; }
    bool macizo(float b, float i) { return hD && suerte(gSe + uint(int(floor(b * .5) + zA)) * 71u + uint(int(i + 3.)) * 1259u, 41u) < .30; } // en las franjas quebradas, el tramo que va tapado
    float raya(float x, float paso, float g, float e) { x = abs(fract(x / paso + .5) - .5) * paso; return mix(cubre(x, g, e), 2. * g / paso, sube(.5, 1., e / paso)); } // rayas de medio grueso g cada paso
    void planTorre(float H, float L, uint s) { float t = suerte(s, 2u), c = suerte(s, 3u), g = suerte(s, 4u), u = suerte(s, 5u), x = suerte(s, 6u), n = suerte(s, 9u);
      cM = c < .42 ? vec3(.955, .935, .89) : c < .60 ? vec3(.925, .865, .75) : c < .72 ? vec3(.81, .82, .80) : c < .82 ? vec3(.86, .745, .60) : c < .90 ? vec3(.78, .53, .41) : c < .94 ? vec3(.53, .30, .28) : vec3(.55, .63, .66);
      cP2 = mix(cM, vec3(.985, .965, .925), c < .72 ? .6 : .85); cP = cM * vec3(.60, .58, .58); cX = x < .34 ? vec3(.79, .46, .33) : x < .52 ? vec3(.90, .70, .38) : x < .74 ? vec3(.60, .42, .30) : x < .88 ? vec3(.30, .52, .53) : vec3(.45, .47, .48); cD = cP;
      cG = g < .28 ? vec3(.42, .65, .67) : g < .50 ? vec3(.52, .69, .79) : g < .66 ? vec3(.36, .58, .51) : g < .80 ? vec3(.26, .41, .57) : g < .93 ? vec3(.37, .44, .48) : vec3(.56, .46, .36);
      hN = max(1., floor(L / 38. + .5)); hW = L / hN; hU = hC = 0.; hB = 6; hD = u > .5; float w = 0., d = .5;
      if (t < .22) { hA = gLa ? 0 : 1; hB = gLa ? 6 : 8; w = gLa ? 3.2 : u < .6 ? 5.5 : 0.; d = gLa ? .5 : 0.; } else if (t < .36) { hA = gLa ? 0 : 2; w = gLa ? 3.2 : 0.; d = .32; }
      else if (t < .47) { hA = 0; w = hW * .30; } else if (t < .58) { hA = 3; hD = true; } else if (t < .72) { hA = 3; hD = false; if (!gLa) { hB = 8; w = hW * .22; d = 0.; } }
      else if (t < .90) { hA = gLa ? 0 : 4; hB = gLa ? 6 : 9; w = gLa ? 3. : u < .7 ? 2.6 : 0.; d = u < .35 ? .5 : 0.; } else hA = 5;
      if (L < 9.) { w = 0.; if (hA == 0 || hA == 5) hA = 1; } if (gCa < .2) { w = 0.; hA = 8; } hU = min(w / hW, .5); hC = max(d, .5 * hU);
      hM = H < 26.; if (hM) { hN = max(1., floor(L / 24. + .5)); hW = L / hN; }
      hP = gFb + (H > 42. && x < .6 ? floor(2. + 3. * g) * gFh : 0.); hQ = H > 32. ? H - gFh * (n < .5 ? 1. : 2.) : H; }
    // lo plano de la torre en p, con pixel e y reflejo r; deja cuánto es vidrio en hG, su color en hV y su luz de noche en hL
    vec3 torre(vec2 p, vec2 e, vec2 r) { cuerpo(p.x); int T = zT; float y = p.y - gFb, u = p.x - zA, i = floor(y / gFh), c = y - i * gFh, px = max(e.x, e.y), g = 0., m = 1., n = grano(p * vec2(.030, .055) + r * 2.2 + float(gSe & 127u)) + .35 * grano(p * vec2(.10, .16) + r * 5.); vec3 a = cM;
      hV = mix(cG * .92, mix(cG, vec3(.95, .93, .87), dot(cG, vec3(.6)) - .72), sube(.66, .69 + .02 * px, n)); bool ba = p.y < gFb; uint re = gSe >> 9 & 3u; if (ba) T = 10; else if (T < 6 && p.y < hP) T = 7; else if (T < 6 && p.y > hQ) T = re < 2u ? 7 : re < 3u ? 8 : 3;
      if (T == 0) { crujias(4.7); float q = abs((fract(u / zW) - .5) * zW) - .66, k = sube(1.6, .6, px); g = mix(4. * .44 * .80 / (zW * gFh), cubre(q, .44, e.x) * cubre(c - gFh * .54, .80, e.y), k); a = mix(a, cP2, k * cubre(q, .56, e.x) * cubre(c - gFh * .54, .92, e.y)); a *= 1. - .06 * raya(y, gFh, .03, e.y); hV *= .80; }
      else if (T == 1) { crujias(3.1); g = raya(y - gFh * .60, gFh, gFh * .27, e.y); hV *= 1. - .30 * raya(y - gFh * .82, gFh, .17, e.y); hV = mix(hV, cP2, .7 * raya(u, zW, .035, e.x)); if (hD) { float k = sube(1.6, .7, px); g *= mix(.70, macizo(floor(u / zW), i) ? 0. : 1., k); a = mix(a, cP2, .5 * k); } }
      else if (T == 2) { crujias(2.5); g = 1. - raya(u, zW, .17, e.x); a = cP2; hV *= 1. - .36 * raya(y, gFh, .42, e.y); }
      else if (T == 3) { crujias(1.55); g = 1.; hV *= 1. - .16 * raya(y - .35, gFh, .35, e.y); hV = mix(hV, mix(cG, vec3(.97, .95, .90), .5), max(raya(u, zW, .035, e.x) * .5, raya(y, gFh, .07, e.y) * .8)); if (hD && zT == 3) { a = cP2; float M = gFh * 4., W = (zB - zA) / max(1., floor((zB - zA) / M + .5)), D = W * M / length(vec2(W, M)); g = 1. - max(raya((u / W + y / M) * D, D, .32, px), raya((u / W - y / M) * D, D, .32, px)); } }
      else if (T == 4) { crujias(6.8); float b = raya(y - .44, gFh, .58, e.y), f = fract(u / zW + (hD ? .5 * mod(i, 2.) : 0.)); if (hD) b = mix(b * .45, b, cubre((f - .5) * zW, zW * .33, e.x)); a = cP2; b = max(b, raya(u, zW, .11, e.x)); g = 1. - b; hV = mix(hV * .72, cX * .9, cubre((fract(u / zW) - .14) * zW, zW * .07, e.x)); hV *= 1. - .35 * raya(y - gFh + .30, gFh, .22, e.y); }
      else if (T == 5) { crujias(5.2); float b = max(raya(u, zW, .26, e.x), raya(y, 2. * gFh, .30, e.y)); a = cP2; g = 1. - b; hV = mix(hV * (1. - .35 * raya(y + .75, 2. * gFh, .45, e.y)), a, .7 * raya(y - gFh, 2. * gFh, .10, e.y)); }
      else if (T == 6) { float l = (zB - zA) * .5; g = cubre(u - l, l - .35, e.x) * (1. - raya(y, gFh, .15, e.y)); hV *= .84; a = cP2; }
      else if (T == 7) { a = mix(cM, cP, .22) * (1. - .36 * raya(p.y, .50, .13, e.y)); } else if (T == 9) a = cX; else if (T == 10) { g = (1. - raya(p.x, gBw, .24, e.x)) * cubre(p.y - gFb * .5 + .45, gFb * .5 - .45, e.y); a = cP2; hV *= .62; }
      if (T == 8 || T == 9) { a *= 1. - .06 * raya(y, gFh, .025, e.y); if (hM) { vec2 q = p - vec2((zA + zB) * .5, gFb + (gH - gFb) * .56); a = mix(a, T == 8 ? cX : cP2, cubre2(q, vec2(min(3.4, hW * .3), min(1.2, gFh * .4)), e)); } }
      if (zT < 6 && !ba) { float l = max(hP > gFb ? cubre(p.y - hP, .20, e.y) : 0., hQ < gH ? cubre(p.y - hQ, .24, e.y) : 0.); a = mix(a, cP2, l); g *= 1. - l; if (re == 2u) { l = cubre(p.y - hQ - .55, .34, e.y); a = mix(a, cP * .7, l); } } float o = cubre(p.y - gH, .22, e.y); a = mix(a, cP2, o); g *= 1. - o;
      // de noche cada piso va por su lado: unos enteros, muchos a oscuras; más claro junto al techo
      uint f = gSe + uint(int(i + 3.)) * 1259u, w = f + uint(int(u / (T == 4 ? 6.8 : 4.7) + zA)) * 71u; float z = suerte(f, 29u); z = z < .14 ? .88 : z < .50 ? .36 : .11; m = mix(.17, step(1. - z, suerte(w, 28u)) * (.30 + .70 * suerte(w, 30u)) * mix(.66, 1., cubre(c - gFh * .74, gFh * .26, e.y)), sube(9., 3., px));
      hG = g; hL = g * m * mix(vec3(1., .78, .47), vec3(1., .95, .82), T == 0 || T == 4 ? .15 : suerte(f, 31u)); return mix(a, hV, g); }
    bool cantera(float H) { return abs(H - 11.39) < .02 || abs(H - 13.6) < .02; } // las dos casas de cantera al sur de la Plaza de Armas
    void plan(int f, float H, float T, float L, float ca, uint s, float q, bool vj) { gH = H; gT = T; gL = L; gCa = ca; gSe = s; float r = suerte(s, 1u), bt = 3.43, fb = 4.2, fh = 3.7;
      gF = f > 0 ? f : vj ? (H > 26. ? 11 : H > 15. ? (r < .5 ? 3 : r < .75 ? 4 : 5) : r < .66 ? 1 : 3) : H < 7.6 ? 8 : H < 11. ? (r < .5 ? 9 : 3) : H < 26. ? (r < .5 ? 4 : r < .8 ? 3 : 5) : 11;
      if (gF == 2) { bool ho = H > 20., ca = cantera(H); bt = ho ? 4.02 : 3.93; fb = ho ? 5.6 : ca ? H > 12. ? 4.9 : 5.5 : 5.3; fh = ho ? 3.75 : ca ? H > 12. ? 4.3 : 5.3 : 3.9; } else if (gF == 3) { bt = 3.87; fb = 3.9; fh = 3.07; } else if (gF == 4) { bt = 3.57; fb = 3.3; fh = 2.93; } else if (gF == 5) { bt = 3.17; fb = 4.7; fh = 3.47; } else if (gF == 6) { bt = 3.03; fb = 5.1; fh = 3.77; }
      else if (gF == 7) { bt = 6.13; fb = 7.3; fh = 6.1; } else if (gF == 8) { bt = 3.63; fb = 3.1; fh = 2.87; } else if (gF == 9) { bt = 3.33; fb = 3.; fh = 2.83; } else if (gF == 10) { bt = 4.27; fb = 4.4; fh = 3.6; } else if (gF == 11) { bt = 4.6; fb = 5.2; fh = 3.42; }
      float np = max(0., floor((H - fb) / fh + .5)), k = H / (fb + np * fh); gFb = fb * k; gFh = fh * k; gNp = np + 1.; gNb = max(1., floor(L / bt + .36)); gBw = L / gNb; if (gF == 11) { planTorre(H, L, s); return; }
      if (gF < 3) { float u = suerte(s, 12u); int i = 5 * int(max(0., u * 13. - 3.)); cM = JC[i]; cP = JC[i + 1]; cP2 = JC[i + 2]; cX = JC[i + 3]; cD = JC[i + 4]; if (gF == 2) { cM = u < .4 ? vec3(.90, .84, .72) : u < .6 ? vec3(.87, .73, .63) : u < .8 ? vec3(.81, .78, .73) : vec3(.90, .77, .57); cP = cM * vec3(.75, .68, .63); cP2 = mix(cM, vec3(.97, .93, .86), .42); cX = u < .4 ? vec3(.93, .78, .47) : u < .6 ? vec3(.62, .30, .27) : u < .8 ? vec3(.38, .51, .53) : vec3(.68, .36, .27); if (H > 20.) { cM = vec3(.835, .745, .59); cP = vec3(.60, .54, .465); cP2 = vec3(.83, .79, .71); cX = vec3(.91, .895, .85); cD = vec3(.20, .19, .20); if (H < 26.) cM = H > 24. ? vec3(.86, .81, .735) : vec3(.85, .745, .575); } if (cantera(H)) { bool o = H > 12.; cM = o ? vec3(.79, .74, .65) : vec3(.72, .67, .59); cP = o ? vec3(.62, .585, .53) : vec3(.60, .55, .495); cP2 = o ? vec3(.80, .77, .71) : vec3(.895, .865, .79); cX = o ? vec3(.68, .64, .58) : vec3(.70, .535, .445); cD = vec3(.20, .215, .235); } } }
      else { int i = 5 * int(suerte(s, 12u) * 8.); cM = JM[i]; cP = JM[i + 1]; cP2 = JM[i + 2]; cX = JM[i + 3]; cD = JM[i + 4]; if (!vj) { cM = muro(q, fract(q * 17.3), H); cP2 = mix(cM, vec3(.98, .955, .90), .72); cP = mix(cM * .5, vec3(.42, .39, .38), .5); } }
      gVe = vec2(min(.56, gBw * .22), gFh * .36); gVc = vec2(0., gFh * .42); gBe = vec2(min(gBw * .40, 1.45), gFb * .34); gBc = vec2(0., gFb * .35);
      if (gF == 2) { gVe = vec2(gBw * (H > 20. ? .385 : .36), gFh * (H > 20. ? .42 : .30)); gVc.y = gFh * (H > 24. ? .43 : .5); gBe = vec2(gBw * .5 - .45, gFb * .42); gBc.y = gFb * .42; if (cantera(H)) { gVe = H > 12. ? vec2(.66, gFh * .34) : vec2(.99, gFh * .255); gVc.y = gFh * (H > 12. ? .45 : .43); gBe = vec2(1., gFb * .30); gBc.y = gFb * .32; } } else if (gF == 3) { gVe = vec2(gBw * .44, gFh * .27); gVc.y = gFh * .56; gBe = vec2(gBw * .5 - .24, gFb * .5 - .48); gBc.y = gBe.y; }
      else if (gF == 4) { gVe = vec2(gBw * .34, gFh * .34); gVc.y = gFh * .46; gBe = vec2(gBw * .36, gFb * .36); gBc.y = gBe.y; } else if (gF == 5) { gVe = vec2(gBw * .5 - .20, gFh * .37); gVc.y = gFh * .53; gBe = vec2(gBw * .5 - .25, gFb * .40); gBc.y = gBe.y; }
      else if (gF == 6) { gVe = vec2(gBw * .5 - .05, gFh * .40); gVc.y = gFh * .5; gBe = vec2(gBw * .5 - .10, gFb * .43); gBc.y = gBe.y; } else if (gF == 7) { gVe = vec2(gBw * .30, .5); gVc.y = gFh * .5; gBe = vec2(gBw * .32, min(gFb * .34, 2.2)); gBc.y = gBe.y; }
      else if (gF > 7) { gVe = vec2(min(.68, gBw * .26), gFh * .24); gVc.y = gFh * .56; gBe = vec2(min(1.15, gBw * .34), gFb * .34); gBc.y = gBe.y; if (gF == 10) { gBe = vec2(gBw * .5 - .25, gFb * .33); gBc.y = gBe.y; } } }`;
  // edificios: el volumen es un dato; colores, puertas, ventanas y manchas son un adorno que sale al azar de cada casa. De lejos, huecos planos; de cerca, el bulto que trae guadalajara-3d-fachadas.js
  // fam: el programa de una sola familia (0, las paredes que colindan), con sus piezas; cerca dice cuánto se ve el bulto y, donde se ve todo, lo de lejos ni se calcula
  const PARED = ({ fam = -1, piezas = "", cerca = "0.", bulto = "" } = {}) => `
    ${LUZ} ${SOMBRA} ${FAROL} ${PLAN} ${piezas}
    in vec3 vP; in vec3 vN; in vec2 vW, vQ; flat in vec4 vD; flat in vec2 vM; out vec4 sale; // vD: altura, largo (o área del techo), semilla, qué es (0 medianera, 1 a la calle, 2 techo). vM: del techo, su medio tamaño; de la pared, el alto del pretil y la familia; vQ, en los programas de una familia, hacia dónde corre x y si ya apareció
    bool viejo(vec2 p) { return length(p - vec2(150., 780.)) < 1300.; } // en el centro histórico, un edificio ancho y bajo es de mampostería, no una nave
    void main() {
      vec3 v = uCam - vP; float d = length(v); v /= d; vec3 n = normalize(vN); bool techo = ${fam < 0 ? "vD.w > 1.5" : "false"}, vj = viejo(vP.xy); float H = vD.x, L = max(vD.y, .5), q = vD.z, m = fract(q * 17.3), dentro = techo ? 0. : step(dot(n, v), 0.); n *= 1. - 2. * dentro;
      vec2 e = fwidth(techo ? vP.xy : vW) + 1e-4; float px = max(e.x, e.y), ao = 1., nl = dot(n, SOL), tapa = 1., so = -1.; vec3 a, em = vec3(0.);
      bool nave = L > (techo ? 650. : 34.) && H < 15. && !vj; uint s = revuelve(uint(q * 16777216.) + uint(H * 256.) * 977u); int cod = int(vM.y + .5), es = cod >> 4;
      if (techo) { // la tapa: el mismo papel, más claro, con la orilla del corte
        float t = suerte(s, 33u), g = sube(1.5, .6, px); vec2 S = vW; a = muro(q, m, H); // S: hacia dónde queda el sol en los ejes del techo
        a = nave ? t < .44 ? vec3(.935, .925, .885) : t < .74 ? vec3(.81, .82, .81) : t < .82 ? vec3(.76, .49, .40) : t < .88 ? vec3(.47, .58, .66) : t < .92 ? vec3(.52, .62, .52) : mix(a, vec3(.90, .87, .80), .6) : H > 26. ? vec3(.80, .80, .78) : t < .26 ? vec3(.95, .935, .89) : t < .50 ? vec3(.835, .56, .455) : t < .68 ? vec3(.80, .785, .745) : mix(a, vec3(.985, .955, .885), .34);
        if (vM.x > 0.) { vec2 b = vM - abs(vQ); a *= 1. - .10 * sube(.9 + px, .5, max(min(b.x, b.y), 0.)) * sube(1.2, .3, px); }
        if (nave) { // lámina a dos aguas, en tramos de unos 22 m: caballete con extractores, canalón y una tira que deja pasar la luz cada 9 m
          bool x = vM.x >= vM.y; vec2 u = x ? vQ : vQ.yx, M = x ? vM : vM.yx; float va = M.y > 0. ? 2. * M.y / max(1., floor(M.y / 11. + .5)) : 22., v = (fract((u.y + M.y) / va) - .5) * va, y = abs(v), c = (fract(u.x / 9.) - .5) * 9.;
          a *= 1. + .05 * sign(x ? S.y : S.x) * (2. * clamp(v / px + .5, 0., 1.) - 1.) * sube(6., 2., px) - .035 * step(.5, fract(u.x / 18.)) * sube(5., 1.5, px); a *= 1. - .24 * g * cubre(y - va * .5, .28, px); a = mix(a, a * 1.05 + .02, g * cubre(v, .3, px));
          float l = g * cubre2(vec2(c, y - va * .25), vec2(.5, va * .15), vec2(px)); a = mix(a, mix(vec3(.87, .91, .895), a, .15), l); em = vec3(1., .90, .70) * .42 * l * step(.45, m);
          vec2 e2 = vec2(4.5 - abs(c), v); a = mix(a, mix(vec3(.60, .62, .63), vec3(.93, .94, .93), clamp(dot(vec2(e2.x * sign(-c), v), x ? S : S.yx) / (.6 * px + .1) + .5, 0., 1.)), g * clamp((.48 - length(e2)) / px + .5, 0., 1.)); }
        else if (L > 240. && g > 0.) { // de losa: juntas del impermeabilizante; en los de más de 900 m², domos blancos en hileras; en los de más de 2000, juntas de dilatación, desagües y escurrimientos
          bool do_ = L > 900.; vec2 pa = do_ ? vec2(4.6 + 1.2 * suerte(s, 35u), 8. + 2. * suerte(s, 36u)) : vec2(7.5), c = floor(vQ / pa), p = (vQ / pa - c - .5) * pa; vec2 bl = vec2(6., 3.), B = floor(c / bl), r = vQ / (pa * bl) - B - .5, j = (.5 - abs(r)) * pa * bl; float z = azar(B + floor(q * 91.));
          if (!do_) a *= 1. - g * (.05 * azar(c + floor(q * 91.)) + .10 * max(raya(vQ.x, 7.5, .05, px), raya(vQ.y, 7.5, .05, px)));
          else { a *= 1. + g * (.014 * (abs(r.x) > abs(r.y) ? sign(r.x) * S.x : sign(r.y) * S.y) - .02 * z);
            if (L > 2000.) { a = mix(a, a * 1.04 + .02, g * cubre(min(j.x, j.y), .5, px)); a *= 1. - .26 * g * cubre(min(j.x, j.y), .09, px); vec2 k = j - 1.; if (r.x > 0. && r.y > 0. || z > .7) { a *= 1. - g * .15 * sube(1.15, .1, length(k / (k.x > 0. ? vec2(2.6, .55) : vec2(.7, .55))) + .7 * grano(k * 1.7 + z * 40.)); a = mix(a, vec3(.30, .32, .33), g * clamp((.24 - length(k)) / px + .5, 0., 1.)); } }
            if (H < 26. && z < .66 && c.x - B.x * 6. < 4.5 && (vM.x <= 0. || all(lessThan(abs((c + .5) * pa) + 2.4, vM)))) { vec2 h = vec2(1.15, .70), f = p / h; float d = g * cubre2(p, h, vec2(px)), i = g * cubre2(p, h - .13, vec2(px)); a *= 1. - .30 * g * cubre2(p + S * .55, h, vec2(px)); a = mix(a, vec3(.66, .68, .69), d); a = mix(a, mix(vec3(.80, .85, .86), vec3(.985, .99, .97), .5 + .62 * (abs(f.x) > abs(f.y) ? sign(f.x) * S.x : sign(f.y) * S.y)), i); em = vec3(1., .90, .70) * .55 * i * step(.25, fract(z * 9.)); } } } }
      else { gLa = (abs(n.x) > abs(n.y)) == (suerte(s, 77u) < .5) && L > 10. && L < 42.; plan(${fam > 0 ? fam : "cod & 15"}, H, H + vM.x, L, es == 1 ? 0. : es == 2 ? .5 : es == 3 || vj || H > 20. ? 1. : vD.w, s, q, vj); a = cM;
        if (dentro > .5) a = mix(a, vec3(.80, .74, .66), .5);
        else { float cer = ${cerca};${fam < 1 || fam === 11 ? ` if (gF == 11 && cer < 1.) { a = torre(vW, e, reflect(-v, n).xy); ao = mix(.70, 1., sube(-.5, 5., vW.y)); em = hL; }` : ""}${fam === 11 ? "" : ` if (gF != 11 && cer < 1.) { // de lejos, los huecos y las cornisas del plan, sin bulto
          float z = vW.y, iy = z < gFb ? 0. : min(1. + floor((z - gFb) / gFh), gNp), ix = clamp(floor(vW.x / gBw), 0., gNb - 1.); bool baja = iy < .5, por = gF == 2 && baja && !cantera(H), dos = gF == 2 && H > 20. && H < 26., hay = z > 0. && iy < gNp - .5 && gCa > .2 && L > 2.2 && !(dos && !baja && (H > 24. ? iy < 1.5 : abs(ix - 3.5) > 1. && iy < gNp - 1.5)); uint w = s + uint(ix) * 71u + uint(iy) * 1259u; if (gCa < .2) a = mix(a, vec3(.86, .80, .71), .35);
          if (dos && H > 24.) a = mix(a, vec3(.375, .335, .30), clamp((4.95 - z) / e.y + .5, 0., 1.)); vec2 h = baja ? gBe : dos ? H > 24. ? vec2(gBw * .5 - .15, gFh * .29) : vec2(gBw * .5 - .03, gFh * .5 - .03) : gF == 2 && H > 20. && (iy < 1.5 || mod(ix, 2.) > .5) ? vec2(.88, gFh * .215) : gVe, p = vec2(vW.x - (ix + .5) * gBw, z - (baja ? 0. : gFb + (iy - 1.) * gFh)) - (baja ? gBc : gVc); float k = sube(.55, .22, px / gBw), vid = hay ? mix(4. * h.x * h.y / (gBw * (baja ? gFb : gFh)), cubre2(p, h, e) * (por ? clamp((h.y - min(h.x, 1.5) * (1. - sqrt(max(1. - p.x * p.x / (h.x * h.x), 0.))) - p.y) / e.y + .5, 0., 1.) : 1.), k) : 0., on = por ? .5 + .5 * step(.5, suerte(w, 28u)) : step(gF == 2 && H > 20. ? .67 : .52, suerte(w, 28u));
          ao = mix(.70, 1., sube(-.5, min(H, 5.), z)); a = mix(a, mix(a * .44, gF == 5 || gF == 6 ? vec3(.27, .37, .42) : por ? mix(vec3(.62, .47, .34), vec3(.36, .30, .26), sube(-.4, .5, p.y / h.y)) : gF == 2 && H > 26. ? vec3(.86, .85, .82) : vec3(.23, .25, .28), .6) * (1. - .30 * k * cubre(p.y - h.y, .22, e.y)), vid);
          float li = abs(fract((z - gFb) / gFh + .5) - .5) * gFh; if (hay && !baja && gF != 6) a = mix(a, cP2, .75 * cubre(li, .13, e.y)); a = mix(a, cP2, cubre(z - H, .15, e.y)); a *= 1. - .22 * cubre(z - H + .42, .26, e.y); a = mix(a, a * 1.08 + .03, sube(H + .1, H + .3, z));
          if (uN > 0.) { if (k < 1.) { float t = 3.2 * exp2(ceil(log2(max(px * .55, .25)))); vec2 c2 = vec2(vW.x, z) / t; on = mix(sube(.70, .72, azar(floor(c2) + q * 57.)) * sube(.46, .14, length(fract(c2) - .5)) * 2.4 * step(.02, vid) * step(z, H), on, k); } em = (suerte(w, 29u) > .86 ? gF == 2 && H > 20. && !baja ? vec3(.74, .86, 1.) : vec3(1., .88, .62) : vec3(1., .70, .34)) * vid * on * .8; } }`}
          ${bulto}
        } }
      a *= .985 + .03 * grano(techo ? vP.xy * 3.1 : vW * 3.1 + q * 50.); nl = max(nl, 0.); float w = nl > 0. ? (so < 0. ? solea(vP, n, 1.) : so) * tapa : 0.; vec3 c = noche(papel(a * (techo ? 1. : .965), nl, w, ao));
      if (uN > 0.) c += uN * (em + KF * a * farol(vP.xy + n.xy * 2., .10) * (techo ? .10 : 1.) * exp(-max(vW.y, 0.) * (techo ? 0. : .2)) * .9);
      sale = vec4(bruma(c, vP), 1.); }`;
  const NADA = "void main() {}";
  // caja: una esquina del cubo por vértice; lo demás, por edificio. El pretil hace la pared más alta que el techo
  const VCAJA = `
    layout(location=0) in vec3 esq; layout(location=1) in vec3 nor; layout(location=2) in float cx; layout(location=3) in float cy; layout(location=4) in float l; layout(location=5) in float w;
    layout(location=6) in float ang; layout(location=7) in float h8; layout(location=8) in float t8; layout(location=9) in float zb;
    uniform mat4 uVP; uniform vec2 uO; uniform float uS; out vec3 vP; out vec3 vN; out vec2 vW, vQ; flat out vec4 vD; flat out vec2 vM;
    float azar(vec2 p) { vec3 q = fract(p.xyx * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
    uint revuelve(uint x) { x ^= x >> 16; x *= 0x7feb352du; x ^= x >> 15; x *= 0x846ca68bu; return x ^ (x >> 16); }
    vec2 gira(vec2 q) { float a = ang * 3.14159265 / 256., c = cos(a), s = sin(a); return vec2(q.x * c - q.y * s, q.x * s + q.y * c); }`;
  const VCASA = VCAJA + `
    layout(location=10) in float fam; // familia y, por cara, si colinda o da a la calle: guadalajara-3d-fachadas.js
    void main() { uint r = revuelve(uint(cx) * 65536u + uint(cy)); float h = h8 * h8 / 256.; vec2 m = vec2(l, w) / 10., p = vec2(cx, cy); float A = m.x * m.y, pre = A < 14. || min(m.x, m.y) < 2.4 ? 0. : h > 24. ? 1.3 : h > 10. ? .9 : A > 650. ? .5 : .25 + .75 * float(revuelve(r + 7u) >> 8) / 16777216.;
      bool te = nor.z > .5; float z = esq.z > 0. ? (h + (te ? 0. : pre)) * uS : -5.; int cara = nor.x > .5 ? 0 : nor.x < -.5 ? 1 : nor.y > .5 ? 2 : 3; vec2 q = esq.xy * m;
      vP = vec3(uO + vec2(cx, -cy) / 32. + gira(q), zb / 10. + z); vN = vec3(gira(nor.xy), nor.z); vQ = q; int fa = int(fam); vM = te ? m * .5 : vec2(pre, float(fa & 15 | (fa >> 4 + 2 * cara & 3) << 4)); float L = nor.x != 0. ? m.y : m.x; vW = te ? vec2(dot(gira(vec2(1., 0.)), vec2(-.5693, -.5126)), dot(gira(vec2(0., 1.)), vec2(-.5693, -.5126))) : vec2((nor.x != 0. ? esq.y : esq.x) * L + L * .5, z);
      vD = vec4(h, te ? A : L, float((uint(t8) / 16u << 20) + (r >> 12) + (revuelve(r) >> 9) & 0xFFFFFFu) / 16777216., te ? 2. : float((int(t8) >> cara) & 1)); gl_Position = uVP * vec4(vP, 1.); }`;
  const VCONTORNO = `
    layout(location=0) in vec3 pos; layout(location=1) in float lar; layout(location=2) in vec4 dat; layout(location=3) in float av; layout(location=4) in float sem; layout(location=5) in float fam;
    uniform mat4 uVP; uniform vec2 uO; uniform float uS; out vec3 vP; out vec3 vN; out vec2 vW, vQ; flat out vec4 vD; flat out vec2 vM;
    void main() { float h = dat.x * dat.x / 256.; int b = int(dat.y); bool te = (b & 4) > 0; float pre = h > 24. ? 1.3 : h > 10. ? .9 : .6, z = (b & 2) > 0 ? (h + (te ? 0. : pre)) * uS : -5.;
      vN = te ? vec3(0., 0., 1.) : vec3((dat.zw - 128.) / 127., 0.); vP = vec3(uO + vec2(1000. + pos.x / 16., -1000. - pos.y / 16.), pos.z / 10. + z); vec2 T = normalize(dat.zw - 128. + 1e-3), W = vec2(pos.x, -pos.y) / 16.; vW = te ? vec2(dot(T, vec2(-.5693, -.5126)), dot(vec2(-T.y, T.x), vec2(-.5693, -.5126))) : vec2(av / 10., z); vQ = te ? vec2(dot(W, T), dot(W, vec2(-T.y, T.x))) : vec2(0.); vM = te ? vec2(0.) : vec2(pre, fam); vD = vec4(h, te ? lar : lar / 10., sem / 256., te ? 2. : float(b & 1)); gl_Position = uVP * vec4(vP, 1.); }`;
  const FINO = 190; // a cuántos metros salen las piezas chicas de la azotea
  // azotea, por edificio (es un adorno): tinaco en su base, cuarto de la escalera, gas, tendedero, clima, domo; en los grandes, enfriadoras en fila con su ducto; en las torres, casa de máquinas con rejillas, puerta y antena. La pieza va en pz: de más de 240 m², todas se ven de lejos; en las casas, solo hasta la 4
  const VTRASTO = VCAJA + `
    layout(location=10) in float pz; uniform vec3 uCam; uniform float uMax; out vec3 vC; // vC negativo: rejilla de láminas; más de 1.5: la luz roja de la antena. vD: 1 si es enfriadora, y su tamaño
    void main() { float h = h8 * h8 / 256.; vec2 m = vec2(l, w) / 10., c0 = uO + vec2(cx - 16384., 16384. - cy) / 16.; int P = int(pz + .5); float A = m.x * m.y, me = min(m.x, m.y), M = P < 5 || A > 240. ? uMax : min(uMax, ${FINO}.), k = clamp((M - distance(vec3(c0, zb / 10. + h), uCam)) / (M * .15), 0., 1.) * step(.99, uS);
      uint s = revuelve(uint(cx) * 65536u + uint(cy)); float r[8]; for (int i = 0; i < 8; i++) r[i] = float(revuelve(s + uint(i) * 977u) >> 8) / 16777216.;
      vec2 sg = vec2(r[0] < .5 ? -1. : 1., r[1] < .5 ? -1. : 1.), c = vec2(0.), ct = sg * (m * .5 - 1.35), ce = -sg * (m * .5 - vec2(1.75, 2.05)); vec3 t = vec3(1.); float z0 = 0., zt = r[2] < .4 ? .25 : r[2] < .75 ? .95 : 1.55, an = 1., ac = 0.; vC = vec3(.86, .85, .82);
      bool hay = false, casa = h < 34., am = A > 420. || t8 > .5, gr = A > 240. && me > 9., ti = casa && A > 34. && !am && me > 4.2 && r[3] < .86, es = casa && A > 60. && me > 6. && h > 4.2 && (r[4] < .72 || h > 15.) && t8 < 1.5, te = casa && A > 46. && !am && me > 6.4 && h < 17. && r[5] < .52;
      vec3 pa = r[6] < .38 ? vec3(.89, .90, .89) : r[6] < .56 ? vec3(.78, .58, .48) : r[6] < .84 ? vec3(.73, .74, .74) : vec3(.88, .81, .70), bl = vec3(.93, .95, .96);
      if (!casa) { // torre: la casa de máquinas en dos o tres alturas, con sus rejillas, su puerta y su antena; dos enfriadoras y su tanque
        vec3 v1 = vec3(clamp(m.x * .40, 4., 13.), clamp(m.y * .38, 3.6, 10.), 3.1 + 1.3 * r[3]), v2 = vec3(v1.x * .40, v1.y * .70, v1.z + 1.6 + 2. * r[4]), v3 = vec3(v1.x * .52, v1.y * .58, 2.5), mu = r[6] < .34 ? vec3(.87, .91, .96) : r[6] < .60 ? vec3(.68, .745, .82) : r[6] < .80 ? vec3(.43, .485, .55) : r[6] < .92 ? vec3(.70, .45, .38) : vec3(.86, .79, .70), mo = r[6] < .60 ? mu * vec3(.70, .73, .76) : vec3(.84, .89, .95), ta = vec3(.92, .95, .985);
        vec2 c1 = sg * m * vec2(.08, .06), c2 = c1 + vec2(sg.x * (v1.x * .30 + .3), (r[5] - .5) * v1.y * .2), c3 = c1 + vec2(-sg.x * (v1.x * .76 - .3), sg.y * v1.y * .14); float al = 4.5 + 4. * r[7]; hay = me > 9.; z0 = v2.z;
        if (P == 1) { c = c1; t = v1; z0 = 0.; vC = mu; } else if (P == 2) { c = c2; t = v2; z0 = 0.; vC = mo; } else if (P == 5) { c = c3; t = v3; z0 = 0.; vC = mu * vec3(.84, .86, .88); }
        else if (P == 6) { c = c1; t = vec3(v1.xy + .5, .24); z0 = v1.z; vC = ta; } else if (P == 16) { c = c2; t = vec3(v2.xy + .36, .2); vC = ta * .96; }
        else if (P == 7) { c = c1 - vec2(sg.x * v1.x * .2, 0.); t = vec3(v1.x * .5, v1.y + .14, v1.z * .46); z0 = v1.z * .34; vC = -vec3(.56, .59, .61); } else if (P == 9) { c = c2; t = vec3(v2.x + .14, v2.y * .66, v2.z - v1.z - .75); z0 = v1.z + .42; vC = -vec3(.56, .59, .61); }
        else if (P == 8) { c = c3 - vec2(0., sg.y * v3.y * .5); t = vec3(1., .14, 2.05); z0 = 0.; vC = r[2] < .5 ? vec3(.27, .38, .42) : vec3(.64, .31, .22); }
        else if (P == 10) { c = c2; t = vec3(.15, .15, al); } else if (P == 11) { c = c2; t = vec3(1.5, .09, .09); z0 += al * .62; } else if (P == 12) { c = c2; t = vec3(.09, 1.1, .09); z0 += al * .8; } else if (P == 13) { c = c2; t = vec3(.36); z0 += al; vC = vec3(2.); }
        else if (P == 14 || P == 15) { c = vec2(P == 14 ? sg.x : -sg.x, sg.y) * (m * .5 - .6); t = vec3(.34, .18, 2.7); z0 = 0.; vC = ta; } else { hay = gr && (P != 0 || m.x > 13.5); if (P == 0) { c = -sg * m * vec2(.33, .32); t = vec3(1.2, 1.2, 2.3); z0 = .3; vC = vec3(.74, .81, .87); }
          else if (P == 19) { c = vec2(0., -sg.y * m.y * .22); t = vec3(.6, m.y * .22, .5); z0 = .7; vC = vec3(.80, .86, .92); } else { hay = gr && P < 5; c = vec2(P == 3 ? -1.75 : 1.75, -sg.y * m.y * .33); t = vec3(2.7, 2.1, 1.6); z0 = .35; vC = vec3(.80, .85, .91); ac = 1.; } } }
      else if (gr && (P > 1 && P < 5 || P > 15 || P == 14 || am && (P == 0 || P == 5 || P > 8))) { // techo grande: de tres a seis enfriadoras en fila, en su base y con su ducto
        bool lx = m.x >= m.y; vec2 q = lx ? m : m.yx, g = lx ? sg : sg.yx, d; float e = A > 2200. ? .95 : A > 900. ? .74 : .56, n = min(am ? 3. + floor(r[7] * 3.99) : 3., min(${chico ? "4." : "6."}, floor((q.x * .8 / e - 2.2) / 2.9))); an = n * 2.9 + 1.2, z0 = am ? .28 : 0.; hay = r[3] < (h > 15. ? 1. : A > 650. ? .45 : .88); int i = P < 5 ? P - 2 : P < 12 ? P - ${chico ? 8 : 6} : 9;
        if (P == 5) { d = vec2(0., .6); t = vec3(an + 1., 5.4, z0); z0 = 0.; vC = vec3(.72, .76, .80); } else if (P == 19) { d = vec2(0., 2.1); t = vec3(an, .85, .7); z0 += .32; vC = vec3(.84, .90, .96); } else if (P == 14) { float y = min(5.6, q.y * .36 / e); d = vec2(an * .5 - .4, 2.1 + y * .5); t = vec3(.85, y, .72); z0 += .31; vC = vec3(.82, .88, .94); }
        else if (P == 0) { hay = hay && q.x * .4 > e * an * .5 + 3.; d = vec2(-an * .5 - 2., .4); t = vec3(1.15, 1.15, 2.2); vC = vec3(.74, .81, .87); }
        else { hay = hay && float(i) < n; d = vec2((float(i) - (n - 1.) * .5) * 2.9, -.5); t = vec3(2.35, 2.1, 1.8); vC = vec3(.80, .85, .91); ac = 1.; }
        t *= e; z0 *= e; c = vec2(g.x * q.x * .10, -g.y * q.y * .17) + e * d * vec2(1., g.y); if (!lx) { c = c.yx; t = t.yxz; } }
      else if (P == 0) { hay = ti; c = ct; t = vec3(.58, .58, 1.3); z0 = zt; vC = r[7] < .60 ? vec3(.27, .28, .31) : r[7] < .82 ? vec3(.84, .79, .68) : r[7] < .92 ? vec3(.24, .40, .60) : vec3(.88); }
      else if (P == 1) { hay = es; c = ce; t = vec3(2.6, 3.2, 2.4); vC = am ? vec3(.86, .89, .93) : pa; }
      else if (P == 5) { hay = ti && zt > .5; c = ct; t = vec3(1.42, 1.42, zt); vC = r[7] < .4 ? vec3(.74, .47, .36) : pa * .96; }
      else if (P == 6) { hay = es; c = ce; t = vec3(3., 3.6, .16); z0 = 2.4; vC = bl; }
      else if (P == 7) { hay = es; c = ce + vec2(sg.x * 1.3, .45); t = vec3(.10, .92, 2.02); vC = r[2] < .5 ? vec3(.30, .36, .40) : vec3(.50, .27, .22); }
      else if (P == 8) { hay = ti && h < 17. && r[1] < .8; c = ct - vec2(sg.x * 1.75, 0.); t = vec3(1.25, .56, .56); z0 = .22; vC = r[4] < .7 ? bl : vec3(.62, .66, .68); }
      else if (P > 8 && P < 14) { float u = float(P - 11), ll = min(m.x * .5 - 1.6, 2.7); hay = te && ll > 1.3; c = vec2(0., ti || es ? 0. : m.y * .15); if (P < 11) { c.x = (float(P - 9) * 2. - 1.) * ll; t = vec3(.07, .07, 1.95); vC = vec3(.55, .56, .57); }
        else { float v = float(revuelve(s + uint(P) * 131u) >> 8) / 16777216.; c.x = (u - 1.) * ll * .62 + (v - .5) * .3; t = vec3(.7 + .55 * v, .05, .75 + .5 * fract(v * 7.)); z0 = 1.86 - t.z; v = fract(v * 13.); vC = v < .3 ? bl : v < .45 ? vec3(.86, .45, .44) : v < .60 ? vec3(.36, .58, .68) : v < .72 ? vec3(.92, .74, .38) : v < .86 ? vec3(.30, .38, .52) : vec3(.62, .74, .56); } }
      else if (P == 14) { hay = !am && A > 90. && r[2] > .35; c = vec2(-sg.x * (m.x * .5 - 1.), sg.y * m.y * .12); t = vec3(.42, .95, .72); z0 = .12; vC = vec3(.88, .88, .86); }
      else if (P == 15) { hay = !am && A > 85. && r[7] > .45; c = vec2(sg.x * m.x * .14, -sg.y * m.y * .22); t = vec3(1.3, 1.3, .30); vC = vec3(.93, .95, .94); }
      if (!hay || k <= 0.) { gl_Position = vec4(2., 2., 2., 1.); vP = vec3(0.); vN = vec3(0., 0., 1.); return; }
      vec3 q = esq * t; if (P == 0 && esq.z < .01) z0 = 0.; if (P == 5 && casa && am) q.xy *= k; vP = vec3(c0 + gira(c + q.xy), zb / 10. + h + (z0 + q.z) * k); vN = vec3(gira(nor.xy / t.xy), nor.z / t.z); vW = vM = vec2(0.); vQ = esq.xy * t.xy; vD = vec4(ac, t); gl_Position = uVP * vec4(vP, 1.); }`;
  // árbol: la copa es una bola irregular que cada árbol gira y estira a su modo; el tronco viene con z de -3 a -2
  const VARBOL = `
    layout(location=0) in vec3 esq; layout(location=1) in vec3 nor; layout(location=2) in vec4 dat; uniform mat4 uVP; uniform vec2 uO; uniform float uS, uV; uniform vec3 uOj; out vec3 vP; out vec3 vN; out vec3 vL; flat out vec3 vC;
    float azar(vec2 p) { vec3 q = fract(p.xyx * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
    void main() { float h = dat.w * uS, s = azar(dat.xy), t = azar(dat.yx + 7.), u = azar(dat.xy + 41.), r = clamp(h * .42, 1.5, 5.4) * (.80 + .42 * t), g = s * 6.2832, c = cos(g), d = sin(g), b = smoothstep(uV * .84, uV + .01, distance(vec3(uO + dat.xy, dat.z), uOj)); bool pal = u >= .93 && u < .955 && dat.w >= 6.; vec3 e = esq, p; if (b <= 0.) { gl_Position = vec4(2., 2., 2., 1.); return; } if (pal) r = 1.8; vN = vec3(nor.x * c - nor.y * d, nor.x * d + nor.y * c, nor.z);
      if (e.z < -1.5) { p = vec3(e.xy * (.10 + h * .016), (e.z + 3.) * h * .5); vL = vec3(0., 0., -3.); } else { e = vec3(e.x * c - e.y * d, e.x * d + e.y * c, e.z); p = pal ? vec3(e.xy * r * b, h * .92 + e.z * .9 * b) : vec3(e.xy * r * b, h * (.62 + .05 * t) + e.z * h * (.33 + .07 * u) * b); vL = esq; vN = normalize(vN * vec3(1., 1., 1.25)); }
      vC = u < .34 ? mix(vec3(.38, .48, .29), vec3(.45, .55, .33), t) : u < .60 ? mix(vec3(.32, .42, .27), vec3(.38, .48, .30), t) : u < .84 ? mix(vec3(.52, .60, .35), vec3(.59, .65, .39), t) : u < .955 ? mix(vec3(.28, .38, .25), vec3(.34, .44, .28), t) : u < .972 ? vec3(.66, .54, .80) : u < .982 ? vec3(.93, .72, .28) : u < .991 ? vec3(.90, .60, .66) : vec3(.84, .42, .27);
      vP = vec3(uO + dat.xy + p.xy, dat.z + p.z); gl_Position = uVP * vec4(vP, 1.); }`;
  // tapete: el suelo de cerca se pinta desde arriba en tres imágenes, con las calles, parques y agua de los archivos c{i}-{j}
  const VFRANJA = `
    layout(location=0) in vec3 esq; layout(location=1) in vec4 seg; layout(location=2) in vec4 dat; uniform vec3 uD, uX; uniform float uW[16]; out vec2 vA; flat out vec4 vD; flat out vec2 vB; flat out int vK;
    void main() { vec2 a = seg.xy / 16., b = seg.zw / 16., d = b - a; float L = length(d); d = L > 0. ? d / L : vec2(1., 0.); vK = int(dat.x); float w = uW[vK], g = w + uX.y; vec2 p = mix(a, b, esq.x) + (d * esq.y + vec2(-d.y, d.x) * esq.z) * g; vA = vec2(esq.x * L + esq.y * g, esq.z * g); vB = vec2(L, w); vD = dat;
      gl_Position = w > 0. ? vec4((p + uD.xy) * uD.z, 1. - 2. * (uX.z + float(vK) * .008), 1.) : vec4(2., 2., 2., 1.); }`; // uX: nada, un texel en metros, capa: las calles anchas y las capas de arriba tapan a las demás
  // el asfalto al sol: en la pantalla queda en 114 de 255, como en las fotos de calle (111 a 121). Un solo gris para el suelo, las calles de colonia y lo que pinten otros módulos
  const GRIS = [.468, .464, .455];
  // qué hay en el suelo de un lote: 0 concreto, 1 pasto, 2 barro, 3 hierba seca, 4 tierra. denso() dice dónde hay ciudad (el mapa de luces, 120 m por punto)
  const LOTE = `
    float sube(float a, float b, float x) { x = clamp((x - a) / (b - a), 0., 1.); return x * x * (3. - 2. * x); }
    float azar(vec2 p) { vec3 q = fract(p.xyx * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
    float olas(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(azar(i), azar(i + vec2(1., 0.)), f.x), mix(azar(i + vec2(0., 1.)), azar(i + 1.), f.x), f.y); }
    vec3 clase(int q, float r) { return q == 0 ? mix(vec3(.735, .715, .675), vec3(.86, .84, .795), r) : q == 1 ? mix(vec3(.455, .585, .32), vec3(.555, .67, .385), r) : q == 2 ? mix(vec3(.70, .535, .455), vec3(.78, .63, .54), r) : q == 3 ? mix(vec3(.745, .68, .49), vec3(.825, .765, .58), r) : mix(vec3(.60, .525, .42), vec3(.72, .645, .53), r); }
    // corte de papel: 1 donde f > 0, con la orilla de un punto
    float corte(float f, float tx) { return clamp(f / tx + .5, 0., 1.); }
    // un baldío: hierba seca con manchones verdes y de tierra, una vereda y matas en racimos; un patio de maniobras: losas de concreto, con las juntas y alguna más gastada
    vec3 baldio(vec2 p, float tx) { float a = olas(p / 27.) + .30 * olas(p / 8. + 31.) + .07 * olas(p / 1.7), b = olas(p / 34. + 9.) + .22 * olas(p / 6. + 3.), e = max(tx, .12) / 20.; vec3 c = mix(clase(3, .55 + .35 * step(.5, olas(p / 5.3 + 70.))), mix(vec3(.60, .64, .41), vec3(.545, .60, .37), step(.98, a)), sube(-e, e, a - .84)); c = mix(c, clase(4, .8), sube(-e, e, b - .88));
      c = mix(c, clase(4, .95), corte(.55 - 46. * abs(olas(p / 46. + 17.) - .5) / 1.9, tx)); vec2 m = floor(p / 1.4), h = vec2(azar(m + 5.), azar(m + 2.)), f = p - (m + .5 + .6 * (vec2(azar(m), azar(m + 9.)) - .5)) * 1.4; float R = .10 + .30 * h.y * h.y; return mix(c, h.y > .55 ? vec3(.50, .565, .335) : vec3(.865, .815, .65), step(1. - .55 * sube(.42, .78, olas(p / 11. + 40.)), h.x) * corte(R - length(f), tx) * sube(.5, .2, tx)); }
    vec3 patio(vec2 p, float tx) { vec2 q = mat2(.94, .34, -.34, .94) * p / 6., m = floor(q), f = min(fract(q), 1. - fract(q)) * 6.; return clase(0, .25 + .6 * azar(m)) * (1. - .14 * sube(tx + .02, .02, min(f.x, f.y)) * sube(.5, .2, tx)); }`;
  const DENSO = `float denso(vec2 p) { return sube(.10, .30, texture(uL, vec2(p.x - uH.x, uH.w - p.y) / vec2(48960., 48000.)).r); }`;
  const VSUELO = `
    layout(location=0) in vec3 ij; uniform mat4 uVP; uniform vec4 uR; uniform vec4 uM; uniform highp usampler2D uZ; uniform float uPiso; out vec3 vP; out vec3 vN;
    float cota(ivec2 i) { return float(texelFetch(uZ, i, 0).r); }
    float z(vec2 p) { vec2 q = vec2(p.x - uM.x, uM.y - p.y) / uM.z; ivec2 t = textureSize(uZ, 0); q = clamp(q, vec2(0.), vec2(t) - 1.001); ivec2 i = ivec2(q); vec2 f = q - vec2(i);
      return .1 * mix(mix(cota(i), cota(i + ivec2(1, 0)), f.x), mix(cota(i + ivec2(0, 1)), cota(i + ivec2(1, 1)), f.x), f.y); }`;
  // las fotos se guardan en bloques de 4×4 que la tarjeta lee tal cual, la cuarta parte de lo que pesan: BC7 o, en teléfono, ASTC. Los calcula ella misma: dos colores por bloque, sobre su eje más largo, y en qué punto entre los dos cae cada pixel; o un canal por su cuenta y los otros dos juntos, lo que se parezca más
  let BL = gl.getExtension("EXT_texture_compression_bptc") ? 0x8E8C : gl.getExtension("WEBGL_compressed_texture_astc") ? 0x93B0 : 0;
  const BLOQUE = `#define ASTC ${BL === 0x93B0 ? 1 : 0}
    uniform sampler2D uT; uniform ivec4 uI; out uvec4 sale;
    // con qué se compara: el color tal cual o, en las fotos del suelo, lo que el suelo saca de ellas: del color (uI.w = 1), arena o pasto, que cambian con unos cuantos niveles de verde; de la luz (2), sol, cielo y agua o calle
    vec3 tono(vec3 b) { float l = dot(b, vec3(.30, .59, .11)); return uI.w == 0 ? b : uI.w == 2 ? vec3(.6 * b.r, .4 * b.g, .35 * smoothstep(.62, .92, b.b) + .5 * smoothstep(.14, .34, b.b)) : .14 * b + mix(mix(vec3(.75, .67, .55), vec3(.83, .80, .71), smoothstep(.30, .62, l)), mix(vec3(.44, .60, .27), vec3(.69, .80, .42), smoothstep(.20, .56, l)), smoothstep(.012, .06, b.g - max(b.r, b.b))); }
    void main() {
      ivec2 b = (ivec2(gl_FragCoord.xy) - uI.xy) * 4, m = textureSize(uT, uI.z) - 1; vec3 c[16], a = vec3(0.), p = vec3(0.), q = vec3(0.);
      for (int i = 0; i < 16; i++) { c[i] = texelFetch(uT, min(b + ivec2(i & 3, i >> 2), m), uI.z).rgb; a += c[i] / 16.; }
      for (int i = 0; i < 16; i++) { vec3 d = c[i] - a; p += d * d; q += d.xxy * d.yzz; }
      // un eje, o en el suelo cinco, cada uno con lo que decide (la diferencia entre verde y rojo, o el agua y la calle) pesando más; se queda el que más se parezca
      mat3 N = mat3(p.x, q.x, q.y, q.x, p.y, q.z, q.y, q.z, p.z); const float K = ASTC == 1 ? 7. : 15.; vec3 A, B, d, C[16], v0 = uI.w == 2 ? vec3(0., 0., 1.) : vec3(-.7071, .7071, 0.); uint w[16]; uvec3 r, s; float E = 1e9; for (int i = 0; i < 16; i++) C[i] = tono(c[i]);
      for (int j = 0; j < (uI.w == 0 ? 1 : 5); j++) { float lo = 0., hi = 0., F = 0.; mat3 T = mat3(1.) + float((1 << j) - 1) * outerProduct(v0, v0), M = T * N * T; vec3 e = M[0].x > M[1].y && M[0].x > M[2].z ? M[0] : M[1].y > M[2].z ? M[1] : M[2];
        for (int i = 0; i < 5; i++) { e = M * e; e /= max(max(abs(e.x), max(abs(e.y), abs(e.z))), 1e-12); }
        e = dot(e, e) > .5 ? normalize(e) : vec3(.577); vec3 g = T * e; e = inverse(T) * e; for (int i = 0; i < 16; i++) { float t = dot(c[i] - a, g); lo = min(lo, t); hi = max(hi, t); }
        A = clamp(a + e * lo, 0., 1.) * 255.; B = clamp(a + e * hi, 0., 1.) * 255.; uint x[16];
    #if ASTC
        uvec3 r1 = uvec3(A + .5), s1 = uvec3(B + .5); A = vec3(r1) / 255.; B = vec3(s1) / 255.;
    #else
        uvec3 r1 = uvec3(clamp(A / 2., 0., 127.)), s1 = uvec3(clamp(B / 2., 0., 127.)); A = (vec3(r1) * 2. + 1.) / 255.; B = (vec3(s1) * 2. + 1.) / 255.;
    #endif
        d = B - A; g = T * T * d; float n = dot(d, g); n = n > 0. ? K / n : 0.;
        for (int i = 0; i < 16; i++) { float t = floor(clamp(dot(c[i] - A, g) * n, 0., K)); x[i] = uint(t); vec3 u = tono(A + d * t / K) - C[i]; if (t < K) { vec3 y = tono(A + d * (t + 1.) / K) - C[i]; if (dot(y, y) < dot(u, u)) { u = y; x[i]++; } } F += dot(u, u); }
        if (F < E) { E = F; r = r1; s = s1; w = x; } }
      if (ASTC == 1 ? r.x + r.y + r.z > s.x + s.y + s.z : w[0] > 7u) { uvec3 t = r; r = s; s = t; for (int i = 0; i < 16; i++) w[i] = uint(K) - w[i]; }
    #if ASTC
      sale = uvec4(0x10053u | r.x << 17 | s.x << 25, s.x >> 7 | r.y << 1 | s.y << 9 | r.z << 17 | s.z << 25, s.z >> 7, 0u);
      for (int i = 0; i < 16; i++) { uint v = (w[i] & 1u) << 2 | (w[i] & 2u) | w[i] >> 2; int o = 125 - 3 * i; if (o > 95) sale.w |= v << (o - 96); else if (o > 94) { sale.w |= v >> 1; sale.z |= v << 31; } else sale.z |= v << (o - 64); }
    #else
      sale = uvec4(64u | r.x << 7 | s.x << 14 | r.y << 21 | s.y << 28, s.y >> 4 | r.z << 3 | s.z << 10 | 0xFFFE0000u, 1u | min(w[0], 7u) << 1, 0u);
      for (int i = 1; i < 8; i++) sale.z |= w[i] << (4 * i); for (int i = 8; i < 16; i++) sale.w |= w[i] << (4 * i - 32);
    #endif
      // el otro modo: un canal va por su cuenta y los otros dos sobre su eje, con cuatro pasos cada uno. Va solo el que deja más parejos a los otros dos
      vec3 S = p.yxx + p.zzy, D = p.yxx - p.zzy, L = S - sqrt(D * D + 4. * q.zyx * q.zyx); int k = L.x <= L.y && L.x <= L.z ? 0 : L.y <= L.z ? 1 : 2;
      float g = .5 * atan(2. * q[2 - k], D[k]); vec3 f = k == 0 ? vec3(0., cos(g), sin(g)) : k == 1 ? vec3(cos(g), 0., sin(g)) : vec3(cos(g), sin(g), 0.), o = vec3(k == 0, k == 1, k == 2); if (f.x + f.y + f.z < 0.) f = -f;
      vec4 l = vec4(0.); for (int i = 0; i < 16; i++) { vec3 t = c[i] - a; float x = dot(t, f), y = t[k]; l = vec4(min(l.x, x), max(l.y, x), min(l.z, y), max(l.w, y)); }
      A = clamp(a + f * l.x + o * l.z, 0., 1.) * 255.; B = clamp(a + f * l.y + o * l.w, 0., 1.) * 255.; uint v[16];
    #if ASTC
      // los extremos van en 160 pasos (cinco veces 32)
      uvec3 X[2]; vec3 Y[2]; for (int j = 0; j < 2; j++) { vec3 z = j == 0 ? A : B; for (int i = 0; i < 3; i++) { bool h = z[i] > 127.5; float t = 4. * (h ? 255. - z[i] : z[i]) + 1.5; uint u = uint(clamp(t / 32., 0., 15.)), g5 = uint(clamp((t - float(u << 5 | u >> 3)) / 6. + .5, 0., 4.)), T = g5 * 6u + (u << 5 | u >> 3); X[j][i] = g5 << 5 | u << 1 | uint(h); T >>= 2; Y[j][i] = float(h ? 255u - T : T) / 255.; } }
      if (dot(Y[0], vec3(1.)) > dot(Y[1], vec3(1.))) { uvec3 t = X[0]; X[0] = X[1]; X[1] = t; vec3 u = Y[0]; Y[0] = Y[1]; Y[1] = u; } A = Y[0]; B = Y[1];
    #else
      uvec3 x0 = uvec3(clamp(A * 127. / 255. + .5, 0., 127.)), x1 = uvec3(clamp(B * 127. / 255. + .5, 0., 127.)); uint y0 = uint(A[k] + .5), y1 = uint(B[k] + .5); A = vec3(x0 << 1 | x0 >> 6); B = vec3(x1 << 1 | x1 >> 6); A[k] = float(y0); B[k] = float(y1); A /= 255.; B /= 255.;
      if (dot(c[0] - A, (B - A) * (1. - o)) > .5 * dot(B - A, (B - A) * (1. - o))) { uvec3 t = x0; x0 = x1; x1 = t; vec3 u = A; A = mix(B, A, o); B = mix(u, B, o); }
      if (abs(c[0][k] - A[k]) > abs(c[0][k] - B[k])) { uint t = y0; y0 = y1; y1 = t; float u = A[k]; A[k] = B[k]; B[k] = u; }
    #endif
      d = B - A; vec3 h = d * (1. - o); float F = 0., n2 = dot(h, h); n2 = n2 > 0. ? 3. / n2 : 0.; float n1 = d[k] != 0. ? 3. / d[k] : 0.; const vec4 Z = vec4(0., 21., 43., 64.) / 64.;
      for (int i = 0; i < 16; i++) { vec3 t = c[i] - A; w[i] = uint(clamp(dot(t, h) * n2 + .5, 0., 3.)); v[i] = uint(clamp(t[k] * n1 + .5, 0., 3.)); t = tono(A + h * Z[w[i]] + o * d[k] * Z[v[i]]) - C[i]; F += dot(t, t); }
      if (F < E) {
    #if ASTC
        uint G[2]; for (int j = 0; j < 2; j++) { uvec3 z = j == 0 ? uvec3(X[0].x, X[1].x, X[0].y) : uvec3(X[1].y, X[0].z, X[1].z), t = z >> 5, y = z & 31u; uint C = t.y == 4u ? t.x << 3 | 5u : t.y << 3 | t.x, Q = t.x == 4u && t.y == 4u ? (t.z == 4u ? 7u : 6u | t.z << 3) : t.z == 4u ? (C & 24u) | 6u | (C & 1u) | (~C & 6u) << 4 : t.z << 5 | C; G[j] = y.x | (Q & 7u) << 5 | y.y << 8 | (Q >> 3 & 3u) << 13 | y.z << 15 | Q >> 5 << 20; }
        sale = uvec4(0x10442u | G[0] << 17, G[0] >> 15 | G[1] << 7 | uint(k) << 30, 0u, 0u); for (int i = 0; i < 16; i++) { uint t = (w[i] & 1u) << 3 | (w[i] & 2u) << 1 | (v[i] & 1u) << 1 | v[i] >> 1; if (i < 8) sale.w |= t << (28 - 4 * i); else sale.z |= t << (60 - 4 * i); }
    #else
        x0[k] = x1[k] = 127u; sale = uvec4(32u | uint(k + 1) << 6 | x0.x << 8 | x1.x << 15 | x0.y << 22 | x1.y << 29, x1.y >> 3 | x0.z << 4 | x1.z << 11 | y0 << 18 | y1 << 26, y1 >> 6 | min(w[0], 1u) << 2, w[15] >> 1 | min(v[0], 1u) << 1);
        for (int i = 1; i < 16; i++) { sale.z |= w[i] << (2 * i + 1); sale.w |= v[i] << 2 * i; }
    #endif
      }
    }`;
  let P;
  try {
    P = {
      // si la tarjeta no puede con éste, las fotos se quedan sin comprimir
      bloque: (() => { try { return BL && compila("void main() { gl_Position = vec4(vec2(gl_VertexID & 1, gl_VertexID >> 1) * 4. - 1., 0., 1.); }", BLOQUE); } catch (e) { console.warn(e.message); return BL = 0; } })(),
      casa: compila(VCASA, PARED()), contorno: compila(VCONTORNO, PARED()), casaS: compila(VCASA, NADA), contornoS: compila(VCONTORNO, NADA), trastoS: compila(VTRASTO, NADA), arbolS: compila(VARBOL, NADA),
      trasto: compila(VTRASTO, `
        ${LUZ} ${SOMBRA} in vec3 vP; in vec3 vN; in vec3 vC; in vec2 vQ; flat in vec4 vD; out vec4 sale;
        void main() { vec3 n = normalize(vN), a = abs(vC); float p = length(fwidth(vQ)) * .7 + 1e-3; float nl = max(dot(n, SOL), 0.), w = nl > 0. ? solea(vP, n, 1.) : 0., luz = step(1.5, vC.x), e = fwidth(vP.z) / .3 + 1e-4; if (vC.x < 0. || vD.x > .5 && n.z < .5) a *= mix(1., vC.x < 0. ? .55 : .72, mix(clamp((abs(fract(vP.z / .3) - .5) - .25) / e + .5, 0., 1.), .5, sube(.5, 1.2, e)));
          if (vD.x > .5 && n.z > .5) { float r = length(vQ), R = min(vD.y, vD.z) * .40; a = mix(a, vec3(.24, .29, .34), clamp((R - r) / p + .5, 0., 1.)); a = mix(a, vec3(.55, .61, .67), clamp((R * .30 - r) / p + .5, 0., 1.)); } a = mix(a, vec3(.80, .26, .18), luz);
          sale = vec4(bruma(noche(papel(a * vec3(1.02, .97, .90), nl, w, 1.)) + uN * luz * vec3(1., .22, .12), vP), 1.); }`),
      arbol: compila(VARBOL, `
        ${LUZ} ${SOMBRA} ${FAROL} in vec3 vP; in vec3 vN; in vec3 vL; flat in vec3 vC; uniform float uB; out vec4 sale;
        void main() { vec3 n = normalize(vN); float px = length(fwidth(vL)), ao = 1.; vec3 a = vC, g = cross(dFdx(vP), dFdy(vP)); if (dot(g, uCam - vP) < 0.) g = -g; n = normalize(mix(n, normalize(g + vec3(0., 0., 1e-9)), .8 * uB * sube(.5, .15, px)));
          if (vL.z < -2.) { a = vec3(.52, .40, .31); n = normalize(vN); } else ao = .45 + .55 * sube(-.9, .5, vL.z);
          float nl = clamp((dot(n, SOL) + .25) / 1.25, 0., 1.), w = nl > 0. ? solea(vP, n * 2.2, 1.) : 0.; vec3 s = noche(papel(a, nl * .62, w, ao)); if (uN > 0.) { float f = farol(vP.xy, .06); vec3 g = vec3(farol(vP.xy + vec2(2.5, 0.), .06) - f, farol(vP.xy + vec2(0., 2.5), .06) - f, .02); s += uN * KF * a * f * (.16 + 1.1 * max(0., dot(n, normalize(g)))); } sale = vec4(bruma(s, vP), 1.); }`),
      // suelo: la rejilla lee su altura de una textura; uF = 1 en el relieve de lejos, que deja el hueco de la ciudad
      suelo: compila(VSUELO + ` void main() { vec2 p = uR.xy + vec2(ij.x, -ij.y) * uR.zw; float e = uM.z * .8; vN = vec3(z(p - vec2(e, 0.)) - z(p + vec2(e, 0.)), z(p - vec2(0., e)) - z(p + vec2(0., e)), 2. * e); vP = vec3(p, z(p) - ij.z * uPiso); gl_Position = uVP * vec4(vP, 1.); }`, `
        ${LUZ} ${SOMBRA} ${FAROL} in vec3 vP; in vec3 vN; uniform sampler2D uT, uK, uL, uG0, uG1, uG2, uC, uBa, uHu; uniform vec4 uD, uH; uniform float uF, uTa, uHay; out vec4 sale;
        // las presas que el satélite ve cubiertas de plantas (experiments/ciudad-3d/humedales.py): rojo, cuánto no es agua abierta; verde, qué tan seco; azul, qué tan claro.
        // Las motas, los canales delgados, las líneas del viento y la franja de la orilla son dibujo; dónde hay plantas y dónde agua, no
        const vec4 HUM[2] = vec4[2](vec4(6250., -13960., 4250., 4050.), vec4(1710., -9340., 1320., 1200.)); const vec4 HUV[2] = vec4[2](vec4(0., 0., 425. / 520., 405. / 1087.), vec4(0., 405. / 1087., 132. / 520., 120. / 1087.));
        int cual(vec2 p, float m) { for (int i = 0; i < 2; i++) { vec2 q = vec2(p.x - HUM[i].x, HUM[i].y - p.y); if (min(q.x, q.y) > -m && q.x < HUM[i].z + m && q.y < HUM[i].w + m) return i; } return -1; }
        vec3 humedal(vec2 p, float px, vec3 agua) { int i = cual(p, 0.); if (i < 0) return agua; vec2 q = vec2(p.x - HUM[i].x, HUM[i].y - p.y) / HUM[i].zw;
            vec3 m = textureLod(uHu, HUV[i].xy + q * HUV[i].zw, clamp(log2(px / 10.), 0., 4.)).rgb; vec2 w = mat2(.92, .39, -.39, .92) * p; float g1 = grano(p / 38.) - .5, g2 = grano(p / 11. + 7.) - .5, cer = sube(3.2, .6, px), med = sube(14., 4., px);
            float k = m.r + (g1 * .5 + g2 * .4 * cer) * med * (1. - abs(m.r * 2. - 1.) * .75), hay = sube(.36, .60, k), seco = sube(.30, .75, m.g + g1 * .35 * med), cl = clamp(m.b * .8 + g1 * .5 * med + g2 * .45 * med, 0., 1.);
            vec3 hondo = mix(mix(agua, vec3(.16, .33, .33), .6), vec3(.56, .67, .69), .22 * sube(.40, .80, grano(p / 70. + 13.) * .7 + grano(w / vec2(30., 9.)) * .3));
            vec3 v = mix(mix(vec3(.385, .50, .265), vec3(.56, .655, .345), cl), mix(vec3(.53, .455, .30), vec3(.74, .65, .455), cl), seco);
            // un tapete de menos de un metro: sin sombras de copa ni orillas oscuras. Colonias de dos o tres verdes que se encuentran, el grano de las hojas de cerca y, a trechos, las líneas en que lo junta el viento
            if (med > 0.) { vec2 t = p + 14. * vec2(grano(p / 9. + 61.) - .5, grano(p / 9. + 83.) - .5) + 5. * (grano(p / 2.7) - .5); float A = grano(t / 29. + 57.), B = grano(t / 13. + 19.), u = max(.055, px / 50.);
              vec3 c = mix(v, v * vec3(1.13, 1.09, .98), sube(.52 - u, .52 + u, A)); c = mix(c, v * vec3(.87, .93, .96), sube(.60 - u, .60 + u, B) * .8); v = mix(v, c, med * .8);
              // manchones más oscuros donde el satélite ve la planta más oscura, y canales delgados solo donde el pixel trae algo de agua
              float tu = sube(.46, .26, m.b + .5 * (A - .5) + .22 * (B - .5)) * (1. - .8 * seco), ca = abs(grano((p + 16. * vec2(B, A)) / vec2(30., 21.) + 71.) - .5); v = mix(v, vec3(.30, .405, .245), tu * med * .55);
              hay *= 1. - sube(.055, .02, ca) * sube(.985, .90, m.r) * sube(9., 3., px) * .9; if (cer > 0.) { float f = grano(p / 4.2 + 41.) * .38 + grano(p / 1.7 + 77.) * .34 + grano(p / .7 + 13.) * .28 - .5; v *= 1. + cer * (.55 + .25 * tu) * f; } }
            if (cer > 0.) { float f = grano(p / 1.5 + 3.) * .5 + grano(p / .62 + 31.) * .5 - .5, l = sube(.54, .74, grano((w + 16. * vec2(0., grano(p / 26. + 5.))) / vec2(26., 2.4) + 17.)) * sube(.50, .70, grano(p / 55. + 29.)); v *= 1. + cer * (.42 * f + .11 * l * (1. - .7 * seco)); }
            v *= mix(.80, 1., sube(.40, .70, k)); return mix(hondo, v, hay); }
        // el suelo alrededor de El Ahogado, de las mismas fechas: rojo, qué tan verde; verde, qué tan claro; azul, qué tan rojizo. Los surcos, las matas y el grano son dibujo; los caminos junto a la tratadora van de tierra porque en la imagen se ven claros
        const vec4 CAM = vec4(5800., -13380., 5200., 5620.);
        vec4 campo(vec2 p, float px) { vec2 q = vec2(p.x - CAM.x, CAM.y - p.y), e = min(q, CAM.zw - q); float w = sube(20., 700., min(e.x, e.y)); if (w <= 0.) return vec4(0.);
            float cer = sube(2.2, .4, px), med = sube(12., 3., px), g1 = grano(p / 31.) - .5, g2 = grano(p / 9. + 5.) - .5; vec2 t = q + med * 9. * vec2(g2, grano(p / 9. + 55.) - .5);
            vec3 m = textureLod(uHu, vec2(t.x / CAM.z, (525. + clamp(t.y / 10., 1., 561.)) / 1087.), clamp(log2(px / 10.), 0., 3.)).rgb; float n = m.r * .8 + med * (.10 * g1 + .09 * g2), cl = clamp(m.g * 1.25 + med * (.16 * g1 + .14 * g2), 0., 1.), seco = sube(.40, .20, n), ver = sube(.46, .68, n), ro = sube(.40, .62, m.b);
            vec3 c = mix(vec3(.70, .645, .43), vec3(.845, .765, .55), cl), ti = mix(mix(vec3(.60, .49, .375), vec3(.655, .485, .365), ro), vec3(.90, .815, .67), sube(.25, .85, cl));
            c = mix(c, ti, seco); c = mix(c, mix(vec3(.455, .545, .29), vec3(.60, .655, .365), cl), ver);
            float ar = seco * sube(.75, .35, cl); if (ar > 0. && px < 2.) c *= 1. - ar * sube(2., .5, px) * .13 * (.5 + .5 * sin((p.x * .41 + p.y * .91 + 1.2 * g1) * 2.1)); // surcos
            if (px < 3.) { float d = grano(p / 3.1 + 31.) * .46 + grano(p / 1.3 + 3.) * .34 + grano(p / .6 + 71.) * .20, r = .71 - .14 * sube(.45, .75, grano(p / 41. + 23.) + .5 * g2) * (1. - .8 * ar), u = .05 + .04 * px; c = mix(c, mix(vec3(.47, .515, .29), vec3(.62, .60, .365), grano(p / 6.7 + 47.)) * (.86 + .28 * grano(p / .6)), sube(r - u, r + u, d) * sube(3., 1.2, px) * .6); }
            c *= 1. + cer * .22 * (grano(p / 1.3) * .6 + grano(p / .5 + 9.) * .4 - .5); return vec4(c, w); }
        // una hoja de I metros en una ladera pe: sombra de la de arriba, canto y tono
        vec3 capa(float z, float pe, float I, float px) { float f = z / I, i = floor(f), g = max(pe, .004); f -= i; float ar = (1. - f) * I / g, ab = f * I / g; return vec3(sube(1., .0, ar / max(I * .45, px * 4.5)), sube(1., .4, ab / (px * 1.6)), mod(i, 2.) * 2. - 1.); }
        void main() { if (uF > .5 && vP.x > uH.x && vP.x < uH.z && vP.y > uH.y && vP.y < uH.w) discard;
          vec2 p = vP.xy, uv = vec2(p.x - uD.x, uD.y - p.y) / uD.zw, dx = dFdx(p), dy = dFdy(p); vec3 l = texture(uK, uv).rgb; vec4 b = vec4(texture(uT, uv).rgb, l.b); float px = max(length(dx), length(dy)), ma = 0., dc = distance(vP, uCam), en = uTa > 0. ? uTa : 4500., ce = uTa > 0. ? sube(en * 1.6, en * 1.1, dc) : 1., kb = uTa > 0. && uF < .5 ? sube(en * .62, en * .95, dc) : 0.; vec2 ub = vec2(p.x - uH.x, uH.w - p.y) / vec2(49000., 11.962890625 * float(textureSize(uBa, 0).y));
          if (kb > 0.) b.rgb = mix(b.rgb, textureGrad(uBa, ub, dx / 49000., dy / 48007.).rgb, kb); vec3 r_ = b.rgb; // de lejos, todas las losas con la misma foto, tengan o no la suya
          if (uF < .5) { vec2 q = (p - uGc[0].xy) * uGc[0].z, r = (p - uGc[1].xy) * uGc[1].z, t = (p - uGc[2].xy) * uGc[2].z; float f = sube(.5, .47, max(abs(q.x), abs(q.y))), g = sube(.5, .47, max(abs(r.x), abs(r.y))), h = ce * sube(.5, .44, max(abs(t.x), abs(t.y))); f *= ce; g *= ce; ma = max(f, max(g, h));
            if (h > 0. && g < 1.) b = mix(b, textureGrad(uG2, t + .5, dx * uGc[2].z, dy * uGc[2].z), h); if (g > 0. && f < 1.) b = mix(b, textureGrad(uG1, r + .5, dx * uGc[1].z, dy * uGc[1].z), g); if (f > 0.) b = mix(b, textureGrad(uG0, q + .5, dx * uGc[0].z, dy * uGc[0].z), f); }
          float ag = sube(.34, .14, b.a), via = sube(.62, .92, b.a), ve = sube(.012, .06, b.g - max(b.r, b.b)) * (1. - ag), lu = dot(b.rgb, vec3(.30, .59, .11));
          vec3 a = mix(mix(vec3(.875, .775, .635), vec3(.965, .925, .83), sube(.30, .62, lu)), b.rgb * vec3(1.12, 1.02, .90) + .10, .14);
          a = mix(a, mix(vec3(.44, .60, .27), vec3(.69, .80, .42), sube(.20, .56, lu)), ve);
          // de lejos, lo que ya no se dibuja sale de lo pintado, con los colores del papel: los techos entre sus calles, los árboles (guadalajara-3d-lejos.js) y, afuera, los campos
          float lj = sube(en * .55, en * 1.55, dc), ln = uTa > 0. ? sube(en * .3, en * .7, dc) : 0., lv = uTa > 0. ? max(ln, .4 * sube(450., 900., dc) + .6 * sube(1200., 1900., dc)) : 0., le = lj * (1. - ma), hilo = 0., fro = 0., luces = 0., cas = 0., cru = 0.; vec3 fo = a;
          if (max(lj, lv * uN) > 0.) { vec3 r = r_, md = kb > 0. ? textureLod(uBa, ub, 5.).rgb : textureLod(uT, uv, 5.).rgb; float urb = 0., gr = sube(-.05, .02, r.g - max(r.r, r.b)), k = 1. / (1. + .45 * log2(max(px / 10., 1.))), lb = dot(r, vec3(.30, .59, .11)), dl = lb - dot(md, vec3(.30, .59, .11)), dt = r.r - r.g - md.r + md.g; vec2 cl = vec2(0.); vec4 L = vec4(0., .45, .42, .38);
            if (uF < .5) { vec2 g = vec2(p.x - uH.x, uH.w - p.y); vec4 e = texture(uL, g / vec2(48960., 48000.)); if (uTa > 0.) { L = e; cl = texture(uC, g / vec2(49000., 48007.)).rg; } urb = sube(.05, .30, e.r) * (1. - ag); }
            fro = sube(.16, .60, cl.g * (1.1 - 2.6 * min(dl, .0)) + .30 * (gr - .32)) * (1. - ag); float av = sube(.46, .86, cl.r), w = (.09 - .13 * L.b) * k, t = (.05 - .06 * L.g) * k, g = (-.09 + .10 * L.a) * k, az = sube(.62, .9, L.b); hilo = av; cas = uTa > 0. ? sube(.02, .22, L.r) * (1. - ag) * ln : 0.;
            if (uN > 0. && uF < .5) { float l = log2(max(px, 4.) * 2.6), f = floor(l); luces = mix(grano(p / exp2(f)), grano(p / exp2(f + 1.)), l - f); float z = sube(5., 14., max(px, 49000. / float(textureSize(uC, 0).x) - 10.)); hilo = sube(mix(.34, .46, z), mix(1.02, .86, z), cl.r); hilo *= mix(hilo, 1., z) * (.90 + .14 * sube(.3, .7, luces)); if (av > .01) cru = sube(.30, .52, textureLod(uC, vec2(p.x - uH.x, uH.w - p.y) / vec2(49000., 48007.), 2.6).r); luces = sube(.05, .40, cl.r) * (.20 + 1.75 * sube(.44, .76, luces)) + .8 * textureLod(uC, vec2(p.x - uH.x, uH.w - p.y) / vec2(49000., 48007.), 5.).r; }
            vec3 te = mix(vec3(.915, .84, .74), mix(vec3(.72, .68, .65), vec3(.70, .77, .82), az), sube(g + .02 * k, g - .02 * k, dl)); te = mix(te, mix(vec3(.84, .54, .42), vec3(.87, .66, .54), sube(8., 30., px)), sube(t - .008 * k, t + .012 * k, dt)); te = mix(te, mix(vec3(.995, .975, .93), vec3(.96, .975, .98), az), sube(w - .015 * k, w + .025 * k, dl)); te *= 1. + (md - vec3(.62, .583, .514)) * 1.4;
            te = mix(te, vec3(.70, .65, .60), .75 * sube(.08, .45, cl.r)); fo = mix(vec3(.37, .515, .25), vec3(.60, .715, .37), sube(.36, .62, lb)); te = mix(te, fo, fro); te = mix(te, vec3(${GRIS}) * 1.08, av * (1. - .5 * sube(.25, .7, cl.g)));
            a = mix(a, mix(mix(mix(a, clamp(r * 1.34 + .06, 0., 1.), .42 * (1. - ve)), fo, fro * (1. - ve)), te, urb), le); if (uTa > 0.) via *= 1. - le * urb; }
          // el asfalto: lo más oscuro que se le pinta son huellas y aceite, lo más claro la pintura; la de color sale con su color
          a = mix(a, mix(vec3(${GRIS}) * mix(.5, 1., clamp((lu - .20) / .275, 0., 1.)), vec3(.965, .93, .85), sube(.50, .80, lu)), via); a = mix(a, b.rgb, via * sube(.09, .20, max(b.r, max(b.g, b.b)) - min(b.r, min(b.g, b.b))));
          a = mix(a, b.rgb, ma * sube(.34, .40, b.a) * sube(.47, .44, b.a)); // banquetas y lotes: el tapete los pinta ya con su color
          a = mix(a, fo, .85 * fro * ma * lj * (1. - via)); // sus árboles, donde ya no se dibujan
          if (uHay > .5 && uF < .5 && ag < .99) { vec4 k = campo(p, px); if (k.a > 0.) a = mix(a, mix(k.rgb, mix(a, vec3(.885, .795, .645) * (.94 + .12 * grano(p / 1.7)), sube(1000., 850., distance(p, vec2(9350., -17950.)))), max(via, ma * sube(.34, .40, b.a) * sube(.47, .44, b.a))), k.a * sube(.34, .10, texture(uL, vec2(p.x - uH.x, uH.w - p.y) / vec2(48960., 48000.)).r)); }
          // el relieve, en capas: cada tantos metros de altura una hoja más, con su canto claro y la sombra que echa sobre la de abajo
          vec3 n = normalize(vN); float pe = length(n.xy) / max(n.z, .05), ni = clamp(log2(max(px * max(.55, min(pe, 1.) * 1.7), .01)), 0., 5.), I = 5. * exp2(floor(ni)), k = sube(.010, .035, pe) * sube(.10, .8, px) * (1. - ag), so = .45 + .55 * sube(-.5, .6, dot(normalize(-n.xy + 1e-5), SOL.xy));
          if (k > 0.) { vec3 c1 = capa(vP.z, pe, I, px), c2 = capa(vP.z, pe, I * 2., px), q = mix(c1, c2, fract(ni)); a *= 1. + k * (.05 * q.z - .30 * so * q.x * (1. - .5 * via)); a = mix(a, vec3(.985, .955, .885), k * .55 * q.y * (1. - via)); }
          a *= .985 + .03 * grano(p * 1.7) * sube(1.2, .3, px);
          float nl = max(dot(n, SOL), 0.), w = clamp(l.r / max(nl, .08), 0., 1.); w = mix(.35, 1., w); if (uF < .5) w = solea(vP, vec3(0., 0., 1.), w);
          // la orilla de esas dos presas: lodo húmedo, tule en manchones y zacate seco, hasta que se vuelve el suelo de siempre
          if (uHay > .5 && uF < .5 && ag < .99 && cual(p, 60.) >= 0) { float o = textureGrad(uK, uv, vec2(64., 0.) / uD.zw, vec2(0., 64.) / uD.zw).b, g = grano(p / 16. + 3.) * .6 + grano(p / 5. + 9.) * .4 - .5, t = sube(.49, .20, o) + g * .5, f = grano(p / 1.9) - .5, no = 1. - via;
            a = mix(a, mix(vec3(.80, .70, .47), vec3(.68, .64, .38), clamp(.5 + 2. * g, 0., 1.)) * (1. + .16 * f), sube(.02, .24, t) * .9 * no); a = mix(a, vec3(.47, .54, .28) * (1. + .3 * f), sube(.34, .56, t + g * .5) * (.55 + .45 * sube(-.12, .12, g)) * no); a = mix(a, vec3(.50, .41, .30) * (1. + .12 * f), sube(.84, 1.02, t - g * 1.3) * .75 * no); }
          if (ag > .01) { // el agua, con dos franjas claras en la orilla
            vec2 dx2 = dx * 9., dy2 = dy * 9.; float o = textureGrad(uK, uv, dx2 / uD.zw, dy2 / uD.zw).b; if (uF < .5) { vec2 q = (p - uGc[0].xy) * uGc[0].z, r = (p - uGc[1].xy) * uGc[1].z; float f = sube(.5, .47, max(abs(q.x), abs(q.y))), g = sube(.5, .47, max(abs(r.x), abs(r.y))); if (g > 0.) o = mix(o, textureGrad(uG1, r + .5, dx2 * uGc[1].z, dy2 * uGc[1].z).a, g); if (f > 0.) o = mix(o, textureGrad(uG0, q + .5, dx2 * uGc[0].z, dy2 * uGc[0].z).a, f); }
            vec3 az = mix(mix(vec3(.215, .515, .555), vec3(.33, .62, .64), sube(.05, .09, o)), vec3(.53, .76, .74), sube(.19, .23, o)); if (uHay > .5) az = humedal(p, px, az); a = mix(a, az, ag); }
          vec3 s = papel(a, mix(.42, nl, .55), w, mix(l.g, 1., .35));
          s = noche(s);
          if (uN > 0.) { float den = uF > .5 ? 0. : texture(uL, vec2(p.x - uH.x, uH.w - p.y) / vec2(48960., 48000.)).r, s_ = 26. * exp2(ceil(log2(max(px / 7., 1.)))), lejos = den * (.14 + .85 * via + 1.7 * sube(.74, .80, azar(floor(p / s_))) * sube(.42, .12, length(fract(p / s_) - .5))) * mix(.6, 1., sube(3000., 14000., dc)); vec3 kf = KF;
            // de lejos, en vez de faroles, hilos de luz: ámbar las calles de colonia, más blancas las avenidas
            float hv = hilo * lv; if (cas > 0.) { lejos = mix(lejos, (.06 * den + .90 * luces * sube(.02, .30, den) * (1. - .9 * hilo)) * (1. - .7 * fro) + (.74 + .50 * cru) * hilo, cas); s *= 1. - .38 * uN * cas; } kf = mix(KF, mix(vec3(1.06, .66, .34), vec3(1.08, .80, .47), sube(.1, .8, hilo)), max(cas, hv));
            float fa = uF > .5 ? 0. : max(mix(farol(p, lejos), lejos, ln), hv * (.74 + .50 * cru)); s *= 1. - uN * min(1., fa) * vec3(.08, .15, .52);
            // de cerca, el asfalto alumbrado sigue gris: la luz se multiplica por el piso y, donde se juntan varios faroles, ya no suma
            float os = sube(.64, .52, a.g) * sube(.13, .06, max(a.r, max(a.g, a.b)) - min(a.r, min(a.g, a.b))) * sube(700., 250., dc);
            s += uN * mix(kf * (fa * (.46 + .5 * a.g)), mix(vec3(1.), kf, .6) * a * (.74 * (1. - exp(-1.9 * fa))), os) * (1. - .8 * ag); }
          sale = vec4(bruma(s, vP), 1.); }`),
      // el canto: la ciudad es una losa de papel, y en su orilla se ven las hojas apiladas
      canto: compila(VSUELO + ` out float vF; void main() { int i = gl_VertexID / 2, k = i / 300; float t = float(i % 300) / 299.; vec2 q = k == 0 ? vec2(t, 0.) : k == 1 ? vec2(1., t) : k == 2 ? vec2(1. - t, 1.) : vec2(0., 1. - t); vec2 p = uR.xy + vec2(q.x, -q.y) * uR.zw; float a = z(p); vP = vec3(p, gl_VertexID % 2 == 0 ? a : -2400.); vN = k == 0 ? vec3(0., 1., 0.) : k == 1 ? vec3(1., 0., 0.) : k == 2 ? vec3(0., -1., 0.) : vec3(-1., 0., 0.); vF = a - vP.z; gl_Position = uVP * vec4(vP, 1.); }`, `
        ${LUZ} in vec3 vP, vN; in float vF; out vec4 sale;
        void main() { float px = fwidth(vF), f = vF / 260., i = floor(f), h = azar(vec2(i, 3.)); vec3 a = mix(vec3(.87, .74, .53), vec3(.72, .56, .38), h) * mix(1., .72, sube(0., 2600., vF)); a *= 1. - .3 * sube(.75, 1., fract(f)) * sube(130., 40., px); a = mix(a, vec3(.985, .955, .885), sube(120., 60., vF));
          sale = vec4(mix(noche(papel(a, max(dot(vN, SOL), 0.), 1., 1.)), cielo(normalize(vP - uCam)), .12), 1.); }`),
      sueloS: compila(VSUELO + ` void main() { vec2 p = uR.xy + vec2(ij.x, -ij.y) * uR.zw; vP = vec3(p, z(p) - ij.z * uPiso - .6); vN = vP; gl_Position = uVP * vec4(vP, 1.); }`, NADA),
      fondo: compila(`uniform vec4 uD, uR; uniform vec3 uX; out vec2 vU, vW, vV; void main() { vec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1); vV = q; vW = uX.xy + uR.xy + vec2(q.x, -q.y) * uR.z; vU = (vec2(uR.x, uR.y) + vec2(q.x, -q.y) * uR.z - uD.xy) * vec2(1., -1.) / uD.zw; gl_Position = vec4((uR.xy + vec2(q.x, -q.y) * uR.z) * uR.w, 0., 1.); }`,
        `in vec2 vU, vW, vV; uniform sampler2D uT, uK, uL, uZ; uniform vec4 uH; uniform float uF; uniform vec3 uX; out vec4 sale; ${LOTE} ${DENSO}
        void main() { vec4 c = vec4(texture(uT, vU).rgb, min(texture(uK, vU).b, uF)); if (c.a > .38) c.a = max(c.a, .5); float d = denso(vW), k = d * sube(.30, .42, c.a) * (1. - sube(.012, .05, c.g - max(c.r, c.b))); if (k > 0.) c = mix(c, vec4(mix(baldio(vW, uX.z), patio(vW, uX.z), step(.5, texture(uZ, vV).g)), .42), k); sale = c; }`),
      // la franja de lotes a cada lado de la calle: cada punto es de la calle más cercana; de frente a fondo, el patio de enfrente, lo que queda bajo la casa y el patio de atrás
      lotes: compila(`layout(location=1) in vec4 seg; layout(location=2) in vec4 dat; uniform highp vec3 uD, uO; uniform float uW[16]; out vec2 vA; out vec2 vW; flat out vec4 vE; flat out vec3 vB;
        void main() { vec2 a = seg.xy / 16., b = seg.zw / 16., d = b - a; float L = length(d), g = uW[int(dat.x)]; d = L > 0. ? d / L : vec2(1., 0.); vec2 q = vec2(gl_VertexID == 1 || gl_VertexID == 2, gl_VertexID > 1), c = vec2(mix(-14., L + 14., q.x), (q.y * 2. - 1.) * g), p = a + d * c.x + vec2(-d.y, d.x) * c.y;
          vA = c; vW = p + uO.xy; vE = vec4(a + uO.xy, d); vB = vec3(L, dat.w / 255. * 12., dat.x); gl_Position = g > 0. ? vec4((p + uD.xy) * uD.z, 0., 1.) : vec4(2., 2., 2., 1.); }`,
        `in vec2 vA, vW; flat in vec4 vE; flat in vec3 vB; uniform sampler2D uL, uZ; uniform vec4 uH; uniform float uW[16], uA[16]; uniform vec3 uX, uO; out vec4 sale; ${LOTE} ${DENSO}
        void main() { float L = vB.x, W = uW[int(vB.z)], u = vA.x, v = abs(vA.y), r = length(vec2(u - clamp(u, 0., L), v)), y = v - uA[int(vB.z)] - 1.9, z = vA.y < 0. ? 31. : 0., den = denso(vW); if (r > W || den < .02) discard; gl_FragDepth = .982 + .018 * r / W;
          // lotes de 6 o 12 m de frente, contados desde el principio de la calle
          float s = u + vB.y, j = floor(s / 12.), i = floor(s / 6.); vec2 C = vE.xy + vE.zw * ((j + .5) * 12. - vB.y), k = floor(C / 5.) + z; bool ancho = azar(k + 3.) < .45; if (!ancho) k = floor((vE.xy + vE.zw * ((i + .5) * 6. - vB.y)) / 5.) + z + 7.;
          float h1 = azar(k), h2 = azar(k + 11.), h3 = azar(k + 23.), h4 = azar(k + 37.), at = 12. + 2. * floor(h2 * 4.), a = ancho ? 6. : 3., w = mod(s, 2. * a) - a, orilla = a - abs(w), tx = max(uX.z, .03);
          // concreto, cada lote con su tono; donde casi no hay casas es un solo piso
          vec2 lo = texture(uZ, vec2(vW.x - uO.x + 1000., uO.y + 1000. - vW.y) / 2000.).rg; float casas = sube(.18, .42, lo.r), n = olas(vW / 1.7) - .5; vec3 c = clase(0, mix(.5, h2, casas)); vec2 l = abs(fract(vec2(w, y) / 3.) - .5) * 3.; c *= 1. - .035 * step(.12, n + .4 * (olas(vW / 6.) - .5)) - .09 * corte(max(l.x, l.y) - 1.485, tx) * sube(.2, .06, uX.z); c = mix(c, clase(0, .5) * .80, corte(.11 - orilla, tx) * step(1., y) * sube(.9, .4, uX.z) * casas);
          if (lo.g < .4 && casas > .5) {
            // atrás, en unos lotes un pasto que llega a las bardas y del lado de la casa acaba en una orilla ondulada, con su arriate; en otros, tierra o piso de barro
            float b = min(y - at - 1.5 - 1.6 * olas(vec2(w / 3.1, h1 * 90.)), orilla - .11 + step(y, at) * -9.); if (casas > .95) { if (h4 > .88) c = mix(c, clase(2, h1), corte(min(b, y - at - 3.), tx)); else if (h4 > .56) c = mix(mix(c, clase(4, .3 + .5 * step(.1, n)), corte(b, tx)), clase(1, .2 + .6 * step(.5, olas(vW / 2.6 + 5.))), corte(min(b - .35 + n * .3, orilla - .5) - 9. * step(.76, h4), tx)); }
            // al frente, en pocos, una jardinera angosta contra la barda, de puntas redondas
            float f = 3. + 3. * h1, x = w * (h2 < .5 ? 1. : -1.) + a - .62; if (h3 > .74 && y < f + 1.) { float g = .38 - length(vec2(x, y - clamp(y, 1.2, f))); c = mix(mix(c, clase(0, 1.), corte(g + .1, tx)), mix(vec3(.37, .50, .28), clase(1, .5), step(.52, olas(vW / .34))), corte(g, tx)); } }
          // el corazón de una manzana grande y lo que no tiene casas
          float vacio = lo.r + .13 * (olas(vW / 9.) - .5); if (lo.g > .5) { if (r > W - 4. || lo.r < .16) c = patio(vW, uX.z); } else if (vacio < .17 || r > W - 6. * olas(vW / 7. + 3.)) c = baldio(vW, uX.z);
          sale = vec4(c, .42); }`),
      mancha: compila(`layout(location=0) in vec2 pos; uniform vec3 uD; void main() { gl_Position = vec4((pos / 16. + uD.xy) * uD.z, 0., 1.); }`, `uniform vec4 uC; out vec4 sale; void main() { sale = uC; }`),
      // el pasto del plano, con su color ya final: 0 podado, 1 su orilla gastada, 2 la tierra de una jardinera, 3 su guarnición; -1 el piso de una plaza: losas de cantera de 1.2 por .6 m, cuatrapeadas, y una hilada rosa cada doce
      prado: compila(`layout(location=0) in vec2 pos; uniform vec3 uD; void main() { gl_Position = vec4((pos / 16. + uD.xy) * uD.z, 0., 1.); }`, `uniform vec4 uSu; uniform float uQ; out vec4 sale; ${LOTE}
        void main() { float tx = uSu.z / uSu.w, v = clamp(1.5 - tx, 0., 1.); vec2 p = (gl_FragCoord.xy / uSu.w - .5) * uSu.z + uSu.xy, q = mat2(.8, .6, -.6, .8) * p; vec3 c;
          if (uQ < -.5) { vec2 b = mat2(.9986, .0523, -.0523, .9986) * p / vec2(1.2, .6); float m = floor(b.y), k = mod(m, 12.), ci = step(k, .5); b.x += .5 * mod(m, 2.); vec2 l = floor(b), f = (.5 - abs(fract(b) - .5)) * vec2(1.2, .6); float h = azar(l + .5), ce = sube(.9, .25, tx);
            c = mix(vec3(.838, .800, .738), mix(mix(vec3(.780, .745, .690), vec3(.892, .858, .800), h), mix(vec3(.735, .625, .560), vec3(.790, .690, .620), h), ci), ce) * (.97 + .06 * olas(p / 9.)) * (1. - .15 * sube(tx + .020, .005, min(f.x, f.y)) * sube(.40, .10, tx)); }
          else if (uQ > 2.5) c = clase(0, .9); else if (uQ > 1.5) c = mix(clase(4, .5 * olas(q / .8)) * .92, clase(1, .5 * olas(q / .6 + 3.)), sube(.38, .52, olas(q / 1.7)));
          else if (uQ > .5) c = mix(clase(4, .35), clase(3, .3), olas(q / 2.3));
          else { c = clase(1, .10 + .50 * olas(q / 31.) + .34 * olas(q / 8.3 + 5.)) * (1. + .03 * v * (step(.5, fract(q.x / 4.4)) - .5)); c = mix(c, clase(3, .35), .55 * sube(.68, .86, olas(q / 13. + 31.))); }
          sale = vec4(c, .42); }`),
      franja: compila(VFRANJA, `in vec2 vA; flat in vec4 vD; flat in vec2 vB; flat in int vK; uniform vec4 uC[16]; uniform vec3 uX; out vec4 sale; void main() { sale = uC[vK]; if (uX.z < .2 && vK > 4 && vK < 11 && uX.y < .5) { float s = (vA.x + vD.w * .047) / 1.8, m = floor(s), l = (s - m) * 1.8, v = abs(vA.y) - vB.y + .95; m = fract(sin(m * 12.9898 + vB.x) * 43758.5453); sale.rgb *= .97 + .045 * m - .10 * clamp((.012 - min(min(l, 1.8 - l), abs(v))) / uX.y + .5, 0., 1.) * clamp(2. - uX.y * 5., 0., 1.); } }`),
      // rayas de carril y pasos de peatones; no pasan por los cruces
      rayas: compila(VFRANJA, `
        in vec2 vA; flat in vec4 vD; flat in vec2 vB; flat in int vK; uniform float uW[16]; uniform vec3 uX; out vec4 sale;
        float ray(float d, float m) { return clamp((m - abs(d)) / uX.y + .5, 0., 1.); }
        void main() { float L = vB.x, w = vB.y, u = vA.x, v = vA.y, a0 = vD.y > 15. ? 0. : uW[int(vD.y)] + 1.2, a1 = vD.z > 15. ? 0. : uW[int(vD.z)] + 1.2, c = 0., z = 0., ce = 0., n = floor(w * 2. / 3.2 + .3); if (abs(v) > w) discard;
          bool p0 = vD.y < 11.5 && vD.y > 6.5, p1 = vD.z < 11.5 && vD.z > 6.5; float b = clamp((.5 - abs(fract(v / .95) - .5) * 2.) * .95 / uX.y + .5, 0., 1.) * step(abs(v), w - .3) * sube_(.9, .3, uX.y);
          if (p0) z = max(z, ray(u - a0 - 1.6, 1.5)); if (p1) z = max(z, ray(L - u - a1 - 1.6, 1.5)); float ini = a0 + (p0 ? 4.4 : 0.), fin = L - a1 - (p1 ? 4.4 : 0.);
          if (vK > 6) { float dentro = step(ini, u) * step(u, fin), g = v + w, k = floor(g / (2. * w / n) + .5); if (k > .5 && k < n - .5) ce = ray(g - k * 2. * w / n, .07) * step(fract(vD.w / 255. + u / 12.), .38); if (vK > 8) ce = max(ce, ray(abs(v) - w + .35, .07)); c = ce * dentro; if (p0) c = max(c, ray(u - ini, .18) * step(abs(v), w - .3)); if (p1) c = max(c, ray(u - fin, .18) * step(abs(v), w - .3)); }
          sale = vec4(.90, .89, .85, max(c * .85, z * b * .9)); }`.replace("float ray(", "float sube_(float a, float b, float x) { x = clamp((x - a) / (b - a), 0., 1.); return x; } float ray(")),
      charco: compila(`layout(location=0) in vec2 pos; uniform vec3 uD; out vec2 vU; void main() { vU = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.; gl_Position = vec4((pos / 16. + vU * 12. * step(pos.x, 32700.) + uD.xy) * uD.z, 0., 1.); }`, `in vec2 vU; out vec4 sale; void main() { float r = max(1. - dot(vU, vU), 0.); r *= r; sale = vec4(r * .14 + r * r * r * .66); }`),
      foco: compila(VSUELO.replace("in vec3 ij", "in vec2 ij") + ` uniform vec3 uCam; uniform float uPx, uFa; out float vF; void main() { vec2 p = uR.xy + ij / 16.; vP = vec3(p, z(p) + 7.5); vN = vP; float d = distance(vP, uCam), t = .55 / (d * uPx); vF = min(1., t / 1.4 + .16) * smoothstep(1., .75, d / uFa); gl_PointSize = clamp(t * 2.4, 1.8, 9.); gl_Position = ij.x > 32700. ? vec4(2., 2., 2., 1.) : uVP * vec4(vP, 1.); }`,
        `in float vF; uniform float uN; out vec4 sale; void main() { vec2 q = gl_PointCoord * 2. - 1.; float r = max(1. - dot(q, q), 0.); sale = vec4(vec3(1., .92, .78) * r * vF * uN, 1.); }`),
      // monumentos: la textura trae la luz y el color medio; las piedras, ladrillos y azulejos (tramas) se dibujan aquí, nítidos a cualquier distancia
      hito: compila(`
        layout(location=0) in vec3 pos; layout(location=1) in vec2 uv; layout(location=2) in vec2 m; layout(location=3) in float tr;
        uniform mat4 uVP; uniform highp vec3 uO, uCam; uniform float uEs, uPx; out vec3 vP; out vec3 vL; out vec2 vU, vM; flat out int vT;
        void main() { vL = pos * uEs; vP = uO + vL; vU = vec2(uv.x, 1. - uv.y); vM = m * .01; vT = int(tr);
          // los cables son cintas que se abren hacia la cámara, de un pixel cuando menos
          if (vT > 199 && vT < 237) { int q = vT - 200; vec3 v = vP - uCam; vP += normalize(cross(vec3(m * .001, 1.), v)) * max(q < 2 ? .062 : .095, length(v) * uPx) * (q % 2 == 0 ? -1. : 1.); vT = 0; }
          gl_Position = vT > 240 ? vec4(2., 2., 2., 1.) : uVP * vec4(vP, 1.); }`, `
        ${LUZ} in vec3 vP; in vec3 vL; in vec2 vU, vM; flat in int vT; uniform sampler2D uT, uE; uniform float uH, uAg; uniform vec4 uK[60]; out vec4 sale;
        float az(vec2 p) { vec3 q = fract(p.xyx * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
        float az3(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
        float ruido(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); vec2 o = vec2(0., 1.);
          return mix(mix(mix(az3(i), az3(i + o.yxx), f.x), mix(az3(i + o.xyx), az3(i + o.yyx), f.x), f.y), mix(mix(az3(i + o.xxy), az3(i + o.yxy), f.x), mix(az3(i + o.xyy), az3(i + 1.), f.x), f.y), f.z); }
        // agua de los tanques: 239 sale del centro hacia la orilla, 238 corre a lo largo; dos ondas corridas que se turnan, y el cielo donde se ve de canto
        vec3 fluye(vec3 c) { float px = length(fwidth(vM)), q = clamp(1.5 - px * 2.2, 0., 1.), t = uAg * .12, o = 0.; vec2 d = vT == 239 ? vM / max(length(vM), .5) : vec2(0., -1.);
          if (q > 0.) for (int i = 0; i < 2; i++) { float k = fract(t + float(i) * .5); vec2 p = vM - d * k * 2.6; o += (ruido(vec3(p * 1.7, float(i) * 9. + t * 2.)) * .6 + ruido(vec3(p * 5.3, float(i) * 5.)) * .4) * (1. - abs(2. * k - 1.)); }
          float e = pow(1. - abs(normalize(uCam - vP).z), 3.); return mix(c * (1. + (o - .5) * .34 * q), vec3(.66, .73, .78), e * .42 + max(o - .6, 0.) * .5 * q); }
        // 237: agua quieta de los tanques, con una onda apenas marcada; de día refleja un cielo azul con nubes, como en las fotos (el del mapa es crema), y de noche el del mapa
        vec3 espejo(vec3 c) { vec3 v = normalize(vP - uCam); float px = length(fwidth(vM)), q = clamp(1.5 - px * 2.2, 0., 1.), t = uAg * .25;
          vec3 n = normalize(vec3((vec2(ruido(vec3(vM * .9, t)), ruido(vec3(vM * .9 + 31., t))) - .5) * .07 * q, 1.)); float e = 1. - max(dot(-v, n), 0.); vec3 r = reflect(v, n);
          vec3 d = mix(vec3(.44, .57, .69), vec3(.80, .84, .85), smoothstep(.2, .75, r.z)); d = mix(d, vec3(.95, .94, .90), .7 * smoothstep(.5, .74, ruido(vec3(r.xy / (r.z + .2) * 1.7, 3.)) * .7 + ruido(vec3(r.xy / (r.z + .2) * 4.6, 9.)) * .3));
          return mix(c, mix(d, cielo(r), min(uN * 2., 1.)), mix(.28 + .72 * pow(e, 1.5), .12 + .88 * pow(e, 2.), uN)); }
        vec3 trama(vec2 m) {
          int i = (vT - 1) * 5; vec4 a = uK[i]; vec3 k1 = uK[i + 1].rgb, k2 = uK[i + 2].rgb, kj = uK[i + 3].rgb; vec2 w = fwidth(m) + 1e-5; float px = max(w.x, w.y), f = clamp(a.y / (px * 2.2) - .55, 0., 1.); if (f <= 0.) return vec3(1.);
          float j, h, g; vec3 k;
          if (a.w == 2.) { // mampostería: piedras sueltas
            vec2 p = m / a.xy; p += .42 * vec2(ruido(vec3(p * 2.1, 3.)) - .5, ruido(vec3(p * 2.1, 9.)) - .5); vec2 c = floor(p), q = p - c; float d1 = 9., d2 = 9.; vec2 id = c;
            for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 o = vec2(x, y), s = o + .15 + .7 * vec2(az(c + o), az(c + o + 57.)) - q; float d = length(s * a.xy) / a.y; if (d < d1) { d2 = d1; d1 = d; id = c + o; } else if (d < d2) d2 = d; }
            float b = (d2 - d1) * a.y * .5; j = clamp((a.z * .5 - b) / px + .5, 0., 1.); h = az(id + 3.); g = az(id + 19.); k = mix(k1, k2, h * h) * (.86 + .3 * g); if (az(id + 41.) < uK[i + 1].a) k = uK[i + 4].rgb * (.86 + .3 * g);
          } else {
            float r = floor(m.y / a.y), y = m.y - r * a.y, L = a.x, o = .5 * mod(r, 2.); if (a.w == 1. && a.x > .4) { L *= mix(.74, 1.28, az(vec2(r, 7.))); o = az(vec2(r, 3.)); }
            float x = m.x / L + o, n = floor(x); x = (x - n) * L; vec2 d = vec2(min(x, L - x), min(y, a.y - y)), q = clamp((a.z * .5 - d) / w + .5, 0., 1.); j = max(q.x, q.y); h = az(vec2(n, r)); g = az(vec2(n + 31., r + 5.));
            k = mix(k1, k2, a.w == 3. ? step(.5, h) : h) * (a.w == 3. ? .95 + .1 * g : .9 + .2 * g) * (a.w == 1. && g > .94 ? .8 : 1.); if (uK[i + 1].a > 0. && az(vec2(n + 7., r + 71.)) < uK[i + 1].a * (a.w == 3. ? smoothstep(.42, .62, ruido(vL * .35)) : 1.)) k = uK[i + 4].rgb * (a.w == 3. ? 1. : .85 + .3 * g);
            k *= 1. - .12 * smoothstep(.09 * a.y + .01, 0., min(d.x, d.y)) * step(px, a.y * .2);
          }
          return mix(vec3(1.), mix(k, kj, j), f); }
        void main() { vec3 c = texture(uT, vU, 1.6).rgb; vec3 n = uH > .5 ? foco(texture(uE, vU, 1.).rgb, 0.) : noche(c); if (vT == 238 || vT == 239) c = fluye(c); c = hora(recorte(c), n); if (vT == 237) c = espejo(c); if (vT > 0 && vT < 200) c *= mix(vec3(1.), trama(vM), .4); 
          float px = length(fwidth(vL)), g = clamp(1.3 - px * 9., 0., 1.); vec3 cn = cross(dFdx(vP), dFdy(vP));
          if (vT == 240) { // follaje: de cerca se rompe en hojas, sobre todo donde la copa se ve de canto
            float q = clamp(1.7 - px * 7., 0., 1.); if (q > 0.) { float e = abs(dot(normalize(cn), normalize(uCam - vP))), a = ruido(vL * 7.), b = ruido(vL * 19.); if (a * .55 + b * .45 > .34 + e * 1.3 + (1. - q)) discard; c *= 1. + ((b - .5) * 1.1 + (a - .5) * .7) * q; } }
          else if (g > 0.) c *= 1. + ((ruido(vL * 7.) - .5) * .05 + (ruido(vL * 23.) - .5) * .05 * clamp(1.4 - px * 26., 0., 1.)) * g;
          sale = vec4(bruma(c, vP), 1.); }`),
      hitoS: compila(`layout(location=0) in vec3 pos; layout(location=3) in float tr; uniform mat4 uVP; uniform vec3 uO; uniform float uEs; void main() { gl_Position = tr > 199. && tr != 240. ? vec4(2., 2., 2., 1.) : uVP * vec4(uO + pos * uEs, 1.); }`, NADA),
      // chorros y brisa de las fuentes: láminas que se deshacen en hilos. 241, cortina: metros a lo largo y parte de su altura; 242, penacho: metros desde su eje y parte de su largo
      brisa: compila(`layout(location=0) in vec3 pos; layout(location=2) in vec2 m; layout(location=3) in float tr; uniform mat4 uVP; uniform highp vec3 uO; uniform float uEs; out vec3 vP; out vec2 vM; flat out int vT;
        void main() { vP = uO + pos * uEs; vM = m * .01; vT = int(tr); gl_Position = vT > 240 ? uVP * vec4(vP, 1.) : vec4(2., 2., 2., 1.); }`, `
        ${LUZ} in vec3 vP; in vec2 vM; flat in int vT; out vec4 sale;
        float az(vec2 p) { vec3 q = fract(p.xyx * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
        float ruido(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(az(i), az(i + vec2(1., 0.)), f.x), mix(az(i + vec2(0., 1.)), az(i + 1.), f.x), f.y); }
        void main() { float px = fwidth(vM.x), q = clamp(1.5 - px * 4., 0., 1.), a, s = mix(.5, ruido(vec2(vM.x * 3.3, vM.y * 1.6)) * .5 + ruido(vec2(vM.x * 9.1 + 40., vM.y * 4.)) * .5, q);
          if (vT == 241) { float t = .55 + .45 * ruido(vec2(vM.x * .7, 7.)); a = smoothstep(t, t * .15, vM.y) * smoothstep(.22, .78, s) * .85; }
          else { float w = mix(.12, .60, sqrt(vM.y)); a = exp(-vM.x * vM.x / (w * w)) * smoothstep(1., .5, vM.y) * smoothstep(.05, .7, s) * .9; }
          sale = vec4(bruma(mix(vec3(.93, .96, 1.), vec3(.50, .38, .92), uN), vP), a); }`),
      lejos: compila(`
        layout(location=0) in vec3 pos; layout(location=1) in vec3 dia; layout(location=2) in vec3 osc; uniform mat4 uVP; uniform vec3 uO; uniform float uEs; out vec3 vP; out vec3 vC, vO; uniform float uN;
        void main() { vP = uO + pos * uEs; vC = pow(dia, vec3(.42)) * vec3(1., .95, .87); vO = osc; gl_Position = uVP * vec4(vP, 1.); }`, `${LUZ} in vec3 vP; in vec3 vC, vO; out vec4 sale; void main() { sale = vec4(bruma(hora(vC, foco(vO, 0.)), vP), 1.); }`),
      // el suelo pintado a detalle alrededor de cada monumento; se desvanece en la orilla
      parche: compila(`
        layout(location=0) in vec3 pos; layout(location=1) in float tapa; uniform mat4 uVP; uniform vec4 uD; out vec3 vP; out vec2 vU; out float vA; void main() { vP = pos; vA = tapa; vec2 d = pos.xy - uD.xy; vU = vec2(d.x * uD.z + d.y * uD.w, d.y * uD.z - d.x * uD.w); gl_Position = uVP * vec4(pos, 1.); }`, `
        ${LUZ} in vec3 vP; in vec2 vU; in float vA; uniform sampler2D uT, uE; uniform float uH, uA; uniform vec2 uL, uJ; out vec4 sale;
        void main() { vec2 u = vU / uL + .5; u.y = 1. - u.y; vec3 c = texture(uT, vec2(u.x, u.y * uJ.x), .8).rgb, n = uH > .5 ? foco(texture(uE, vec2(u.x, u.y * uJ.y)).rgb, .7) : noche(c); vec2 b = uL * .5 - abs(vU); sale = vec4(bruma(hora(recorte(c), n), vP), uA * (vA < 0. ? smoothstep(0., 16., min(b.x, b.y)) : sube(.12, .88, vA + (grano(vP.xy / 9.) + grano(vP.xy / 3.1) * .5 - .75) * .7 * (1. - abs(2. * vA - 1.))))); }`),
      // cielo: nubes altas y delgadas de día; estrellas de noche
      cielo: compila(`out vec2 v; void main() { v = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2) * 2. - 1.; gl_Position = vec4(v, .99999, 1.); }`, `
        ${LUZ} in vec2 v; uniform mat3 uB; out vec4 sale;
        void main() { vec3 d = normalize(uB * vec3(v, 1.)), c = cielo(d);
          if (d.z > .004) { vec2 p = d.xy / (d.z + .16) * mat2(.8, .6, -.6, .8) * vec2(1.3, 2.4); float f = grano(p) * .6 + grano(p * 2.1 + 7.) * .28 + grano(p * 4.3 + 3.) * .12, e = fwidth(f) * .8 + .001, k = 0.;
            for (int i = 0; i < 3; i++) { float t = .60 + .065 * float(i), v = sube(t - e, t + e, f) * sube(.015, .09, d.z); c = mix(c, mix(vec3(.93, .895, .83), vec3(1., .985, .95), float(i) * .5) * mix(1., .22, uN) * mix(vec3(1.), vec3(.85, .85, 1.2), uN), v); k = max(k, v); }
            if (uN > 0.) { vec2 s = vec2(atan(d.y, d.x) * 95., d.z * 120.), i = floor(s), q = fract(s) - .5; float r = azar(i); vec2 o = (vec2(azar(i + 5.), azar(i + 9.)) - .5) * .7; c += uN * step(.93, r) * sube(.12, .0, length(q - o)) * (.25 + .75 * azar(i + 2.)) * vec3(.85, .9, 1.) * sube(.03, .25, d.z) * (1. - k); } }
          sale = vec4(grado(c), 1.); }`),
    };
  } catch (e) { console.error(e); falla("No se pudo preparar el dibujo en 3D en este equipo."); return; }

  // ---- geometrías fijas ----
  const bufer = (d, t = gl.ARRAY_BUFFER, uso = gl.STATIC_DRAW) => { const b = gl.createBuffer(); gl.bindBuffer(t, b); gl.bufferData(t, d, uso); return b; };
  const atr = (i, n, t, paso = 0, d = 0, div = 0) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, false, paso, d); if (div) gl.vertexAttribDivisor(i, div); };
  // un cubo sin fondo, de -.5 a .5 y de 0 a 1 de alto; m, medio lado
  const caras = (v, ix, m, extra = [], n0 = 6) => { const cara = (n, e) => { const b = v.length / n0; e.forEach((p) => v.push(...p, ...n, ...extra)); ix.push(b, b + 1, b + 2, b, b + 2, b + 3); };
    cara([0, 0, 1], [[-m, -m, 1], [m, -m, 1], [m, m, 1], [-m, m, 1]]); cara([1, 0, 0], [[m, -m, 0], [m, m, 0], [m, m, 1], [m, -m, 1]]); cara([-1, 0, 0], [[-m, m, 0], [-m, -m, 0], [-m, -m, 1], [-m, m, 1]]);
    cara([0, 1, 0], [[m, m, 0], [-m, m, 0], [-m, m, 1], [m, m, 1]]); cara([0, -1, 0], [[-m, -m, 0], [m, -m, 0], [m, -m, 1], [-m, -m, 1]]); };
  const cubo = (() => { const v = [], ix = []; caras(v, ix, .5); return { v: bufer(new Float32Array(v)), i: bufer(new Uint8Array(ix), gl.ELEMENT_ARRAY_BUFFER) }; })();
  // lo que hay en las azoteas: el tinaco (cilindro) y diecinueve cajas; el séptimo dato dice qué pieza es (VTRASTO)
  const trastos = (() => { const v = [], ix = [], n = 8; for (let k = 0; k < n; k++) { const a = k * 2 * Math.PI / n, c = Math.cos(a), s = Math.sin(a); v.push(c, s, 0, c, s, 0, 0, c, s, .86, c, s, .15, 0, c * .55, s * .55, 1, c * .5, s * .5, 1, 0); }
    for (let k = 0; k < n; k++) { const a = 3 * k, b = 3 * ((k + 1) % n); ix.push(a, b, b + 1, a, b + 1, a + 1, a + 1, b + 1, b + 2, a + 1, b + 2, a + 2); if (k > 1) ix.push(2, 3 * (k - 1) + 2, 3 * k + 2); }
    for (let p = 1; p < (chico ? 3 : 5); p++) caras(v, ix, .5, [p], 7); const lejos = ix.length; for (let p = 5; p < (chico ? 14 : 20); p++) caras(v, ix, .5, [p], 7); return { v: bufer(new Float32Array(v)), i: bufer(new Uint16Array(ix), gl.ELEMENT_ARRAY_BUFFER), lejos, n: ix.length }; })();
  // copas: siete gajos redondos de cerca; de lejos, una sola bola que envuelve a esos gajos
  const copas = (() => {
    const ico = (n) => { const t = (1 + Math.sqrt(5)) / 2, u = (a) => { const m = Math.hypot(...a); return a.map((q) => q / m); }; let V = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map(u);
      let F = [0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1];
      for (; n--;) { const m = new Map(), med = (a, b) => { const k = a < b ? a * 4096 + b : b * 4096 + a; if (!m.has(k)) { m.set(k, V.length); V.push(u(V[a].map((q, i) => q + V[b][i]))); } return m.get(k); }, G = []; for (let i = 0; i < F.length; i += 3) { const [a, b, c] = F.slice(i, i + 3), d = med(a, b), e = med(b, c), f = med(c, a); G.push(a, d, f, d, b, e, f, e, c, d, e, f); } F = G; } return { V, F }; };
    const G = [[0, 0, -.02, .74], [.50, .12, -.18, .50], [-.02, .52, -.08, .52], [-.50, .18, -.22, .48], [-.30, -.44, -.04, .54], [.30, -.46, -.24, .47], [.08, .02, .46, .52]], N = (a) => { const m = Math.hypot(...a) || 1; return a.map((q) => q / m); }, onda = (p) => 1 + .09 * Math.sin(p[0] * 7.1 + p[2] * 4.3 + 1.) * Math.sin(p[1] * 6.3 + p[2] * 3.1 + 2.);
    const forma = (n, cerca, lados) => { const v = [], ix = [], { V, F } = ico(n);
      if (cerca) for (const [x, y, z, r] of G) { const b = v.length / 6; for (const d of V) { const p = [x + d[0] * r, y + d[1] * r, z + d[2] * r], k = onda(p); v.push(...p.map((q) => q * k), ...N([d[0] * .75 + p[0] * .5, d[1] * .75 + p[1] * .5, d[2] * .75 + p[2] * .5 + .1])); } for (const i of F) ix.push(b + i); }
      else { for (const d of V) { let R = 0, m = d; for (const [x, y, z, r] of G) { const q = d[0] * x + d[1] * y + d[2] * z, s = r * r - x * x - y * y - z * z + q * q; if (s > 0 && q + Math.sqrt(s) > R) { R = q + Math.sqrt(s); m = N([d[0] * R - x * .7, d[1] * R - y * .7, d[2] * R - z * .7 + .08]); } } const k = n ? 1 : 1.06; v.push(...d.map((q) => q * R * k), ...m); } ix.push(...F); }
      for (let k = 0; k < lados; k++) { const a = k * 2 * Math.PI / lados, c = Math.cos(a), s = Math.sin(a), b = v.length / 6; v.push(c * 1.35, s * 1.35, -3, c, s, 0, c * .8, s * .8, -2, c, s, 0); const o = k + 1 < lados ? b + 2 : b + 2 - 2 * lados; ix.push(b, o, o + 1, b, o + 1, b + 1); }
      return { v: bufer(new Float32Array(v)), i: bufer(new Uint16Array(ix), gl.ELEMENT_ARRAY_BUFFER), n: ix.length }; };
    return [forma(1, true, 6), forma(1, false, 4), forma(0, false, 0)]; })();
  // franjas: el molde de un tramo de calle, con las puntas redondas (o sin ellas, para las rayas)
  const franjas = [8, 2, 0].map((n) => { const v = []; if (n) for (const e of [0, 1]) for (let i = 0; i <= n; i++) { const a = Math.PI * (i / n + (e ? -.5 : .5)); v.push(e, Math.cos(a), Math.sin(a)); } else v.push(0, 0, 1, 0, 0, -1, 1, 0, -1, 1, 0, 1); return { v: bufer(new Float32Array(v)), n: v.length / 3 }; });
  const rejilla = (nx, ny, pasos) => { const v = [], w = nx + 1; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) v.push(i, j, 0); const borde = v.length / 3; const id = new Map();
    const falda = (i, j) => { const k = j * w + i; if (!id.has(k)) { id.set(k, v.length / 3); v.push(i, j, 1); } return id.get(k); };
    const niveles = pasos.map((s) => { const ix = []; for (let j = 0; j < ny; j += s) for (let i = 0; i < nx; i += s) { const a = j * w + i, b = a + s, c = a + s * w, d = c + s; ix.push(a, c, b, b, c, d); }
      const pega = (i, j, i2, j2) => { const a = j * w + i, b = j2 * w + i2, c = falda(i, j), d = falda(i2, j2); ix.push(a, b, c, b, d, c); };
      for (let i = 0; i < nx; i += s) { pega(i, 0, i + s, 0); pega(i, ny, i + s, ny); } for (let j = 0; j < ny; j += s) { pega(0, j, 0, j + s); pega(nx, j, nx, j + s); } return ix; });
    const vao = gl.createVertexArray(); gl.bindVertexArray(vao); bufer(new Float32Array(v)); atr(0, 3, gl.FLOAT); const todo = niveles.flat(); bufer(new Uint32Array(todo), gl.ELEMENT_ARRAY_BUFFER); gl.bindVertexArray(null);
    let o = 0; return { vao, n: niveles.map((x) => { const r = [o * 4, x.length]; o += x.length; return r; }), borde }; };
  const RJ = rejilla(64, 64, [1, 2, 4, 8]), RF = rejilla(25, 25, [1]);
  // ---- imágenes en las que se dibuja: el tapete y las sombras ----
  const af = gl.getExtension("EXT_texture_filter_anisotropic");
  const filtra = (mn, mg, aniso) => { for (const [p, v] of [[gl.TEXTURE_MIN_FILTER, mn], [gl.TEXTURE_MAG_FILTER, mg], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, p, v); if (af && aniso) gl.texParameterf(gl.TEXTURE_2D, af.TEXTURE_MAX_ANISOTROPY_EXT, aniso); };
  const tablero = (n, f, mips) => { const t = gl.createTexture(), m = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, mips ? Math.log2(n) + 1 : 1, f, n, n); filtra(mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR, gl.LINEAR, mips ? 8 : 0); gl.bindFramebuffer(gl.FRAMEBUFFER, m); return [t, m]; };
  const niveles = [0, 1, 2].map(() => { const [t] = tablero(Q.tapete, gl.RGBA8, true), [l, g] = tablero(Q.charco, gl.R8, false); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, l, 0); return { t, l, g, x: 0, y: 0, s: 0, v: -1, vl: -1, cuando: 0 }; });
  // el tapete se teje por cuartos, uno en cada cuadro, sobre una imagen de repuesto que entra cuando está completa: el telar pesa la cuarta parte y ningún cuadro carga con todo
  const LT = Q.tapete / 2, [corte, alCorte] = tablero(LT, gl.RGBA8, false); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, corte, 0); let [repuesto] = tablero(Q.tapete, gl.RGBA8, true), obra = null;
  const telar = gl.createFramebuffer(), M4 = Math.min(4, gl.getParameter(gl.MAX_SAMPLES)); gl.bindFramebuffer(gl.FRAMEBUFFER, telar);
  for (const [f, a] of [[gl.RGBA8, gl.COLOR_ATTACHMENT0], [gl.DEPTH24_STENCIL8, gl.DEPTH_STENCIL_ATTACHMENT]]) { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, M4, f, LT, LT); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, a, gl.RENDERBUFFER, r); }
  const sombras = [0, 1].map(() => { const [t, f] = tablero(Q.sombra, gl.DEPTH_COMPONENT24, false); filtra(gl.NEAREST, gl.NEAREST);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, t, 0); gl.drawBuffers([gl.NONE]); return { t, f, m: new Float32Array(16), x: 0, y: 0, h: 0, v: -1, cuando: 0 }; });
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);

  // lo que estorba en la plaza de Tonalá, mientras se vuelve a hornear la ciudad (QUITA en hitos/sitios.py): el Santuario, el Palacio, el mercado, las casas y las lonas del tianguis, que salían como casas. El octavo es la plaza con sus andadores; los siete siguientes, las casas del Andador Independencia, en Tlaquepaque, y la calle misma, que no lleva faroles de avenida; los dos que siguen, las carpas del estacionamiento del Akron; el último, El Parián hasta la banqueta
  const SOBRAN = [[11053.8, -4954, 11102, -4966.6, 11106.8, -4938.2, 11099.2, -4936.4, 11060.5, -4927], [11104.5, -4884.8, 11115.7, -4886.7, 11118.4, -4880, 11138.3, -4885.3, 11138.2, -4893.9, 11142.9, -4893.9, 11132.4, -4929.3, 11132.7, -4931.1, 11129.1, -4930.2, 11125.6, -4942.8, 11106.8, -4938.2, 11099.2, -4936.4, 11102.9, -4916, 11098.7, -4913.8], [11147.1, -4934.6, 11156.6, -4896.8, 11199.5, -4907.7, 11188, -4944.6], [11098.1, -4968.5, 11118.6, -4973.8, 11112.5, -4997.1, 11092, -4991.7], [11121.9, -4986.5, 11151.6, -4994.2, 11150, -5000.2, 11120.3, -4992.5], [11188.3, -4984.1, 11238, -4993.1, 11239.5, -4984.5, 11230.3, -4982.1, 11234.4, -4959.6, 11232.1, -4943.8, 11234.6, -4930, 11233.4, -4914, 11201.9, -4908.4], [11145.7, -4979.3, 11187.1, -4990, 11175.6, -5034.2, 11134.2, -5023.4], [11120.4, -4976.4, 11187.2, -4993.8, 11209.9, -4906.7, 11143.1, -4889.3], [3845.8, -3353.9, 3845.8, -3338.6, 3823.2, -3339.6, 3823.2, -3345.9, 3802.8, -3346.5, 3802.8, -3353.7], [3768.8, -3328.1, 3762.4, -3328.2, 3762.6, -3354, 3795.8, -3353.8, 3795.6, -3334.9, 3785.9, -3335, 3785.9, -3330.4, 3777.9, -3330.5, 3777.7, -3313, 3768.2, -3313.1], [3764.1, -3412.7, 3800.2, -3412.1, 3799.3, -3361.4, 3756.7, -3362.1, 3758.1, -3445.7, 3767.4, -3445.5, 3766.9, -3415, 3764.2, -3415.1], [3843.9, -3384.4, 3861.4, -3384.4, 3861.4, -3363, 3831.4, -3363, 3831.4, -3384.2, 3837.8, -3384.3, 3837.8, -3380.5, 3843.9, -3380.5], [3842.5, -3380.6, 3838.7, -3380.7, 3838.8, -3390.8, 3842.6, -3390.8], [3757, -3362, 3757, -3354.2, 3791, -3354.2, 3791, -3362], [3807, -3362, 3807, -3354.2, 3847, -3354.2, 3847, -3362], [-12133, 1228, -12120, 1228, -12120, 1264, -12133, 1264], [-12132, 1266, -12123, 1266, -12123, 1297, -12132, 1297],
    // Centro: la calle peatonal 16 de Septiembre entre la Plaza de Armas y Juárez, donde los datos traen un edificio que no existe (en el satélite ahí camina gente), y una casa de la Plaza de los Mariachis que viene dos veces
    [131, 651, 135.2, 588, 158.4, 588, 158.4, 619, 158, 651], [789.5, 563.6, 792.6, 563.6, 792.6, 566.6, 789.5, 566.6], [3924.5, -3448.9, 3996.3, -3451.3, 4000.3, -3448, 4003.2, -3377.5, 4004.5, -3364, 3924.5, -3364], [132.5, -142, 146, -144.3, 140, -187, 122.8, -187.8], [-3048.9, -1588.6, -2988.5, -1617.1, -2988.1, -1630.2, -2981.2, -1665.2, -3018.7, -1665.2, -3019.5, -1658.7, -3038.7, -1658.7, -3044.4, -1646.5], [968.5, 225.5, 996, 221.5, 1016.5, 211, 1004.5, 171, 988.8, 166.8, 971.5, 175, 975.3, 190, 961.8, 194.5], [-1142.3, 3706.9, -1091.7, 3708.1, -1069.3, 3714.2, -1061.1, 3704, -1042.4, 3691.8, -1018.3, 3653.1, -1018.3, 3638.8, -1061.1, 3624.5, -1097.8, 3624.5, -1090.9, 3640.8, -1091.7, 3662.2, -1134.1, 3663.3, -1140.7, 3667.3], [102.1, -79.1, 66.2, -68.6, 61.6, -70.6, 41.8, -119.4, 40.5, -122.5, 90.3, -122.2, 88, -121.5], [-4059.4, 5593, -4046.6, 5599.2, -4019, 5556.2, -3996.8, 5588.6, -4001.6, 5553.2, -4019, 5543.8, -4008.5, 5521.5, -4036.8, 5531.5]];
  const sobra = (x, y) => { if ((x < 11050 || x > 11245 || y < -5040 || y > -4875) && (x < 3756 || x > 4005 || y < -3452 || y > -3313) && (x < -12133 || x > -12120 || y < 1228 || y > 1297) && (x < 131 || x > 793 || y < 563 || y > 651) && (x < 122 || x > 147 || y < -188 || y > -142) && (x < -3049 || x > -2981 || y < -1666 || y > -1588) && (x < 961 || x > 1017 || y < 166 || y > 226) && (x < -1143 || x > -1018 || y < 3624 || y > 3715) && (x < 40 || x > 103 || y < -123 || y > -68) && (x < -4060 || x > -3996 || y < 5521 || y > 5600)) return false; return SOBRAN.some((q) => { let si = false; for (let i = 0, j = q.length - 2; i < q.length; j = i, i += 2) if ((q[i + 1] > y) !== (q[j + 1] > y) && x < q[i] + (y - q[i + 1]) * (q[j] - q[i]) / (q[j + 1] - q[i + 1])) si = !si; return si; }); };
  // ---- datos ----
  let V = ""; // versión del horneado: así el navegador no mezcla losas viejas con nuevas
  let nSuelo = 0, nSombra = 0; // suben cuando llega algo que cambia el tapete o las sombras
  // recién publicada una versión, unos archivos contestan 404 por un minuto y el navegador lo recuerda un día: se vuelve a pedir sin su memoria
  const pide = async (u, o = u.includes("?") ? undefined : { cache: "no-cache" }) => { let r = await fetch(u, o); if (!r.ok) r = await fetch(u, { cache: "reload" }); if (!r.ok) throw new Error(u + " " + r.status); return r; };
  const abre = async (u) => { let b = await (await pide(u)).arrayBuffer(); const c = new Uint8Array(b, 0, 2); if (c[0] === 31 && c[1] === 139) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer(); return b; };
  const nace = (w, h, f) => { const t = Object.assign(gl.createTexture(), { w, h, v: 1 }); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1 + Math.floor(Math.log2(Math.max(w, h))), f, w, h); filtra(gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR, 8); return t; };
  const remata = () => new Promise((ok) => { const s = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); const mira = () => { if (gl.getSyncParameter(s, gl.SYNC_STATUS) === gl.UNSIGNALED) setTimeout(mira, 8); else { gl.deleteSync(s); ok(); } }; mira(); });
  // copia una foto 2^k veces más chica (con 0, igual), en bloques si se puede. Los bloques se recogen cuando ya están hechos, para no hacer esperar a nadie
  const calca = gl.createFramebuffer(), encoge = async (t, k, q = 0) => { const w = t.w >> k || 1, h = t.h >> k || 1, n = 1 + Math.floor(Math.log2(Math.max(w, h))), pega = (q, i) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, q, i);
    if (!BL) { const r = nace(w, h, gl.RGB8); gl.bindFramebuffer(gl.FRAMEBUFFER, calca); for (let i = 0; i < n; i++) { pega(t, k + i); gl.copyTexSubImage2D(gl.TEXTURE_2D, i, 0, 0, 0, 0, w >> i || 1, h >> i || 1); } pega(null, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null); return r; }
    const a = w + 3 >> 2, b = h + 3 >> 2, c = gl.createTexture(), v = gl.createBuffer(), N = [], { p, u } = P.bloque; let x = 0, o = 0; gl.bindTexture(gl.TEXTURE_2D, c); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32UI, a + 4, b + (b >> 1) + 2);
    gl.bindFramebuffer(gl.FRAMEBUFFER, calca); pega(c, 0); gl.useProgram(p); gl.bindVertexArray(hueco); pon(0, t);
    for (let i = 0; i < n; i++) { const W = w >> i || 1, H = h >> i || 1, A = W + 3 >> 2, B = H + 3 >> 2, X = i ? x : 0, Y = i ? b : 0; if (i) x += A; N.push([X, Y, A, B, W, H, o]); o += A * B * 16; gl.viewport(X, Y, A, B); gl.uniform4i(u.uI, X, Y, k + i, q); gl.drawArrays(gl.TRIANGLES, 0, 3); }
    gl.bindBuffer(gl.PIXEL_PACK_BUFFER, v); gl.bufferData(gl.PIXEL_PACK_BUFFER, o, gl.STREAM_COPY); for (const [X, Y, A, B, , , O] of N) gl.readPixels(X, Y, A, B, gl.RGBA_INTEGER, gl.UNSIGNED_INT, O);
    gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); pega(null, 0); gl.deleteTexture(c); gl.bindFramebuffer(gl.FRAMEBUFFER, null); await remata(); const r = Object.assign(nace(w, h, BL), { v: t.v });
    gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, v); N.forEach(([, , A, B, W, H, O], i) => gl.compressedTexSubImage2D(gl.TEXTURE_2D, i, 0, 0, W, H, BL, A * B * 16, O)); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, null); gl.deleteBuffer(v); return r; };
  // los bloques se prueban una vez, con ocho de cada modo, muy contrastados y con los pasos revueltos: si uno sale mal, las fotos se quedan sin comprimir
  const prueba = (async () => { await 0; if (!BL) return; const n = 16, d = new Uint8Array(n * n * 4), z = new Uint8Array(n * n * 4); for (let i = 0; i < n * n * 4; i++) { const k = i & 3, x = i >> 2 & 15, y = i >> 6, b = x >> 2 | y & 12, u = x & 3, v = y & 3, q = 12 + (b * 5 + k * 7) % 8 * 9 + 160 * (b < 8 ? (u * 3 + v * 4 + b) % 8 / 7 : (k === b % 3 ? v : u) / 3); d[i] = k > 2 ? 255 : b >> k & 1 ? 255 - q : q; }
    try { const t = nace(n, n, gl.RGBA8); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, n, n, gl.RGBA, gl.UNSIGNED_BYTE, d); gl.generateMipmap(gl.TEXTURE_2D); const r = await encoge(t, 0), u = usa(P.fondo); gl.bindFramebuffer(gl.FRAMEBUFFER, alCorte); gl.viewport(0, 0, n, n); gl.bindVertexArray(hueco); pon(0, r); pon(3, r); gl.uniform4f(u.uD, -1, -1, 2, -2); gl.uniform4f(u.uR, -1, 1, 2, 1);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.readPixels(0, 0, n, n, gl.RGBA, gl.UNSIGNED_BYTE, z); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteTexture(t); gl.deleteTexture(r); if (d.some((q, i) => i % 4 < 3 && Math.abs(q - z[i]) > 14)) throw new Error("los bloques salen mal"); } catch (e) { console.warn(e.message); BL = 0; } })();
  // el alto de una foto en bloques se completa a un múltiplo de m repitiendo su última orilla, para que siga siendo de 4 en 4 cuando se achique (tres veces, a lo más); «v» es la parte que sí es foto
  const imagen = async (u) => createImageBitmap(await (await pide(u)).blob());
  const subeImagen = async (im, k = 0, m = 32, color = 0) => { await prueba; const { width: w, height: q } = im, h = BL && color >= 0 ? Math.ceil(q / m) * m : q, f = h > q && await createImageBitmap(im, 0, q - 1, w, 1), t = nace(w, h, gl.RGB8); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGB, gl.UNSIGNED_BYTE, im); for (let i = q; i < h; i++) gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, i, gl.RGB, gl.UNSIGNED_BYTE, f);
    im.close(); if (f) f.close(); gl.generateMipmap(gl.TEXTURE_2D); t.v = q / h; if (color >= 0 && (BL || k)) { const r = await encoge(t, k, color); gl.deleteTexture(t); return r; } return t; };
  const textura = async (u) => subeImagen(await imagen(u), 0, 32, -1);   // sin comprimir: la que se lee como dato y no como foto
  // las losas del suelo traen dos imágenes en una: el color arriba y la luz abajo (sol, cielo, y agua o calle)
  let Thumedal = null; const humedales = () => textura("/ciudad-humedales.webp").then((t) => { gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); Thumedal = t; });
  const pareja = async (u, cruda) => { const b = await (await pide(u)).blob(), [c, l] = await Promise.all([0, 512].map(async (y) => subeImagen(await createImageBitmap(b, 0, y, 512, 512), 0, 32, cruda ? -1 : y ? 2 : 1))); return { c, l, cruda }; };
  const sueltaPareja = (t) => { gl.deleteTexture(t.c); gl.deleteTexture(t.l); };
  let IDX, Zd, Tz, Tzf, Tl, densidad, Tbase, Tfuera; const losas = [], lomas = [];
  const cota = (x, y) => { const d = IDX.denso, w = d.w, m = w - 1.001, n = d.h - 1.001; let c = (x - d.x) / d.c, r = (d.y - y) / d.c; c = c < 0 ? 0 : c > m ? m : c; r = r < 0 ? 0 : r > n ? n : r; const i = c | 0, j = r | 0, k = j * w + i, a = Zd[k], b = Zd[k + w]; c -= i; r -= j; const p = a + (Zd[k + 1] - a) * c, q = b + (Zd[k + w + 1] - b) * c; return (p + (q - p) * r) / 10; };
  // el suelo que se ve son los triángulos de RJ, más anchos que el relieve: la altura se lee sobre el triángulo, para que nada flote ni se hunda
  const altura = (x, y) => { const x0 = OX0 - IDX.origen[0], y1 = OY1 - IDX.origen[1], u = x - x0, v = y1 - y; if (u < 0 || v < 0 || u >= 49000 || v >= 48000) return cota(x, y);
    const w = (u < 48000 ? LADO : 1000) / 64, h = LADO / 64, a = Math.floor(u / w), b = Math.floor(v / h), i = u / w - a, j = v / h - b, X = x0 + a * w, Y = y1 - b * h, p = cota(X + w, Y), q = cota(X, Y - h);
    if (i + j < 1) { const o = cota(X, Y); return o + (p - o) * i + (q - o) * j; } const o = cota(X + w, Y - h); return o + (q - o) * (1 - i) + (p - o) * (1 - j); };

  // triangula un contorno por orejas; devuelve índices de sus vértices
  const orejas = (p, n) => { const id = [], sal = []; let A = 0; for (let i = 0, j = n - 1; i < n; j = i++) A += p[2 * j] * p[2 * i + 1] - p[2 * i] * p[2 * j + 1]; for (let i = 0; i < n; i++) id.push(A > 0 ? i : n - 1 - i);
    const X = (i) => p[2 * i], Y = (i) => p[2 * i + 1], giro = (a, b, c) => (X(b) - X(a)) * (Y(c) - Y(a)) - (Y(b) - Y(a)) * (X(c) - X(a)); let vueltas = 0, i = 0;
    while (id.length > 3 && vueltas < id.length) { const m = id.length, a = id[(i + m - 1) % m], b = id[i % m], c = id[(i + 1) % m]; let ok = giro(a, b, c) > 0;
      if (ok) for (const q of id) if (q !== a && q !== b && q !== c && giro(a, b, q) >= 0 && giro(b, c, q) >= 0 && giro(c, a, q) >= 0) { ok = false; break; }
      if (ok) { sal.push(a, b, c); id.splice(i % m, 1); vueltas = 0; } else { i++; vueltas++; } if (i >= id.length) i = 0; }
    for (let k = 1; k < id.length - 1; k++) sal.push(id[0], id[k], id[k + 1]); return sal; };
  const azar = (x, y) => { const s = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453; return s - Math.floor(s); };

  // qué tan construido está cada cuadro de 16 m de la losa y sus vecinos: rojo, si hay casas; verde, qué tanto son naves o edificios grandes. Con eso se pinta el suelo de los lotes
  const loteado = (g) => { const N = 125, a = new Float32Array(N * N), c = new Float32Array(N * N), pon = (x, y, m, grande) => { const i = Math.floor(x / 16) + N * Math.floor(y / 16); if (x < 0 || y < 0 || x >= 2000 || y >= 2000) return; a[i] += m; if (grande) c[i] += m; };
    if (g.datos) { const { cx, cy, l, w, an } = g.datos; for (let i = 0; i < g.nc; i++) { const L = l[i] / 10, W = w[i] / 10, A = L * W, n = Math.ceil(L / 14), m = Math.ceil(W / 14), r = an[i] * Math.PI / 256, C = Math.cos(r), S = Math.sin(r); for (let j = 0; j < n; j++) for (let k = 0; k < m; k++) { const u = ((j + .5) / n - .5) * L, v = ((k + .5) / m - .5) * W; pon(cx[i] / 32 + u * C - v * S, cy[i] / 32 - u * S - v * C, A / n / m, A > 420); } } }
    if (g.planos) { const { pn, xy } = g.planos; let k = 0; for (let e = 0; e < pn.length; e++) { const n = pn[e]; let x = 0, y = 0, A = 0; for (let i = 0, j = n - 1; i < n; j = i++) { const p = 2 * (k + i), q = 2 * (k + j); x += xy[p]; y += xy[p + 1]; A += xy[q] * xy[p + 1] - xy[p] * xy[q + 1]; } A = Math.abs(A) / 512; for (let i = 0; i < n; i++) pon(1000 + xy[2 * (k + i)] / 16, 1000 + xy[2 * (k + i) + 1] / 16, A / (n + 1), A > 420); pon(1000 + x / n / 16, 1000 + y / n / 16, A / (n + 1), A > 420); k += n; } }
    const d = new Uint8Array(N * N * 2); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let s = 0, q = 0; for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const X = x + i, Y = y + j; if (X < 0 || Y < 0 || X >= N || Y >= N) continue; const f = i || j ? 1 : 2.5; s += f * a[X + N * Y]; q += f * c[X + N * Y]; } d[2 * (x + N * y)] = Math.min(255, s * 1.1); d[2 * (x + N * y) + 1] = s ? 255 * q / s : 0; }
    g.lote = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, g.lote); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG8, N, N, 0, gl.RG, gl.UNSIGNED_BYTE, d); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); };
  // Miravalle: donde va el modelo de la planta se esconden las casas genéricas (dentro de los contornos) y los árboles que caen sobre tanques, techos y obra; y el terreno se vuelve el plano donde se asienta.
  // Es lo mismo que hará hornea.py con QUITA y PARCHES de sitios.py la próxima vez que se hornee la ciudad: quitar este bloque en ese mismo commit, porque aplanar dos veces vuelve a mover la orilla del terreno.
  const PLANTAS = [{ llano: [760, -5765, 560, 440], casas: [[[499, -5720], [526, -5676], [530, -5674], [543, -5651], [573, -5616], [593, -5611], [594, -5607], [625, -5614], [627, -5590], [687, -5585], [770, -5581], [799, -5675], [824, -5700], [818, -5880], [678, -5976]], [[779, -5577], [1007, -5558], [1013, -5620], [1006, -5691], [906, -5687], [874, -5672], [820, -5670], [814, -5663], [807, -5638], [792, -5643]]], piezas: [[[779, -5577], [1007, -5558], [1013, -5620], [1006, -5691], [906, -5687], [874, -5672], [820, -5670], [814, -5663], [807, -5638], [792, -5643]], [[679, -5651], [701, -5659], [674, -5741], [651, -5731]], [[784, -5693], [808, -5703], [786, -5788], [761, -5779]], [[530, -5684], [556, -5700], [538, -5738], [508, -5723]], [[699, -5802], [769, -5827], [755, -5896], [683, -5865]], [[592, -5662], [595, -5654], [608, -5649], [614, -5635], [609, -5621], [594, -5615], [580, -5620], [574, -5634], [576, -5640], [579, -5648], [577, -5654], [565, -5658], [559, -5672], [564, -5686], [570, -5684], [572, -5690], [578, -5692], [592, -5687], [598, -5672], [595, -5663]], [[736, -5608], [693, -5596], [686, -5619], [729, -5631]], [[631, -5751], [635, -5752], [633, -5759], [659, -5766], [663, -5751], [658, -5749], [660, -5739], [624, -5729], [621, -5738], [627, -5739], [625, -5746], [632, -5748]], [[692, -5768], [679, -5764], [670, -5794], [664, -5792], [659, -5806], [678, -5812]], [[581, -5817], [567, -5792], [558, -5798], [572, -5822]], [[553, -5795], [574, -5785], [570, -5779], [559, -5785], [556, -5779], [547, -5784]]], tanques: [[594, -5634], [578, -5672], [651, -5658], [636, -5696], [755, -5702], [738, -5738], [670, -5904], [706, -5920]] },
    // El Ahogado: todo lo que cae dentro de su barda se dibuja aparte
    { llano: [9795, -17850, 420, 420], casas: [[[9560, -17753], [9943, -17559], [10048, -18116], [9999, -18134], [9997, -18126], [9722, -18234], [9694, -18145], [9659, -18034], [9631, -17968], [9607, -17882], [9596, -17833]]], piezas: [[[9789, -17723], [9858, -17702], [9913, -17884], [9844, -17905]], [[9806, -17939], [9883, -17916], [9897, -17964], [9820, -17987]], [[9672, -17864], [9634, -17872], [9643, -17894], [9676, -17883]], [[9677, -17898], [9654, -17904], [9659, -17923], [9684, -17918]], [[9694, -17934], [9681, -17937], [9687, -17963], [9701, -17959]], [[9697, -17769], [9685, -17730], [9674, -17732], [9664, -17737], [9675, -17776]], [[9695, -17729], [9686, -17731], [9692, -17751], [9700, -17749]], [[9704, -17711], [9709, -17708], [9706, -17702], [9701, -17704]], [[9686, -17721], [9679, -17722], [9680, -17729], [9687, -17728]], [[9769, -17708], [9768, -17702], [9764, -17703], [9764, -17708]], [[9778, -17705], [9775, -17697], [9772, -17697], [9774, -17706]], [[9718, -17765], [9720, -17780], [9731, -17779], [9729, -17763]], [[9896, -17696], [9909, -17696], [9909, -17682], [9896, -17682]], [[9866, -17668], [9852, -17664], [9850, -17673], [9864, -17676]], [[9868, -17668], [9868, -17678], [9881, -17679], [9882, -17660], [9871, -17660], [9871, -17668]], [[9893, -17680], [9895, -17680], [9897, -17669], [9895, -17669]], [[9891, -17624], [9875, -17622], [9873, -17632], [9871, -17641], [9875, -17642], [9875, -17645], [9884, -17646], [9884, -17642], [9885, -17643], [9885, -17646], [9888, -17646]], [[9882, -17604], [9884, -17610], [9896, -17605], [9893, -17599]], [[9820, -17665], [9817, -17656], [9814, -17656], [9817, -17666]], [[9812, -17666], [9811, -17659], [9795, -17663], [9796, -17670]], [[9918, -17640], [9926, -17642], [9930, -17624], [9922, -17622]], [[9902, -17638], [9909, -17640], [9913, -17620], [9906, -17618]], [[9620, -17796], [9619, -17788], [9604, -17790], [9605, -17803], [9617, -17802], [9616, -17796]], [[9639, -17969], [9641, -17978], [9648, -17976], [9645, -17968]], [[9716, -18123], [9742, -18115], [9738, -18103], [9718, -18108], [9716, -18102], [9710, -18104]]], tanques: [[9701, -17808], [9765, -17792], [9722, -17878], [9786, -17855], [9768, -17979], [9700, -17998], [9902, -17764], [9944, -17751], [9917, -17808], [9959, -17796], [9959, -17925], [9741, -17737, 12], [9746, -17708, 12], [9766, -17728, 12], [9753, -17757, 10], [9645, -17827, 13], [9745, -17939, 9]] }];
  const dentro = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if (p[i][1] > y !== p[j][1] > y && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
  const planta = (x, y) => PLANTAS.find(({ llano: [a, b, l, w] }) => Math.abs(x - a) < l / 2 + 60 && Math.abs(y - b) < w / 2 + 180), sinCasa = (x, y) => !!planta(x, y)?.casas.some((p) => dentro(p, x, y)), sinArbol = (x, y) => { const q = planta(x, y); return !!q && (q.tanques.some(([a, b, r = 25]) => Math.hypot(x - a, y - b) < r + (q === PLANTAS[1] && r === 25 ? 3 : 0)) || q.piezas.some((p) => dentro(p, x, y))); };
  const allana = (z, D) => { for (const { llano: [cx, cy, l, w] } of PLANTAS) allanaUna(z, D, cx, cy, l, w); }, allanaUna = (z, D, cx, cy, l, w) => { const A = [0, 0, 0, 0, 0, 0, 0, 0, 0], i0 = Math.floor((cx - l / 2 - 190 - D.x) / D.c), i1 = Math.ceil((cx + l / 2 + 190 - D.x) / D.c), j0 = Math.floor((D.y - cy - w / 2 - 190) / D.c), j1 = Math.ceil((D.y - cy + w / 2 + 190) / D.c), por = (f) => { for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const x = D.x + i * D.c - cx, y = D.y - j * D.c - cy; f(j * D.w + i, x, y, Math.hypot(Math.max(Math.abs(x) - l / 2, 0), Math.max(Math.abs(y) - w / 2, 0))); } };
    por((k, x, y, d) => { if (d < 20) [x * x, x * y, x, y * y, y, 1, x * z[k], y * z[k], z[k]].forEach((v, q) => { A[q] += v; }); }); const [a, b, c, d, e, f, p, q, r] = A, det = a * (d * f - e * e) - b * (b * f - e * c) + c * (b * e - d * c), u = (p * (d * f - e * e) - b * (q * f - e * r) + c * (q * e - d * r)) / det, v = (a * (q * f - e * r) - p * (b * f - e * c) + c * (b * r - q * c)) / det, t = (a * (d * r - q * e) - b * (b * r - q * c) + p * (b * e - d * c)) / det;
    por((k, x, y, d) => { const m = lim((175 - d) / 130, 0, 1); z[k] = Math.round(z[k] + m * m * (3 - 2 * m) * (u * x + v * y + t - z[k])); }); };

  const lee = (L, b) => {
    const [nc, np, nv, na] = new Uint32Array(b, 0, 4), g = { nc }; let o = 16; const u16 = (n) => { const r = new Uint16Array(b, o, n); o += 2 * n; return r; }, u8 = (n) => { const r = new Uint8Array(b, o, n); o += n; return r; };
    const cx = u16(nc), cy = u16(nc), l = u16(nc), w = u16(nc), an = u8(nc), h = u8(nc), t = u8(nc); if (o & 1) o++;
    const z = new Int16Array(nc); for (let i = 0; i < nc; i++) if (sobra(L.x + cx[i] / 32, L.y - cy[i] / 32) || sinCasa(L.x + cx[i] / 32, L.y - cy[i] / 32)) l[i] = w[i] = h[i] = 0; for (let i = 0; i < nc; i++) z[i] = altura(L.x + cx[i] / 32, L.y - cy[i] / 32) * 10;
    g.b = []; const B = (d, tg) => { const q = bufer(d, tg); g.b.push(q); return q; };
    if (nc) { g.caja = gl.createVertexArray(); gl.bindVertexArray(g.caja); gl.bindBuffer(gl.ARRAY_BUFFER, cubo.v); atr(0, 3, gl.FLOAT, 24, 0); atr(1, 3, gl.FLOAT, 24, 12); g.datos = { cx, cy, l, w, an, h, t, z };
      [cx, cy, l, w].forEach((d, i) => { B(d); atr(2 + i, 1, gl.UNSIGNED_SHORT, 0, 0, 1); }); [an, h, t].forEach((d, i) => { B(d); atr(6 + i, 1, gl.UNSIGNED_BYTE, 0, 0, 1); }); B(z); atr(9, 1, gl.SHORT, 0, 0, 1); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, cubo.i); }
    // contornos: por vértice, x, y, z y avance (int16), largo o área (u16), semilla, y altura, qué es (1 da a la calle, 2 arriba, 4 techo) y normal (u8)
    if (np) { const pn = u16(np), ph = u8(np), pt = u8(np), xy = new Int16Array(b, o, 2 * nv); o += 4 * nv; g.planos = { pn, ph, pt, xy, z: new Int16Array(np) }; const V = new ArrayBuffer(nv * 5 * 16), vi = new Int16Array(V), vu = new Uint16Array(V), vb = new Uint8Array(V), ix = []; let k = 0, s = 0; const corte = [0];
      for (let e = 0; e < np; e++) { const n = pn[e], p = xy.subarray(2 * s, 2 * (s + n)); let mx = 0, my = 0, A = 0, lm = 0, tx = 128, ty = 128; for (let i = 0, j = n - 1; i < n; j = i++) { mx += p[2 * i]; my += p[2 * i + 1]; A += p[2 * j] * p[2 * i + 1] - p[2 * i] * p[2 * j + 1]; }
        if (sobra(L.x + 1000 + mx / n / 16, L.y - 1000 - my / n / 16) || sinCasa(L.x + 1000 + mx / n / 16, L.y - 1000 - my / n / 16)) { ph[e] = 0; s += n; corte.push(ix.length); continue; }
        const zz = altura(L.x + 1000 + mx / n / 16, L.y - 1000 - my / n / 16) * 10, se = pt[e] & 240 | azar(mx, my) * 16; g.planos.z[e] = zz;
        const pon = (x, y, q, nx, ny, av, la) => { const i = k * 8, j = k * 16; vi[i] = x; vi[i + 1] = y; vi[i + 2] = zz; vi[i + 3] = av; vu[i + 4] = la; vb[j + 10] = se; vb[j + 12] = ph[e]; vb[j + 13] = q; vb[j + 14] = nx; vb[j + 15] = ny; return k++; };
        for (let i = 0, j = n - 1; i < n; j = i++) { const x0 = p[2 * j], y0 = p[2 * j + 1], x1 = p[2 * i], y1 = p[2 * i + 1], D = Math.hypot(x1 - x0, y1 - y0) || 1, sg = A > 0 ? 1 : -1, nx = 128 + 127 * sg * (y1 - y0) / D, ny = 128 + 127 * sg * (x1 - x0) / D, av = Math.min(32000, D / 1.6), c = x0 & 1; if (D > lm) { lm = D; tx = 128 + 127 * (x1 - x0) / D; ty = 128 - 127 * (y1 - y0) / D; }
          const a = pon(x0, y0, c, nx, ny, 0, av), d = pon(x1, y1, c, nx, ny, av, av), f = pon(x1, y1, c | 2, nx, ny, av, av), q = pon(x0, y0, c | 2, nx, ny, 0, av); ix.push(a, d, f, a, f, q); }
        const base = k, ar = Math.min(65000, Math.abs(A) / 512); for (let i = 0; i < n; i++) pon(p[2 * i], p[2 * i + 1], 6, tx, ty, 0, ar); for (const q of orejas(p, n)) ix.push(base + q); s += n; corte.push(ix.length); }
      g.np = np; g.corte = corte; g.contorno = gl.createVertexArray(); gl.bindVertexArray(g.contorno); B(new Uint8Array(V)); atr(0, 3, gl.SHORT, 16, 0); atr(3, 1, gl.SHORT, 16, 6); atr(1, 1, gl.UNSIGNED_SHORT, 16, 8); atr(4, 1, gl.UNSIGNED_BYTE, 16, 10); atr(2, 4, gl.UNSIGNED_BYTE, 16, 12); g.ti = k < 65536 ? gl.UNSIGNED_SHORT : gl.UNSIGNED_INT; B(k < 65536 ? new Uint16Array(ix) : new Uint32Array(ix), gl.ELEMENT_ARRAY_BUFFER); }
    // árboles: ordenados en cuadros de 250 m, para dibujar cada cuadro con el detalle que le toca
    // g.vivero dice dónde va el árbol i (x, y desde la orilla de la losa, y alto); guadalajara-3d-barrio.js vuelve a plantar con los de las banquetas y sin los que quedaron en medio de una calle
    { const a = u8(3 * na); g.vivero = { n: na, de: (i) => { const m = a[3 * i + 2]; return [a[3 * i] * 10 + ((m & 3) + .5) * 2.5 + azar(i, 1) * 1.6 - .8, -(a[3 * i + 1] * 10 + ((m >> 2 & 3) + .5) * 2.5) + azar(i, 2) * 1.6 - .8, 4.2 + (m >> 4) * 2 + 1.6 * azar(i, 3)]; } };
      // d: x, y, z, alto por árbol, en el orden de los cuadros; q: dónde empieza cada cuadro
      g.planta = (d, q) => { for (let i = 0; i < d.length; i += 4) if (sobra(L.x + d[i], L.y + d[i + 1])) d[i + 2] = -999; else if (sinArbol(L.x + d[i], L.y + d[i + 1])) { d[i + 2] = -999; d[i + 3] = 0; } g.na = d.length / 4; g.cuadros = q; g.plantas = d; g.arboles = g.orilla = g.giro = null; if (g.ab) { gl.bindBuffer(gl.ARRAY_BUFFER, g.ab); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); return; }
        g.ab = B(d); g.arbol = copas.map((c) => { const v = gl.createVertexArray(); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER, c.v); atr(0, 3, gl.FLOAT, 24, 0); atr(1, 3, gl.FLOAT, 24, 12); gl.bindBuffer(gl.ARRAY_BUFFER, g.ab); atr(2, 4, gl.FLOAT, 0, 0, 1); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, c.i); return v; }); gl.bindVertexArray(null); };
      if (na) g.arboles = () => { const d = new Float32Array(na * 4), cu = new Uint8Array(na), q = new Uint32Array(65); for (let i = 0; i < na; i++) { cu[i] = Math.min(7, a[3 * i] * 10 / 250 | 0) + 8 * Math.min(7, a[3 * i + 1] * 10 / 250 | 0); q[cu[i] + 1]++; } for (let i = 0; i < 64; i++) q[i + 1] += q[i]; const p = q.slice();
        for (let i = 0; i < na; i++) { const [x, y, h] = g.vivero.de(i); d.set([x, y, altura(L.x + x, L.y + y), h], 4 * p[cu[i]]++); } g.planta(d, q); }; }
    gl.bindVertexArray(null); loteado(g); g.nace = performance.now(); return g; };
  const suelta = (g) => { for (const v of [g.caja, g.contorno, g.trasto, ...(g.arbol || [])]) if (v) gl.deleteVertexArray(v); g.b.forEach((b) => gl.deleteBuffer(b)); gl.deleteTexture(g.lote); };

  // calles, parques y agua de una losa (el formato está en experiments/ciudad-3d/calles.py); de las calles salen también los faroles
  const ANCHO = [1.1, .9, 1.2, 2.5, 1.8, 2, 4.4, 3.6, 5.25, 5.4, 5.55, 5.7, 1.6, 1.2, 3, 7];
  // parques del plano que en la calle son explanadas de piedra: Plaza de la Liberación y la del Expiatorio
  const EXPLANADAS = [[330, 790], [-1048, 320]];
  const leeTrazos = (b, L0) => { const [nl, np, nr, nq] = new Uint32Array(b, 0, 4), D = new Uint8Array(b); let o = 16; const u8 = (n) => D.subarray(o, o += n), par = (n, T, suma) => { const r = new T(n); let s = 0; for (let i = 0; i < n; i++) { const v = D[o + i] | D[o + n + i] << 8; r[i] = suma ? s += v : v; } o += 2 * n; return r; };
    const cl = u8(nl), us = u8(nr), cu = par(nl + nr, Uint16Array), x = par(np, Int16Array, true), y = par(np, Int16Array, true), X = par(nq, Int16Array, true), Y = par(nq, Int16Array, true), es = u8(np), g = { b: [], n: np - nl, v: [] };
    const S = new ArrayBuffer(12 * g.n), si = new Int16Array(S), sb = new Uint8Array(S), F = [], Fd = [], de = []; let k = 0, p = 0;
    for (let i = 0; i < nl; i++) { const n = cu[i], c = cl[i], paso = c > 7 ? 19 : 34; let av = 0, luz = paso * azar(i, n), lado = i & 1 ? 1 : -1;
      for (let j = p; j < p + n - 1; j++) { const dx = (x[j + 1] - x[j]) / 16, dy = (y[j + 1] - y[j]) / 16, L = Math.hypot(dx, dy); si.set([x[j], y[j], x[j + 1], y[j + 1]], 6 * k); sb.set([c, es[j], es[j + 1], av / 12 % 1 * 255], 12 * k + 8); k++;
        if (c > 2 && c < 11 && c !== 4) for (; luz < av + L; luz += paso, lado = -lado) { const t = (luz - av) / L, q = lado * (ANCHO[c] - .9) / L, fx = x[j] + (dx * t - dy * q) * 16, fy = y[j] + (dy * t + dx * q) * 16, bx = L0.x + 1000 + fx / 16 - dy * lado / L * 1.8, by = L0.y - 1000 + fy / 16 + dx * lado / L * 1.8; if (sobra(bx - 2, by) || sobra(bx + 2, by)) continue; F.push(fx, fy); Fd.push(dy * lado / L * 127, -dx * lado / L * 127); de.push(i); } av += L; } p += n; }
    const B = (d, t) => { const q = bufer(d, t); g.b.push(q); return q; }, vao = (f) => { const v = gl.createVertexArray(); gl.bindVertexArray(v); f(); gl.bindVertexArray(null); g.v.push(v); return v; };
    g.lin = { nl, cl, cu, x, y, es, F: new Int16Array(F), de: Uint16Array.from(de), usos: { us, cu: cu.subarray(nl), X, Y } }; // lo que lee guadalajara-3d-barrio.js, que planta los postes de luz de las calles de colonia lejos de las cocheras: g.faros los deja fuera de la losa
    if (k) { const q = g.lin.q = B(sb); g.tramos = S; g.calle = franjas.map((f) => vao(() => { gl.bindBuffer(gl.ARRAY_BUFFER, f.v); atr(0, 3, gl.FLOAT); gl.bindBuffer(gl.ARRAY_BUFFER, q); atr(1, 4, gl.SHORT, 12, 0, 1); atr(2, 4, gl.UNSIGNED_BYTE, 12, 8, 1); })); }
    if (F.length) { const q = g.lin.f = B(g.lin.F); g.faros = g.lin.F.map((v, i) => { const c = cl[de[i >> 1]]; return c > 4 && c < 7 ? 32767 : v; }); g.brazos = new Int8Array(Fd); g.nf = F.length / 2; g.foco = vao(() => { gl.bindBuffer(gl.ARRAY_BUFFER, q); atr(0, 2, gl.SHORT); }); g.charco = vao(() => { gl.bindBuffer(gl.ARRAY_BUFFER, q); atr(0, 2, gl.SHORT, 0, 0, 1); }); }
    // anillos: abanicos de triángulos que el esténcil suma y resta, con los huecos al revés
    if (nr) { const P2 = new Int16Array(2 * nq), ix = []; g.usos = []; for (let i = 0; i < nq; i++) { P2[2 * i] = X[i]; P2[2 * i + 1] = Y[i]; } const ini = [], cl = []; for (let i = 0, s = 0; i < nr; s += cu[nl + i++]) { ini.push(s); const n = cu[nl + i]; let a = 0; for (let j = s, k = s + n - 1; j < s + n; k = j++) a += X[k] * Y[j] - X[j] * Y[k];
        const piedra = us[i] === 2 && a > 0 && EXPLANADAS.some(([x, y]) => { x = (x - L0.x - 1000) * 16; y = (y - L0.y + 1000) * 16; let d = false; for (let j = s, k = s + n - 1; j < s + n; k = j++) if (Y[j] > y !== Y[k] > y && x < (X[k] - X[j]) * (y - Y[j]) / (Y[k] - Y[j]) + X[j]) d = !d; return d; });
        cl.push(piedra ? 5 : us[i] < 4 && a > 0 && a < 9e4 ? 10 : us[i]); } // un pasto de menos de 180 m2 es una jardinera
      for (const i of cl.map((_, i) => i).sort((a, b) => cl[a] - cl[b] || a - b)) { const s = ini[i]; if (g.usos.at(-1)?.[0] !== cl[i]) g.usos.push([cl[i], ix.length, 0]); for (let j = 1; j < cu[nl + i] - 1; j++) ix.push(s, s + j, s + j + 1); g.usos.at(-1)[2] = ix.length - g.usos.at(-1)[1]; }
      g.anillo = vao(() => { B(P2); atr(0, 2, gl.SHORT); B(new Uint32Array(ix), gl.ELEMENT_ARRAY_BUFFER); }); }
    return g; };
  const sueltaTrazos = (g) => { g.v.forEach((v) => gl.deleteVertexArray(v)); g.b.forEach((b) => gl.deleteBuffer(b)); };

  // ---- monumentos: modelos aparte con la luz horneada (experiments/ciudad-3d/hitos); de lejos va una versión de pocas caras ----
  // pisos horneados antes de que el plano tuviera calles y losas: pintaban de arena el asfalto de alrededor
  const CALLES_VIEJAS = ["centro", "expiatorio", "basilica", "cabanas", "puente"];
  const hitos = [], parches = []; let VH = "";
  const suma = (b, o, T, n) => { const r = new T(b, o, n); for (let i = 1; i < n; i++) r[i] += r[i - 1]; return r; };
  const leeHito = (H, b) => { const [nv, ni] = new Uint32Array(b, 0, 2), vao = gl.createVertexArray(), bs = []; let o = 8; gl.bindVertexArray(vao); const toma = (T) => { const r = suma(b.slice(o, o + nv * T.BYTES_PER_ELEMENT), 0, T, nv); o += nv * T.BYTES_PER_ELEMENT; return r; };
    const junta = (T, k, n, i, tipo, norma) => { const cs = Array.from({ length: k }, () => toma(T)), d = new T(nv * n); for (let v = 0; v < nv; v++) for (let q = 0; q < k; q++) d[v * n + q] = cs[q][v]; bs.push(bufer(d)); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, k, tipo, norma, n * T.BYTES_PER_ELEMENT, 0); return cs[0]; };
    junta(Int16Array, 3, 4, 0, gl.SHORT, false); junta(Uint16Array, 2, 2, 1, gl.UNSIGNED_SHORT, true); junta(Int16Array, 2, 2, 2, gl.SHORT, false); const que = junta(Uint8Array, 1, 4, 3, gl.UNSIGNED_BYTE, false), brisa = que.some((t) => t > 240), viva = que.some((t) => t > 236 && t < 240);
    bs.push(bufer(new Uint32Array(suma(b.slice(o, o + ni * 4), 0, Int32Array, ni).buffer), gl.ELEMENT_ARRAY_BUFFER)); gl.bindVertexArray(null); return { vao, n: ni, bs, brisa, viva, nace: performance.now() }; };
  const leeLejos = (b) => { let o = 0; const toma = (T, n) => { const r = suma(b.slice(o, o + n * T.BYTES_PER_ELEMENT), 0, T, n); o += n * T.BYTES_PER_ELEMENT; return r; };
    for (const H of hitos) { const p = [0, 1, 2].map(() => toma(Int16Array, H.lv)), ix = toma(Uint16Array, H.lt * 3), c = [0, 1, 2, 3, 4, 5].map(() => toma(Uint8Array, H.lt)), n = H.lt * 3, P3 = new Int16Array(n * 4), C = new Uint8Array(n * 8);
      for (let v = 0; v < n; v++) { const i = ix[v], f = v / 3 | 0; for (let q = 0; q < 3; q++) { P3[v * 4 + q] = p[q][i]; C[v * 8 + q] = c[q][f]; C[v * 8 + 4 + q] = c[q + 3][f]; } }
      H.lejos = gl.createVertexArray(); gl.bindVertexArray(H.lejos); bufer(P3); atr(0, 3, gl.SHORT, 8, 0); bufer(C); for (const [i, d] of [[1, 0], [2, 4]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, gl.UNSIGNED_BYTE, true, 8, d); } gl.bindVertexArray(null); H.ln = n; } };
  // el suelo de las dos plantas (q: cuál de PLANTAS) no se desvanece en la orilla de su cuadro, sino pasando la barda, y tampoco donde se juntan los cuartos; -1, los demás: en su propia orilla
  const parche = (p, q) => { const tapa = (x, y) => { if (!q) return -1; const [cx, cy, l, w] = q.llano; let d = 1e9; for (const c of q.casas) { if (dentro(c, x, y)) { d = 0; break; } for (let i = 0; i < c.length; i++) { const [a, b] = c[i], [e, f] = c[(i + 1) % c.length], t = lim(((x - a) * (e - a) + (y - b) * (f - b)) / ((e - a) ** 2 + (f - b) ** 2 || 1), 0, 1); d = Math.min(d, Math.hypot(x - a - t * (e - a), y - b - t * (f - b))); } }
    return lim(Math.min(1 - d / 22, (l / 2 - Math.abs(x - cx)) / 42, (w / 2 - Math.abs(y - cy)) / 42), 0, 1); };
    const n = q ? 48 : 24, v = [], ix = [], a = p.g * Math.PI / 180, s = Math.sin(a), k = Math.cos(a); for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const u = (i / n - .5) * p.l, w = (j / n - .5) * p.w, x = p.x + u * k - w * s, y = p.y + u * s + w * k; v.push(x, y, altura(x, y) + .04, tapa(x, y)); if (i < n && j < n) { const q = j * (n + 1) + i; ix.push(q, q + 1, q + n + 1, q + 1, q + n + 2, q + n + 1); } }
    const vao = gl.createVertexArray(); gl.bindVertexArray(vao); bufer(new Float32Array(v)); atr(0, 3, gl.FLOAT, 16); atr(1, 1, gl.FLOAT, 16, 12); bufer(new Uint16Array(ix), gl.ELEMENT_ARRAY_BUFFER); gl.bindVertexArray(null); return { vao, nx: ix.length, giro: [k, s] }; };
  // cuántos índices se dibujan: las piezas van de grandes a chicas y de lejos sobran las que miden menos de unos pixeles (CORTES de hitos/publica.py)
  const cuantos = (H, d = H.dist) => { if (!H.cortes) return H.g.n; const m = d * pixel * (chico ? 8 : 5); let j = chico ? 2 : 0; while (j < 5 && [.1, .2, .4, .8, 1.6][j] < m) j++; return H.cortes[j]; };
  // las fotos de los monumentos y de sus pisos se guardan del tamaño que se alcanza a ver: talla 2 es el archivo grande, 1 el chico, 0 y -1 su mitad y su cuarto. «fino» son los metros que cubre un pixel del chico (hitos/fino.py)
  // los factores salen del nivel que pide cada sombreador (el tercer dato de texture) y de las orillas de la pantalla; el piso, además, se ve de canto. La de la hora que no es, a lo más la chica
  const tallaDe = (o, q) => { const tope = (q === "d" ? noche === 1 && nocheA === 1 : !noche && !nocheA) ? 1 : Q.talla, d = o.l ? o.dist * Math.max(1, o.dist / (8 * Math.max(1, ojo[2] - o.z))) * (q === "d" ? 1.3 : .75) : o.dist * (q === "d" ? 2.27 : 1.5), n = 1 + Math.log2(o.fino / (d * pixel + 1e-6)), t = o["t" + q]; return t === undefined || n > t || n < t - 1.4 || t > tope ? lim(Math.ceil(n), -1, tope) : t; };
  const foto = async (o, q, nombre) => { const f = Math.max(1, tallaDe(o, q)), im = await imagen(`/hitos/${nombre}${f}.webp${VH}`), k = Math.max(0, f - tallaDe(o, q)), t = await subeImagen(im, k); if (o[q]) gl.deleteTexture(o[q]); o[q] = t; o["t" + q] = f - k; };
  const achica = (o) => { for (const q of ["d", "n"]) { const de = o[q], t = de && tallaDe(o, q), k = o["t" + q] - t; if (!de || !(k > 0) || o["p" + q]) continue; o["p" + q] = true; encoge(de, k).then((r) => { if (o[q] !== de) return gl.deleteTexture(r); gl.deleteTexture(de); o[q] = r; o["t" + q] = t; }).finally(() => { o["p" + q] = false; sucio = true; }); } };
  const sueltaFotos = (o) => { for (const q of ["d", "n"]) { if (o[q]) gl.deleteTexture(o[q]); o[q] = null; o["t" + q] = undefined; } };
  const sueltaHito = (H) => { gl.deleteVertexArray(H.g.vao); H.g.bs.forEach((b) => gl.deleteBuffer(b)); H.g = null; sueltaFotos(H); };

  // ---- cámara: mira un punto del suelo desde una distancia, un rumbo y una altura ----
  const cam = { x: 0, y: 0, d: 3200, r: 0, a: .6, h: 0 }, CERCA = 11, LEJOS = 140000; let ancho = 1, alto = 1, vp = new Float32Array(16), ojo = [0, 0, 0], ejes = null, sucio = true, noche = 0, nocheA = 0, pixel = .001;
  const FOV = 45 * Math.PI / 180;
  const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; };
  // C.mando = { ojo: [x, y, z], f: hacia dónde mira (unitario), gira: ladeo, fov: alto del cuadro en radianes, cerca: plano cercano }: otro archivo lleva la cámara; cam sigue diciendo alrededor de qué se carga y con qué detalle
  const coloca = () => { const M = ctx.mando;
    cam.x = lim(cam.x, -26000, 21000); cam.y = lim(cam.y, -45000, 16000); cam.d = lim(cam.d, CERCA, LEJOS); cam.a = lim(cam.a, cam.h ? -.12 : .09, 1.55);
    const zt = altura(cam.x, cam.y) + cam.h, ca = Math.cos(cam.a), sa = Math.sin(cam.a), sr = Math.sin(cam.r), cr = Math.cos(cam.r);
    ojo = [cam.x - sr * ca * cam.d, cam.y - cr * ca * cam.d, zt + sa * cam.d]; ojo[2] = Math.max(ojo[2], altura(ojo[0], ojo[1]) + lim(cam.d * .06, 2.2, 18));
    let f = [cam.x - ojo[0], cam.y - ojo[1], zt - ojo[2]], R = [cr, -sr, 0]; const m = Math.hypot(...f); f = f.map((v) => v / m); if (M) { ojo = [...M.ojo]; f = [...M.f]; const l = Math.hypot(f[0], f[1]) || 1e-6; R = [f[1] / l, -f[0] / l, 0]; }
    let U = [R[1] * f[2] - 0, 0 - R[0] * f[2], R[0] * f[1] - R[1] * f[0]]; if (M?.gira) { const c = Math.cos(M.gira), s = Math.sin(M.gira), r = R; R = r.map((v, i) => v * c + U[i] * s); U = U.map((v, i) => v * c - r[i] * s); }
    const t = M ? Math.tan(M.fov / 2) : Math.tan(FOV / 2) * (alto > ancho ? 1.25 : 1), as = ancho / alto; pixel = 2 * t / lienzo.height; const n = M ? M.cerca : lim(Math.min(cam.d, (ojo[2] - altura(ojo[0], ojo[1])) * 1.4) * .08, .6, 400), F = Math.max(190000, cam.d * 2);
    const p = new Float32Array([1 / (t * as), 0, 0, 0, 0, 1 / t, 0, 0, 0, 0, -(F + n) / (F - n), -1, 0, 0, -2 * F * n / (F - n), 0]), e = (v) => -(v[0] * ojo[0] + v[1] * ojo[1] + v[2] * ojo[2]);
    vp = mul(p, new Float32Array([R[0], U[0], -f[0], 0, R[1], U[1], -f[1], 0, R[2], U[2], -f[2], 0, e(R), e(U), -e(f), 1])); ejes = { f, R, U, t, as }; };
  const rayo = (px, py) => { const { f, R, U, t, as } = ejes, u = (px / ancho * 2 - 1) * t * as, v = (1 - py / alto * 2) * t; const d = [0, 1, 2].map((i) => f[i] + R[i] * u + U[i] * v), m = Math.hypot(...d); return d.map((x) => x / m); };
  // el punto del suelo bajo un pixel, sobre el plano a la altura del punto que se mira
  const enSuelo = (px, py, z = altura(cam.x, cam.y)) => { const d = rayo(px, py); if (d[2] > -.02) return null; const s = (z - ojo[2]) / d[2]; return s > 0 && s < cam.d * 12 ? [ojo[0] + d[0] * s, ojo[1] + d[1] * s] : null; };
  const pantalla = (x, y, z) => { const w = vp[3] * x + vp[7] * y + vp[11] * z + vp[15]; return w <= 0 ? null : [(1 + (vp[0] * x + vp[4] * y + vp[8] * z + vp[12]) / w) / 2 * ancho, (1 - (vp[1] * x + vp[5] * y + vp[9] * z + vp[13]) / w) / 2 * alto, w]; };
  const seVe = (x0, y0, x1, y1, z0, z1, m = vp) => { let a = 1, b = 1, c = 1, d = 1, e = 1; for (let i = 0; i < 8; i++) { const x = i & 1 ? x1 : x0, y = i & 2 ? y1 : y0, z = i & 4 ? z1 : z0, X = m[0] * x + m[4] * y + m[8] * z + m[12], Y = m[1] * x + m[5] * y + m[9] * z + m[13], w = m[3] * x + m[7] * y + m[11] * z + m[15];
      a &= X < -w; b &= X > w; c &= Y < -w; d &= Y > w; e &= w < 0; } return !(a | b | c | d | e); };

  // ---- qué se pide y qué se suelta ----
  let vivos = 0, faltan = 0, atoradas = 0;
  // lo que no llega se vuelve a pedir, cada vez con más calma, y en cuanto regresa la conexión
  const espera = (n) => Math.min(60000, 5000 * 3 ** (n - 1));
  const insiste = async (f, mal) => { for (let n = 1; ; n++) try { return await f(); } catch (e) { console.warn(e.message); mal?.(n); await new Promise((r) => { setTimeout(r, espera(n)); addEventListener("online", r, { once: true }); }); } };
  addEventListener("online", () => { for (const o of [...losas, ...hitos, ...parches]) for (const c in o) if (c.startsWith("mal")) o[c] = 0; sucio = true; });
  // el suelo que se pisa va con sus fotos tal cual: en bloques, una orilla de tierra cambia de tono y de cerca se nota. Al alejarse se comprimen, y al volver se piden otra vez
  // en las losas de las dos presas con plantas, la orilla se pinta con el agua de la imagen de la luz, muy borrosa, y los bloques la corren: ahí se quedan sin comprimir desde más lejos
  const PRESAS = [[6250, -18010, 10500, -13960], [1710, -10540, 3030, -9340]], pisado = (L) => L.pisado ||= PRESAS.some(([a, b, c, d]) => L.x < c && L.x + LADO > a && L.y - LADO < d && L.y > b) ? 3500 : 300, deLosa = (L) => `/ciudad/s${L.i}-${L.j}.webp${V}`;
  const afina = (L, t) => { const cruda = L.dist < pisado(L) * (t.cruda ? 1.6 : 1); if (!BL || cruda === t.cruda || L.pideF || L.malF > performance.now()) return; L.pideF = true; (cruda ? pareja(deLosa(L), true) : Promise.all([encoge(t.c, 0, 1), encoge(t.l, 0, 2)]).then(([c, l]) => ({ c, l, cruda })))
    .then((r) => { if (L.t !== t) return sueltaPareja(r); sueltaPareja(t); L.t = r; if (cruda) nSuelo++; }).catch((e) => { L.malF = performance.now() + 30000; console.warn(e.message); }).finally(() => { L.pideF = false; sucio = true; }); };
  const reparte = () => {
    const pend = []; faltan = 0;
    for (const L of losas) { const dx = Math.max(0, L.x - ojo[0], ojo[0] - L.x - LADO), dy = Math.max(0, L.y - LADO - ojo[1], ojo[1] - L.y); L.dist = Math.hypot(dx, dy, Math.max(0, ojo[2] - L.z)); L.vista = seVe(L.x, L.y - LADO, L.x + LADO, L.y, L.z - 400, L.z + 700);
      const pr = L.dist * (L.vista ? 1 : 4); if (L.n && !L.g && !L.pide && L.dist < Q.ver && (L.vista || L.dist < 2500)) pend.push([pr, L, "pide"]); if (L.t) afina(L, L.t); else if (L.fino && !L.pideT && L.dist < Q.fino && L.vista) pend.push([pr * 1.3 + 200, L, "pideT"]);
      if (L.conC && !L.c && !L.pideC && L.dist < Q.trazo && (L.vista || L.dist < 900)) pend.push([pr * .8, L, "pideC"]); }
    const oscuro = nocheA || noche; for (const H of hitos) { H.dist = Math.max(0, Math.hypot(H.x - ojo[0], H.y - ojo[1], H.z + H.alto / 2 - ojo[2]) - H.radio); H.vista = seVe(H.x - H.radio, H.y - H.radio, H.x + H.radio, H.y + H.radio, H.z - 5, H.z + H.alto); H.toca = H.dist < Math.min(Math.max(H.radio, 45), 150) * Q.hito;
      const pr = H.dist * .5, quiere = (q, si) => { if (si && (!H[q] || tallaDe(H, q) > H["t" + q]) && !H["p" + q]) pend.push([pr, H, "p" + q]); }; achica(H); if (H.toca && (H.vista || H.dist < 400)) { quiere("g", true); quiere("d", true); quiere("n", oscuro); } }
    for (const S of parches) { S.dist = Math.max(0, Math.hypot(S.x - ojo[0], S.y - ojo[1], S.z - ojo[2]) - S.r); S.vista = seVe(S.x - S.r, S.y - S.r, S.x + S.r, S.y + S.r, S.z - 8, S.z + 8); const quiere = (q, si) => { if (si && (!S[q] || tallaDe(S, q) > S["t" + q]) && !S["p" + q]) pend.push([S.dist * .4, S, "p" + q]); }; achica(S); if (S.dist < Math.min(S.r, 280) * Q.hito * .6 && S.vista) { quiere("d", true); quiere("n", oscuro); } }
    const mal = performance.now(); pend.sort((a, b) => a[0] - b[0]); faltan = pend.length + vivos; atoradas = pend.filter(([, L, c]) => L["falla" + c] > 1).length;
    for (const [, L, c] of pend) { if (vivos >= 8) break; if (L["mal" + c] > mal) continue; vivos++; L[c] = true;
      (L.baja ? L.baja(c) : c === "pide" ? abre(`/ciudad/e${L.i}-${L.j}.gz${V}`).then((b) => { L.g = lee(L, b); nSuelo++; }) : c === "pideC" ? abre(`/ciudad/c${L.i}-${L.j}.gz${V}`).then((b) => { L.c = leeTrazos(b, L); nSuelo++; }) : pareja(deLosa(L), L.dist < pisado(L)).then((t) => { L.t = t; nSuelo++; }))
        .then(() => { L["falla" + c] = 0; }).catch((e) => { const n = L["falla" + c] = (L["falla" + c] || 0) + 1; L["mal" + c] = performance.now() + espera(n); setTimeout(() => { sucio = true; }, espera(n) + 100); console.warn(e.message); }).finally(() => { vivos--; L[c] = false; sucio = true; }); }
    const sobra = (cual, tope, fn) => { const h = losas.filter((L) => L[cual]); if (h.length > tope) h.sort((a, b) => b.dist * (b.vista ? 1 : 3) - a.dist * (a.vista ? 1 : 3)).slice(0, h.length - tope).forEach((L) => { fn(L[cual]); L[cual] = null; }); };
    sobra("g", Q.losas, suelta); sobra("t", Q.suelos, sueltaPareja); sobra("c", Q.trazos, sueltaTrazos);
    const lejanos = hitos.filter((H) => H.g && !H.toca).sort((a, b) => b.dist - a.dist); while (hitos.filter((H) => H.g).length > Q.hitos && lejanos.length) sueltaHito(lejanos.shift());
    const suelos = parches.filter((S) => S.d).sort((a, b) => b.dist - a.dist); let van = suelos.reduce((a, S) => a + S.parte, 0); while (van > Q.hitos) { const S = suelos.shift(); van -= S.parte; sueltaFotos(S); } };

  // ---- tapete: el suelo cercano se pinta desde arriba en tres imágenes, cada una cuatro veces más ancha que la anterior ----
  const relleno = (() => { const v = gl.createVertexArray(); gl.bindVertexArray(v); bufer(new Int16Array([-32000, -32000, 32000, -32000, -32000, 32000, 32000, 32000])); atr(0, 2, gl.SHORT); gl.bindVertexArray(null); return v; })();
  const hueco = gl.createVertexArray(), Tcasas = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, Tcasas); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG8, 1, 1, 0, gl.RG, gl.UNSIGNED_BYTE, new Uint8Array([255, 0, 0, 0])); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); // mientras no llegan las casas de una losa
  // colores del suelo (sRGB) y, en el cuarto dato, qué es: 0 agua, .5 lo demás, 1 calle
  const ORILLA = [[.16, .16], [-.16, .16], [.16, -.16], [-.16, -.16]];
  const USOS = [null, [.52, .53, .33], [.48, .52, .29], [.45, .57, .30], [.76, .68, .52], [.73, .70, .64], [.45, .54, .34], [.64, .41, .32], [.22, .38, .45], [.38, .63, .69]].map((c, i) => c && [...c, i > 7 ? 0 : .5]);
  const VIAS = [[.68, .61, .50, .5], [.70, .68, .63, .5], [.55, .60, .55, .5], [.71, .68, .62, .5], [.485, .478, .465, .42], [.47, .465, .455, .42], [.47, .465, .455, .42], [.505, .505, .50, 1], [.48, .48, .48, 1], [.475, .475, .475, 1], [.46, .46, .465, 1], [.45, .45, .455, 1], [.50, .47, .43, .5], [.36, .43, .38, .1], [.24, .39, .45, 0], [.25, .39, .43, 0]];
  const tabla = (f) => new Float32Array(16).map((_, c) => f(c)), color = (f) => new Float32Array(Array.from({ length: 16 }, (_, c) => f(c)).flat());
  // de abajo arriba: agua y banquetas; guarniciones; veredas, calles y vías
  const PASOS = [[tabla((c) => c > 12 ? ANCHO[c] : c > 4 && c < 11 ? ANCHO[c] + 1.9 : c === 11 ? ANCHO[c] + .8 : 0), color((c) => c > 12 ? VIAS[c] : [.845, .822, .775, .42])],
    [tabla((c) => c > 4 && c < 11 ? ANCHO[c] + .22 : 0), color(() => [.93, .908, .86, .42])], [tabla((c) => c < 13 ? ANCHO[c] : 0), color((c) => VIAS[c])]];
  const HONDO = tabla((c) => c === 5 || c === 6 ? 40 : c > 6 && c < 11 ? 34 : 0), ANCHOS = tabla((c) => ANCHO[c]); // hasta dónde llegan los lotes desde el eje
  const PINTAS = tabla((c) => c > 5 && c < 12 ? ANCHO[c] : 0);
  const cerca = {}; // lo que se ve del suelo, a partir del pie de la cámara y en la dirección en que mira: de g0 a g1 metros
  const mideCerca = () => { const { f, t } = ejes, H = Math.max(1, ojo[2] - altura(cam.x, cam.y)), el = Math.asin(lim(-f[2], -1, 1)), tv = Math.atan(t), b = el + tv, c = el - tv, m = Math.hypot(f[0], f[1]) || 1e-6; cerca.fx = m > 1e-5 ? f[0] / m : ejes.U[0]; cerca.fy = m > 1e-5 ? f[1] / m : ejes.U[1];
    cerca.g0 = b > 1.569 ? -H * Math.tan(b - Math.PI / 2) : H / Math.tan(Math.max(b, .02)); cerca.g1 = c > .02 ? H / Math.tan(c) : 1e6; };
  const centra = (s, orilla) => { const q = Math.min(cerca.g0 + s * orilla, (cerca.g0 + cerca.g1) / 2); return [ojo[0] + cerca.fx * q, ojo[1] + cerca.fy * q]; };
  // a ras de calle, tres centímetros por punto
  const quiereNivel = (k) => { const b = 2 ** Math.round(Math.log2(lim(cam.d * 1.7, 128, 4096))), s = cam.d < 53 && !ctx.mando ? [64, 384, 2048][k] : b * 4 ** k; if (cam.d > 14000 || s > (chico ? 4096 : 8192)) return null; const [x, y] = centra(s, .44), e = s / 32; return [Math.round(x / e) * e, Math.round(y / e) * e, s]; };
  // ctx.libres: los predios que dibuja una sola capa, cada uno [[x, y], …] en metros del mapa. Ahí no se pintan lotes ni va lo que otras capas reparten por toda la ciudad; con contorno.arboles = true se quedan los árboles de la ciudad. ctx.ajeno(x, y) dice si un punto cae en alguno
  const rodea = (q) => q.caja ||= [0, 1].flatMap((k) => { const v = q.map((p) => p[k]); return [Math.min(...v), Math.max(...v)]; });
  const ajeno = (x, y, arbol) => ctx.libres.some((q) => { const [a, b, c, d] = rodea(q); if (x < a || x > b || y < c || y > d || arbol && q.arboles) return false; let si = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) if (q[i][1] > y !== q[j][1] > y && x < (q[j][0] - q[i][0]) * (y - q[i][1]) / (q[j][1] - q[i][1]) + q[i][0]) si = !si; return si; });
  // su piso, concreto liso, antes que los lotes y con profundidad: ahí no se pinta ninguno
  const reja = { v: gl.createVertexArray(), b: null, de: 0, n: 0, vi: 0 }, aparta = (x, y, e) => { gl.bindVertexArray(reja.v); if (reja.de !== ctx.libres.length) { reja.de = ctx.libres.length; const p = []; for (const q of ctx.libres) { const n = q.length - (q[0][0] === q.at(-1)[0] && q[0][1] === q.at(-1)[1] ? 1 : 0); for (const i of orejas(q.flat(), n)) p.push(q[i][0] * 16, q[i][1] * 16); } if (reja.b) gl.deleteBuffer(reja.b); reja.b = bufer(new Float32Array(p)); reja.n = p.length / 2; atr(0, 2, gl.FLOAT); }
    const u = usa(P.mancha); gl.uniform3f(u.uD, -x, -y, e); gl.uniform4f(u.uC, .798, .778, .735, .42); gl.depthRange(.975, .975); gl.drawArrays(gl.TRIANGLES, 0, reja.n); gl.depthRange(0, 1); };
  const enCuadro = (x, y, s) => losas.filter((L) => L.x < x + s / 2 && L.x + LADO > x - s / 2 && L.y > y - s / 2 && L.y - LADO < y + s / 2);
  // teje el cuarto que sigue de la obra; x, y, s son del cuarto. Se toman las losas de un poco más allá: sus calles salen de la orilla
  const teje = (ahora) => { const [X, Y, S] = obra.q, i = obra.i & 1, j = obra.i >> 1, s = S / 2, x = X + (i - .5) * s, y = Y + (j - .5) * s, e = 2 / s, tx = s / LT, L0 = enCuadro(x, y, s + 80), con = L0.filter((L) => L.c); let u;
    gl.bindFramebuffer(gl.FRAMEBUFFER, telar); gl.viewport(0, 0, LT, LT); gl.clearColor(.6, .58, .53, .5); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT); gl.disable(gl.CULL_FACE); gl.disable(gl.DEPTH_TEST);
    u = usa(P.fondo); gl.bindVertexArray(hueco); const x0 = OX0 - IDX.origen[0], y1 = OY1 - IDX.origen[1], ciudad = () => { pon(2, Tl); gl.uniform4f(u.uH, x0, y1 - 48000, x0 + 49000, y1); }; ciudad(); gl.uniform3f(u.uX, x, y, tx);
    for (const L of L0) { pon(1, L.g ? L.g.lote : Tcasas); const T = L.t || Tbase; pon(0, T.c); pon(3, T.l); if (L.t) gl.uniform4f(u.uD, L.x - x, L.y - y, LADO, LADO); else gl.uniform4f(u.uD, x0 - x, y1 - y, 49000, Tbase.c.h * 49000 / 4096); gl.uniform4f(u.uR, L.x - x, L.y - y, LADO, e); gl.uniform1f(u.uF, L.c ? .5 : 1); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } // con sus calles ya trazadas, la mancha borrosa que la losa trae de ellas no es calle: ensuciaba las esquinas
    // los lotes, antes que los parques: lo que no sea lote los tapa
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); if (ctx.libres.length) aparta(x, y, e); u = usa(P.lotes); ciudad(); gl.uniform1fv(u["uW[0]"], HONDO); gl.uniform1fv(u["uA[0]"], ANCHOS); gl.uniform3f(u.uX, 0, 0, tx); for (const L of con) if (L.c.calle) { pon(1, L.g ? L.g.lote : Tcasas); gl.uniform3f(u.uD, L.x + 1000 - x, L.y - 1000 - y, e); gl.uniform3f(u.uO, L.x + 1000, L.y - 1000, 0); gl.bindVertexArray(L.c.calle[2]); gl.drawArraysInstanced(gl.TRIANGLE_FAN, 0, 4, L.c.n); } gl.disable(gl.DEPTH_TEST);
    // parques, canchas, plazas y agua: primero su forma en el esténcil y luego el color
    u = usa(P.mancha); gl.enable(gl.STENCIL_TEST); for (let k = 1; k < 11; k++) { const pasto = k < 4 || k === 6 || k > 9, piso = pasto || k === 5, orilla = pasto && tx < .35, R = con.filter((L) => L.c.usos && L.c.usos.some((q) => q[0] === k)); if (!R.length) continue;
      gl.colorMask(false, false, false, false); gl.stencilFunc(gl.ALWAYS, 0, 255); gl.stencilOpSeparate(gl.FRONT, gl.KEEP, gl.KEEP, gl.INCR_WRAP); gl.stencilOpSeparate(gl.BACK, gl.KEEP, gl.KEEP, gl.DECR_WRAP);
      for (const L of R) { gl.bindVertexArray(L.c.anillo); for (const [dx, dy] of orilla ? ORILLA : [[0, 0]]) { gl.uniform3f(u.uD, L.x + 1000 - x + dx, L.y - 1000 - y + dy, e); for (const [q, a, n] of L.c.usos) if (q === k) gl.drawElements(gl.TRIANGLES, n, gl.UNSIGNED_INT, a * 4); } }
      gl.colorMask(true, true, true, true); gl.stencilFunc(gl.NOTEQUAL, 0, 255); gl.bindVertexArray(relleno); if (piso) { u = usa(P.prado); gl.uniform4f(u.uSu, x, y, s, LT); } gl.uniform3f(u.uD, 0, 0, .001);
      // el pasto se dibuja cuatro veces, corrido un poco a cada lado: donde caen las cuatro es pasto y donde faltan, su orilla
      if (orilla) { gl.stencilOp(gl.INCR, gl.KEEP, gl.KEEP); gl.uniform1f(u.uQ, k > 9 ? 3 : 1); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.stencilFunc(gl.EQUAL, 0, 3); }
      gl.stencilOp(gl.ZERO, gl.ZERO, gl.ZERO); if (piso) gl.uniform1f(u.uQ, k > 9 ? 2 : k === 5 ? -1 : 0); else gl.uniform4fv(u.uC, USOS[k]); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); if (piso) u = usa(P.mancha); }
    gl.disable(gl.STENCIL_TEST); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
    const m = S > 1100 ? 1 : 0, calles = (n) => { for (const L of con) if (L.c.calle) { gl.uniform3f(u.uD, L.x + 1000 - x, L.y - 1000 - y, e); gl.bindVertexArray(L.c.calle[n]); gl.drawArraysInstanced(gl.TRIANGLE_FAN, 0, franjas[n].n, L.c.n); } };
    u = usa(P.franja); PASOS.forEach(([w, c], i) => { if (i === 1 && tx > .6) return; gl.uniform1fv(u["uW[0]"], w); gl.uniform4fv(u["uC[0]"], c); gl.uniform3f(u.uX, 0, i ? 0 : tx, .1 + i * .2); calles(m); });
    for (const f of ctx.tapizan) f({ x, y, s, tx, e, con: L0 });
    if (tx < .3 && ctx.raya) ctx.raya({ x, y, s, tx, e }); else if (tx < .3) { u = usa(P.rayas); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); gl.uniform1fv(u["uW[0]"], PINTAS); gl.uniform3f(u.uX, 0, tx, .7); calles(2); gl.disable(gl.BLEND); }
    for (const f of ctx.rematan) f({ x, y, s, tx, e });
    gl.depthFunc(gl.LESS); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, alCorte); gl.blitFramebuffer(0, 0, LT, LT, 0, 0, LT, LT, gl.COLOR_BUFFER_BIT, gl.NEAREST); gl.bindFramebuffer(gl.FRAMEBUFFER, alCorte); pon(0, repuesto); gl.copyTexSubImage2D(gl.TEXTURE_2D, 0, i * LT, j * LT, 0, 0, LT, LT); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    if (++obra.i === 4) { const { N, v } = obra; gl.generateMipmap(gl.TEXTURE_2D); [N.t, repuesto] = [repuesto, N.t]; Object.assign(N, { x: X, y: Y, s: S, v, vl: -1, cuando: ahora }); obra = null; } };
  // de noche, los charcos de luz de los faroles
  const alumbra = (N) => { N.vl = N.v; const { x, y, s } = N; gl.bindFramebuffer(gl.FRAMEBUFFER, N.g); gl.viewport(0, 0, Q.charco, Q.charco); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT); gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); const u = usa(P.charco);
    for (const L of enCuadro(x, y, s)) if (L.c && L.c.nf) { gl.uniform3f(u.uD, L.x + 1000 - x, L.y - 1000 - y, 2 / s); gl.bindVertexArray(L.c.charco); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, L.c.nf); }
    for (const F of ctx.faroles) if (Math.abs(F.x - x) < s / 2 + F.r && Math.abs(F.y - y) < s / 2 + F.r) { if (!F.va) { F.va = gl.createVertexArray(); gl.bindVertexArray(F.va); bufer(new Int16Array(F.p.flatMap((q) => [Math.round((q[0] - F.x) * 16), Math.round((q[1] - F.y) * 16)]))); atr(0, 2, gl.SHORT, 0, 0, 1); } gl.uniform3f(u.uD, F.x - x, F.y - y, 2 / s); gl.bindVertexArray(F.va); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, F.p.length); }
    ctx.charcos?.(N); gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.bindFramebuffer(gl.FRAMEBUFFER, null); };

  // ---- sombras: la ciudad vista desde el sol ----
  const SOL = [-.5693, -.5126, .6428], SR = [.66914, -.74314, 0], SU = [.47770, .43013, .76604];
  const quiereSombra = (i) => { let h = lim(cam.d * 1.25, 80, 900); if (i) h = lim(h * 4.5, 360, Q.sol); h = 2 ** (Math.ceil(Math.log2(h) * 2) / 2); const [x, y] = centra(h * 2, .30); return [x, y, h]; };
  const asolea = (i, [x, y, h], ahora) => { const S = sombras[i], z = altura(x, y), D = h * 1.5 + 700, k = 2 * h / Q.sombra, c = [x, y, z], pr = (v) => v[0] * c[0] + v[1] * c[1] + v[2] * c[2], a = Math.round(pr(SR) / k) * k, b = Math.round(pr(SU) / k) * k; Object.assign(S, { x, y, h, v: nSombra, cuando: ahora });
    S.m.set([SR[0] / h, SU[0] / h, -SOL[0] / D, 0, SR[1] / h, SU[1] / h, -SOL[1] / D, 0, 0, SU[2] / h, -SOL[2] / D, 0, -a / h, -b / h, pr(SOL) / D, 1]);
    gl.bindFramebuffer(gl.FRAMEBUFFER, S.f); gl.viewport(0, 0, Q.sombra, Q.sombra); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.6, 4); gl.disable(gl.CULL_FACE); let u;
    const en = losas.filter((L) => seVe(L.x, L.y - LADO, L.x + LADO, L.y, L.z - 60, L.z + 140, S.m));
    u = usa(P.sueloS, S.m); relieve(u); for (const L of en) { gl.uniform4f(u.uR, L.x, L.y, L.ancho / 64, LADO / 64); gl.drawElements(gl.TRIANGLES, RJ.n[0][1], gl.UNSIGNED_INT, RJ.n[0][0]); } for (const q of ctx.huecos) q.sombraHueco(S.m, ojo);
    casas(P.casaS, P.contornoS, en, ahora, S.m);
    if (h < 1500) { u = usa(P.arbolS, S.m); for (const L of en) if (L.g && L.g.arbol) bosque(u, L, S.m, i ? 2 : 1, ahora); if (ctx.arboles) { ctx.arboles.lejos(u, i ? 2 : 1); ctx.arboles.sombra(losas, S.m, ojo); } }
    if (!i) { u = usa(P.trastoS, S.m); trastea(u, en); }
    u = usa(P.hitoS, S.m); for (const H of hitos) if (H.g && seVe(H.x - H.radio, H.y - H.radio, H.x + H.radio, H.y + H.radio, H.z - 5, H.z + H.alto, S.m)) { gl.uniform3f(u.uO, H.x, H.y, H.z); gl.uniform1f(u.uEs, .01 * (H.e || 1)); gl.bindVertexArray(H.g.vao); gl.drawElements(gl.TRIANGLES, H.cortes ? H.cortes[chico ? 3 : 2] : H.g.n, gl.UNSIGNED_INT, 0); }
    for (const f of ctx.sombrean) f(S.m, ojo);
    gl.disable(gl.POLYGON_OFFSET_FILL); gl.bindFramebuffer(gl.FRAMEBUFFER, null); };

  // ---- dibujo ----
  const pon = (n, t) => { gl.activeTexture(gl.TEXTURE0 + n); gl.bindTexture(gl.TEXTURE_2D, t); if (n) gl.activeTexture(gl.TEXTURE0); };
  const usa = (q, m = vp) => { const u = q.u; gl.useProgram(q.p); if (u.uVP) gl.uniformMatrix4fv(u.uVP, false, m); if (u.uN) gl.uniform1f(u.uN, noche); if (u.uCam) gl.uniform3fv(u.uCam, ojo); if (u.uOj) gl.uniform3fv(u.uOj, ojo); if (u.uV) gl.uniform1f(u.uV, ctx.arboles ? q === P.arbolS ? ctx.arboles.R : ctx.arboles.V : 0);
    if (u.uM0) { const [a, b] = sombras; gl.uniformMatrix4fv(u.uM0, false, a.m); gl.uniformMatrix4fv(u.uM1, false, b.m); gl.uniform4f(u.uSk, a.h / Q.sombra * 3.2, b.h / Q.sombra * 3.2, 1 / Q.sombra, 1 / Q.sombra); } if (u["uGc[0]"]) gl.uniform3fv(u["uGc[0]"], niveles.flatMap((N) => N.s ? [N.x, N.y, 1 / N.s] : [0, 0, 1e9])); return u; };
  let crece = false; // algo sigue en movimiento o quedó para el siguiente cuadro
  const talla = (L, ahora) => { const k = quieto.matches ? 1 : lim((ahora - L.g.nace) / 900, 0, 1); if (k < 1) crece = true; else if (!L.g.listo) { L.g.listo = true; nSombra++; } return 1 - (1 - k) ** 3; };
  // según la distancia, solo los edificios más grandes; los demás ya van pintados en el suelo
  const parte = (L) => L.dist < Q.entero ? 1 : lim((Q.entero / L.dist) ** 1.35, .02, 1);
  // uQ: los cuadros de la losa cuyas paredes ya dibuja, familia por familia, guadalajara-3d-fachadas.js
  const casas = (pc, pt, vis, ahora, m) => { let u = usa(pc, m), q = u["uQ[0]"];
    for (const L of vis) if (L.g && L.g.caja && L.dist < Q.ver * 1.15) { gl[L.dist > 900 && !(m && m !== vp) ? "enable" : "disable"](gl.CULL_FACE); gl.uniform2f(u.uO, L.x, L.y); gl.uniform1f(u.uS, talla(L, ahora)); if (q) gl.uniform4uiv(q, L.celdas); gl.bindVertexArray(L.g.caja); gl.drawElementsInstanced(gl.TRIANGLES, 30, gl.UNSIGNED_BYTE, 0, Math.ceil(L.g.nc * parte(L))); }
    gl.disable(gl.CULL_FACE); u = usa(pt, m); q = u["uQ[0]"];
    for (const L of vis) if (L.g && L.g.contorno && L.dist < Q.ver * 1.15) { gl.uniform2f(u.uO, L.x, L.y); gl.uniform1f(u.uS, talla(L, ahora)); if (q) gl.uniform4uiv(q, L.celdas); gl.bindVertexArray(L.g.contorno); gl.drawElements(gl.TRIANGLES, L.g.corte[Math.ceil(L.g.np * parte(L))], L.g.ti, 0); } };
  // árboles por cuadros de 250 m; los seguidos con el mismo detalle van juntos
  const bosque = (u, L, m, minimo, ahora) => { const g = L.g, q = g.cuadros, dentro = m === vp && ctx.arboles ? ctx.arboles.V * .84 : 0; gl.uniform2f(u.uO, L.x, L.y); gl.uniform1f(u.uS, talla(L, ahora) * lim((Q.arbol - L.dist) / 500, 0, 1)); let n0 = -1, a = 0, b = 0;
    const saca = () => { if (n0 < 0 || b <= a) return; gl.bindVertexArray(g.arbol[n0]); gl.bindBuffer(gl.ARRAY_BUFFER, g.ab); gl.vertexAttribPointer(2, 4, gl.FLOAT, false, 0, a * 16); if (u.uB) gl.uniform1f(u.uB, n0 ? 0 : 1); gl.drawElementsInstanced(gl.TRIANGLES, copas[n0].n, gl.UNSIGNED_SHORT, 0, b - a); };
    for (let k = 0; k < 64; k++) { if (q[k] === q[k + 1]) continue; const x = L.x + (k & 7) * 250, y = L.y - (k >> 3) * 250, d = Math.hypot(Math.max(0, x - ojo[0], ojo[0] - x - 250), Math.max(0, y - 250 - ojo[1], ojo[1] - y), Math.max(0, ojo[2] - L.z - 60)); let n = d < Q.hoja ? 0 : d < Q.copa ? 1 : 2; n = Math.max(n, minimo); if (!seVe(x - 6, y - 256, x + 256, y + 6, L.z - 120, L.z + 160, m) || dentro && Math.hypot(Math.max(Math.abs(x - ojo[0]), Math.abs(x + 250 - ojo[0])), Math.max(Math.abs(y - ojo[1]), Math.abs(y - 250 - ojo[1])), Math.abs(ojo[2] - altura(x + 125, y - 125)) + 160) < dentro) n = -1;
      if (n !== n0 || q[k] !== b) { saca(); n0 = n; a = q[k]; } b = q[k + 1]; } saca(); };
  // tinacos y cuartos de azotea: solo de los edificios cercanos, que se vuelven a juntar cuando la cámara avanza
  let junto = [1e9, 0, 0, 0];
  const reune = () => { const R = Q.trasto; if (Math.hypot(ojo[0] - junto[0], ojo[1] - junto[1], ojo[2] - junto[2]) < R * .06 && junto[3] === nSombra) return; junto = [...ojo, nSombra]; // los contornos los acomoda guadalajara-3d-fachadas.js (L.sitio: x, y, largo, ancho, ángulo y de cuál es); el último dato: 1 y 2 si ese techo tiene varios claros, el primero y los demás
    for (const L of losas) { const g = L.g; if (!g || !g.datos) continue; if (L.dist > R) { g.nt = g.nf = 0; continue; } const { cx, cy, l, w, an, h, z } = g.datos, r2 = (R * 1.08) ** 2, X = (ojo[0] - L.x) * 32, Y = (L.y - ojo[1]) * 32, s = [], p = g.planos, q = L.sitio;
      for (let i = 0; i < g.nc; i++) { const d = ((cx[i] - X) ** 2 + (cy[i] - Y) ** 2) / 1024; if (d < r2 && l[i] * w[i] > 3400) s.push([l[i] * w[i] > 24000 ? d * .1 : d, cx[i], cy[i], l[i], w[i], z[i], an[i], h[i], 0]); }
      if (p && q) for (let k = 0; k < q.length; k += 6) { const d = ((q[k] - X) ** 2 + (q[k + 1] - Y) ** 2) / 1024, e = q[k + 5]; if (d < r2) s.push([q[k + 2] * q[k + 3] > 24000 ? d * .1 : d, q[k], q[k + 1], q[k + 2], q[k + 3], p.z[e], q[k + 4], p.ph[e], q[k - 1] === e ? 2 : q[k + 11] === e ? 1 : 0]); }
      s.sort((a, b) => a[0] - b[0]); const b = new ArrayBuffer(16 * s.length), a = new Uint16Array(b), c = new Int16Array(b), e = new Uint8Array(b); s.forEach((v, k) => { for (let i = 0; i < 4; i++) a[8 * k + i] = i < 2 ? (v[i + 1] + 32768) / 2 : v[i + 1]; c[8 * k + 4] = v[5]; e[16 * k + 10] = v[6]; e[16 * k + 11] = v[7]; e[16 * k + 12] = v[8]; }); g.nf = s.findIndex((v) => v[0] > (FINO + R * .06 + 20) ** 2); if (g.nf < 0) g.nf = s.length;
      if (!g.trasto) { g.trasto = gl.createVertexArray(); gl.bindVertexArray(g.trasto); gl.bindBuffer(gl.ARRAY_BUFFER, trastos.v); atr(0, 3, gl.FLOAT, 28, 0); atr(1, 3, gl.FLOAT, 28, 12); atr(10, 1, gl.FLOAT, 28, 24); g.tb = bufer(e, gl.ARRAY_BUFFER, gl.DYNAMIC_DRAW); g.b.push(g.tb); for (let i = 0; i < 4; i++) atr(2 + i, 1, gl.UNSIGNED_SHORT, 16, 2 * i, 1); atr(9, 1, gl.SHORT, 16, 8, 1); for (let i = 0; i < 3; i++) atr(6 + i, 1, gl.UNSIGNED_BYTE, 16, 10 + i, 1); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, trastos.i); gl.bindVertexArray(null); }
      else { gl.bindBuffer(gl.ARRAY_BUFFER, g.tb); gl.bufferData(gl.ARRAY_BUFFER, e, gl.DYNAMIC_DRAW); } g.nt = s.length; } };
  const trastea = (u, vis) => { gl.uniform1f(u.uMax, Q.trasto); gl.uniform3fv(u.uCam, ojo); for (const L of vis) if (L.g && L.g.nt) { gl.uniform2f(u.uO, L.x, L.y); gl.uniform1f(u.uS, L.g.listo || quieto.matches ? 1 : 0); gl.bindVertexArray(L.g.trasto); gl.drawElementsInstanced(gl.TRIANGLES, trastos.lejos, gl.UNSIGNED_SHORT, 0, L.g.nt); if (L.g.nf) gl.drawElementsInstanced(gl.TRIANGLES, trastos.n - trastos.lejos, gl.UNSIGNED_SHORT, 2 * trastos.lejos, L.g.nf); } };
  const relieve = (u) => { const d = IDX.denso; pon(1, Tz); gl.uniform4f(u.uM, d.x, d.y, d.c, 0); gl.uniform1f(u.uPiso, 60); gl.bindVertexArray(RJ.vao); };
  // lo que se pinta aparte (tapete, charcos de luz y sombras) se reparte entre varios cuadros
  const prepara = (ahora) => { mideCerca();
    if (reja.vi !== ctx.libres.length) { reja.vi = ctx.libres.length; nSuelo++; }
    niveles.forEach((N, k) => { const q = quiereNivel(k), mia = obra && obra.N === N; if (!q) { N.s = 0; if (mia) obra = null; return; } const [x, y, s] = q; if (mia) { if (obra.q[2] === s) return; obra = null; }
      const viejo = N.s !== s || Math.hypot(N.x - x, N.y - y) > s * .09, llego = N.v !== nSuelo; if (!viejo && !llego) return; if (obra || (!viejo && ahora - N.cuando < 350)) { crece = true; return; } obra = { N, q, v: nSuelo, i: 0 }; });
    if (obra) { do teje(ahora); while (obra && !obra.N.s); crece = true; }
    if (noche || nocheA) for (const N of niveles) if (N.s && N.vl !== N.v) alumbra(N);
    reune(); let hechos = 0; sombras.forEach((S, i) => { const q = quiereSombra(i), [x, y, h] = q, viejo = S.h !== h || Math.hypot(S.x - x, S.y - y) > h * .14; if (!viejo && S.v === nSombra) return; if (hechos || (!viejo && ahora - S.cuando < 300)) { crece = true; return; } asolea(i, q, ahora); hechos++; }); };
  const pinta = (ahora) => { crece = false; prepara(ahora);
    gl.viewport(0, 0, lienzo.width, lienzo.height); gl.clear(gl.DEPTH_BUFFER_BIT | gl.COLOR_BUFFER_BIT | gl.STENCIL_BUFFER_BIT);
    const vis = losas.filter((L) => L.vista).sort((a, b) => a.dist - b.dist); let u; pon(2, Tl); sombras.forEach((S, i) => pon(4 + i, S.t)); niveles.forEach((N, i) => { pon(6 + i, N.t); pon(9 + i, N.l); });
    const conDos = (t, n) => { gl.uniform1f(u.uH, n ? 1 : 0); pon(3, n || t); pon(0, t); };
    u = usa(P.hito); const corre = !quieto.matches && $("#mueve").getAttribute("aria-pressed") === "true"; gl.uniform1f(u.uAg, corre ? ahora / 1000 % 5000 : 0); for (const H of hitos) if (H.vista && H.toca && H.g && H.d) { if (H.g.viva && corre && H.dist < 150) crece = true; gl.uniform3f(u.uO, H.x, H.y, H.z); gl.uniform1f(u.uEs, .01 * (H.e || 1)); gl.uniform1f(u.uPx, pixel * .6); gl.uniform4fv(u["uK[0]"], H.k); conDos(H.d, H.n); gl.bindVertexArray(H.g.vao); gl.drawElements(gl.TRIANGLES, cuantos(H), gl.UNSIGNED_INT, 0); }
    u = usa(P.lejos); for (const H of hitos) if (H.vista && H.lejos && !(H.toca && H.g && H.d)) { gl.uniform3f(u.uO, H.x, H.y, H.z); gl.uniform1f(u.uEs, .01 * (H.e || 1)); gl.bindVertexArray(H.lejos); gl.drawArrays(gl.TRIANGLES, 0, H.ln); }
    const fr = ctx.frentes, cerca = fr && fr.pinta(vp, ojo, ahora) ? vis.filter((L) => L.celdas) : []; if (cerca.length) casas(fr.casa, fr.contorno, cerca, ahora); casas(P.casa, P.contorno, cerca.length ? vis.filter((L) => !L.celdas) : vis, ahora); u = usa(P.trasto); trastea(u, vis);
    let hechos = 0; for (const L of vis) if (L.g && L.g.arboles && L.dist < Q.arbol) { if (hechos++ > 1) { crece = true; break; } L.g.arboles(); nSombra++; }
    u = usa(P.arbol); for (const L of vis) if (L.g && L.g.arbol && L.dist < Q.arbol) bosque(u, L, vp, 0, ahora); if (ctx.arboles) { ctx.arboles.lejos(u, 0); ctx.arboles.pinta(losas, vp, ojo); }
    // el suelo deja su marca y los suelos de los monumentos solo se pintan sobre ella: así no tapan nada de lo que está de pie
    gl.enable(gl.STENCIL_TEST); gl.stencilFunc(gl.ALWAYS, 1, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.REPLACE);
    u = usa(P.suelo); relieve(u); gl.uniform1f(u.uTa, ctx.tapiz ? Q.entero : 0); if (ctx.tapiz) { pon(15, ctx.tapiz); pon(12, Tbase.c); } gl.uniform1f(u.uHay, Thumedal ? 1 : 0); if (Thumedal) pon(13, Thumedal); const x0 = OX0 - IDX.origen[0], y1 = OY1 - IDX.origen[1], f = IDX.fuera; gl.uniform4f(u.uH, x0, y1 - 48000, x0 + 49000, y1); gl.uniform1f(u.uF, 0); let puesta = null;
    for (const L of vis) { const t = L.t || Tbase; if (t !== puesta) { puesta = t; pon(3, t.l); pon(0, t.c); if (L.t) gl.uniform4f(u.uD, L.x, L.y, LADO, LADO); else gl.uniform4f(u.uD, x0, y1, 49000, Tbase.c.h * 49000 / 4096); }
      gl.uniform4f(u.uR, L.x, L.y, L.ancho / 64, LADO / 64); const [o, n] = RJ.n[L.dist < 5000 ? 0 : L.dist < 12000 ? 1 : L.dist < 26000 ? 2 : 3]; gl.drawElements(gl.TRIANGLES, n, gl.UNSIGNED_INT, o); }
    pon(1, Tzf); pon(3, Tfuera.l); pon(0, Tfuera.c); gl.uniform1f(u.uF, 1); gl.uniform4f(u.uM, f.x, f.y, f.c, 0); gl.uniform4f(u.uD, 636000 - IDX.origen[0], 2326000 - IDX.origen[1], 84000, Tfuera.c.h * 60); gl.uniform1f(u.uPiso, 0);
    gl.bindVertexArray(RF.vao); for (const q of lomas) if (seVe(...q)) { gl.uniform4f(u.uR, q[0], q[3], 240, 240); gl.drawElements(gl.TRIANGLES, 6 * 25 * 25, gl.UNSIGNED_INT, 0); } // sin la falda, que aquí no hace falta
    if (cam.d > 9000) { u = usa(P.canto); gl.uniform4f(u.uM, f.x, f.y, f.c, 0); gl.uniform4f(u.uR, 636000 - IDX.origen[0], 2326000 - IDX.origen[1], 84000, 114000); gl.bindVertexArray(hueco); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 2400); }
    for (const q of ctx.huecos) q.hueco({ ojo });
    gl.stencilFunc(gl.EQUAL, 1, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP);
    u = usa(P.parche); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-2, -8); gl.depthMask(false);
    for (const S of parches) if (S.vista && S.d) { const k = quieto.matches ? 1 : lim((ahora - S.nace) / 500, 0, 1); if (k < 1) crece = true; gl.uniform1f(u.uA, k * lim(1.3 - S.dist / (S.r * Q.hito * .6), 0, 1)); gl.uniform4f(u.uD, S.x, S.y, S.giro[0], S.giro[1]); gl.uniform2f(u.uL, S.l, S.w); gl.uniform2f(u.uJ, S.d.v, S.n ? S.n.v : 1); conDos(S.d, S.n); gl.bindVertexArray(S.vao); gl.drawElements(gl.TRIANGLES, S.nx, gl.UNSIGNED_SHORT, 0); }
    gl.disable(gl.BLEND); gl.disable(gl.POLYGON_OFFSET_FILL); gl.disable(gl.STENCIL_TEST);
    u = usa(P.cielo); const e = ejes; gl.uniformMatrix3fv(u.uB, false, [...e.R.map((v) => v * e.t * e.as), ...e.U.map((v) => v * e.t), ...e.f]); gl.depthFunc(gl.LEQUAL); gl.bindVertexArray(hueco); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.depthFunc(gl.LESS);
    for (const q of capas) if (q.pinta({ vp, ojo, noche, pixel })) crece = true;
    // faroles: puntos de luz sobre las calles
    if (noche > 0) { u = usa(P.foco); relieve(u); gl.uniform1f(u.uPx, pixel); gl.uniform1f(u.uFa, Q.faro); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); for (const L of vis) if (L.c && L.c.nf && L.dist < Q.faro) { gl.uniform4f(u.uR, L.x + 1000, L.y - 1000, 0, 0); gl.bindVertexArray(L.c.foco); gl.drawArrays(gl.POINTS, 0, L.c.nf); } gl.disable(gl.BLEND); }
    u = usa(P.brisa); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); for (const H of hitos) if (H.vista && H.toca && H.g && H.d && H.g.brisa) { gl.uniform3f(u.uO, H.x, H.y, H.z); gl.uniform1f(u.uEs, .01 * (H.e || 1)); gl.bindVertexArray(H.g.vao); gl.drawElements(gl.TRIANGLES, H.g.n, gl.UNSIGNED_INT, 0); } gl.disable(gl.BLEND);
    gl.depthMask(true); gl.bindVertexArray(null); return crece; };

  // ---- nombres ----
  // [lugar de lugares.py, texto, clase, hasta qué distancia de cámara]
  const NOMBRES = [["Lago de Chapala", "Lago de Chapala", "agua", 1e6], ["Guadalajara", "Guadalajara", "sitio", 60000], ["Zapopan", "Zapopan", "sitio", 45000], ["Tlaquepaque", "Tlaquepaque", "sitio", 40000], ["Tonalá", "Tonalá", "sitio", 40000],
    ["Potabilizadora 1, Miravalle", "Potabilizadora 1, Miravalle", "planta", 26000], ["Potabilizadora 2, Las Huertas", "Potabilizadora 2, Las Huertas", "planta", 26000], ["Potabilizadora 3, San Gaspar", "Potabilizadora 3, San Gaspar", "planta", 26000], ["Potabilizadora 4, Toluquilla", "Potabilizadora 4, Toluquilla", "planta", 26000],
    ["Tratadora El Ahogado", "Tratadora El Ahogado", "sucia", 26000], ["Tratadora Agua Prieta", "Tratadora Agua Prieta", "sucia", 26000], ["Presa El Ahogado", "Presa El Ahogado", "agua", 45000], ["Presa de las Pintas", "Presa de las Pintas", "agua", 32000], ["Laguna de Cajititlán", "Laguna de Cajititlán", "agua", 60000],
    ["Río Santiago", "Río Santiago", "agua", 50000], ["Río Atemajac", "Río Atemajac", "agua", 26000], ["San Juan de Dios", "Río San Juan de Dios", "agua", 26000], ["Canal Las Pintas", "Canal Las Pintas", "agua", 26000], ["Arroyo de Osorio", "Arroyo de Osorio", "agua", 14000], ["Arroyo Seco", "Arroyo Seco", "agua", 14000], ["Río Blanco", "Río Blanco", "agua", 18000],
    ["Los Colomos", "Los Colomos", "sitio", 16000], ["Andares", "Andares", "sitio", 16000], ["Barranca de Huentitán", "Barranca de Huentitán", "sitio", 30000]];
  // nombre, a cuántos metros al oriente y al norte de su origen se pone, y a cuántos se quita (los estadios lo taparían con su techo)
  const NOMBRE_HITO = { catedral: ["Catedral", 6, 0], centro_quiosco: ["Quiosco de la Plaza de Armas", 0, 0], expiatorio: ["Templo Expiatorio", -5, 22], basilica: ["Basílica de Zapopan", 0, 0], puente: ["Puente Matute Remus", 0, 0], cabanas: ["Hospicio Cabañas", 60, 2], degollado: ["Teatro Degollado", 20, 0], arcos: ["Arcos Vallarta", 0, 0], minerva: ["La Minerva", 0, 0], akron: ["Estadio Akron", 0, 0, 110], jalisco: ["Estadio Jalisco", 0, 0, 90], andador: ["Andador Independencia", 0, 0, 120], parian: ["El Parián", 0, 0, 90], zapopan_arcos: ["Arcos de Zapopan", 0, 0], miravalle: ["", 0, 0], miravalle_obra: ["Ampliación en obra", 0, 0, 60], ahogado: ["", 0, 0], santuario: ["Santuario del Sagrado Corazón", 0, 0], tonala: ["Plaza Cihualpilli", 0, 0, 40], tonala_palacio: ["Palacio Municipal de Tonalá", 0, 0], tonala_mercado: ["Mercado municipal de Tonalá", 0, 0], juarez: ["Calle Benito Juárez", 0, 0, 30], parga: ["Calle Juan García Parga", 0, 0, 30] };
  const CIUDADES = ["Guadalajara", "Zapopan", "Tlaquepaque", "Tonalá"];
  let vida = null, letreros = null, ocupados = [], etiquetas = [], conNombres = true, fijas = [], piso = 0; // donde no van nombres: el título, los botones y de piso para abajo
  const rotula = (t, c, x, y, z, lejos) => { const el = document.createElement("span"); el.className = "rot " + c; el.textContent = t; rotulos.append(el); return { el, x, y, z, lejos, c, w: el.offsetWidth, d: 0, orden: 2, ciudad: CIUDADES.includes(t) }; };
  // un cerro o la orilla de la barranca lo tapa
  const tapado = (e) => { for (let i = 1; i < 24; i++) { const k = i / 24; if (altura(mez(ojo[0], e.x, k), mez(ojo[1], e.y, k)) > mez(ojo[2], e.z, k) + 12) return true; } return false; };
  // o un monumento más cercano: la mirada pasa por su cuerpo
  const trasHito = (e) => { const ax = e.x - ojo[0], ay = e.y - ojo[1], l = ax * ax + ay * ay; return hitos.some((H) => { if (H === e.hito) return false; const bx = H.x - ojo[0], by = H.y - ojo[1], t = (ax * bx + ay * by) / l;
    return t > .02 && t < .96 && Math.abs(ax * by - ay * bx) / Math.sqrt(l) < Math.min(H.radio * .6, H.alto * 1.6) && mez(ojo[2], e.z, t) < H.z + H.alto * .85; }); };
  // de cerca gana el monumento más próximo y no se nombra la ciudad ni lo que queda lejos; de lejos, primero las ciudades
  const nombra = () => { const puestos = [...fijas, ...ctx.tapa], cerca = cam.d < 1500, hasta = cam.d * 9 + 700, fino = window.devicePixelRatio || 1;
    for (const e of etiquetas) { e.d = Math.hypot(e.x - ojo[0], e.y - ojo[1], e.z - ojo[2]); e.orden = e.ciudad ? (cam.d > 2600 ? 0 : 3) : e.hito ? 1 : 2; }
    etiquetas.sort((a, b) => a.orden - b.orden || a.d - b.d);
    for (const e of etiquetas) { const p = conNombres && e.d < Math.min(e.lejos, hasta) && !(cerca && e.ciudad) && !(e.cerca && e.hito.dist < e.cerca) && pantalla(e.x, e.y, e.z); let ok = !!p, x, y;
      if (ok) { x = e.c === "agua" || e.c === "planta" || e.c === "sucia" ? p[0] : p[0] - e.w / 2; y = e.hito ? p[1] - e.h : p[1]; const c = e.hito ? [x - 5, y - 3, x + e.w + 5, p[1]] : [x - 12, y - 15, x + e.w + 6, y + 13];
        ok = c[0] > 4 && c[1] > 4 && c[2] < ancho - 4 && c[3] < piso && !puestos.some((q) => c[0] < q[2] && c[2] > q[0] && c[1] < q[3] && c[3] > q[1]) && !tapado(e) && !trasHito(e); if (ok) puestos.push(c); }
      if (ok) e.el.style.transform = `translate(${Math.round(x * fino) / fino}px,${Math.round(y * fino) / fino}px)`; if (ok !== e.ok) { e.el.classList.toggle("ve", ok); e.ok = ok; } } if (letreros) letreros(conNombres, puestos, { ancho, alto, piso }); ocupados = puestos; };

  // ---- vuelos ----
  // lugar o [x, y], distancia, rumbo y altura en grados, metros sobre el suelo, y cuánto más lejos en una pantalla vertical
  const VISTAS = { inicio: [[330, 775], 520, 72, 17, 10, 1], ciudad: [[-1000, -6500], 33000, 180, 33], centro: ["Guadalajara", 1500, 25, 26], catedral: [[163, 789], 175, 68, 13, 24], degollado: [[398, 782], 130, 83, 9, 9], cabanas: [[1120, 770], 260, 49, 24, 8], expiatorio: [[-1048, 385], 145, 27, 11, 21],
    basilica: [[-4560, 5629], 135, -78, 13, 13, 1.35], puente: [[-4677, -618], 170, 12, 12, 14, 1.4], arcos: [[-3759, 454], 70, 90, 8, 8], minerva: [[-4022, 452], 75, 63, 18, 5], chivas: [[-11864, 1182], 150, 117, 38, 2, 1.25], linea3: [[-665.3, 3235.7], 59.6, 95.7, -7.6, 9.5, [62, 95.7, -3.2, 5.1]], plaza: [[100, 787.5], 87, 86.8, 6.5, 26.6, [50, 86.8, -.8, 16.6]], tianguis: [[10682.3, -5033], 6.5, 15, 3, 1.5, 1], baratillo: [[2982, 1203], 6.5, 17, 3, 1.5, 1], teresita: [[-2032, 1590], 6.5, 2, 3, 1.5, 1], talpita: [[4850, 2788.8], 6.5, 247, 3, 1.5, 1], tejuino: [[-5669.7, -501.6], 11, 22, 3.5, 1.03, [15, 22, 2.6, 1.02]], get chapultepec() { return alto > ancho ? [[-2056.7, 12.9], 6.6, 153, 7, 2, 1] : [[-2059.9, 11.7], 7.6, 178.5, 8, 1.7]; }, mariachis: [[766.0, 557.5], 9.6, -31.5, 4, 1.5, [8.6, -60, 8, 2.2]], get simi() { return alto > ancho ? [[2275.6, 1482], 18.5, 114, 10, 3.2, 1] : [[2275.6, 1482], 14.6, 123, 16, 1.7]; }, tonala: [[11118, -4948], 78, -74, 12, 7, 1.3], marcha: [[-3540, 1596], 50, -24, 17, 2], get akron() { return alto > ancho ? [[-12030, 1228], 390, 103, 13, 5, 1] : [[-12040, 1290], 330, 119, 9.5, 8]; }, jalisco: [[2113, 3899], 400, 115, 24, 10], andares: ["Andares", 1500, 60, 22], tlaquepaque: [[3823, -3358], 25, 268, 3, 2.6, 1], parian: [[3967.4, -3415.8], 12, 33, 4, 1.9, [12.5, 39, 4, 2.2]], colomos: ["Los Colomos", 1700, -70, 26], barranca: ["Barranca de Huentitán", 4700, -140, 24],
    zapopan: [[-4148, 5542], 82, -81, 14, 8, 1.25],
    calandrias: [[306.6, 810.6], 5.6, 215, 7, 1.3, [12, 222, 10, 1.6]], jarabe: [[176.8, 840.2], 6.4, 4, 5, 1.3, [7.4, 4, 6, 1.7]], lienzo: [[3411, -4978], 14, 235, 13, 1.6, [22, 235, 14, 1.6]], agaves: [[-8754.5, 7562.5], 11.5, 72, 7, 1.5, 1.35],

    plazadearmas: [[177.4, 672.2], 51.7, 56, 15, 9.7, [32, 31, 13, 5]],
    get casonas() { return alto > ancho ? [[-1796.2, 515], 22.2, -16, -5.2, 6.6, 1] : [[-1787, 513], 40, 22, 14, 5]; }, get francesa() { return alto > ancho ? [[-1729.4, 519.3], 27.4, 20, -2.1, 6.6, 1] : [[-1737, 514], 46, -20, 14, 6]; }, get palacio() { return alto > ancho ? [[238, 693.4], 23.9, 94.8, -19, 9.5, 1] : [[240, 688], 60, 62, 9, 8.6]; },
    chapalita: [[-5658.1, -479.6], 12, 52, 8, .73, 1],
    milenio: [[-3630, -1222], 73, 36, -6.5, 14, [140, 36, 11, 11]],
    ahogado: ["Presa El Ahogado", 4200, 165, 22], pintas: ["Presa de las Pintas", 2300, -20, 26], pp1: ["Potabilizadora 1, Miravalle", 1100, -30, 32], pp2: ["Potabilizadora 2, Las Huertas", 1100, 20, 32], pp3: ["Potabilizadora 3, San Gaspar", 1300, 60, 28], pp4: ["Potabilizadora 4, Toluquilla", 1100, 160, 32] };
  const RUTA = ["catedral", "degollado", "cabanas", "jalisco", "barranca", "basilica", "andares", "akron", "puente", "minerva", "arcos", "expiatorio", "pintas", "ahogado", "ciudad"];
  const capas = []; // lo que se enciende aparte: las leyendas de APARTE y la calle
  // la marcha se explica al ir a verla; se quita al ir a otro lugar o al prender una capa
  let relato = null; const cuenta = (si) => { if (si && encendida) enciende(""); if (si && !relato) { relato = panel("marcha", "Marcha por el agua, 11 de octubre"); relato.querySelector(".cuerpo").innerHTML = $("#relato").innerHTML; Object.assign(relato.dataset, { abre: "Qué pasó", cierra: "Ocultar" }); relato.querySelector(".cuerpo").tabIndex = -1; relato.setAttribute("aria-label", "Marcha del 11 de octubre"); despliega(relato, ancho > 620); } if (relato) { relato.hidden = !si; topes(); } };
  let vuelo = null, paseo = -1; const gr = Math.PI / 180;
  const destino = (v) => { let [l, d, r, a, h = 0, k = 1.15] = Array.isArray(v) ? v : VISTAS[v]; const p = typeof l === "string" ? IDX.lugares[l] : l; if (alto > ancho) { if (k.length) [d, r, a, h] = k; else d *= k; } return { x: p[0], y: p[1], d, r: r * gr, a: a * gr, h }; };
  const vuela = (v, s) => { if (!IDX) return; const b = destino(v), a = { ...cam }; b.r = a.r + Math.atan2(Math.sin(b.r - a.r), Math.cos(b.r - a.r)); if (quieto.matches) { Object.assign(cam, b); vuelo = null; quedo = ""; pausa = performance.now() + 6500; sucio = true; return; }
    const D = Math.hypot(b.x - a.x, b.y - a.y); vuelo = { a, b, t0: performance.now(), s: s || lim(1600 + D * .22, 1800, 5200), alto: Math.max(0, D * .55 - Math.max(a.d, b.d) * .5) }; sucio = true; };
  const botones = [...document.querySelectorAll("[data-vista]")], menus = [...document.querySelectorAll(".barra details")];
  const marca = (v) => { for (const b of botones) b.setAttribute("aria-pressed", b.dataset.vista === v); for (const m of menus) m.classList.toggle("activo", botones.some((b) => b.dataset.vista === v && m.contains(b))); };
  const cierra = (menos) => { for (const m of menus) if (m !== menos) m.open = false; };
  const topes = () => { const t = $(".titulo"); escena.style.setProperty("--tit", t.offsetTop + t.offsetHeight + "px"); escena.style.setProperty("--bar", alto - $(".barra").offsetTop + "px"); piso = $(".barra").offsetTop - 22; fijas = [t, $(".lado"), ...document.querySelectorAll(".leyenda:not([hidden])")].map((q) => [q.offsetLeft - 4, q.offsetTop - 4, q.offsetLeft + q.offsetWidth + 4, q.offsetTop + q.offsetHeight + 4]); sucio = true; };
  // en el teléfono, al empezar a moverse, el letrero se queda en el puro título: abajo caben los nombres
  const pliega = () => { if (!escena.classList.contains("movida")) { escena.classList.add("movida"); setTimeout(topes, 300); } };
  const bPaseo = $("#paseo"), detiene = () => { pliega(); marca(""); if (paseo < 0 && !vuelo) return; vuelo = null; paseo = -1; bPaseo.setAttribute("aria-pressed", "false"); };
  const sigue = () => { if (paseo < 0) return; pliega(); const v = RUTA[paseo % RUTA.length]; paseo++; marca(v); cuenta(false); vuela(v, 6500); };

  let antes = 0, nReparte = 0, nCuadros = 0, lento = 0, DPR = Math.min(devicePixelRatio || 1, Q.dpr), pausa = 0;
  const mide = () => { escena.style.setProperty("--cab", Math.round(escena.getBoundingClientRect().top + scrollY) + "px"); ancho = escena.clientWidth; alto = escena.clientHeight; topes(); lienzo.width = Math.round(ancho * DPR); lienzo.height = Math.round(alto * DPR); sucio = true; };
  const cuadro = (t) => { requestAnimationFrame(cuadro); if (!IDX || document.hidden || gl.isContextLost()) return; const dt = Math.min(100, t - antes); antes = t; let mueve = false;
    if (ctx.juego) { ctx.juego(t, dt); mueve = true; }
    else if (vuelo) { const k = lim((t - vuelo.t0) / vuelo.s, 0, 1), e = suave(k); for (const c of ["x", "y", "r", "a", "h"]) cam[c] = mez(vuelo.a[c], vuelo.b[c], e); cam.d = Math.exp(mez(Math.log(vuelo.a.d), Math.log(vuelo.b.d), e)) + vuelo.alto * Math.sin(Math.PI * e); mueve = true; if (k >= 1) { vuelo = null; pausa = t + 3200; } }
    else if (paseo >= 0) { if (!quieto.matches) { cam.r += dt * .00005; mueve = true; } if (t > pausa) sigue(); }
    if (teclas.size && !ctx.juego) { const v = cam.d * dt * .0007, g = dt * .0012, s = Math.sin(cam.r), c = Math.cos(cam.r); const ir = (a, b) => { cam.x += (c * a + s * b) * v; cam.y += (-s * a + c * b) * v; };
      for (const q of teclas) { if (q === "ArrowUp") ir(0, 1); if (q === "ArrowDown") ir(0, -1); if (q === "ArrowLeft") ir(-1, 0); if (q === "ArrowRight") ir(1, 0); if (q === "q") cam.r -= g; if (q === "e") cam.r += g; if (q === "r") cam.a += g * .6; if (q === "f") cam.a -= g * .6; if (q === "+" || q === "=") cam.d *= 1 - g; if (q === "-") cam.d *= 1 + g; } mueve = true; }
    if (noche !== nocheA) { { const p = dt / 900; noche = quieto.matches || Math.abs(nocheA - noche) <= p ? nocheA : noche + Math.sign(nocheA - noche) * p; } mueve = true; }
    let anima = false; for (const q of capas) if (q.avanza(t, dt)) anima = true;
    vigila(t); if (!mueve && !sucio && !anima) return; sucio = false; coloca(); if (t - nReparte > 140 || (!mueve && !anima)) { reparte(); nReparte = t; } else { sucio = true; for (const L of losas) L.vista = seVe(L.x, L.y - LADO, L.x + LADO, L.y, L.z - 400, L.z + 700); }
    if (pinta(t)) sucio = true; if (!ctx.juego) nombra(); aguja.style.transform = `rotate(${-cam.r}rad)`; estado.hidden = !faltan && !letrero; const dice = letrero || (atoradas ? "Falta cargar una parte. Revisa tu conexión." : "Cargando edificios…"); if (estado.textContent !== dice) estado.textContent = dice;
    // si el equipo no alcanza, se dibuja con menos pixeles
    if (mueve && ++nCuadros > 40) { lento = lento * .95 + dt * .05; if (lento > 40 && DPR > 1) { DPR = Math.max(1, DPR * .75); lento = 16; nCuadros = 0; mide(); } } };

  // ---- controles ----
  const aguja = $("#aguja"), estado = $("#estado"), teclas = new Set(), dedos = new Map(); let gira = false, junta = null, toma = null, letrero = "", borraLetrero = 0;
  // un aviso corto en el renglón de «Cargando edificios…»
  const avisa = (t, s) => { clearTimeout(borraLetrero); letrero = t; sucio = true; if (s) borraLetrero = setTimeout(() => avisa(""), s * 1000); };
  const local = (e) => { const r = lienzo.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  const acerca = (k, p) => { const a = p && enSuelo(...p); const d = cam.d; cam.d = lim(cam.d * k, CERCA, LEJOS); if (a) { const q = 1 - cam.d / d; cam.x += (a[0] - cam.x) * q; cam.y += (a[1] - cam.y) * q; } sucio = true; };
  lienzo.addEventListener("pointerdown", (e) => { detiene(); lienzo.setPointerCapture(e.pointerId); dedos.set(e.pointerId, local(e)); gira = e.button === 2 || e.ctrlKey || e.shiftKey; toma = null; junta = null; lienzo.focus({ preventScroll: true }); });
  lienzo.addEventListener("pointermove", (e) => { if (!dedos.has(e.pointerId)) return; const p = local(e), q = dedos.get(e.pointerId); dedos.set(e.pointerId, p);
    if (dedos.size === 1) { if (gira) { cam.r += (p[0] - q[0]) * .005; cam.a += (p[1] - q[1]) * .004; } else { toma = toma || enSuelo(...q); const b = toma && enSuelo(...p); if (b) { cam.x += lim(toma[0] - b[0], -cam.d, cam.d); cam.y += lim(toma[1] - b[1], -cam.d, cam.d); coloca(); } else { const s = cam.d * .0012, dx = (q[0] - p[0]) * s, dy = (p[1] - q[1]) * s; cam.x += Math.cos(cam.r) * dx + Math.sin(cam.r) * dy; cam.y += -Math.sin(cam.r) * dx + Math.cos(cam.r) * dy; } } }
    else if (dedos.size === 2) { const [a, b] = [...dedos.values()], n = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), g: Math.atan2(b[1] - a[1], b[0] - a[0]), x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2 };
      if (junta) { acerca(junta.d / Math.max(20, n.d), [n.x, n.y]); cam.r -= Math.atan2(Math.sin(n.g - junta.g), Math.cos(n.g - junta.g)); cam.a += (n.y - junta.y) * .005; } junta = n; } sucio = true; });
  for (const c of ["pointerup", "pointercancel", "lostpointercapture"]) lienzo.addEventListener(c, (e) => { dedos.delete(e.pointerId); junta = null; toma = null; });
  lienzo.addEventListener("contextmenu", (e) => e.preventDefault());
  lienzo.addEventListener("wheel", (e) => { e.preventDefault(); detiene(); acerca(Math.exp(lim(e.deltaY * (e.deltaMode ? 24 : 1), -240, 240) * (e.ctrlKey ? .008 : .0016)), local(e)); }, { passive: false });
  // el pellizco del trackpad en Safari llega como gesto, no como rueda
  let gesto = 1; for (const c of ["gesturestart", "gesturechange", "gestureend"]) lienzo.addEventListener(c, (e) => { e.preventDefault(); if (dedos.size) return; if (c === "gesturestart") { detiene(); gesto = 1; } else if (e.scale > 0) { acerca(gesto / e.scale, local(e)); gesto = e.scale; } });
  lienzo.addEventListener("dblclick", (e) => acerca(.5, local(e)));
  lienzo.addEventListener("keydown", (e) => { const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; if (e.metaKey || e.ctrlKey || e.altKey || !["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "q", "e", "r", "f", "+", "=", "-"].includes(k)) return; e.preventDefault(); detiene(); teclas.add(k); });
  addEventListener("keyup", (e) => { const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; for (const q of k === "+" || k === "=" ? ["+", "="] : [k]) teclas.delete(q); }); addEventListener("blur", () => teclas.clear());
  const bNoche = $("#noche"); const HORAS = ["De día", "Por la tarde", "Atardecer", "Anochecer", "De noche"], ponNoche = (n) => { nocheA = lim(+n, 0, 1); bNoche.value = nocheA; bNoche.setAttribute("aria-valuetext", HORAS[Math.round(nocheA * 4)]); escena.classList.toggle("de-noche", nocheA > .6); sucio = true; };
  bNoche.addEventListener("input", () => ponNoche(bNoche.value));
  { const bG = $("#gente"), bM = $("#mueve"), bS = $("#sonido"), pon = (b, si) => b.setAttribute("aria-pressed", si), puesto = (b) => b.getAttribute("aria-pressed") === "true"; pon(bM, andan); bS.disabled = true;
    bG.addEventListener("click", () => { const si = !puesto(bG); pon(bG, si); vida?.prende(si); }); bM.addEventListener("click", () => { const si = andan = !puesto(bM); pon(bM, si); vida?.mueve(si); ctx.tren?.mueve(si); });
    bS.addEventListener("click", async () => { if (!vida) return; const si = !puesto(bS); pon(bS, si); try { await vida.suena(si); } catch (e) { console.warn(e.message); pon(bS, false); } }); }
  // en el teléfono los botones caben en un renglón: monumentos y lugares en «Lugares»; las capas en «Capas»; la hora, los nombres y lo demás en «Ver». En pantallas anchas vuelven a su lugar
  { const tel = matchMedia("(max-width: 760px)"), lugares = [...$("#m-lugares .lista").children], titulos = ["Monumentos", "Lugares"].map((t) => { const h = document.createElement("h3"); h.textContent = t; return h; }), van = [["#m-capas", ["#b-cortes", "#b-transporte", "#b-avenidas", "#b-rios"]], ["#m-ver", ['[data-vista="ciudad"]', "#paseo", "#nombres", ".barra .hora"]]].map(([m, l]) => [$(m), l.map((q) => { const e = $(q), hueco = document.createComment(""); e.before(hueco); return [e, hueco]; })]);
    const acomoda = () => { for (const [m, l] of van) for (const [e, hueco] of l) if (tel.matches) m.lastElementChild.append(e); else hueco.after(e); const sitios = $("#m-sitios .lista"); if (tel.matches) { sitios.prepend(titulos[0]); sitios.append(titulos[1], ...lugares); } else { $("#m-lugares .lista").append(...lugares); titulos.forEach((h) => h.remove()); } $("#m-sitios summary").textContent = tel.matches ? "Lugares" : "Monumentos"; if (IDX) topes(); }; tel.addEventListener("change", acomoda); acomoda();
    // el menú se cierra cuando la capa ya cargó; si falla, ahí queda el aviso
    $("#m-capas").addEventListener("click", (e) => { const b = e.target.closest("button"), m = $("#m-capas"); if (!b) return; const ya = () => { if (b.getAttribute("aria-busy") === "true") setTimeout(ya, 120); else if (!b.dataset.mal) { const suyo = document.activeElement === b; m.open = false; if (suyo) m.firstElementChild.focus({ preventScroll: true }); } }; ya(); }); }
  $("#nombres").addEventListener("click", (e) => { conNombres = !conNombres; e.currentTarget.setAttribute("aria-pressed", conNombres); sucio = true; });
  $("#mas").addEventListener("click", () => { detiene(); acerca(.6); }); $("#menos").addEventListener("click", () => { detiene(); acerca(1.6); });
  $("#norte").addEventListener("click", () => { detiene(); cam.r = 0; sucio = true; });
  bPaseo.addEventListener("click", () => { if (paseo >= 0) { detiene(); return; } paseo = 0; bPaseo.setAttribute("aria-pressed", "true"); sigue(); });
  // la vista elegida queda en la dirección, para poder compartirla
  for (const b of botones) b.addEventListener("click", () => { const v = b.dataset.vista, m = menus.find((q) => q.contains(b)); detiene(); if (m) m.firstElementChild.focus({ preventScroll: true }); cierra(); marca(v); cuenta(v === "marcha"); if (v === "marcha") relato.querySelector(".cuerpo").focus({ preventScroll: true }); vuela(v === "marcha" ? alLado(v) : v); history.replaceState(null, "", "#" + v); });
  for (const m of menus) m.addEventListener("toggle", () => { if (m.open) cierra(m); });
  addEventListener("pointerdown", (e) => cierra(menus.find((m) => m.contains(e.target))), true);
  addEventListener("keydown", (e) => { const m = e.key === "Escape" && menus.find((q) => q.open); if (m) { m.open = false; m.firstElementChild.focus(); } });
  // cualquier lugar se puede compartir: #v=x,y,distancia,rumbo,altura,sobre el suelo[,leyenda], en metros y grados. Se escribe al soltar el mapa: no en los vuelos ni con una colonia buscada (ctx.callada)
  const leeVista = () => { const m = /^#v=(-?[\d.]+(?:,-?[\d.]+){5})(?:,([a-z]+))?$/.exec(location.hash), n = m ? m[1].split(",").map(Number) : []; return m && n.every(Number.isFinite) ? { v: [[n[0], n[1]], n[2], n[3], n[4], lim(n[5], 0, 300), 1], capa: m[2] && Object.hasOwn(APARTE, m[2]) ? m[2] : "" } : null; };
  const escribeVista = () => { const g = (a) => Math.round(Math.atan2(Math.sin(a), Math.cos(a)) / gr), f = cam.d < 400 ? 1 : 0; history.replaceState(null, "", "#v=" + [cam.x.toFixed(f), cam.y.toFixed(f), cam.d.toFixed(f), g(cam.r), Math.round(cam.a / gr), +cam.h.toFixed(1), ...(encendida ? [encendida] : [])].join()); };
  let quedo = "", desde = 0; const vigila = (t) => { const k = [cam.x, cam.y, cam.d, cam.r, cam.a].map((v) => v.toFixed(3)).join(); if (vuelo || paseo >= 0 || ctx.juego || location.hash === "#manejar" || ctx.callada || !quedo) { quedo = vuelo ? "" : k; desde = 0; } else if (k !== quedo) { quedo = k; desde = t; } else if (desde && t - desde > 500 && !dedos.size) { desde = 0; escribeVista(); } };
  const enHash = () => { let h = ""; try { h = decodeURIComponent(location.hash.slice(1)); } catch { /* mal escrita: se abre la vista de inicio */ } return Object.hasOwn(VISTAS, h) ? h : ""; };
  addEventListener("hashchange", () => { const h = enHash(), c = location.hash.slice(1), w = leeVista(); if (IDX && w) { window.__guia?.sale(); detiene(); cuenta(false); if (w.capa !== encendida) enciende(w.capa); vuela(w.v); return; } if (IDX && Object.hasOwn(APARTE, c) && c !== encendida) enciende(c); if (IDX && c === "manejar") maneja(); else window.__guia?.sale(); if (IDX && h) { detiene(); marca(h); cuenta(h === "marcha"); vuela(h === "marcha" ? alLado(h) : h); } });
  lienzo.addEventListener("webglcontextlost", (e) => { e.preventDefault(); vida?.suena(false); falla("El dibujo se detuvo. Recarga la página para volver a verlo."); });
  new ResizeObserver(mide).observe(escena); document.addEventListener("visibilitychange", () => { sucio = true; antes = performance.now(); });

  // ---- transporte, ríos, avenidas y cortes: cada uno trae su leyenda y se descarga la primera vez que se pide; se ve uno a la vez ----
  const panel = (id, titulo) => { const p = document.createElement("aside"); p.className = "leyenda"; p.id = "leyenda-" + id; p.setAttribute("aria-label", "Leyenda: " + titulo); p.innerHTML = `<header><h2>${titulo}</h2><button type="button" class="dobla" aria-expanded="true">Ocultar leyenda</button></header><div class="cuerpo" tabindex="0"></div>`;
    p.querySelector(".dobla").addEventListener("click", () => despliega(p, p.classList.contains("doblada"))); $(".barra").before(p); return p; };
  const despliega = (p, si = true) => { p.classList.toggle("doblada", !si); const b = p.querySelector(".dobla"); b.setAttribute("aria-expanded", si); b.textContent = si ? p.dataset.cierra || "Ocultar leyenda" : p.dataset.abre || "Ver leyenda"; topes(); };
  // el destino queda a un lado de la leyenda (en el teléfono, arriba), no detrás
  const alLado = (v) => { const b = destino(v), p = $(".leyenda:not([hidden]):not(.doblada)"); if (!p) return v; const m = pixel * lienzo.width / ancho * b.d / 2, s = Math.sin(b.r), c = Math.cos(b.r), lado = p.offsetWidth < ancho * .6, dx = lado ? -(p.offsetLeft + p.offsetWidth) * m : 0, dy = lado ? 0 : -(alto - p.offsetTop) * m / Math.max(.35, Math.sin(b.a));
    return [[b.x + c * dx + s * dy, b.y - s * dx + c * dy], b.d, b.r / gr, b.a / gr, b.h, 1]; };
  // solidos: quien pone algo de pie se anota con (x0, y0, x1, y1, pon) y llama pon(x, y, medio largo, medio ancho, coseno, seno, alto, qué es): 0 detiene, 1 se tumba, 2 coche parado, 3 poste o tronco (medio largo es su radio)
  // tapizan: quien pinta en el suelo cercano (teje) recibe { x, y, s, tx, e, con }: centro, ancho, metros por texel, escala y losas; rematan, igual pero al final, encima de las rayas
  // faroles: los de una plaza que no salen de sus calles, { x, y, r, p }: centro, radio en metros y la lista de [x, y] de la escena
  // luces: las que trae cada pieza, { c: [[x, y, metros que alcanza, fuerza de 0 a 1], …], f: [[x, y, z, radio del foco, r, g, b], …] }. c alumbra el piso, a la gente y lo que esté cerca; f es el foco que se ve. Quien pone o cambia las suyas llama alumbra(); las dibuja guadalajara-3d-pisos.js
  // mando lleva la cámara (coloca), juego(t, dt) corre en cada cuadro en lugar de los vuelos y las teclas, raya pinta los carriles en el tapete cercano (teje), radio dice hasta dónde hay coches y gente
  const ctx = { arboles: null, copas, bufer, atr, tapa: [], callada: false, mando: null, juego: null, raya: null, radio: 0, solidos: [], tapizan: [], rematan: [], libres: SOBRAN.map((q) => q.flatMap((v, i) => i & 1 ? [] : [[v, q[i + 1]]])), ajeno, rodea, LOTE, GRIS, gl, cam, hitos, rotulos, pantalla, compila, encarga, acaba, LUZ, SOMBRA, FAROL, PARED, VCASA, VCONTORNO, frentes: null, sombrean: [], huecos: [], siembran: [], faroles: [], luces: [], nLuces: 0, charcos: null, alumbra: () => { ctx.nLuces++; for (const N of niveles) N.vl = -1; sucio = true; }, echa: () => { nSombra++; sucio = true; }, usa: (...a) => usa(...a), seVe: (...a) => seVe(...a), encendida: (q) => encendida === q, altura, escena, lienzo, chico, quieto, abre, pide, panel, despliega, detiene, ponNoche, vuela: (v) => { detiene(); vuela(alLado(v)); if (location.hash.startsWith("#v=")) history.replaceState(null, "", encendida ? "#" + encendida : location.pathname); }, sucia: () => { sucio = true; }, losas, repinta: () => { nSuelo++; sucio = true; }, pixel: () => pixel, ocupado: () => [...ocupados], get lugares() { return IDX.lugares; }, get vuelo() { return vuelo; }, get anda() { return andan; }, get noche() { return noche; }, get ancho() { return ancho; }, get alto() { return alto; }, LADO, ANCHO, Q, capas, trae: (...a) => trae(...a) };
  { // El Ahogado: los cinco árboles que las fotos de 2024 muestran entre los tanques, y su predio para que nadie ponga casas ni coches ahí
    const A = [[9812.6, -17833, 8, "laurel", 1.3], [9775, -17746.5, 7, "laurel", 3.2], [9783, -17751, 7, "laurel", 3.2], [9798.9, -17762.5, 6, "laurel", 2.6], [9835, -17892, 6, "laurel", 2.4]];
    ctx.siembran.push((q) => q.siembra("ahogado", A.map(([x, y, h, e, r], i) => [x, y, null, h, e, r, i])));
    // sin ctx.libres: su predio es casi todo campo y al apartarlo se pinta de banqueta gris
  }
  const APARTE = { transporte: ["/guadalajara-3d-transporte.js", "__transporte"], rios: ["/guadalajara-3d-rios.js", "__rios"], avenidas: ["/guadalajara-3d-avenidas.js", "__avenidas"], cortes: ["/guadalajara-3d-cortes.js", "__cortes"] }, puestas = {}, bCapa = (k) => $("#b-" + k); let encendida = "", antesNoche = 0;
  const guion = (src, enOrden) => new Promise((ok, no) => { const s = document.createElement("script"); s.async = !enOrden; s.src = src; s.onload = ok; s.onerror = () => { s.remove(); fetch(src, { cache: "reload" }).catch(() => {}).finally(() => no(new Error(src))); }; document.head.append(s); });
  const trae = (src, enOrden) => traidos[src] ||= guion(src, enOrden).catch((e) => { delete traidos[src]; throw e; }), traidos = {};
  const enciende = async (k) => { const era = encendida; if (era === "transporte" && k !== era) ponNoche(antesNoche); if (k === "transporte" && era !== k) antesNoche = nocheA; encendida = k; if (k) cuenta(false);
    for (const q in APARTE) { const si = q === k; bCapa(q).setAttribute("aria-pressed", si); if (puestas[q]) { puestas[q].panel.hidden = !si; if ((q === era) !== si) puestas[q].prende(si); } } topes(); if (!k || puestas[k] || bCapa(k).hasAttribute("aria-busy")) return;
    const b = bCapa(k); b.setAttribute("aria-busy", "true"); try { const [src, f] = APARTE[k]; if (!window[f]) await trae(src); const q = puestas[k] || await window[f](ctx); if (!puestas[k]) { puestas[k] = q; capas.push(q); } if (encendida !== k) { q.panel.hidden = true; q.prende(false); } else { q.prende(true); pliega(); if (document.activeElement === b) q.panel.querySelector(".cuerpo").focus({ preventScroll: true }); } topes(); }
    catch (e) { console.warn(e.message); $("#leyenda-" + k)?.remove(); if (encendida === k) { encendida = ""; b.setAttribute("aria-pressed", "false"); if (k === "transporte") ponNoche(antesNoche); topes(); } b.textContent = "No cargó. Reintentar"; b.dataset.mal = "1"; return; } finally { b.removeAttribute("aria-busy"); }
    if (b.dataset.mal) { b.textContent = b.dataset.t; delete b.dataset.mal; } };
  new MutationObserver(() => $("#m-capas").classList.toggle("activa", !!$("#m-capas .lista [aria-pressed=true]"))).observe($("#m-capas"), { subtree: true, childList: true, attributeFilter: ["aria-pressed"] });
  for (const k in APARTE) { const b = bCapa(k); b.dataset.t = b.textContent; b.addEventListener("click", () => { const no = encendida === k; enciende(no ? "" : k); if (location.hash.startsWith("#v=")) escribeVista(); else if (!no) history.replaceState(null, "", "#" + k); else if (location.hash === "#" + k) history.replaceState(null, "", location.pathname); }); }

  // lo que llena la calle: guadalajara-3d-NOMBRE.js. Los que agregan algo se anotan solos en window.__figurasMas y window.__vidaMas (guadalajara-3d-vida.js)
  const CALLE = ["gente", "flujo", "carros", "trafico", "frentes", "barrio", "simi", "lotes", "casonas", "personas", "vida", "zapopan", "vestuario", "pisos", "centro", "puestos", "chapultepec", "tejuinos", "cultura", "tonala", "tianguis", "tlaquepaque", "chapalita", "calandrias", "agaves"];

  // ---- el juego: #manejar lo descarga la primera vez y lo abre (juego/juego.js). Espera a que haya calles, coches y gente ----
  let conVida; ctx.calle = new Promise((ok) => { conVida = ok; });
  let juego; const maneja = () => { avisa("Abriendo el juego…"); (juego ||= trae("/juego/juego.js").then(() => window.__juego(ctx))).then((J) => { avisa(""); if (location.hash === "#manejar") J.entra(); }).catch((e) => { console.warn(e.message); juego = null; if (location.hash === "#manejar") history.replaceState(null, "", location.pathname); avisa("No se pudo abrir el juego. Revisa tu conexión y vuelve a intentarlo.", 8); }); };

  // ---- arranque ----
  (async () => {
    IDX = null; const idx = await (await pide("/ciudad/indice.json", { cache: "no-cache" })).json(); V = "?v=" + idx.version; const [rel, tb, tl, tf, tfl] = await Promise.all([abre("/ciudad/relieve.gz" + V), ...["base", "base-l", "fuera", "fuera-l"].map(async (n, i) => subeImagen(await imagen(`/ciudad/${n}.webp${V}`), 0, i % 2 ? 8 : 16, i || chico ? 1 + i % 2 : -1))]);
    Tbase = { c: tb, l: tl }; Tfuera = { c: tf, l: tfl }; let b = new Uint8Array(rel), o = 0;
    const malla = ({ w, h }) => { const n = w * h, z = new Uint16Array(n); for (let j = 0, k = 0; j < h; j++) for (let i = 0; i < w; i++, k++) z[k] = (b[o + k] | b[o + n + k] << 8) + (i ? z[k - 1] : j ? z[k - w] : 0); o += 2 * n; return z; }; // en decímetros
    const sube = (d, w, h) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R16UI, w, h, 0, gl.RED_INTEGER, gl.UNSIGNED_SHORT, d); for (const p of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, p, gl.NEAREST); return t; };
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); Zd = malla(idx.denso); allana(Zd, idx.denso); Tz = sube(Zd, idx.denso.w, idx.denso.h); const F = idx.fuera, Zf = malla(F); Tzf = sube(Zf, F.w, F.h);
    // las lomas de lejos van en trozos de 25 cuadros de 240 m, cada uno con su altura menor y mayor, para dibujar solo los que se ven; los que caen enteros bajo la ciudad no hacen falta
    for (let j = 0; j < 19; j++) for (let i = 0; i < 14; i++) { const x = 636000 - idx.origen[0] + i * 6000, y = 2326000 - idx.origen[1] - j * 6000, X = OX0 - idx.origen[0], Y = OY1 - idx.origen[1]; if (x >= X && x + 6000 <= X + 49000 && y <= Y && y - 6000 >= Y - 48000) continue;
      let a = 1e9, z = 0; for (let r = Math.max(0, j * 50 - 1); r < Math.min(F.h, j * 50 + 52); r++) for (let c = Math.max(0, i * 50 - 1); c < Math.min(F.w, i * 50 + 52); c++) { const q = Zf[r * F.w + c]; if (q < a) a = q; if (q > z) z = q; } lomas.push([x, y - 6000, x + 6000, y, a / 10, z / 10]); }
    densidad = b.slice(o); Tl = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, Tl); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 408, 400, 0, gl.RED, gl.UNSIGNED_BYTE, densidad); b = null; for (const p of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, p, gl.LINEAR);
    idx.lugares["Tratadora El Ahogado"] = [9790, -17850]; // el índice publicado la pone 340 m al suroeste; lugares.py ya está corregido, quitar esto cuando se vuelva a hornear
    IDX = idx; const hay = new Map(idx.losas.map((l) => [l[0] + "-" + l[1], l]));
    for (let j = 0; j < 24; j++) for (let i = 0; i < 25; i++) { const l = hay.get(i + "-" + j), x = OX0 + i * LADO - idx.origen[0], y = OY1 - j * LADO - idx.origen[1], an = i === 24 ? 1000 : LADO; losas.push({ i, j, x, y, ancho: an, z: altura(x + 1000, y - 1000), n: l ? l[2] : 0, fino: l ? l[3] : 0, conC: l ? l[4] : 0, dist: 1e9 }); }
    // los monumentos no detienen el arranque: si fallan, queda la ciudad sin ellos
    insiste(humedales).then(() => { sucio = true; });
    insiste(() => pide("/hitos/hitos.json", { cache: "no-cache" }).then((r) => r.json())).then(async (h) => { VH = "?v=" + h.version; const lj = await insiste(() => abre("/hitos/lejos.gz" + VH));
      for (const [k, H] of Object.entries(h.hitos)) hitos.push(Object.assign(H, { cortes: chico && H.cortesm || H.cortes, z: altura(H.x, H.y) + (H.s || 0), k: new Float32Array(240), dist: 1e9, baja: (c) => c === "pg" ? abre(`/hitos/${k}${chico && H.cortes ? "-m" : ""}.gz${VH}`).then((b) => { H.g = leeHito(H, b); nSombra++; }) : foto(H, c[1], `${k}-${c[1]}`) }));
      for (const H of hitos) H.tramas.forEach((r, i) => { const [l, a, j, tipo, ...q] = r, o = i * 20, m = q.slice(9); H.k.set([l, a, j, tipo, q[0], q[1], q[2], m.length ? m[0] : 0, q[3], q[4], q[5], 0, q[6], q[7], q[8], 0, ...(m.length ? m.slice(1) : [1, 1, 1]), 0], o); });
      for (const [k, S] of Object.entries(h.parches)) if (!CALLES_VIEJAS.includes(k)) parches.push(Object.assign(S, { parte: /_(no|ne|so|se)$/.test(k) ? .25 : 1, z: altura(S.x, S.y), r: Math.hypot(S.l, S.w) / 2, dist: 1e9, baja: (c) => foto(S, c[1], `${k}-${c[1] === "d" ? "s" : "z"}`).then(() => { S.nace = S.nace || performance.now(); }) }, parche(S, k === "miravalle" ? PLANTAS[0] : /^ahogado_/.test(k) ? PLANTAS[1] : null)));
      leeLejos(lj); for (const [k, H] of Object.entries(h.hitos)) { const [t, x, y, cerca = 0] = NOMBRE_HITO[k] || []; if (!t) continue; if (k === "miravalle_obra") { etiquetas.push(rotula(t, "planta", H.x, H.y, H.z + 8, 5000)); continue; } const e = rotula(t, "hito", H.x + x, H.y + y, H.z + H.alto + 2, 7000); etiquetas.push(Object.assign(e, { hito: H, cerca, h: e.el.offsetHeight + 11 })); } sucio = true; }).catch((e) => console.warn(e.message));
    etiquetas = NOMBRES.map(([k, t, c, lejos]) => { const [x, y] = idx.lugares[k]; return rotula(chico ? t.replace("Potabilizadora", "Planta") : t, c, x, y, altura(x, y) + (c === "sitio" ? 60 : 8), lejos); });
    gl.enable(gl.DEPTH_TEST); const h = enHash(), w = leeVista(); marca(h); cuenta(h === "marcha"); Object.assign(cam, destino(w ? w.v : h === "marcha" ? alLado(h) : h || "inicio"));
    mide(); if (gl.isContextLost()) return; aviso.hidden = true; escena.classList.remove("sin-mapa"); escena.classList.add("lista"); requestAnimationFrame(cuadro);
    ctx.insiste = insiste; ctx.construido = (t) => { if (t) Tl = t; return densidad; }; insiste(() => trae("/guadalajara-3d-lejos.js")).then(() => window.__lejos(ctx)).catch((e) => console.warn(e.message)); insiste(() => trae("/guadalajara-3d-fachadas.js")).then(() => window.__fachadas(ctx)).catch((e) => console.warn(e.message)); const desnivel = insiste(() => trae("/guadalajara-3d-niveles.js").then(() => window.__niveles(ctx))).then((q) => { ctx.niveles = q; ctx.sombrean.push(q.sombra); ctx.huecos.push(q); capas.unshift(q); sucio = true; return q.recorte; }).catch((e) => console.warn(e.message)); ctx.desnivel = Promise.race([desnivel, new Promise((r) => setTimeout(r, 5000))]); ctx.viaducto = insiste(() => trae("/guadalajara-3d-tren.js").then(() => window.__tren(ctx))); ctx.viaducto.then((q) => { ctx.tren = q; ctx.sombrean.push(q.sombra); q.mueve($("#mueve").getAttribute("aria-pressed") === "true"); capas.unshift(q); ctx.echa(); });
      // los Arcos del Milenio se piden al acercarse a seis kilómetros
      const milenio = { pinta: () => false, avanza: () => { if (!milenio.va && Math.hypot(cam.x + 3632, cam.y + 1222) < 6000) { milenio.va = true; insiste(() => trae("/guadalajara-3d-milenio.js").then(() => window.__milenio(ctx))).then((q) => { capas[capas.indexOf(milenio)] = q; ctx.sombrean.push(q.sombra); ctx.echa(); }).catch((e) => console.warn(e.message)); } return false; } }; capas.push(milenio);
      { const e = rotula("Arcos del Milenio", "hito", -3632, -1218, altura(-3632, -1218) + 42, 7000); etiquetas.push(Object.assign(e, { hito: e, h: e.el.offsetHeight + 11 })); }
    // los árboles de cerca esperan a que la primera imagen esté completa, seis segundos a lo más: mientras, están las bolas de lejos
    const primera = new Promise((r) => { const t0 = performance.now(), v = setInterval(() => { if ((faltan || !vida) && performance.now() - t0 < 6000) return; clearInterval(v); r(); }, 100); });
    primera.then(() => insiste(() => trae("/guadalajara-3d-arboles.js"))).then(() => window.__arboles(ctx)).then((q) => { ctx.arboles = q; const planta = (f) => { try { f(q); } catch (e) { console.error(e); } }; ctx.siembran.forEach(planta); ctx.siembran = { push: planta }; ctx.echa(); }).catch((e) => console.warn(e.message));
    const sinCalle = (n) => { if (n === 3) avisa("No han cargado los coches ni la gente. Revisa tu conexión.", 12); };
    insiste(() => trae("/guadalajara-3d-avenidas.js").then(() => window.__letreros(ctx)), sinCalle).then((f) => { letreros = f; sucio = true; return insiste(() => Promise.all([ctx.desnivel, ...CALLE.map((n) => trae(`/guadalajara-3d-${n}.js`, true))]).then(() => window.__vida(ctx)), sinCalle); }).then((q) => { vida = ctx.vida = q; conVida(q); q.prende($("#gente").getAttribute("aria-pressed") === "true"); q.mueve($("#mueve").getAttribute("aria-pressed") === "true"); capas.unshift(q); $("#sonido").disabled = false; sucio = true; }); const cual = location.hash.slice(1); if (Object.hasOwn(APARTE, cual)) { Object.assign(cam, destino(cual === "rios" ? "ciudad" : cual === "cortes" ? (alto > ancho && ancho <= 760 ? [[1800, -9500], 44000, 0, 62] : [[-600, -3300], 33000, 0, 62]) : "centro")); enciende(cual); } else { const w = leeVista(); if (w?.capa) enciende(w.capa); } if (cual === "manejar") { Object.assign(cam, destino([[-2064.5, 300], 60, 8, 17])); maneja(); }
    // para revisar la página: scripts y capturas
    window.__ciudad = { ctx, cam, puestas, enciende, hitos, parches, altura, vuela, ponNoche, pinta: () => { sucio = true; }, dibuja: (t) => pinta(t), estado: () => ({ vida: vida && vida.datos(), tren: ctx.tren && ctx.tren.datos(), niveles: ctx.niveles && ctx.niveles.datos(), faltan, vivos, losas: losas.filter((L) => L.g).length, suelos: losas.filter((L) => L.t).length, trazos: losas.filter((L) => L.c).length, crece, lento, DPR, error: gl.getError(), cam: { ...cam } }) };
  })().catch((e) => { console.error(e); falla("No se pudo cargar la ciudad. Revisa tu conexión y recarga la página."); });
})();
