/* La ciudad vista de lejos, para guadalajara-3d.js: cuando las casas ya no se dibujan, quedan las manzanas entre sus calles, con los techos que abundan en cada rumbo, el verde de los árboles y las torres más altas, y de noche sus luces.
   Los datos (web/capas-3d/lejos.gz) los hace experiments/ciudad-3d/lejos.mjs con las losas ya horneadas. */
window.__lejos = async (C) => {
  const { gl, LUZ } = C, B = new Uint8Array(await C.insiste(() => C.abre("/capas-3d/lejos.gz?v=2"))), [nl, np, nt, ...cl] = new Uint32Array(B.buffer, B.byteOffset, 10); let o = 40;
  const siete = (n) => { const r = new Int32Array(n); for (let i = 0; i < n; i++) { let v = 0, s = 0, b; do { b = B[o++]; v |= (b & 127) << s; s += 7; } while (b > 127); r[i] = v; } return r; }, zz = (v) => v & 1 ? -(v + 1) / 2 : v / 2;
  const cu = siete(nl), ix = siete(nl), iy = siete(nl), sx = siete(np - nl), sy = siete(np - nl);
  // tramos: dos puntas en cuadros de 6 m y la clase
  const nq = np - nl, T = new ArrayBuffer(12 * nq), t16 = new Uint16Array(T), t8 = new Uint8Array(T); let x = 0, y = 0, k = 0, c = 0, hasta = cl[0];
  for (let i = 0; i < nl; i++) { while (i >= hasta) hasta += cl[++c]; x += zz(ix[i]); y += zz(iy[i]); for (let j = 0; j < cu[i]; j++, k++) { t16[6 * k] = x; t16[6 * k + 1] = y; x += zz(sx[k]); y += zz(sy[k]); t16[6 * k + 2] = x; t16[6 * k + 3] = y; t8[12 * k + 8] = c + 5; } }

  // ---- una imagen con el mismo cuadro que el mapa base: en rojo, las calles; en verde, cuánto cubren las copas ----
  const W = C.chico ? 2048 : 4096, H = Math.round(W * 4013 / 4096), va = gl.createVertexArray(), vb = gl.createBuffer(), F = gl.createFramebuffer(), tex = gl.createTexture();
  const traza = C.compila(`
    layout(location=0) in vec4 seg; layout(location=1) in float cl; uniform vec3 uE; flat out vec4 vS; flat out vec2 vR; out vec2 vQ;
    const float AN[7] = float[7](9., 10., 13., 17., 20., 20., 22.), TO[7] = float[7](.50, .55, .74, .88, 1., 1., 1.);
    void main() { int c = int(cl) - 5; vec2 a = seg.xy * uE.z, b = seg.zw * uE.z, d = b - a; float r = AN[c] * uE.z / 12., L = length(d); d = L > 0. ? d / L : vec2(1., 0.); vec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.;
      vQ = (q.x < 0. ? a : b) + (d * q.x + vec2(-d.y, d.x) * q.y) * (r + 1.); vS = vec4(a, b); vR = vec2(r, TO[c] * min(1., 2. * r)); gl_Position = vec4(vQ * uE.xy - 1., 0., 1.); }`,
    `flat in vec4 vS; flat in vec2 vR; in vec2 vQ; out vec4 sale; void main() { vec2 e = vS.zw - vS.xy, p = vQ - vS.xy; float d = length(p - e * clamp(dot(p, e) / max(dot(e, e), 1e-6), 0., 1.)); sale = vec4(clamp(vR.x + .5 - d, 0., 1.) * vR.y, 0., 0., 0.); }`);
  gl.activeTexture(gl.TEXTURE15); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texStorage2D(gl.TEXTURE_2D, Math.floor(Math.log2(W)) + 1, gl.RG8, W, H); const ani = gl.getExtension("EXT_texture_filter_anisotropic");
  for (const [p, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, p, v); if (ani) gl.texParameterf(gl.TEXTURE_2D, ani.TEXTURE_MAX_ANISOTROPY_EXT, 8);
  gl.bindFramebuffer(gl.FRAMEBUFFER, F); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
  gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, T, gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.UNSIGNED_SHORT, false, 12, 0); gl.vertexAttribDivisor(0, 1); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 1, gl.UNSIGNED_BYTE, false, 12, 8); gl.vertexAttribDivisor(1, 1);
  gl.viewport(0, 0, W, H); gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND);
  const AW = 1024, AH = 1003, hoja = new Uint8Array(AW * AH), q0 = o + 9 * nt, Ta = gl.createTexture(); for (let i = 0; i < hoja.length; i++) hoja[i] = (B[q0 + (i >> 1)] >> 4 * (i & 1) & 15) * 42.5;
  const copas = C.compila(`out vec2 vU; void main() { vU = vec2(gl_VertexID & 1, gl_VertexID >> 1); gl_Position = vec4(vU * 2. - 1., 0., 1.); }`, `in vec2 vU; uniform sampler2D uT; out vec4 sale; void main() { sale = vec4(0., texture(uT, vU).r, 0., 0.); }`);
  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, Ta); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, AW, AH, 0, gl.RED, gl.UNSIGNED_BYTE, hoja); for (const [p, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, p, v);
  gl.useProgram(copas.p); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.deleteTexture(Ta); gl.deleteProgram(copas.p); gl.activeTexture(gl.TEXTURE15); gl.enable(gl.BLEND); gl.blendEquation(gl.MAX); gl.blendFunc(gl.ONE, gl.ONE);
  gl.useProgram(traza.p); gl.uniform3f(traza.u.uE, 2 / W, 2 / H, 6 * W / 49000); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, nq);
  gl.blendEquation(gl.FUNC_ADD); gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(F); gl.deleteProgram(traza.p); gl.generateMipmap(gl.TEXTURE_2D); gl.activeTexture(gl.TEXTURE0); gl.bindVertexArray(null);
  C.tapiz = tex;
  // qué tanto abundan los techos de teja, los blancos y los grises, junto a lo construido que ya trae la página
  const TW = 408, TH = 400, qt = q0 + AW * AH / 2, tono = new Uint8Array(4 * TW * TH), de = C.construido(), Tt = gl.createTexture(); for (let i = 0; i < TW * TH; i++) { tono[4 * i] = de[i]; for (let z = 0; z < 3; z++) { const k = i + z * TW * TH; tono[4 * i + 1 + z] = (B[qt + (k >> 1)] >> 4 * (k & 1) & 15) * 17; } }
  gl.bindTexture(gl.TEXTURE_2D, Tt); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, TW, TH, 0, gl.RGBA, gl.UNSIGNED_BYTE, tono); for (const p of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, p, gl.LINEAR); C.construido(Tt);

  // ---- las torres más altas: antes de que la de verdad se pierda en la distancia sale esta encima, y desde muy arriba crece para que la ciudad se reconozca por ellas (la página lo avisa) ----
  const D = new Float32Array(8 * nt), x0 = C.losas[0].x, y1 = C.losas[0].y, u16 = (i, k) => B[o + k * nt + i] | B[o + (k + 1) * nt + i] << 8;
  for (let i = 0; i < nt; i++) { const x = x0 + u16(i, 0), y = y1 - u16(i, 2), e = (k) => B[o + k * nt + i]; D.set([x, y, C.altura(x, y), e(7), e(4), e(5), e(6) * Math.PI / 256, i * .61803 % 1], 8 * i); }
  const SALE = `layout(location=0) in vec4 a; layout(location=1) in vec4 b; uniform mat4 uVP; uniform float uD0; out vec3 vP;
    vec2 gira(vec2 q) { float c = cos(b.z), s = sin(b.z); return vec2(q.x * c - q.y * s, q.x * s + q.y * c); }
    vec4 talla() { float d = distance(a.xyz, uCam), al = sube(1200., 5000., uCam.z - a.z), E = mix(1., clamp(d / uD0, 1., 3.2) * (1. + .55 * sube(1., 2.4, d / uD0) * sube(30., 75., a.w)), al); return vec4(1.02 * pow(E, .62), 1.01 * E * sube(.84, 1., d / uD0), al, d); }`,
    SUELTA = ` if (e.y < .01) { gl_Position = vec4(2., 2., 2., 1.); return; }`;
  const torre = C.compila(LUZ + SALE + `out vec3 vN; out vec2 vW; flat out vec4 vD;
    void main() { vec4 e = talla();${SUELTA} int i = gl_VertexID, f = i / 6 % 5, k = i % 6; vec2 q = vec2(k == 1 || k == 4 || k == 5, k == 2 || k == 3 || k == 5); vec3 n = f == 4 ? vec3(0., 0., 1.) : f == 0 ? vec3(1., 0., 0.) : f == 1 ? vec3(-1., 0., 0.) : f == 2 ? vec3(0., 1., 0.) : vec3(0., -1., 0.);
      vec3 p = f == 4 ? vec3(q - .5, 1.) : vec3(n.xy * .5 + vec2(-n.y, n.x) * (q.x - .5), q.y); bool co = i > 29; float s = b.w, c = (.05 + .09 * fract(s * 7.3)) * a.w; vec2 m = b.xy * e.x; if (co) { m *= vec2(.48, .55) + .3 * vec2(fract(s * 13.7), fract(s * 5.1)); }
      vN = vec3(gira(n.xy), n.z); vW = vec2((q.x - .5) * (n.x != 0. ? b.y : b.x), q.y); vP = vec3(a.xy + gira(p.xy * m), a.z + (co ? a.w + p.z * c : mix(-6., a.w, p.z)) * e.y); vD = vec4(s, a.w, co, f == 4); gl_Position = uVP * vec4(vP, 1.); }`,
    LUZ + `in vec3 vP; in vec3 vN; in vec2 vW; flat in vec4 vD; out vec4 sale;
    void main() { float s = fract(vD.x * 31.7), y = vW.y * clamp(vD.y / 8., 4., 14.), e = fwidth(y), b = abs(fract(y) - .5); vec3 m = s < .46 ? vec3(1.10, 1.09, 1.05) : s < .62 ? vec3(1.02, .97, .89) : s < .82 ? vec3(.80, .98, 1.00) : s < .92 ? vec3(1.04, .86, .70) : vec3(.62, .69, .77), v = s < .46 ? vec3(.72, .82, .88) : s < .62 ? vec3(.62, .67, .70) : s < .82 ? vec3(.50, .73, .78) : s < .92 ? vec3(.62, .53, .51) : vec3(.42, .50, .58);
      float g = mix(clamp((b - .24) / max(e, .01) + .5, 0., 1.), .52, sube(.35, .8, e)); vec3 a = vD.w > .5 ? mix(m, vec3(.90, .87, .81), .6) : vD.z > .5 ? mix(m, vec3(.72, .69, .66), .5) : mix(v, m, g);
      vec3 c = noche(papel(a, max(.13, dot(vN, SOL)), 1., vD.w > .5 || vD.z > .5 ? 1. : mix(.6, 1., sube(0., .5, vW.y))));
      if (uN > 0. && vD.w < .5) { vec2 q = floor(vec2(vW.x / 6., y)); float l = mix(step(.42, azar(q + s * 91.)), .55, sube(.3, .8, max(e, fwidth(vW.x / 6.)))); c += uN * (vD.z > .5 ? vec3(.34, .34, .36) : l * (1. - g * .7) * mix(vec3(1.05, .80, .50), vec3(.70, .86, 1.), step(.62, azar(q.yy + s)))) * .62; } if (vD.z > .5 && vD.y > 85.) c += uN * vec3(1.1, .08, .05) * sube(.55, .75, vD.w > .5 ? 1. - 2. * length(vW / 8.) : vW.y);
      sale = vec4(bruma(c, vP), 1.); }`);
  const sombra = C.compila(LUZ + SALE + `out float vK; void main() { vec4 e = talla();${SUELTA} const int I[12] = int[12](0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5); int i = I[gl_VertexID]; vec2 m = b.xy * .5 * e.x, u = gira(vec2(1., 0.)), h = -SOL.xy / SOL.z * a.w * e.y, s = vec2(dot(h, u), dot(h, vec2(-u.y, u.x))), g = vec2(s.x < 0. ? -1. : 1., s.y < 0. ? -1. : 1.);
      vec2 q = (i < 2 || i > 4 ? vec2(-g.x, i == 1 ? -g.y : g.y) : vec2(g.x, i == 4 ? g.y : -g.y)) * m + (i > 2 ? s : vec2(0.)); vP = vec3(a.xy + gira(q), a.z + 2.); vK = e.z * min(1., e.y) * (1. - uN) * exp(-pow(e.w / max(26000., uCam.z * 4.2), 1.25)); gl_Position = uVP * vec4(vP + (uCam - vP) * min(.02, 150. / e.w), 1.); }`,
    `in vec3 vP; in float vK; out vec4 sale; void main() { sale = vec4(mix(vec3(1.), vec3(.60, .54, .62), vK), 1.); }`);
  const vt = gl.createVertexArray(); gl.bindVertexArray(vt); C.bufer(D); for (const k of [0, 1]) { gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, 4, gl.FLOAT, false, 32, 16 * k); gl.vertexAttribDivisor(k, 1); } gl.bindVertexArray(null);
  C.capas.unshift({ avanza() {}, pinta: ({ ojo }) => { if (ojo[2] - C.altura(ojo[0], ojo[1]) < 1500) return false; gl.bindVertexArray(vt); gl.disable(gl.CULL_FACE);
    if (C.noche < 1) { const u = C.usa(sombra); gl.uniform1f(u.uD0, C.Q.ver * .7); gl.enable(gl.BLEND); gl.blendFunc(gl.DST_COLOR, gl.ZERO); gl.enable(gl.STENCIL_TEST); gl.stencilFunc(gl.EQUAL, 1, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.INCR); gl.drawArraysInstanced(gl.TRIANGLES, 0, 12, nt); gl.disable(gl.STENCIL_TEST); gl.disable(gl.BLEND); } // el suelo quedó marcado con 1: ahí cae la sombra, y una sola vez
    const u = C.usa(torre); gl.uniform1f(u.uD0, C.Q.ver * .7); gl.depthMask(true); gl.drawArraysInstanced(gl.TRIANGLES, 0, 60, nt); gl.depthMask(false); return false; } });
  C.sucia();
};
