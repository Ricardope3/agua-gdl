// Avenidas de /guadalajara-3d: sus nombres sobre la calle, como en un mapa, y la leyenda «Avenidas». Los datos de /capas-3d los escribe experiments/ciudad-3d/vida.py.
window.__calles = (C) => C.calles ||= (async () => {
  "use strict";
  const J = await (await C.pide("/capas-3d/vida.json", { cache: "no-cache" })).json(), b = new Uint8Array(await C.abre("/capas-3d/calles.gz?v=" + J.version));
  let o = 0; const r = () => { let n = 0, m = 1, c; do { c = b[o++]; n += (c & 127) * m; m *= 128; } while (c > 127); return n; }, zz = (n) => n & 1 ? -(n + 1) / 2 : n / 2;
  const camino = (mas) => { const n = r(), p = new Float32Array(n * 2), e = mas ? new Float32Array(n) : null; let x = 0, y = 0; for (let i = 0; i < n; i++) { p[2 * i] = (x += zz(r())) / 10; p[2 * i + 1] = (y += zz(r())) / 10; if (mas) e[i] = r() / 10; } return [p, e]; };
  const mide = (p) => { const s = new Float32Array(p.length / 2); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (let i = 0; i < s.length; i++) { const x = p[2 * i], y = p[2 * i + 1]; if (i) s[i] = s[i - 1] + Math.hypot(x - p[2 * i - 2], y - p[2 * i - 1]); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } return [s, [x0, y0, x1, y1]]; };
  const rutas = Array.from({ length: r() }, () => { const clase = r(), f = r(), carriles = r(), gente = r(), av = r(), nombre = r(), [p, h] = camino(f & 2), [s, caja] = mide(p); let a = 0; const cruces = Array.from({ length: r() }, () => { const q = r(); a += (q >> 1) / 10; return [a, q & 1]; }); return { clase, uno: f & 1, carriles, gente, av, nombre, p, h, s, caja, cruces, largo: s[s.length - 1] }; });
  const franjas = Array.from({ length: r() }, () => { const tipo = r(), [p, an] = camino(1), [s, caja] = mide(p); return { tipo, p, an, s, caja, largo: s[s.length - 1] }; });
  return { J, rutas, franjas };
})().catch((e) => { C.calles = null; throw e; });

// los nombres de los lugares (guadalajara-3d-lugares.js), los acostados sobre su calle y, de cerca, los restaurantes. Devuelve lo que se llama cada vez que se acomodan los demás nombres
window.__letreros = async (C) => {
  "use strict";
  const { cam, altura, pantalla } = C, { J, rutas } = await window.__calles(C), MAX = C.chico ? 13 : 30, FONDAS = C.chico ? 6 : 14, vivos = new Map(); let turno = 0, lugares = null;
  const pon = (k, texto, clase) => { let e = vivos.get(k); if (!e) { const el = document.createElement("span"); el.className = "rot " + clase; el.textContent = texto; C.rotulos.append(el); e = { el, w: el.offsetWidth }; vivos.set(k, e); } return e; };
  const libre = (cajas, puestos, ancho, alto, piso) => cajas.every((c) => c[0] > 6 && c[1] > 6 && c[2] < ancho - 6 && c[3] < piso && !puestos.some((q) => c[0] < q[2] && c[2] > q[0] && c[1] < q[3] && c[3] > q[1]));
  C.trae("/guadalajara-3d-lugares.js").then(() => window.__lugares(C)).then((f) => { lugares = f; C.lugaresPuestos = f.datos; C.simbolos = { dibujo: f.dibujo, cuantos: { ...f.cuantos, calle: J.nombres.length, fonda: J.comida.length, simi: J.simis.length } }; C.sucia(); }).catch((e) => console.warn(e.message)); // si tardan, las calles no los esperan
  return (si, puestos, { ancho, alto, piso, radio = Infinity }) => { turno++; lugares?.(0, si, puestos, { ancho, alto, piso, radio });
    const calles = si && cam.d < 15000 && radio === Infinity; if (!calles) lugares?.(1, si, puestos, { ancho, alto, piso, radio });
    if (calles) { const R = Math.min(cam.d * (cam.a < .35 ? 1.1 : 1.7), 11000), minima = cam.d > 7000 ? 9 : cam.d > 2600 ? 8 : 7, paso = 2 ** Math.round(Math.log2(Math.max(90, cam.d * .42))), can = [];
      if (!C.ocultos.has("calle") && !C.hondo?.()) for (const q of rutas) { if (q.clase < minima || q.caja[0] > cam.x + R || q.caja[2] < cam.x - R || q.caja[1] > cam.y + R || q.caja[3] < cam.y - R) continue;
        let i = 1; for (let s = Math.min(q.largo / 2, paso / 2); s < q.largo; s += paso) { while (q.s[i] < s) i++; const k = (s - q.s[i - 1]) / (q.s[i] - q.s[i - 1] || 1), x = q.p[2 * i - 2] + (q.p[2 * i] - q.p[2 * i - 2]) * k, y = q.p[2 * i - 1] + (q.p[2 * i + 1] - q.p[2 * i - 1]) * k, D = Math.hypot(x - cam.x, y - cam.y); if (D < R) can.push([D * (q.clase > 8 ? .55 : q.clase > 7 ? .8 : 1.1), x, y, q, i, s]); } }
      can.sort((a, b) => a[0] - b[0]); const ya = []; let n = 0;
      for (const [, x, y, q, i, s] of can) { if (n >= MAX) break; const t = J.nombres[q.nombre]; if (ya.some((e) => e[0] === t && Math.hypot(e[1] - x, e[2] - y) < paso * .8)) continue;
        const dx = q.p[2 * i] - q.p[2 * i - 2], dy = q.p[2 * i + 1] - q.p[2 * i - 1], l = Math.hypot(dx, dy) || 1, z = altura(x, y); if (cam.d < 1500 && C.tren?.estacion(x, y, 48)) continue; const m = Math.min(30, cam.d * .03), a = pantalla(x, y, z), b = pantalla(x + dx / l * m, y + dy / l * m, z); if (!a || !b || C.tras?.(x, y, z)) continue;
        let vx = b[0] - a[0], vy = b[1] - a[1]; const v = Math.hypot(vx, vy); if (v < 1) continue; vx /= v; vy /= v; if (vx < 0) { vx = -vx; vy = -vy; }
        const e = pon(t + "·" + Math.round(x / 40) + "·" + Math.round(y / 40), t, "calle" + (q.clase > 8 ? " grande" : "")); if (e.w / v * m > q.largo * 1.1 + 40 || e.w / v * m > 520 + cam.d * .3) { continue; } // la calle, vista de lado, no da para su nombre
        if (ya.some((o) => o[0] === t && Math.hypot(o[3] - a[0], o[4] - a[1]) < e.w * 2 + 60)) continue;
        const h = e.w / 2 + 3, nc = Math.ceil(h / 9), cajas = Array.from({ length: nc + 1 }, (_, i) => 2 * i / nc - 1).map((f) => [a[0] + vx * h * f - 9, a[1] + vy * h * f - 9, a[0] + vx * h * f + 9, a[1] + vy * h * f + 9]); if (!libre(cajas, puestos, ancho, alto, piso)) continue;
        puestos.push(...cajas); ya.push([t, x, y, a[0], a[1]]); n++; e.turno = turno; e.el.style.transform = `translate(${(a[0] - e.w / 2).toFixed(1)}px,${a[1].toFixed(1)}px) rotate(${Math.atan2(vy, vx).toFixed(3)}rad)`; }
      lugares?.(1, si, puestos, { ancho, alto, piso, radio });
      if (cam.d < 800 && !C.ocultos.has("fonda") && !C.hondo?.()) { const cerca = []; J.comida.forEach((c, i) => { const D = Math.hypot(c[1] - cam.x, c[2] - cam.y); if (D < cam.d * 1.15 && !C.sinFonda?.(c[1], c[2])) cerca.push([D, i]); }); cerca.sort((a, b) => a[0] - b[0]); let k = 0;
        for (const [, i] of cerca) { if (k >= FONDAS) break; const [t, x, y] = J.comida[i], a = pantalla(x, y, altura(x, y) + 4); if (!a || C.tras?.(x, y, altura(x, y) + 4)) continue; const e = pon("f" + i, t, "fonda"), cajas = [[a[0] - 9, a[1] - 11, a[0] + e.w + 3, a[1] + 11]]; if (!libre(cajas, puestos, ancho, alto, piso)) continue; puestos.push(...cajas); k++; e.turno = turno; e.el.style.transform = `translate(${a[0].toFixed(1)}px,${a[1].toFixed(1)}px)`; } } }
    for (const [k, e] of vivos) { const ve = e.turno === turno; if (ve !== e.ve) { e.el.classList.toggle("ve", ve); e.ve = ve; } if (!ve && turno - (e.turno || (e.turno = turno - 1)) > 90) { e.el.remove(); vivos.delete(k); } } };
};

window.__avenidas = async (C) => {
  "use strict";
  const { gl, cam, altura, lienzo } = C, { J, rutas } = await window.__calles(C);
  const TIPOS = [["Vías rápidas", "#c2410c", 5], ["Avenidas principales", "#e0a100", 4], ["Avenidas secundarias", "#2f6b3a", 3], ["Calles colectoras", "#8a6fb0", 2]], rgb = [...TIPOS.map((t) => t[1]), "#1d3f9e"].flatMap((c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16) / 255)), ve = [1, 1, 1, 0, 1];
  let elegida = 0, prende = true; const d = [];
  for (const q of rutas) { const t = q.clase >= 10 ? 0 : q.clase === 9 ? 1 : q.clase === 8 ? 2 : 3; for (const c of q.av ? [t, 4] : [t]) for (let i = 1; i < q.s.length; i++) { const [a, b, x, y] = q.p.subarray(2 * i - 2, 2 * i + 2), l = q.s[i] - q.s[i - 1], n = Math.max(1, Math.ceil(l / 60)); for (let j = 0; j < n; j++) { const u = j / n, w = (j + 1) / n, P = (k) => { const X = a + (x - a) * k, Y = b + (y - b) * k; return [X, Y, altura(X, Y) + (q.h ? q.h[i - 1] + (q.h[i] - q.h[i - 1]) * k : 0)]; }; d.push(...P(u), ...P(w), c, q.av); } } }
  const w = 8, orden = Array.from({ length: d.length / w }, (_, i) => i).sort((i, j) => (d[i * w + 6] === 4) - (d[j * w + 6] === 4) || d[j * w + 6] - d[i * w + 6]), dd = new Float32Array(d.length); orden.forEach((i, j) => { for (let k = 0; k < w; k++) dd[j * w + k] = d[i * w + k]; });
  const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, `layout(location=0) in vec2 q; layout(location=1) in vec3 a; layout(location=2) in vec3 b; layout(location=3) in vec2 k; uniform mat4 uVP; uniform vec2 uR; uniform float uG, uVe[5], uAv, uM; flat out int vC; out float vL;
    void main() { int c = int(k.x); vC = c; vec4 A = uVP * vec4(a + vec3(0., 0., 1.2), 1.), B = uVP * vec4(b + vec3(0., 0., 1.2), 1.); if (A.w < 1. || B.w < 1. || uVe[c] < .5 || (c == 4 && k.y != uAv)) { gl_Position = vec4(2., 2., 2., 1.); return; }
      vec2 d = B.xy / B.w * uR - A.xy / A.w * uR; float l = length(d); d = l > .01 ? d / l : vec2(1., 0.); vec4 P = q.x < .5 ? A : B; float g = (c == 4 ? 4.6 : 2.9 - .55 * k.x) * uG; P.xy += (vec2(-d.y, d.x) * q.y + d * (q.x < .5 ? -.35 : .35)) * g / uR * P.w; P.z -= .0025 * P.w; gl_Position = P; vL = q.y; }`],
    [gl.FRAGMENT_SHADER, `flat in int vC; in float vL; out vec4 o; uniform vec3 uC[5]; void main() { float g = abs(vL); vec3 c = mix(uC[vC], vec3(1.), smoothstep(.6, .78, g) * .85); o = vec4(c, 1.) * smoothstep(1., .84, g); }`]]) { const o = gl.createShader(t); gl.shaderSource(o, "#version 300 es\nprecision highp float; precision highp int;\n" + s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); }
  gl.linkProgram(p); const u = {}; for (const n of ["uVP", "uR", "uG", "uVe", "uAv", "uC"]) u[n] = gl.getUniformLocation(p, n);
  const vao = gl.createVertexArray(), pon = (i, n, paso, de) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, paso, de); }; gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, -1, 1, -1, 0, 1, 1, 1]), gl.STATIC_DRAW); pon(0, 2, 0, 0);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, dd, gl.STATIC_DRAW); pon(1, 3, 32, 0); pon(2, 3, 32, 12); pon(3, 2, 32, 24); for (const i of [1, 2, 3]) gl.vertexAttribDivisor(i, 1); gl.bindVertexArray(null);

  const panel = C.panel("avenidas", "Avenidas"), cuerpo = panel.querySelector(".cuerpo");
  cuerpo.innerHTML = `<p class="dice">Toca una avenida para verla completa en azul. Toca un tipo para quitarlo o ponerlo.</p>
    ${TIPOS.map(([n, c, g], i) => `<div class="sis"><button type="button" class="ver" data-t="${i}" aria-pressed="${!!ve[i]}"><i class="linea" style="--c:${c};--g:${g}px"></i><span>${n}</span></button></div>`).join("")}
    ${J.avenidas.map(([g, l]) => `<h3>${g}<em>${l.length}</em></h3><div class="rutas">${l.map(([n, k]) => `<button type="button" data-a="${k}" aria-pressed="false">${n}</button>`).join("")}</div>`).join("")}
    <p class="nota">Calles, nombres y tipos de OpenStreetMap. <a href="#datos">De dónde salen</a></p>`;
  const todas = J.avenidas.flatMap((g) => g[1]);
  cuerpo.addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; const { t, a } = b.dataset;
    if (t) { ve[t] = 1 - ve[t]; b.setAttribute("aria-pressed", !!ve[t]); } else if (a) { elegida = elegida === +a ? 0 : +a; for (const q of cuerpo.querySelectorAll("[data-a]")) q.setAttribute("aria-pressed", +q.dataset.a === elegida); if (elegida) { const [, , x, y, m] = todas.find((q) => q[1] === elegida); C.vuela([[x, y], Math.min(34000, Math.max(1500, m * 1.3)), 0, 50]); } } C.sucia(); });
  const pinta = ({ vp }) => { if (!prende) return false; const dpr = lienzo.width / C.escena.clientWidth; gl.useProgram(p); gl.uniformMatrix4fv(u.uVP, false, vp); gl.uniform2f(u.uR, lienzo.width / 2, lienzo.height / 2); gl.uniform1f(u.uG, dpr * (cam.d > 30000 ? .8 : 1.2)); gl.uniform1fv(u.uVe, elegida ? [.6, .6, 0, 0, 1].map((v, i) => i < 4 ? Math.min(ve[i], v ? 1 : 0) : 1) : ve); gl.uniform1f(u.uAv, elegida); gl.uniform3fv(u.uC, rgb);
    gl.disable(gl.CULL_FACE); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); gl.bindVertexArray(vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, dd.length / w); gl.bindVertexArray(null); gl.disable(gl.BLEND); gl.depthMask(true); return false; };
  C.sucia(); return { panel, pinta, avanza: () => false, prende: (si) => { prende = si; C.sucia(); }, datos: () => ({ tramos: dd.length / w }) };
};
