// Camiones sobre el visor 3D. window.__cuadro(s) pinta el segundo s de la película y dice si ya cargó todo.
(async () => {
  "use strict";
  const lim = (x, a, b) => Math.min(b, Math.max(a, x)), mez = (a, b, t) => a + (b - a) * t, suave = (a, b, x) => { x = lim((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
  const D = await (await fetch("/viajes.json")).json();
  const F = D.formas.map((p) => { const n = p.length, x = new Float32Array(n), y = new Float32Array(n), d = new Float32Array(n); p.forEach((q, i) => { x[i] = q[0]; y[i] = q[1]; d[i] = i ? d[i - 1] + Math.hypot(x[i] - x[i - 1], y[i] - y[i - 1]) : 0; }); return { x, y, d, n }; });
  const P = D.patrones.map(([f, q]) => { const n = q.length / 2, t = new Float32Array(n), d = new Float32Array(n); for (let i = 0; i < n; i++) { t[i] = q[2 * i]; d[i] = q[2 * i + 1]; } return { f: F[f], t, d, n, fin: t[n - 1] }; });
  const V = D.viajes.map(([q, n, s], i) => ({ q, p: P[n], s, j: 0 })), PUNTO = [0, 0, 1, 0];
  const busca = (a, n, v) => { let i = 0, j = n - 1; while (j - i > 1) { const m = (i + j) >> 1; if (a[m] <= v) i = m; else j = m; } return i; };
  // dónde va un viaje t segundos después de salir: x, y y hacia dónde apunta
  const donde = (p, t) => { t = lim(t, 0, p.fin); const i = busca(p.t, p.n, t), k = lim((t - p.t[i]) / Math.max(1, p.t[i + 1] - p.t[i]), 0, 1), s = mez(p.d[i], p.d[i + 1], k), f = p.f;
    const en = (s) => { s = lim(s, 0, f.d[f.n - 1]); const a = busca(f.d, f.n, s), u = (s - f.d[a]) / Math.max(.01, f.d[a + 1] - f.d[a]); return [mez(f.x[a], f.x[a + 1], u), mez(f.y[a], f.y[a + 1], u)]; };
    const a = en(s - 7), b = en(s + 7), dx = b[0] - a[0], dy = b[1] - a[1], m = Math.hypot(dx, dy) || 1; PUNTO[0] = (a[0] + b[0]) / 2; PUNTO[1] = (a[1] + b[1]) / 2; PUNTO[2] = dx / m; PUNTO[3] = dy / m; return PUNTO; };

  // ---- película: segundo -> hora del día y cámara ----
  const H = 3600, DUR = 10;
  const VEL = (s) => mez(1200, 28, suave(5.2, 7.9, s)), HORA0 = 5 * H, TABLA = [HORA0]; for (let i = 0; i < DUR * 240; i++) TABLA.push(TABLA[i] + VEL(i / 240) / 240);
  const hora = (s) => { const k = lim(s, 0, DUR) * 240, i = Math.min(TABLA.length - 2, k | 0); return mez(TABLA[i], TABLA[i + 1], k - i); };
  const CAM = window.__CAM || [ // segundo, x, y, distancia, rumbo, altura (grados)
    [0, 300, -2600, 38000, -14, 62], [3.2, -600, -900, 27000, -4, 55], [5.9, -3000, 100, 7200, -36, 40], [7.9, -3830, 455, 480, -76, 27], [10, -3822, 455, 335, -90, 21]];
  const camara = (s) => { let i = 0; while (i < CAM.length - 2 && s > CAM[i + 1][0]) i++; const a = CAM[i], b = CAM[i + 1], pr = CAM[i - 1] || a, sg = CAM[i + 2] || b, u = lim((s - a[0]) / (b[0] - a[0]), 0, 1), h = b[0] - a[0];
    const c = (k, f = (v) => v) => { const va = f(a[k]), vb = f(b[k]), ma = pr === a ? 0 : (vb - f(pr[k])) / (b[0] - pr[0]) * h, mb = sg === b ? (vb - va) * .55 : (f(sg[k]) - va) / (sg[0] - a[0]) * h, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * va + (u3 - 2 * u2 + u) * ma + (3 * u2 - 2 * u3) * vb + (u3 - u2) * mb; };
    const G = Math.PI / 180, d = Math.exp(c(3, Math.log)); return { x: c(1), y: c(2), d, r: c(4) * G, a: c(5) * G, h: 0 }; };
  // el sol sale a las 7:19 ese día: la luz cambia alrededor
  const noche = (T) => 1 - suave(6.5 * H, 8.1 * H, T);

  // ---- dibujo ----
  const C = [[1, .66, .16], [1, .22, .15], [.25, .82, 1]], CD = [[.98, .60, .02], [.86, .12, .08], [0, .45, .78]]; let prog, caja, T = HORA0, activos = 0;
  const hace = (gl, v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, "#version 300 es\nprecision highp float;\n" + s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); } gl.linkProgram(p); return { p, u: (n) => gl.getUniformLocation(p, n) }; };
  const NC = 7; // trozos de cada estela
  window.__sobre = ({ gl, vp, ojo, noche: N, pixel, cam, altura, alto, ancho }) => {
    if (!prog) { prog = hace(gl, `layout(location=0) in vec3 a; layout(location=1) in vec3 b; layout(location=2) in vec2 l; layout(location=3) in vec4 c; uniform mat4 uVP; uniform vec2 uR; uniform float uG; out vec4 vC; out float vL;
        void main() { vec4 p = uVP * vec4(a, 1.), q = uVP * vec4(b, 1.); vec2 d = q.xy / max(q.w, 1.) * uR - p.xy / max(p.w, 1.) * uR; float m = length(d); d = m > .01 ? d / m : vec2(1., 0.); p.xy += (vec2(-d.y, d.x) * l.x + d * l.y) * uG / uR * p.w; gl_Position = p; vC = c; vL = sign(l.x); if (p.w < 1.) gl_Position = vec4(2., 2., 2., 1.); }`,
        `in vec4 vC; in float vL; out vec4 o; uniform float uB; void main() { float g = 1. - abs(vL); g = mix(smoothstep(0., .5, g), g * g, uB); o = vC * g; }`);
      prog.b = gl.createBuffer(); prog.v = gl.createVertexArray(); gl.bindVertexArray(prog.v); gl.bindBuffer(gl.ARRAY_BUFFER, prog.b); let o = 0; [3, 3, 2, 4].forEach((n, i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 48, o); o += n * 4; });
      caja = hace(gl, `layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec4 i; layout(location=3) in vec4 k; uniform mat4 uVP; out vec3 vP, vN, vK; flat out vec2 vR;
        void main() { vec3 q = p * vec3(k.w, 2.6, 3.15) * i.w; vP = p; vN = n; vR = k.xy; vK = vec3(k.z); vec2 d = k.xy; gl_Position = uVP * vec4(i.xyz + vec3(d * q.x + vec2(-d.y, d.x) * q.y, q.z), 1.); }`,
        `in vec3 vP, vN, vK; flat in vec2 vR; uniform float uN; out vec4 o; const vec3 SOL = vec3(-0.5693, -0.5126, 0.6428);
        void main() { vec3 n = vec3(vR * vN.x + vec2(-vR.y, vR.x) * vN.y, vN.z); vec3 c = vK.x < .5 ? vec3(1., .72, .10) : vK.x < 1.5 ? vec3(.95, .25, .18) : vec3(.2, .7, .95);
          float lat = step(.5, abs(vN.y)), fr = step(.5, abs(vN.x)); float ven = max(lat * step(.45, vP.z) * step(vP.z, .84) * step(.12, fract(vP.x * 7. + .5)) * step(abs(vP.x), .47), fr * step(.42, vP.z) * step(vP.z, .9) * step(abs(vP.y), .42));
          vec3 s = c * (.55 + .75 * max(dot(n, SOL), 0.)); s = mix(s, vec3(.13, .17, .22), ven); vec3 nn = c * .62; nn = mix(nn, vec3(1., .86, .55), ven); s = mix(s, nn, uN);
          float faro = step(.5, vN.x) * step(vP.z, .26) * step(.12, vP.z) * step(.26, abs(vP.y)); s = mix(s, vec3(1., .97, .85), faro); o = vec4(s, 1.); }`);
      const q = [], cara = (n, a, b) => { const e = (u, v) => { const r = [0, 1, 2].map((i) => n[i] * .5 + a[i] * u + b[i] * v); r[2] += .56; q.push(...r, ...n); }; e(-.5, -.5); e(.5, -.5); e(.5, .5); e(-.5, -.5); e(.5, .5); e(-.5, .5); };
      cara([1, 0, 0], [0, 1, 0], [0, 0, 1]); cara([-1, 0, 0], [0, -1, 0], [0, 0, 1]); cara([0, 1, 0], [-1, 0, 0], [0, 0, 1]); cara([0, -1, 0], [1, 0, 0], [0, 0, 1]); cara([0, 0, 1], [1, 0, 0], [0, 1, 0]);
      caja.v = gl.createVertexArray(); gl.bindVertexArray(caja.v); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(q), gl.STATIC_DRAW); for (const i of [0, 1]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, gl.FLOAT, false, 24, 12 * i); }
      caja.b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, caja.b); for (const i of [2, 3]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 32, 16 * (i - 2)); gl.vertexAttribDivisor(i, 1); } }
    const lejos = suave(900, 3200, cam.d), g = alto / 1920, cinta = [], cajas = []; activos = 0;
    // la estela cubre los últimos segundos del horario, y se acorta al frenar el reloj
    const v = VEL(__s), largo = lim(v * .11, 7, 150), luz = Math.max(lejos, .8 * N), W = mez(5, 2.7, suave(6000, 30000, cam.d)) * g;
    for (const e of V) { const t = T - e.q; if (e.q > T) break; if (t > e.p.fin) continue; activos++;
      const [x, y, dx, dy] = donde(e.p, t), dist = Math.hypot(x - ojo[0], y - ojo[1]); const z = altura(x, y);
      if (lejos < 1 && dist < 6000) { const es = Math.max(1, 1.35, dist * pixel * 26 / 12), of = 3.4 * es; if (es < 9) cajas.push(x + dy * of, y - dx * of, z + .15, es, dx, dy, e.s, e.s === 2 ? 30 : e.s === 1 ? 17 : 11.5); }
      if (luz > 0 && (lejos > 0 || dist < 6000)) { const k = C[e.s], ca = (1 - lejos) * 3.4 * Math.max(1.35, dist * pixel * 26 / 12), c = [0, 1, 2].map((i) => mez(CD[e.s][i], k[i], N)), base = (e.s ? 1 : .82) * luz, w = W * (e.s ? 1.25 : 1); let a = [x + dy * ca, y - dx * ca, z + mez(1.6, 14, lejos)];
        for (let j = 1; j < NC; j++) { const p = donde(e.p, t - largo * j / (NC - 1)), b = [p[0] + p[3] * ca, p[1] - p[2] * ca, a[2]], f = (j) => (1 - j / (NC - 1)) ** 1.5 * base, al = mez(1, .12, N); const cc = (q) => [c[0] * q, c[1] * q, c[2] * q, q * al], A = cc(f(j - 1)), B = cc(f(j)), n = [a[0] - b[0], a[1] - b[1]], L = Math.hypot(...n), b2 = L < .5 ? [a[0] - dx, a[1] - dy, a[2]] : b, ad = [2 * a[0] - b2[0], 2 * a[1] - b2[1], a[2]], bd = [a[0], a[1], a[2]], cab = j === 1 ? w : 0;
          const p1 = [...a, ...ad, -w, cab, ...A], p2 = [...a, ...ad, w, cab, ...A], p3 = [...b2, ...bd, -w, 0, ...B], p4 = [...b2, ...bd, w, 0, ...B]; cinta.push(...p1, ...p2, ...p3, ...p2, ...p4, ...p3); if (L < .5) break; a = b; } } }
    gl.disable(gl.CULL_FACE); const baja = lejos * mez(.12, .42, N);
    if (baja > 0) { const q = [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]].flatMap(([x, y]) => [x, y, 0, x, y, 0, 0, 0, .02 * baja, .025 * baja, .06 * baja, baja]); gl.useProgram(prog.p); gl.uniformMatrix4fv(prog.u("uVP"), false, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]); gl.uniform2f(prog.u("uR"), 1, 1); gl.uniform1f(prog.u("uG"), 0); gl.uniform1f(prog.u("uB"), 1); gl.bindVertexArray(prog.v); gl.bindBuffer(gl.ARRAY_BUFFER, prog.b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(q), gl.DYNAMIC_DRAW); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.disable(gl.DEPTH_TEST); gl.drawArrays(gl.TRIANGLES, 0, 6); gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); }
    if (cajas.length) { gl.useProgram(caja.p); gl.uniformMatrix4fv(caja.u("uVP"), false, vp); gl.uniform1f(caja.u("uN"), N); gl.bindVertexArray(caja.v); gl.bindBuffer(gl.ARRAY_BUFFER, caja.b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(cajas), gl.DYNAMIC_DRAW); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.drawArraysInstanced(gl.TRIANGLES, 0, 30, cajas.length / 8); }
    if (cinta.length) { gl.useProgram(prog.p); gl.uniformMatrix4fv(prog.u("uVP"), false, vp); gl.uniform2f(prog.u("uR"), ancho / 2, alto / 2); gl.bindVertexArray(prog.v); gl.bindBuffer(gl.ARRAY_BUFFER, prog.b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(cinta), gl.DYNAMIC_DRAW);
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); if (lejos > .4) gl.disable(gl.DEPTH_TEST); if (N > .02) { gl.uniform1f(prog.u("uB"), 1); gl.uniform1f(prog.u("uG"), 3.4); gl.blendColor(0, 0, 0, .3 * N); gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE); gl.drawArrays(gl.TRIANGLES, 0, cinta.length / 12); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); }
      gl.uniform1f(prog.u("uB"), 0); gl.uniform1f(prog.u("uG"), 1); gl.drawArrays(gl.TRIANGLES, 0, cinta.length / 12); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.disable(gl.BLEND); }
    gl.bindVertexArray(null); };

  // ---- letras, sobre una copia del cuadro: así cada foto sale completa y siempre igual ----
  const FRASES = [[0, 3.3, "Un miércoles en Guadalajara,", "según el horario oficial"], [3.5, 6.3, "En dos horas, de mil viajes", "a la vez a cinco mil"], [7, 99, "Los Arcos y La Minerva,", "poco antes de que amanezca"]];
  const FUENTE = ["Viajes programados (GTFS de SETRAN, dic. 2026); no son posiciones de GPS.", "Ciudad: © OpenStreetMap, Overture Maps, Google, Microsoft, INEGI, Meta y WRI"], CLAVE = [["#ffc94d", "Camión"], ["#ff6b57", "Macro y SiTren"], ["#6fe3ff", "Tren"]];
  const hoja = document.createElement("canvas"); hoja.width = 1080; hoja.height = 1920; hoja.style.cssText = "position:fixed;inset:0;width:100vw;height:100vh;z-index:9"; document.body.append(hoja); const x2 = hoja.getContext("2d");
  const letra = (t, x, y, px, peso, a = 1, esp = 0) => { x2.globalAlpha = a; x2.font = `${peso} ${px}px "Avenir Next", system-ui, sans-serif`; x2.letterSpacing = esp + "px"; x2.fillStyle = "#fff"; x2.shadowColor = "rgba(5,9,28,.75)"; x2.shadowBlur = px * .35; x2.fillText(t, x, y); x2.shadowBlur = 0; const w = x2.measureText(t).width; x2.globalAlpha = 1; return w; };
  const escribe = (s) => { x2.drawImage(document.querySelector("#lienzo"), 0, 0, 1080, 1920); let g = x2.createLinearGradient(0, 0, 0, 1920); for (const [k, a] of [[0, .72], [.16, .5], [.28, 0], [.62, 0], [.76, .62], [1, .86]]) g.addColorStop(k, `rgba(8,13,34,${a})`); x2.fillStyle = g; x2.fillRect(0, 0, 1080, 1920);
    const m = Math.floor(T / 60); letra(Math.floor(m / 60) + ":" + String(m % 60).padStart(2, "0"), 58, 330, 188, 700, 1, -7); letra(activos.toLocaleString("es-MX") + " viajes en curso", 62, 404, 43, 600);
    for (const [a, b, ...l] of FRASES) if (s >= a && s < b) { const o = (a ? suave(a, a + .35, s) : 1) * (1 - suave(b - .3, b, s)); l.forEach((t, i) => letra(t, 60, 1450 + 64 * i, 54, 700, o)); }
    let x = 60; for (const [c, t] of CLAVE) { x2.fillStyle = c; x2.beginPath(); x2.roundRect(x, 1594, 34, 11, 6); x2.fill(); x += 48; x += letra(t, x, 1610, 31, 600) + 38; } FUENTE.forEach((t, i) => letra(t, 60, 1668 + 30 * i, 22, 500, .92)); };
  let __s = 0; while (!window.__ciudad) await new Promise((r) => setTimeout(r, 50));
  window.__cuadro = (s) => { __s = s; T = hora(s); Object.assign(window.__ciudad.cam, camara(s)); const r = window.__ciudad.cuadro(noche(T)); escribe(s); return { ...r, activos, T }; };
  window.__foto = () => hoja.toDataURL("image/jpeg", .97).slice(23); window.__ciudad.mide(); await document.fonts.ready; window.__listo = true;
})();
