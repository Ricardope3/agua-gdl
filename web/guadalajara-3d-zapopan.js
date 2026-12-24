// El centro de Zapopan en /guadalajara-3d: el Andador 20 de Noviembre con el Cielo Tejido, como estuvo en junio y julio de 2026.
// Las medidas, los colores y los dibujos del tejido salen de fotos y videos de esas semanas (experiments/ciudad-3d/README.md); lo que no se ve en ellos está dibujado, y la página lo dice.
(window.__vidaMas ||= []).push((V) => {
  "use strict";
  const { C } = V, { gl, altura } = C, TAU = Math.PI * 2;
  const lim = (x, a, b) => Math.min(b, Math.max(a, x)), sua = (a, b, x) => { x = lim((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, mod = (x, n) => ((x % n) + n) % n;
  // el eje del andador: k, metros al poniente desde su entrada; q, metros al norte del eje
  const EX = -4157.3, EY = 5551.5, UX = -.9866, UY = .1630, xy = (k, q) => [EX + UX * k + UY * q, EY + UY * k - UX * q], kq = (x, y) => [(x - EX) * UX + (y - EY) * UY, (x - EX) * UY - (y - EY) * UX];

  // ---- el tejido: hexágonos de 75 cm en hileras que cruzan la calle, con una punta hacia cada lado de la calle ----
  const P = .75, R = P * Math.sqrt(3) / 2, K0 = 13.3, HILERAS = 339, K1 = K0 + (HILERAS - 1) * R, ANCHO = 4.5, ALTO = 3.5;
  // los ocho troncos, de los Arcos a la plaza: España, Corea, Uruguay, Congo, República Checa, Colombia, el árbol de Zapopan y México
  const TRONCOS = [20, 55.4, 78.8, 102.1, 129.4, 156.8, 185.2, 213.6], CALLES = [45.2, 141.1];
  // cuánto queda el tejido sobre el piso: alto en las orillas, colgado en medio, tenso en las dos puntas y embudo en cada tronco
  const alto = (k, q) => { let l = 99; for (const t of TRONCOS) l = Math.min(l, Math.abs(k - t)); const f = sua(5, 0, Math.min(k - K0, K1 - k)), u = Math.min(1.15, Math.abs(q) / 4.25) ** 1.8, z = (4.05 + .72 * u) * (1 - f) + (4.35 + .16 * u) * f; return z - (z - ALTO) * Math.exp(-Math.max(Math.hypot(l, q) - .5, 0) / 1.9); };
  const ALTO_GLSL = `uniform float uK[8]; float alto(vec2 g) { float l = 99.; for (int i = 0; i < 8; i++) l = min(l, abs(g.x - uK[i])); float f = sube(5., 0., min(g.x - ${K0}, ${K1.toFixed(2)} - g.x)), u = pow(min(1.15, abs(g.y) / 4.25), 1.8), z = mix(4.05 + .72 * u, 4.35 + .16 * u, f); return z - (z - ${ALTO}) * exp(-max(length(vec2(l, g.y)) - .5, 0.) / 1.9); }`;
  const base = (k) => altura(...xy(k, 0));

  const PAL = { r: [.80, .11, .15], y: [.98, .76, .10], b: [.10, .31, .72], w: [.97, .96, .93], g: [.04, .50, .27], l: [.42, .74, .40], v: [.10, .62, .34], k: [.14, .14, .17], c: [.32, .66, .88], p: [.94, .43, .62], m: [.50, .28, .64], t: [.14, .66, .66], n: [.60, .07, .17] };
  const tri = (x, p) => Math.abs(mod(x, p) - p / 2), aro = (x, d) => Math.hypot(x * P, d * R);
  // qué color lleva cada panel. d, hileras desde el tronco; x, paneles desde el eje; c, columna; r, hilera
  const CIELO = [
    (d, x, c, r) => r < 1 ? c === 2 ? "r" : "y" : mod(Math.abs(x - 1.5) - Math.abs(d) / 2, 4) < 2 ? "y" : "r",
    (d, x, c, r) => { const h = aro(x, d + 11); return h < 1.75 ? x * .9 + (d + 11) * .4 > 0 ? "r" : "b" : h < 2.7 ? "w" : Math.abs(x) > 4.6 ? mod(r, 8) < 4 ? "r" : "b" : mod(d / 2 + tri(x, 6), 3) < 1 ? "k" : "w"; },
    (d, x) => aro(x, d - 10) < 1.1 ? "y" : mod(d / 2 + tri(x, 6), 4) < 1.5 ? "b" : "w",
    (d, x) => { const h = Math.abs(x) + Math.abs(Math.abs(d) - 10) / 2, f = mod(d / 2 + tri(x, 12), 8); return h < 1.1 ? "r" : h < 2.1 ? "w" : f < 1 ? "y" : f < 2 ? "r" : f < 3 ? "y" : "c"; },
    (d, x) => { const f = mod(d / 2 + Math.abs(x), 6); return f < 2 ? "r" : f < 4 ? "w" : "b"; },
    (d, x, c) => { const z = Math.abs(mod(d + 8, 16) - 8) / 2, s = c - z, t = c + z; return s <= 5 ? "yybryrbyyr"[lim(Math.round(s) + 4, 0, 9)] : "bryrbyrb"[lim(Math.round(t) - 6, 0, 7)]; },
    (d, x) => "pwmtwl"[Math.floor(mod(d / 2 + tri(x, 12), 6))],
    (d, x, c) => { const z = Math.abs(mod(d + 12, 24) - 12) / 2, s = c - z, t = c + z; return Math.abs(c - 6) + z <= 1 ? "r" : c < 6 || s < 0 ? "ggwrggwrwggg"[lim(Math.round(s) + 6, 0, 11)] : "ggwggrwg"[lim(Math.round(t) - 6, 0, 7)]; }];
  // en el tronco: r, hilera de arriba abajo; x, columna de doce
  const tira = (l) => (b) => { for (const [h, q] of l) if (b < h) return q; return l[l.length - 1][1]; };
  const T0 = (b, x) => { const s = Math.cos(TAU * x / 12) * 1.2; return b < 2.6 ? "r" : b < 7 ? "y" : b < 11 - s ? "r" : b < 14.2 ? "y" : "r"; }, T1 = tira([[9, "w"], [11, "b"], [12, "w"], [14, "r"], [99, "b"]]), T2 = tira([[7, "w"], [10, "b"], [12, "w"], [14.6, "b"], [99, "w"]]);
  const FUSTE = [(r, x) => T0(r + tri(x, 2) * .8, x), (r, x) => T1(r + tri(x, 6) * .7), (r, x) => T2(r + tri(x, 4) * .9), (r, x) => "ccyryc"[Math.floor(mod(r + tri(x, 6), 6))], (r, x) => "rwb"[Math.floor(mod(r / 2 + tri(x, 6), 3))], () => "o", (r, x) => "pmtlc"[Math.floor(mod(r / 2 + tri(x, 6), 5))],
    (r, x, c) => { const h = Math.hypot(mod(x - 3 + 6, 12) - 6, (r - 8) * .87); return h < 1.3 ? "w" : "gvglgvvgl"[Math.floor(V.azar(r * 31 + c * 7 + 5) * 9)]; }];
  const FT = HILERAS + 1 + (HILERAS & 1), FILAS = FT + 16 * 9; // las hileras de cada tronco van después de las del cielo, desde una par; las últimas, para las bases forradas
  const colores = () => { const d = new Uint8Array(12 * FILAS * 4), pon = (r, c, q, junto) => { const o = 4 * (12 * r + c), k = PAL[q === "o" ? "y" : q]; for (let i = 0; i < 3; i++) d[o + i] = k[i] * 255; d[o + 3] = q === "o" ? 128 : junto ? 200 : 255; };
    for (let r = 0; r < HILERAS; r++) { const k = K0 + r * R; let t = 0; while (t < 7 && k > (TRONCOS[t] + TRONCOS[t + 1]) / 2) t++; const de = Math.round((TRONCOS[t] - K0) / R); for (let c = 0; c < 12 - (r & 1); c++) { const x = c + (r & 1) / 2 - 5.5, j = aro(x, r - de) < 1.05; pon(r, c, j ? FUSTE[t](0, x, c) : CIELO[t](r - de, x, x + 5.5, r), j); } }
    for (let t = 0; t < 9; t++) for (let r = 0; r < 16; r++) for (let c = 0; c < 12; c++) pon(FT + 16 * t + r, c, t < 8 ? FUSTE[t](r, c + (r & 1) / 2, c) : V.azar(r * 17 + c * 3) > .5 ? "w" : "k"); return d; };

  // panel de g: cr, su columna y su hilera; regresa (orilla, hilo): qué tanto está dentro del panel y qué tanto es hilo y no agujero. px, metros por pixel
  const PANEL = `vec2 panel(vec2 g, float px, out vec2 cr, out float ro) { const float P = ${P}, R = ${R.toFixed(5)}, A = ${P / 2}; float f = floor(g.x / R); vec2 m = vec2(9.);
      for (int i = 0; i < 2; i++) { float r = f + float(i), s = mod(r, 2.) * .5, c = floor(g.y / P - s); vec2 d = vec2(g.x - r * R, g.y - (c + .5 + s) * P); if (dot(d, d) < dot(m, m)) { m = d; cr = vec2(c, r); } }
      vec2 a = abs(m); float n = a.x * .8660 + a.y * .5, d = max(a.y, n), t = a.y > n ? a.x : abs(.8660 * a.y - .5 * a.x), S = min(t / max(d * .57735, 1e-4), 1.), an = A - .058 * (1. - S * S);
      ro = d / an; float orilla = clamp((an - d) / px + .5, 0., 1.), hilo = .88; if (px > .045) return vec2(orilla, hilo);
      // hacia fuera del aro, la red: hileras de agujeros y una costilla a cada punta
      float q = (ro - .53) * 17.; if (q > 0.) { if (px < .013) { float i = floor(q), u = t / .0255 + .5 * mod(i, 2.); hilo = mix(1. - step(S, .94) * clamp((min((.5 - abs(fract(u) - .5)) * .0255, (.5 - abs(fract(q) - .5)) * .022) - .0050) / px + .5, 0., 1.), .76, smoothstep(.006, .013, px)); } else hilo = .76; hilo = mix(hilo, .88, smoothstep(.013, .045, px)); }
      // hacia dentro, la flor: tres vueltas de doce agujeros
      else if (ro < .47) { float l = length(m), z = mod(atan(m.y, m.x) + .2618, .5236) - .2618, w = .2618 - abs(z); vec2 e = vec2(l * cos(z), l * sin(z)), h = vec2(l * cos(w), l * sin(w));
        float o = min(min((length(vec2((e.x - .148) / .025, e.y / .020)) - 1.) * .020, (length(vec2((h.x - .102) / .015, h.y / .0125)) - 1.) * .0125), min(length(e - vec2(.058, 0.)) - .0072, l - .010)); hilo = mix(clamp(o / px + .5, 0., 1.), .88, smoothstep(.02, .045, px)); } else hilo = mix(1., .88, smoothstep(.02, .045, px));
      return vec2(orilla, hilo); }`;

  // ---- piso ----
  // las orillas del andador y de la plazoleta de la fuente (OpenStreetMap), hasta el paño de las fachadas
  const PISO = [[-4389.5, 5580], [-4199.6, 5548.1], [-4199.3, 5544.6], [-4196.9, 5546.4], [-4182.8, 5544], [-4180.2, 5543.7], [-4173.7, 5542.9], [-4174.2, 5540.3], [-4165.4, 5539.7], [-4155.3, 5533.8], [-4134, 5509.3], [-4125.5, 5499.3], [-4127, 5492.6], [-4124, 5483], [-4110.5, 5485], [-4104.5, 5496.1], [-4090.1, 5543.5], [-4094.5, 5543.8], [-4096.5, 5556], [-4102.7, 5556], [-4189.7, 5566.9], [-4197, 5565.4], [-4205.3, 5569.9], [-4233.3, 5574.2], [-4289, 5581], [-4386.5, 5597.4]].map((p) => kq(...p));
  // se parte en franjas a lo largo de k y cada franja en cuadros, para que siga al terreno
  const teja = () => { const v = [], cortes = [...new Set([...PISO.map((p) => p[0]), ...Array.from({ length: 160 }, (_, i) => -80 + i * 2.5)])].sort((a, b) => a - b), n = PISO.length;
    for (let i = 0; i + 1 < cortes.length; i++) { const a = cortes[i], b = cortes[i + 1]; if (b - a < 1e-3) continue; const m = (a + b) / 2, cruza = []; for (let j = 0; j < n; j++) { const [p, q] = [PISO[j], PISO[(j + 1) % n]]; if ((p[0] > m) !== (q[0] > m)) { const en = (k) => p[1] + (q[1] - p[1]) * (k - p[0]) / (q[0] - p[0]); cruza.push([en(m), en(a), en(b)]); } } cruza.sort((p, q) => p[0] - q[0]);
      for (let j = 0; j + 1 < cruza.length; j += 2) { const [, a0, b0] = cruza[j], [, a1, b1] = cruza[j + 1], w = Math.max(1, Math.ceil((cruza[j + 1][0] - cruza[j][0]) / 2.5)), pt = (k, q) => { const [x, y] = xy(k, q); return [x, y, altura(x, y) + .04]; }; for (let s = 0; s < w; s++) { const f = (l, h, t) => l + (h - l) * t / w, A = pt(a - .01, f(a0, a1, s)), B = pt(b + .01, f(b0, b1, s)), D = pt(b + .01, f(b0, b1, s + 1)), F = pt(a - .01, f(a0, a1, s + 1)); v.push(...A, ...B, ...D, ...A, ...D, ...F); } } } return new Float32Array(v); };
  const PI = C.compila(`layout(location=0) in vec3 p; uniform mat4 uVP; uniform vec3 uCam; out vec3 vR; void main() { vR = p - uCam; gl_Position = uVP * vec4(p, 1.); }`, `${C.LUZ} ${C.SOMBRA} ${C.FAROL} ${ALTO_GLSL} ${PANEL} in vec3 vR; out vec4 sale;
    const vec2 E = vec2(${EX}, ${EY}), U = vec2(${UX}, ${UY}), N = vec2(${UY}, ${-UX});
    float raya(float x, float w, float px) { return clamp((w - abs(x)) / px + .5, 0., 1.); }
    void main() { vec3 p = vR + uCam; vec2 r = p.xy - E, g = vec2(dot(r, U), dot(r, N)); float px = max(max(length(dFdx(vR.xy)), length(dFdy(vR.xy))), 1e-3);
      // losas de 60 por 30, cuatrapeadas, en cuatro grises
      vec2 L = vec2(g.x / .6, g.y / .3); L.x += .5 * mod(floor(L.y), 2.); vec2 b = floor(L); float z = azar(b + 11.); vec3 a = mix(z < .08 ? vec3(.715, .70, .685) : z < .36 ? vec3(.765, .75, .73) : z < .74 ? vec3(.785, .77, .748) : vec3(.808, .793, .768), vec3(.780, .765, .742), sube(.12, .6, px));
      vec2 j = .5 - abs(fract(L) - .5); a *= 1. - .15 * max(clamp((.006 - j.x * .6) / px + .5, 0., 1.), clamp((.006 - j.y * .3) / px + .5, 0., 1.)) * sube(.06, .012, px);
      // las dos calles que lo cruzan: concreto liso entre dos cintas claras
      for (int i = 0; i < 2; i++) { float d = abs(g.x - (i == 0 ? ${CALLES[0]} : ${CALLES[1]}) - (i == 0 ? -.010 : .014) * g.y); a = mix(a, vec3(.60, .585, .565), clamp((3.6 - d) / px + .5, 0., 1.)); a = mix(a, vec3(.86, .82, .76), raya(d - 3.85, .25, px)); }
      // el sol pasa por el tejido: del piso se sube hasta él y se ve qué hay ahí (el sol, más parado que el de la ciudad, para que el encaje quede debajo)
      vec3 n = vec3(0., 0., 1.); float luz = 1., deja = 0.; vec2 s = vec2(dot(SOL.xy, U), dot(SOL.xy, N)) / SOL.z * .24, t = g + s * 4.1; t = g + s * alto(t);
      if (t.x > ${(K0 - R).toFixed(3)} && t.x < ${(K1 + R).toFixed(3)} && abs(t.y) < ${ANCHO}) { vec2 cr; float ro; vec2 h = panel(vec2(t.x - ${K0}, t.y + ${ANCHO}), max(px, .022), cr, ro); if (cr.y >= 0. && cr.y < ${HILERAS}. && cr.x >= 0. && cr.x < 12. - mod(cr.y, 2.)) { luz = 1. - h.x * h.y; deja = smoothstep(0., -1.6, g.y); } }
      luz *= mix(solea(p, n, 1.), 1., deja); float pie = 9.; for (int i = 0; i < 8; i++) pie = min(pie, length(g - vec2(uK[i], 0.))); a *= mix(.70, 1., smoothstep(.75, 1.5, pie));
      vec3 s1 = noche(papel(a, SOL.z, luz, 1.)); if (uN > 0.) s1 += uN * KF * a * (farol(p.xy, .06) * 1.1 + .16 * exp(-pow(abs(g.y) / 9., 4.))); sale = vec4(bruma(s1, p), 1.); }`);

  // ---- tejido, troncos, banderas, postes ----
  // vértice: lugar, lugar en el tejido y qué es (0 cielo, 1 forro de hexágonos, 2 color liso) y color
  const VT = `layout(location=0) in vec3 p; layout(location=1) in vec3 g; layout(location=2) in vec4 c; uniform mat4 uVP; uniform vec3 uCam; out vec3 vR, vG; out vec3 vC; void main() { vR = p - uCam; vG = g; vC = c.rgb; gl_Position = uVP * vec4(p, 1.); }`;
  const PT = C.compila(VT, `${C.LUZ} ${C.SOMBRA} ${C.FAROL} ${PANEL} uniform highp sampler2D uT; in vec3 vR, vG, vC; out vec4 sale;
    void main() { vec3 n = cross(dFdx(vR), dFdy(vR)), p = vR + uCam; if (dot(n, vR) > 0.) n = -n; n = normalize(n + vec3(0., 0., 1e-9)); float px = max(length(fwidth(vG.xy)) * .7, 1e-4), nl = max(dot(n, SOL), 0.), al = 1.; vec3 a = vC;
      if (vG.z < 1.5) { vec2 cr; float ro; vec2 h = panel(vG.xy, px, cr, ro); if (vG.z > .5) cr.x = mod(cr.x, 12.); vec4 q = cr.x < 0. || cr.x > 11. || cr.y < 0. ? vec4(0.) : texelFetch(uT, ivec2(cr), 0); a = q.rgb;
        if (q.a > .3 && q.a < .7) a = ro > .82 ? vec3(.20, .17, .16) : ro > .62 ? vec3(.98, .76, .10) : ro > .46 ? vec3(.10, .31, .72) : ro > .26 ? vec3(.98, .76, .10) : vec3(.80, .11, .15);
        if (vG.z > .5) { a *= mix(.72, 1., h.x) * mix(.86, 1., h.y); float g = vG.y * ${(TAU / 12 / P).toFixed(5)}; n = normalize(vec3(cos(g), sin(g), n.z * .8)); nl = max(dot(n, SOL), 0.); }
        else { if (q.a < .1) discard; if (q.a < .9) h.y = max(h.y, .94); al = h.x * h.y; if (al < .01) discard; if (vR.z < 0.) al = mix(al, h.x, .55);
          float w = solea(p + SOL * .6, vec3(0., 0., 1.), 1.); vec3 s = a * mix(vec3(.70, .64, .69), vec3(1.06, 1.01, .94), w) * (.90 + .10 * h.y); s = noche(s); s += uN * a * vec3(1., .74, .46) * .52; sale = vec4(bruma(s, p), al); return; } }
      else { a *= 1. - .05 * step(.5, fract(vG.y / .05)) * sube(.03, .012, px); if (vG.z > 2.5) { n = normalize(vec3(cos(vG.x), sin(vG.x), n.z * .8)); nl = max(dot(n, SOL), 0.); } }
      float w = nl > 0. ? solea(p, n, 1.) : 0.; vec3 s = noche(papel(a, nl, w, .94 + .06 * n.z)); s += uN * a * vec3(1., .72, .42) * (.34 + .16 * n.z); sale = vec4(bruma(s, p), 1.); }`);
  const PM = C.compila(`layout(location=0) in vec3 p; uniform mat4 uVP; void main() { gl_Position = uVP * vec4(p, 1.); }`, `void main() {}`);

  const PASO = 28, malla = () => { const v = []; return { v, get n() { return v.length / 7; }, pon(p, g, k) { v.push(p[0], p[1], p[2], g[0], g[1], g[2], k ? (lim(k[0] * 255, 0, 255) | 0) | (lim(k[1] * 255, 0, 255) | 0) << 8 | (lim(k[2] * 255, 0, 255) | 0) << 16 : 0); }, tri(a, b, c, k, g) { for (const p of [a, b, c]) this.pon(p, [g ? p[3] : 0, p[2], g ? 3 : 2], k); }, cuad(a, b, c, d, k) { this.tri(a, b, c, k); this.tri(a, c, d, k); },
    empaca() { const f = new Float32Array(v), u = new Uint32Array(f.buffer); for (let i = 6; i < v.length; i += 7) u[i] = v[i]; return f; } }; };
  // radio del tronco a la altura z (0 a 1, de abajo arriba): falda abierta, cintura y boca, con pliegues que se cierran al subir
  const radio = (t, a) => .415 + .07 * (1 - t) + .37 * Math.max(0, 1 - t / .55) ** 1.9 + .07 * Math.max(0, (t - .55) / .45) ** 1.5 + .13 * Math.max(0, (t - .90) / .10) ** 1.6 + .035 * Math.max(0, 1 - t / .5) * Math.sin(a * 9) + .015 * Math.sin(a * 2 + 1);
  const fuste = (m, t) => { const [x, y] = xy(TRONCOS[t], 0), z = altura(x, y), n = 24, H = ALTO - .02, fila = (i) => i / 15; const en = (h, a) => { const r = radio(h, a); return [x + r * Math.cos(a), y + r * Math.sin(a), z - .03 + h * H]; };
    for (let i = 0; i < 15; i++) for (let j = 0; j < n; j++) { const h = [1 - fila(i), 1 - fila(i + 1)], a = [TAU * j / n, TAU * (j + 1) / n], q = [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]; for (const [u, w] of q) m.pon(en(h[u], a[w]), [(FT + 16 * t + i + u) * R, (j + w) / n * 12 * P, 1]); }
    return { x, y, z, en }; };
  // pega un dibujo plano (s a lo ancho, t a lo alto, de 0 a 1) sobre el tronco: a0, hacia dónde mira; an, cuánto abarca; h0 y h1, de dónde a dónde; cae, cuánto baja de un lado al otro
  const pega = (m, T, a0, an, h0, h1, cae, figs) => figs.forEach(([k, ...ps], capa) => { for (const p of ps) for (let i = 0; i < 9; i++) { let q = p; for (const [lado, c] of [[1, i / 9], [-1, (i + 1) / 9]]) { const s = []; q.forEach((A, e) => { const B = q[(e + 1) % q.length], da = (A[0] - c) * lado, db = (B[0] - c) * lado; if (da >= 0) s.push(A); if (da * db < 0) { const f = da / (da - db); s.push([A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f]); } }); q = s; }
    const pt = ([s, t]) => { const a = a0 + (s - .5) * an, h = h0 + (h1 - h0) * t - cae * (s - .5), b = T.en(h, a); return [b[0] + Math.cos(a) * (.02 + capa * .006), b[1] + Math.sin(a) * (.02 + capa * .006), b[2], a]; }; for (let e = 1; e + 1 < q.length; e++) m.tri(pt(q[0]), pt(q[e]), pt(q[e + 1]), k, 1); } });
  const rec = (a, b, c, d) => [[a, b], [c, b], [c, d], [a, d]], disco = (x, y, rx, ry, n = 12, a = 0, b = TAU) => Array.from({ length: n + (b - a < 6 ? 1 : 0) }, (_, i) => [x + rx * Math.cos(a + (b - a) * i / n), y + ry * Math.sin(a + (b - a) * i / n)]);
  const { r, y, b, w, g, k: neg, c: cel, v: ver } = PAL, CAFE = [.52, .36, .20], ORO = [.90, .66, .20];
  // banderas de lado a lado del tronco; los escudos, apenas en manchas
  const BANDERA = [[[r, rec(0, 0, 1, 1)], [y, rec(0, .25, 1, .75)], [r, disco(.24, .52, .055, .15, 8)], [ORO, rec(.215, .66, .265, .74)]],
    [[w, rec(0, 0, 1, 1)], [r, disco(.5, .5, .17, .27, 8, 0, Math.PI)], [b, disco(.5, .5, .17, .27, 8, Math.PI, TAU)], [r, disco(.415, .5, .085, .135, 10)], [b, disco(.585, .5, .085, .135, 10)], [neg, ...[[.2, .76], [.8, .76], [.2, .24], [.8, .24]].flatMap(([p, q]) => [-.07, 0, .07].map((d) => { const s = (p - .5) * (q - .5) > 0 ? 1 : -1; return [[p - .06 + s * d * .6, q - .05 * s + d], [p + .06 + s * d * .6, q + .05 * s + d], [p + .06 + s * d * .6, q + .05 * s + d + .035], [p - .06 + s * d * .6, q - .05 * s + d + .035]]; }))]],
    [[w, rec(0, 0, 1, 1)], [b, rec(0, .11, 1, .22), rec(0, .33, 1, .44), rec(.38, .56, 1, .67), rec(.38, .78, 1, .89)], [ORO, disco(.18, .74, .095, .15, 16)], [y, disco(.18, .74, .055, .09, 12)]],
    [[cel, rec(0, 0, 1, 1)], [y, [[0, 0], [.16, 0], [1, .84], [1, 1], [.84, 1], [0, .16]]], [r, [[0, 0], [.09, 0], [1, .91], [1, 1], [.91, 1], [0, .09]]], [y, disco(.17, .77, .07, .12, 5, Math.PI / 2, Math.PI / 2 + TAU)]],
    [[w, rec(0, .5, 1, 1)], [r, rec(0, 0, 1, .5)], [b, [[0, 0], [.48, .5], [0, 1]]]],
    [[y, rec(0, .5, 1, 1)], [b, rec(0, .25, 1, .5)], [r, rec(0, 0, 1, .25)]], null,
    [[w, rec(0, 0, 1, 1)], [g, rec(0, 0, .333, 1)], [r, rec(.667, 0, 1, 1)], [ver, disco(.5, .43, .115, .2, 12)], [w, disco(.5, .5, .085, .16, 12)], [CAFE, disco(.505, .52, .07, .15, 9)], [ORO, disco(.47, .44, .035, .05, 6)]]];
  // tubo por una lista de puntos, con un color por tramo
  const tubo = (m, pts, rs, n, ks) => { const an = pts.map((p, i) => { const a = pts[Math.max(0, i - 1)], c = pts[Math.min(pts.length - 1, i + 1)], d = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], l = Math.hypot(...d) || 1, f = d.map((q) => q / l), e = Math.abs(f[2]) > .9 ? [1, 0, 0] : [0, 0, 1], u = [f[1] * e[2] - f[2] * e[1], f[2] * e[0] - f[0] * e[2], f[0] * e[1] - f[1] * e[0]], lu = Math.hypot(...u), s = u.map((q) => q / lu), t = [f[1] * s[2] - f[2] * s[1], f[2] * s[0] - f[0] * s[2], f[0] * s[1] - f[1] * s[0]], ra = Array.isArray(rs) ? rs[i] : rs; return Array.from({ length: n }, (_, j) => { const co = Math.cos(TAU * j / n) * ra, si = Math.sin(TAU * j / n) * ra; return [0, 1, 2].map((q) => p[q] + s[q] * co + t[q] * si); }); }); for (let i = 0; i + 1 < pts.length; i++) for (let j = 0; j < n; j++) m.cuad(an[i][j], an[i][(j + 1) % n], an[i + 1][(j + 1) % n], an[i + 1][j], Array.isArray(ks[0]) ? ks[i % ks.length] : ks); };
  // flores tejidas en la falda de los troncos: pétalos y corazón
  const flores = (m, T, filas, cuantas, tam, petalo, corazon, np = 6) => { for (let f = 0; f < filas; f++) for (let i = 0; i < cuantas; i++) { const a = TAU * (i + (f & 1) * .5) / cuantas, h = .035 + f * .052, e = tam * (.85 + .3 * V.azar(f * 91 + i * 7)), P0 = T.en(h, a), fu = [Math.cos(a), Math.sin(a), .28], la = [-Math.sin(a), Math.cos(a), 0], up = [-Math.cos(a) * .30, -Math.sin(a) * .30, .95], gi = V.azar(i * 13 + f) * TAU, en = (u, v, s) => [0, 1, 2].map((q) => P0[q] + fu[q] * (.03 + s) + la[q] * u * e + up[q] * v * e), ko = Array.isArray(petalo[0]) ? petalo[(i + f) % petalo.length] : petalo;
    for (let j = 0; j < np; j++) { const t = gi + TAU * j / np, c = Math.cos(t), s = Math.sin(t), an = 1.7 / np; m.tri(en(c * .12, s * .12, .012), en(c * .72 - s * an * .62, s * .72 + c * an * .62, .028), en(c * .72 + s * an * .62, s * .72 - c * an * .62, .028), ko); m.tri(en(c * .72 - s * an * .62, s * .72 + c * an * .62, .028), en(c, s, .008), en(c * .72 + s * an * .62, s * .72 - c * an * .62, .028), ko); }
    for (let j = 1; j < 5; j++) { const t = (q) => [Math.cos(q * TAU / 6) * .26, Math.sin(q * TAU / 6) * .26]; m.tri(en(...t(0), .035), en(...t(j), .035), en(...t(j + 1), .035), corazon); } } };

  const GRIS = [.80, .785, .75], ACERO = [.20, .21, .24], CUERDA = [.90, .87, .80];
  // los postes que levantan las orillas: uno a cada lado entre tronco y tronco y en las puntas, nunca en las calles que cruzan
  const POSTES = [K0 - 1.2, 37.4, 67.1, 90.5, 115.8, 134.2, 149.6, 171, 199.4, K1 + 1.4];
  const levanta = () => { const m = malla(); TRONCOS.forEach((k, t) => { const T = fuste(m, t); if (BANDERA[t]) for (const lado of [0, Math.PI]) pega(m, T, Math.atan2(UY, UX) + lado, 2.2, t ? .52 : .62, t ? .72 : .83, t ? .05 : .10, BANDERA[t]);
      if (t === 0) flores(m, T, 2, 15, .155, [y, r, y], b, 8); if (t === 1) flores(m, T, 2, 14, .15, [r, b], w, 6); if (t === 2) flores(m, T, 1, 14, .17, [w, b], b, 6); if (t === 4) flores(m, T, 2, 14, .13, w, r, 5); if (t === 7) flores(m, T, 3, 13, .165, w, r, 5);
      // el Congo levanta cuatro brazos y el árbol de Zapopan, sus ramas
      if (t === 3 || t === 6) for (let i = 0; i < 4; i++) { const a = TAU * (i + .5) / 4 + .2, c = Math.cos(a), s = Math.sin(a), z = T.z + 2.55, L = t === 3 ? 1.15 : 1.5; tubo(m, [[0, 0], [.35, .30], [.62, .62], [.86, .92], [1, 1.12]].map(([d, h]) => [T.x + c * (.30 + d * L), T.y + s * (.30 + d * L), z + h]), [.20, .18, .15, .12, .05], 7, t === 3 ? [y, cel, r, y] : [PAL.p, PAL.m, PAL.t, PAL.l]); } });
    // cuerdas en las cuatro orillas y postes con su base de concreto
    const orilla = (k, q) => { const [x, y0] = xy(k, q); return [x, y0, base(k) + alto(k, q) + .01]; };
    for (const l of [1, -1]) { for (let k = K0; k < K1; k += 2) tubo(m, [orilla(k, l * 4.42), orilla(Math.min(K1, k + 2), l * 4.42)], .017, 3, CUERDA); const e = l > 0 ? K0 : K1; for (let q = -4.4; q < 4.3; q += 1.1) tubo(m, [orilla(e, q), orilla(e, q + 1.1)], .02, 3, CUERDA); }
    POSTES.forEach((k, i) => { const punta = i === 0 || i === POSTES.length - 1; for (const l of [1, -1]) { const [x, y0] = xy(k, l * 5.3), z = altura(x, y0), H = 5.1, c = (h, e) => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([p, q]) => [x + (UX * p + UY * q) * e, y0 + (UY * p - UX * q) * e, z + h]);
        if (punta) { for (let j = 0; j < 4; j++) { const A = c(-.1, .56)[j], B = c(-.1, .56)[(j + 1) % 4], D = c(1.02, .50)[(j + 1) % 4], F = c(1.02, .50)[j], g0 = (FT + 16 * 8 + 2) * R, u = j * 3 * P; for (const [q, gx, gy] of [[A, 4, 0], [B, 4, 3], [D, 0, 3], [A, 4, 0], [D, 0, 3], [F, 0, 0]]) m.pon(q, [g0 + gx * R, u + gy * P, 1]); } m.cuad(...c(1.02, .50), PAL.w); }
        else { const A = c(-.1, .54), B = c(1.0, .33); for (let j = 0; j < 4; j++) m.cuad(A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j], GRIS); m.cuad(...B, GRIS); }
        tubo(m, [[x, y0, z + .9], [x, y0, z + H]], .055, 6, ACERO); tubo(m, [[x, y0, z + H - .15], orilla(lim(k, K0, K1), l * 4.42)], .012, 3, CUERDA); if (punta) { const [x1, y1] = xy(k + (i ? 1 : -1) * 2.6, l * 6.6); tubo(m, [[x, y0, z + H - .1], [x1, y1, altura(x1, y1)]], .014, 3, CUERDA); } } }); return m; };
  // el cielo, por hileras: NQ cuadros a lo ancho
  const NQ = 16, NK = HILERAS + 1, cuelga = () => { const f = new Float32Array((NK + 1) * (NQ + 1) * 7); let o = 0; for (let i = 0; i <= NK; i++) { const k = K0 + (i - 1) * R + .0001, kk = lim(k, K0 - .5, K1 + .5), z0 = base(kk); for (let j = 0; j <= NQ; j++) { const q = (j / NQ * 2 - 1) * ANCHO, [x, y0] = xy(kk, q); f.set([x, y0, z0 + alto(kk, q), kk - K0, q + ANCHO, 0, 0], o); o += 7; } } return f; };

  let G = null; const bufer = (d, tipo = gl.ARRAY_BUFFER) => { const q = gl.createBuffer(); gl.bindBuffer(tipo, q); gl.bufferData(tipo, d, gl.STATIC_DRAW); return q; };
  const vao = (q, i) => { const a = gl.createVertexArray(); gl.bindVertexArray(a); gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, PASO, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, PASO, 12); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 4, gl.UNSIGNED_BYTE, true, PASO, 24); if (i) gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, i); gl.bindVertexArray(null); return a; };
  const arma = () => { const g0 = { tex: gl.createTexture() }; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, g0.tex); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 12, FILAS, 0, gl.RGBA, gl.UNSIGNED_BYTE, colores()); for (const [p, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, p, v);
    const piso = teja(), m = levanta(), idx = (al) => { const a = new Uint16Array(NK * NQ * 6); let o = 0; for (let s = 0; s < NK; s++) { const i = al ? NK - 1 - s : s; for (let j = 0; j < NQ; j++) { const p = i * (NQ + 1) + j; a.set([p, p + 1, p + NQ + 2, p, p + NQ + 2, p + NQ + 1], o); o += 6; } } return a; };
    const bp = bufer(piso), va = gl.createVertexArray(); gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER, bp); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 12, 0); gl.bindVertexArray(null); g0.piso = { va, n: piso.length / 3 };
    const bc = bufer(cuelga()), i0 = bufer(idx(false), gl.ELEMENT_ARRAY_BUFFER), i1 = bufer(idx(true), gl.ELEMENT_ARRAY_BUFFER), bf = bufer(m.empaca()); g0.sube = vao(bc, i0); g0.baja = vao(bc, i1); g0.firme = { va: vao(bf), n: m.n }; g0.tris = piso.length / 9 + m.n / 3 + NK * NQ * 2; G = g0; C.echa(); };
  // qué se ve: el recuadro de todo el andador
  const CAJA = [-4405, 5480, -4080, 5605], lejos = (ojo) => Math.hypot(Math.max(CAJA[0] - ojo[0], 0, ojo[0] - CAJA[2]), Math.max(CAJA[1] - ojo[1], 0, ojo[1] - CAJA[3]), ojo[2] - 1575), veo = (ojo, m) => { const d = lejos(ojo); if (!G) { if (d > 3600) return false; arma(); } return d < 9000 && C.seVe(CAJA[0], CAJA[1], CAJA[2], CAJA[3], 1562, 1590, m); };
  V.obras.push((ojo) => { if (!veo(ojo)) return []; let u = C.usa(PI); gl.uniform1fv(u["uK[0]"], TRONCOS); gl.enable(gl.STENCIL_TEST); gl.stencilFunc(gl.EQUAL, 1, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP); gl.depthFunc(gl.ALWAYS); gl.bindVertexArray(G.piso.va); gl.drawArrays(gl.TRIANGLES, 0, G.piso.n); gl.depthFunc(gl.LESS); gl.disable(gl.STENCIL_TEST);
    u = C.usa(PT); gl.bindTexture(gl.TEXTURE_2D, G.tex); gl.bindVertexArray(G.firme.va); gl.drawArrays(gl.TRIANGLES, 0, G.firme.n); return []; });
  C.sombrean.push((m) => { if (!G) return; C.usa(PM, m); gl.bindVertexArray(G.firme.va); gl.drawArrays(gl.TRIANGLES, 0, G.firme.n); gl.bindVertexArray(null); });
  // el cielo tejido se dibuja al final, de lo más lejano a lo más cercano, porque deja ver lo que hay atrás
  C.capas.push({ avanza: () => false, pinta: ({ ojo }) => { if (!G || !veo(ojo)) return false; const e = lim(Math.round((kq(ojo[0], ojo[1])[0] - K0) / R) + 1, 0, NK), n = NQ * 6; C.usa(PT); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, G.tex); gl.disable(gl.CULL_FACE); gl.enable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
      if (e < NK) { gl.bindVertexArray(G.baja); gl.drawElements(gl.TRIANGLES, (NK - e) * n, gl.UNSIGNED_SHORT, 0); } if (e > 0) { gl.bindVertexArray(G.sube); gl.drawElements(gl.TRIANGLES, e * n, gl.UNSIGNED_SHORT, 0); } gl.disable(gl.BLEND); gl.bindVertexArray(null); return false; } });
  // contra qué se choca al andar en coche
  C.solidos.push((x0, y0, x1, y1, pon) => { const si = (x, y) => x > x0 && x <= x1 && y > y0 && y <= y1; for (const k of TRONCOS) { const [x, y0_] = xy(k, 0); if (si(x, y0_)) pon(x, y0_, .85, .85, 1, 0, 4, 0); } for (const k of POSTES) for (const l of [1, -1]) { const [x, y0_] = xy(k, l * 5.3); if (si(x, y0_)) pon(x, y0_, .55, .55, UX, UY, 1.05, 0); } });
  return () => ({ zapopan: G ? G.tris : 0 });
});
