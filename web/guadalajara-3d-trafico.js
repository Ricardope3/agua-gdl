// El tráfico de /guadalajara-3d: trae la red de calles, corre la simulación (guadalajara-3d-flujo.js) alrededor de la cámara y dibuja coches, semáforos y altos. Lo usa guadalajara-3d-vida.js.
// Las calles, su sentido, sus carriles y las vueltas salen de OpenStreetMap (experiments/ciudad-3d/trafico.py). Quién circula y los tiempos de los semáforos son inventados, y la página lo dice.
// las piezas para armar figuras las presta guadalajara-3d-vida.js; aquí se guardan y se dice qué sombra echa cada una
(window.__figurasMas ||= []).push((H) => { window.__piezas = H; return { semaforo: [.3, .3, .4], semaforo_largo: [.3, .3, .4], alto: [.25, .25, .3], portico: [.3, .3, .4] }; });
window.__trafico = (V) => {
  "use strict";
  const { C, Q, chico, FIG, monton, mete, sube, lim, dado, elige, tinte, COCHES, PINTURA, TAXI } = V, { gl, cam, altura } = C, { min, max, abs, hypot, floor, sin, cos, PI } = Math;
  // los colores, en la proporción contada en 105 coches de 42 fotos de avenida Vallarta (2018 a 2025): 38 de cada 100 blancos, 21 plata, 13 oscuros, 12 rojos, 7 grises
  const COLORES = [[10, .95, .94, .91], [6, .74, .75, .76], [2, .17, .18, .20], [2, .24, .26, .30], [2, .70, .16, .14], [1, .56, .13, .13], [2, .47, .48, .49], [1, .36, .50, .44], [1, .82, .74, .60], [1, .25, .40, .58]].flatMap(([n, ...c]) => Array(n).fill(tinte(c)));
  let F = null, S = null, G = null, K = null, red = -1, alfa = 1, mx = 1e9, my = 1e9, mr = 0, vivos = 0; const mov = {}, movil = (n) => mov[n] ||= monton(n, gl.DYNAMIC_DRAW);

  // ---- qué coches hay ----
  const M = window.__tipos, SUMA = Object.values(M).reduce((s, t) => s + t.n, 0);
  for (const k in M) M[k].fig = k;
  const reparte = (D, dado, F) => { let u = dado() * SUMA; for (const k in M) if ((u -= M[k].n) <= 0) { const t = M[k]; return D.e.cl < (t.solo || 0) || D.e.cl < 6 && t.a > 1.78 || t.l > 9 && F.i < D.n - 1 || t.l > 6 && (D.e.lig || D.s1 - D.s0 < t.l + 3) ? M.v_sedan : t; } return M.v_sedan; };

  const CAMISA = [[.93, .92, .88], [.28, .40, .58], [.62, .22, .22], [.24, .26, .30], [.38, .52, .42], [.80, .62, .34], [.55, .62, .68], [.52, .36, .50]];

  // ---- la red ----
  C.abre && (async () => { const idx = await (await C.pide("/capas-3d/trafico/indice.json", { cache: "no-cache" })).json(), v = "?v=" + idx.version, pa = new Int16Array(await (await C.pide("/capas-3d/trafico/paradas.bin" + v)).arrayBuffer()); await Promise.all([C.trae("/guadalajara-3d-senales.js"), C.trae("/guadalajara-3d-peatones.js"), C.trae("/guadalajara-3d-cables.js")]);
    F = window.__flujo({ indice: idx, paradas: pa, dado, tope: Q.coches, elige: reparte, estorbos: T.estorbos, hora: () => C.noche, trae: async (i, j) => new Uint8Array(await C.abre(`/capas-3d/trafico/t${i}-${j}.gz${v}`)) }); const U = { ...V, ...window.__piezas }; U.cables = K = window.__cables(U, F); S = window.__senales(U, F); G = window.__peatones(F); T.F = F; T.G = G; T.cede = G.cede; F.visto = visto; mx = 1e9; C.repinta(); C.sucia(); })().catch((e) => console.warn(e.message));
  const alcance = () => C.radio || min(Q.radio * 1.15, max(260, cam.d * 1.35));
  // al llegar a un lugar nuevo el tránsito se adelanta 70 segundos antes de verse, para que ya haya filas en los altos
  const FRIO = 70; let frio = 0;
  const reune = () => { red = -1; }, sigue = () => { const r = alcance(); if (hypot(cam.x - mx, cam.y - my) > 40 || abs(r - mr) > mr * .15) { if (hypot(cam.x - mx, cam.y - my) > r + mr) frio = FRIO; mx = cam.x; my = cam.y; mr = r; F.centra(mx, my, r); } };
  const mueve = (dt) => { if (!F) return; sigue(); if (F.da(2) === 0) { S.avanza(1.5, G); K.sigue(); const r = F.activos.size + F.vias.size * 1e4; if (r !== red) { red = r; if (cerradas.length) revisa(F.vias); G.reune(V.paseos()); } if (frio > 0) { const t = performance.now(); while (frio > 0 && performance.now() - t < 5) { F.corre(.1); frio -= .1; } if (frio <= 0) C.sucia(); } } else if (frio > 0) return; alfa = F.corre(dt); };

  // ---- dibujo ----
  // modos de color de cada cara: 0 fijo, 1 y 2 los tintes, 3 faro, 4 calavera (freno), 5 y 6 direccionales izquierda y derecha, 7 vidrio, 8 siempre prendido, 9 prendido con el primer tinte. Partes: 1 llanta de enfrente, 2 de atrás, con su eje en e
  const DA = `vec3 pon(vec3 v, vec4 i, vec4 k) { v *= i.w; return i.xyz + vec3(k.x * v.x - k.y * v.y, k.y * v.x + k.x * v.y, v.z); }`;
  const VC = `${DA} layout(location=0) in vec3 p; layout(location=1) in vec4 c; layout(location=2) in vec4 q; layout(location=3) in vec4 i; layout(location=4) in vec4 k; layout(location=5) in vec4 t1; layout(location=6) in vec4 t2;
    uniform mat4 uVP; uniform vec3 uOjo, uEje; out vec3 vR; flat out vec3 vC; flat out float vM; flat out vec2 vL;
    void main() { vec3 v = p; int b = int(q.y + .5); float g = floor(k.w / 16.), f = k.w - g * 16., d = (g - 64.) / 90.;
      if (b > 0) { float x = b == 1 ? uEje.x : uEje.y, r = uEje.z, a = -k.z / r, s = sin(a), h = cos(a); v.xz = vec2(v.x - x, v.z - r); v.xz = vec2(h * v.x + s * v.z, h * v.z - s * v.x); if (b == 1) { float y = sign(v.y) * t2.a * 1.2; v.y -= y; s = sin(d); h = cos(d); v.xy = vec2(h * v.x - s * v.y, s * v.x + h * v.y); v.y += y; } v.x += x; v.z += r; }
      vec3 w = pon(v, i, k); vR = w - uOjo; vM = q.x; vL = vec2(f, q.x > .5 && q.x < 1.5 ? t1.a * (1. - smoothstep(.25, 1.15, p.z)) : 0.); vC = c.rgb * (q.x > .5 && q.x < 1.5 || q.x > 8.5 ? t1.rgb : q.x > 1.5 && q.x < 2.5 ? t2.rgb : vec3(1.)); gl_Position = uVP * vec4(w, 1.); }`;
  const P = C.compila(VC, `${C.LUZ} ${C.SOMBRA} uniform float uT, uV; in vec3 vR; flat in vec3 vC; flat in float vM; flat in vec2 vL; out vec4 sale;
    bool bit(float f, float n) { return mod(floor(f / n), 2.) > .5; }
    void main() { vec3 n = cross(dFdx(vR), dFdy(vR)); if (dot(n, vR) > 0.) n = -n; n = normalize(n + vec3(0., 0., 1e-9)); int m = int(vM + .5); if (uV > .5 && (m == 7) != (uV > 1.5)) discard; vec3 a = mix(vC, vec3(.66, .57, .46), vL.y), w = vR + uCam; float nl = max(dot(n, SOL), 0.), on = 0.;
      if (m == 4) { on = bit(vL.x, 1.) ? 1. : .45 * uN; a = mix(a * .8, vec3(1., .16, .10), on); } if (m == 5 || m == 6) { on = bit(vL.x, m == 5 ? 2. : 4.) && fract(uT * 1.5) < .55 ? 1. : 0.; a = mix(a, vec3(1., .62, .12), on); } if (m == 3) on = sube(.35, .8, uN); if (m > 7) on = 1.;
      vec3 s = noche(papel(a, nl, nl > 0. ? solea(w, n, 1.) : 0., .9 + .1 * n.z)); if (m == 7) { vec3 r = reflect(normalize(vR), n); float fr = .16 + .6 * pow(1. - abs(dot(normalize(vR), n)), 3.); s = mix(s, cielo(normalize(vec3(r.xy, abs(r.z) + .05))), fr); if (uV > 1.5) { sale = vec4(bruma(s, w), .42 + fr * .55); return; } } s = mix(s, a * (m == 3 ? 1.1 : 1.), on); sale = vec4(bruma(s, w), 1.); }`);
  // sombra de papel debajo de cada coche y, de noche, la luz de sus faros en el piso
  const PS = C.compila(`${DA} layout(location=0) in vec2 p; layout(location=3) in vec4 i; layout(location=4) in vec4 k; uniform mat4 uVP; uniform vec4 uTam; out vec2 vU; flat out float vR; void main() { vU = p; vR = mod(k.w, 2.) > .5 ? .34 : .13; vec3 w = pon(vec3(p * uTam.xy + vec2(uTam.w, 0.), .07 / i.w), i, k); if (uTam.w == 0.) w.xy += vec2(.60, .54) * uTam.z; gl_Position = uVP * vec4(w, 1.); }`,
    `uniform float uN; uniform vec4 uTam; in vec2 vU; flat in float vR; out vec4 sale; void main() { if (uTam.w == 0.) { float d = pow(pow(abs(vU.x), 4.) + pow(abs(vU.y), 4.), .25); sale = vec4(.16, .12, .17, (1. - smoothstep(.80, 1., d)) * mix(.38, .24, uN)); } else { float at = step(uTam.w, 0.), u = mix(vU.x, -vU.x, at) * .5 + .5, y = (at > .5 ? vU.y : abs(vU.y) - .27) / (at > .5 ? .35 + .65 * u : .20 + .52 * u); sale = vec4(mix(vec3(1., .93, .78), vec3(1., .13, .08), at), uN * mix(.62, vR, at) * smoothstep(0., .10, u) * pow(1. - u, 1.3) * (1. - smoothstep(.35, 1., abs(y)))); } }`);
  // de noche, el resplandor de cada faro y cada calavera, que se apaga al verlo de lado
  const PH = C.compila(`${DA} layout(location=0) in vec2 p; layout(location=3) in vec4 i; layout(location=4) in vec4 k; uniform mat4 uVP; uniform vec3 uOjo; uniform vec4 uL; uniform float uPx; out vec2 vU; out float vA; void main() { vU = p; vec3 c = pon(vec3(uL.xyz), i, k), v = uOjo - c; float d = length(v), s = sign(uL.x); v /= d; float f = max(0., dot(v.xy, vec2(k.x, k.y) * s)); bool fr = mod(k.w, 2.) > .5; vA = smoothstep(.15, .9, f) * (s > 0. ? .62 : fr ? .62 : .26) * smoothstep(240., 90., d); float r = (s > 0. ? .42 : .30) * (1. + d * .012); vec3 x = normalize(vec3(-v.y, v.x, 0.)), y = cross(v, x); c += v * .25 + (x * p.x + y * p.y) * r; gl_Position = vA < .01 ? vec4(2., 2., 2., 1.) : uVP * vec4(c, 1.); }`,
    `uniform vec4 uL; uniform float uN; in vec2 vU; in float vA; out vec4 sale; void main() { float r = length(vU), a = pow(max(0., 1. - r), 2.2) + .5 * smoothstep(.22, .10, r); sale = vec4(uL.x > 0. ? vec3(1., .94, .78) : vec3(1., .16, .10), a * vA * uN); }`);
  const mezcla = (a, b, k) => a + (b - a) * k;
  const forma = (ojo, quietos) => { vivos = 0; for (const n in mov) mov[n].n = 0; if (!F || C.encendida("transporte")) return; if (quietos && (sigue(), frio > 0 || F.da(0))) { mueve(0); C.sucia(); } if (frio > 0) return; const k = quietos ? 1 : alfa, lejos = Q.cerca * .8, medio = Q.cerca * .32;
    for (const c of F.coches) { const x = mezcla(c.px, c.x, k), y = mezcla(c.py, c.y, k), z = altura(x, y) + .05, d = hypot(x - ojo[0], y - ojo[1], z - ojo[2]); if (!C.seVe(x - 7, y - 7, x + 7, y + 7, z, z + 4)) continue; const pz = c.r[c.r.length - 1].p; if ((pz.carril ? pz.D.e.niv : pz.niv) < 0) continue;
      let dx = mezcla(c.pdx, c.dx, k), dy = mezcla(c.pdy, c.dy, k); const l = hypot(dx, dy) || 1; dx /= l; dy /= l; const t = c.m; c.k1 ??= ((t.pinta ? tinte(elige(t.pinta)) : elige(COLORES)) & 0xffffff | (dado() < .3 ? 40 + dado() * 110 : dado() * 20) << 24) >>> 0; c.k2 ??= (tinte(elige(CAMISA)) & 0xffffff | min(255, t.a * 100 | 0) << 24) >>> 0;
      const luz = (c.frena ? 1 : 0) + (c.parado ? 6 : c.baja ? 4 : c.dir > 0 ? 2 : c.dir < 0 ? 4 : 0), gira = lim(c.gira || 0, -.6, .6), e = quietos ? 1 : lim((F.T - c.nace) * 2, .2, 1), fig = d > lejos && t.lejos ? t.lejos : d > medio && t.medio ? t.medio : t.fig;
      mete(movil(fig), x, y, z, e, dx, dy, c.d - (1 - k) * c.v * .05, luz + 16 * (64 + Math.round(gira * 90)), c.k1, c.k2); mov[fig].t = t; vivos++; }
    if (K) K.pinta(ojo); if (!vivos) return; for (const n in mov) if (mov[n].n) sube(mov[n]);
    let u = C.usa(P); gl.uniform3fv(u.uOjo, ojo); gl.uniform1f(u.uT, quietos ? .9 : F.T); const cerca = (m) => m.t.vidrio && m.t.fig === m.nom; for (const n in mov) { mov[n].nom = n; gl.uniform1f(u.uV, mov[n].n && cerca(mov[n]) ? 1 : 0); const m = mov[n]; if (!m.n) continue; gl.uniform3f(u.uEje, ...(m.t.ejes || [m.t.e / 2, -m.t.e / 2, .31])); gl.bindVertexArray(m.va); gl.drawArraysInstanced(gl.TRIANGLES, 0, m.h.n, m.n); }
    gl.uniform1f(u.uV, 0); if (S?.luces.n) { gl.bindVertexArray(S.luces.va); gl.drawArraysInstanced(gl.TRIANGLES, 0, S.luces.h.n, S.luces.n); }
    gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); gl.depthMask(false); const vidrios = () => { u = C.usa(P); gl.uniform3fv(u.uOjo, ojo); gl.uniform1f(u.uV, 2); for (const n in mov) { const m = mov[n]; if (!m.n || !cerca(m)) continue; gl.uniform3f(u.uEje, ...m.t.ejes); gl.bindVertexArray(m.va); gl.drawArraysInstanced(gl.TRIANGLES, 0, m.h.n, m.n); } }; gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-1, -4); u = C.usa(PS);
    for (const luz of C.noche > .3 ? [0, 1, -1] : [0]) for (const n in mov) { const m = mov[n], t = m.t; if (!m.n) continue; if (luz > 0) gl.uniform4f(u.uTam, 8, 2.9, 0, t.l / 2 + 7.6); else if (luz) gl.uniform4f(u.uTam, 2.6, t.a / 2 + .5, 0, -t.l / 2 - 2.4); else gl.uniform4f(u.uTam, t.l / 2 + .1, t.a / 2 + .12, .25, 0); gl.bindVertexArray(m.vs); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, m.n); }
    gl.disable(gl.POLYGON_OFFSET_FILL); vidrios();
    if (C.noche > .3) { gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE, gl.ZERO, gl.ONE); u = C.usa(PH); gl.uniform3fv(u.uOjo, ojo); for (const n in mov) { const m = mov[n], t = m.t; if (!m.n) continue; gl.bindVertexArray(m.vs); for (const g of [1, -1]) for (const o of t.moto ? [0] : [1, -1]) { gl.uniform4f(u.uL, g * t.l / 2, o * (t.a / 2 - .28), t.moto ? .85 : t.l > 6 ? .85 : .68, 0); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, m.n); } } }
    gl.depthMask(true); gl.disable(gl.BLEND); gl.bindVertexArray(null); };

  // cuánto se oyen: de(punto) dice qué tan cerca está de la cámara, de 0 a 1
  const ruido = (de) => { let n = 0; if (F && !C.encendida("transporte")) for (const c of F.coches) n += de([c.x, c.y]) * (.35 + c.v / 12); return n; };
  // el reloj de los semáforos para quien todavía pregunta por la esquina más cercana
  const paso = (x, y, turno, t) => { const f = ((t / 58 + (x + y) / 900) % 1 + 1) % 1; return turno ? f > .5 && f < .9 : f < .4; };
  // ---- lo que otros archivos le preguntan al tráfico ----
  // a un coche atorado no lo quita nadie mientras se vea
  const visto = (c) => { const z = altura(c.x, c.y); return hypot(c.x - cam.x, c.y - cam.y) < 700 && C.seVe(c.x - 7, c.y - 7, c.x + 7, c.y + 7, z, z + 4); };
  // cada coche a r metros de (x, y); el objeto se vuelve a usar: quien quiera guardarlo, lo copia
  const uno = { id: 0, x: 0, y: 0, z: 0, dx: 1, dy: 0, v: 0, largo: 0, ancho: 0, alto: 0, fig: "", tinte: 0, frena: false, pita: false };
  const carros = (x, y, r, fn) => { if (F) for (const c of F.coches) { const X = mezcla(c.px, c.x, alfa), Y = mezcla(c.py, c.y, alfa); if (hypot(X - x, Y - y) > r) continue; const t = c.m; uno.id = c.id; uno.x = X; uno.y = Y; uno.z = altura(X, Y) + .05; uno.dx = c.dx; uno.dy = c.dy; uno.v = c.v; uno.largo = t.l; uno.ancho = t.a; uno.alto = t.zt || (t.moto ? 1.6 : t.l > 7 ? 3 : 1.5); uno.fig = t.fig; uno.tinte = c.k1 || 0; uno.frena = c.frena; uno.pita = c.quieto > 4 && !!c.estorbo; fn(uno); } };
  const saca = (id) => { const c = F && F.por.get(id); if (c) F.saca(c); return !!c; };
  // el carril más cercano que va para donde ve (dx, dy)
  const halla = (x, y, dx, dy) => { let m = 9, r = null; if (F) F.cercaDe(x, y, 9, (e) => { if (!e.D || e.niv < 0) return; const [, s, l] = F.proyecta(e, x, y); for (const D of e.D) if (D && F.vias.has(D)) { const u = D.g > 0 ? s : e.L - s, h = F.rumbo(D, u), a = cos(h) * dx + sin(h) * dy; if (a < .3) continue; for (const f of D.F) { const d = abs(l * D.g - f.o) + (1 - a) * 6; if (d < m) { m = d; r = { D, f, u, h }; } } } }); return r; };
  const carril = (x, y, dx, dy) => { const r = halla(x, y, dx, dy); if (!r) return null; const e = r.D.e, q = F.enCalle(r.D, r.u, r.f.o, [0, 0]); return { x: q[0], y: q[1], dx: cos(r.h), dy: sin(r.h), clase: e.cl, nombre: e.nom || "", limite: e.vel, uno: !(e.D[0] && e.D[1]) }; };
  const luz = (x, y, dx, dy) => { const r = halla(x, y, dx, dy); if (!r || !r.D.J1) return null; const B = r.D.J1.br[r.D.b1]; return B.ctl === 3 ? F.estado(r.D.J1, B.fase) : null; };
  // calles cerradas: una línea por media calle. Se acuerda de ellas para las que lleguen después
  const cerradas = []; const revisa = (ds) => { for (const D of ds) { if (D.cerrada) continue; const n = max(2, Math.ceil(D.L / 8)); let k = 0; for (let i = 1; i < n; i++) { const p = F.enCalle(D, D.L * i / n, 0, [0, 0]); if (cerradas.some((L) => { for (let j = 0; j + 3 < L.length; j += 2) { const ux = L[j + 2] - L[j], uy = L[j + 3] - L[j + 1], l = ux * ux + uy * uy || 1, t = lim(((p[0] - L[j]) * ux + (p[1] - L[j + 1]) * uy) / l, 0, 1); if (hypot(p[0] - L[j] - ux * t, p[1] - L[j + 1] - uy * t) < 3) return true; } return false; })) k++; } if (k > (n - 1) * .5 || k > 3) F.cierra(D); } };
  const cierra = (l) => { cerradas.push(l); if (F) revisa(F.vias); };
  const T = { carros, saca, luz, carril, cierra, cebras: (...q) => S && S.cebras ? S.cebras(...q) : null, amarillas: (...q) => S && S.amarillas ? S.amarillas(...q) : null, get version() { return red; }, paso, reune, mueve, forma, ruido, estorbos: [], F: null, datos: () => ({ ...S?.datos(), ...K?.datos(), vivos, coches: F ? F.coches.length : 0, cruces: F ? F.activos.size : 0 }) };
  return T;
};
