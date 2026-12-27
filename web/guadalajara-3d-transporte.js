// Camiones y trenes de /guadalajara-3d: dónde va cada viaje según el horario oficial (GTFS de SETRAN), no por GPS.
// Se carga al pedir «Transporte». Los datos de /capas-3d los escribe experiments/ciudad-3d/transporte.py.
window.__transporte = async (C) => {
  "use strict";
  const { gl, cam, altura, escena, lienzo, chico, quieto, abre, pide } = C, $ = (s) => escena.querySelector(s);
  const lim = (x, a, b) => Math.min(b, Math.max(a, x)), mez = (a, b, t) => a + (b - a) * t, suave = (a, b, x) => { x = lim((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
  const I = await (await pide("/capas-3d/rutas.json", { cache: "no-cache" })).json(), v = "?v=" + I.version;
  const baja = async (n) => { const b = new Uint8Array(await abre(`/capas-3d/${n}.gz${v}`)); let o = 0; return () => { let n = 0, m = 1, c; do { c = b[o++]; n += (c & 127) * m; m *= 128; } while (c > 127); return n; }; };
  const zz = (n) => n & 1 ? -(n + 1) / 2 : n / 2;

  // ---- horario ----
  let r = await baja("trazos"); const trazos = [];
  for (let k = r(); k > 0; k--) { const n = r(), x = new Float32Array(n), y = new Float32Array(n), d = new Float32Array(n); let X = 0, Y = 0, D = 0; for (let i = 0; i < n; i++) { x[i] = X += zz(r()); y[i] = Y += zz(r()); d[i] = D += r(); } trazos.push({ x, y, d, n, fin: D }); }
  const horarios = {};
  const horario = async (tipo) => horarios[tipo] ||= (async () => { const r = await baja(tipo), v = [];
    for (let k = r(); k > 0; k--) { const f = r(), ruta = r(), dest = r(), n = r(), t = new Float32Array(n), d = new Float32Array(n); let T = 0, D = 0; for (let i = 0; i < n; i++) { t[i] = T += r(); d[i] = D += r(); }
      const p = { f: trazos[f], nf: f, ruta, s: I.rutas[ruta][2], dest, t, d, n, dura: T }; let q = 0; for (let m = r(); m > 0; m--) v.push({ q: q += r(), p, ve: 0 }); }
    return v.sort((a, b) => a.q - b.q); })().catch((e) => { delete horarios[tipo]; throw e; });
  const busca = (a, n, v) => { let i = 0, j = n - 1; while (j - i > 1) { const m = (i + j) >> 1; if (a[m] <= v) i = m; else j = m; } return i; };
  const metros = (p, t) => { t = lim(t, 0, p.dura); const i = busca(p.t, p.n, t); return mez(p.d[i], p.d[i + 1], lim((t - p.t[i]) / Math.max(1, p.t[i + 1] - p.t[i]), 0, 1)); };
  const O = [0, 0], en = (f, s) => { s = lim(s, 0, f.fin); const i = busca(f.d, f.n, s), k = (s - f.d[i]) / Math.max(.01, f.d[i + 1] - f.d[i]); O[0] = mez(f.x[i], f.x[i + 1], k); O[1] = mez(f.y[i], f.y[i + 1], k); return O; };

  // ---- reloj: el día de servicio va de las 4 de la mañana a las 4 del día siguiente ----
  const H = 3600, INI = 4 * H, FIN = 28 * H, DIAS = { habil: "Entre semana", sabado: "Sábado", domingo: "Domingo o festivo" };
  const reloj = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Mexico_City", hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", second: "2-digit" });
  const ahora = () => { const q = Object.fromEntries(reloj.formatToParts(new Date()).map((p) => [p.type, p.value])), s = q.hour * H + q.minute * 60 + +q.second, f = new Date(Date.UTC(q.year, q.month - 1, q.day)); if (s < INI) f.setUTCDate(f.getUTCDate() - 1); return { t: s < INI ? s + 24 * H : s, f }; };
  const tipoDe = (f) => f.getUTCDay() === 0 || I.festivos.includes(f.toISOString().slice(0, 10)) ? "domingo" : f.getUTCDay() === 6 ? "sabado" : "habil";
  let { t: T, f: fecha } = ahora(), tipo = tipoDe(fecha), V = await horario(tipo), vivo = true, corre = !quieto.matches, vel = "auto", prende = true, act = [], sig = 0, hecho = -1, ultimo = 0, pedido = 0;
  const activos = () => { if (hecho < 0 || T < hecho || T - hecho > 600) { act = V.filter((e) => e.q <= T && T < e.q + e.p.dura); sig = V.findIndex((e) => e.q > T); if (sig < 0) sig = V.length; }
    else { while (sig < V.length && V[sig].q <= T) act.push(V[sig++]); act = act.filter((e) => T < e.q + e.p.dura); } hecho = T; };
  const cambia = async (t) => { const n = ++pedido; try { const v = await horario(t); if (n !== pedido) return; V = v; tipo = t; hecho = -1; deja(); llena(); tDia.value = t; cuenta(); C.sucia(); } catch (e) { console.warn(e.message); if (n === pedido) { tDia.value = tipo; dice.textContent = "No se pudo cargar ese horario. Inténtalo otra vez."; } } };
  // de cerca, a la velocidad real; de lejos se acelera para que se note que avanzan
  const rapidez = () => vivo ? 1 : vel === "auto" ? Math.round(Math.exp(mez(0, Math.log(40), suave(500, 12000, cam.d)))) : +vel;
  // cuándo sale y se mete el sol en Guadalajara ese día, para encender la noche con el reloj
  const deNoche = () => { const n = (fecha - Date.UTC(fecha.getUTCFullYear(), 0, 1)) / 864e5, B = 2 * Math.PI * (n - 81) / 365, dec = .4093 * Math.sin(B), w = Math.acos(-Math.tan(.3607) * Math.tan(dec)) * 12 / Math.PI, medio = 12 + (103.35 - 90) / 15 - (9.87 * Math.sin(2 * B) - 7.53 * Math.cos(B) - 1.5 * Math.sin(B)) / 60, h = T / H % 24; return h < medio - w || h > medio + w; };
  let era = null; const luz = () => { const n = deNoche(); if (n !== era) { era = n; C.ponNoche(n); } };

  // ---- lo que se ve ----
  const nS = I.sistemas.length, apagado = new Set(); let sola = -1, sel = null, nPorS = new Array(nS).fill(0);
  const seVe = (e) => sola >= 0 ? e.p.ruta === sola : !apagado.has(e.p.s), troncal = (s) => s < 7;
  const rgb = I.sistemas.map((s) => [1, 3, 5].map((i) => parseInt(s.color.slice(i, i + 2), 16) / 255)), claro = rgb.map(([a, b, c]) => .3 * a + .59 * b + .11 * c > .6);

  // ---- dibujo ----
  const hace = (vs, fs) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(t); gl.shaderSource(o, "#version 300 es\nprecision highp float;\nprecision highp int;\n" + s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); } gl.linkProgram(p); const u = {}; for (const n of ["uVP", "uR", "uC", "uN", "uG", "uB", "uT", "uE"]) u[n] = gl.getUniformLocation(p, n); return { p, u }; };
  const COLOR = `uniform vec3 uC[${nS}];`;
  // estela: un tramo por instancia, del ancho que le toca en pantalla
  const PE = hace(`layout(location=0) in vec2 q; layout(location=1) in vec4 a; layout(location=2) in vec4 b; layout(location=3) in vec2 k; uniform mat4 uVP; uniform vec2 uR; uniform float uG, uN; ${COLOR} out vec4 vC; out float vL;
    void main() { vec4 A = uVP * vec4(a.xyz, 1.), B = uVP * vec4(b.xyz, 1.); if (A.w < 1. || B.w < 1.) { gl_Position = vec4(2., 2., 2., 1.); return; } vec2 d = B.xy / B.w * uR - A.xy / A.w * uR; float m = length(d); d = m > .01 ? d / m : vec2(1., 0.); vec4 P = q.x < .5 ? A : B;
      P.xy += (vec2(-d.y, d.x) * q.y - d * (q.x < .5 ? .8 : 0.)) * k.y * uG / uR * P.w; gl_Position = P; vec3 c = uC[int(k.x)]; c = mix(c, mix(c, vec3(1.), .38), uN); vC = vec4(c, 1.) * mix(a.w, b.w, q.x); vL = q.y; }`,
    `in vec4 vC; in float vL; out vec4 o; uniform float uB; void main() { float g = 1. - abs(vL); o = vC * mix(smoothstep(0., .45, g), g * g, uB); }`);
  const PC = hace(`layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec4 i; layout(location=3) in vec4 k; layout(location=4) in vec2 w; uniform mat4 uVP; out vec3 vP, vN; flat out vec2 vR; flat out vec3 vK;
    void main() { vec3 q = p * vec3(k.w, w.x, 3.15) * i.w; vP = p; vN = n; vR = k.xy; vK = vec3(k.z, w.y, k.w); gl_Position = uVP * vec4(i.xyz + vec3(k.xy * q.x + vec2(-k.y, k.x) * q.y, q.z), 1.); }`,
    `in vec3 vP, vN; flat in vec2 vR; flat in vec3 vK; uniform float uN; ${COLOR} out vec4 o; const vec3 SOL = vec3(-.5693, -.5126, .6428);
    void main() { vec3 n = vec3(vR * vN.x + vec2(-vR.y, vR.x) * vN.y, vN.z), c = uC[int(vK.x)]; float lat = step(.5, abs(vN.y)), fr = step(.5, abs(vN.x)), tr = step(17., vK.z), ventanas = floor(vK.z / 1.6);
      float ven = max(lat * step(.45, vP.z) * step(vP.z, .84) * step(.12, fract((vP.x + .5) * ventanas)) * step(abs(vP.x), .47), fr * step(.42, vP.z) * step(vP.z, .9) * step(abs(vP.y), .42));
      c = mix(c, vec3(.93), step(.5, vN.z) * .55); vec3 s = c * (.62 + .72 * max(dot(n, SOL), 0.)); s = mix(s, vec3(.13, .17, .22), ven); vec3 nn = c * .62 + .05; nn = mix(nn, vec3(1., .86, .55), ven); s = mix(s, nn, uN);
      float faro = fr * step(vP.z, .3) * step(.14, vP.z) * step(.26, abs(vP.y)); s = mix(s, vN.x > 0. ? vec3(1., .97, .85) : vec3(.85, .08, .05), faro * (vN.x > 0. ? step(.5, vK.y) : step(vK.y, .5) * step(-.5, vK.y) + step(1.5, vK.y))); o = vec4(s, 1.); }`);
  const PL = hace(`layout(location=0) in vec2 q; layout(location=1) in vec4 i; layout(location=2) in vec4 u; layout(location=3) in vec2 w; uniform mat4 uVP; uniform vec2 uR; uniform float uE; out vec2 vU; out float vA;
    void main() { vec4 P = uVP * vec4(i.xyz, 1.); if (P.w < 1.) { gl_Position = vec4(2., 2., 2., 1.); return; } P.xy += vec2(q.x * .5 * w.x, (q.y * .5 + .5) * w.y + 3. * uE) / uR * P.w; P.z -= .0004 * P.w; gl_Position = P; vU = mix(u.xy, u.zw, q * vec2(.5, -.5) + .5); vA = i.w; }`,
    `in vec2 vU; in float vA; uniform sampler2D uT; out vec4 o; void main() { o = texture(uT, vU) * vA; }`);
  const bufer = (d, uso) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d, uso || gl.STATIC_DRAW); return b; };
  const junto = (geo, ng, pasos) => { const vao = gl.createVertexArray(); gl.bindVertexArray(vao); bufer(new Float32Array(geo)); let o = 0; const pg = ng.reduce((a, b) => a + b) * 4; ng.forEach((n, i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, pg, o); o += n * 4; });
    const b = bufer(0, gl.DYNAMIC_DRAW), pi = pasos.reduce((a, b) => a + b) * 4; o = 0; pasos.forEach((n, i) => { i += ng.length; gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, pi, o); gl.vertexAttribDivisor(i, 1); o += n * 4; }); gl.bindVertexArray(null); return { vao, b, d: new Float32Array(4096), n: 0, w: pi / 4 }; };
  const caras = [], cara = (n, a, b) => { const e = (u, v) => { const r = [0, 1, 2].map((i) => n[i] * .5 + a[i] * u + b[i] * v); r[2] += .58; caras.push(...r, ...n); }; e(-.5, -.5); e(.5, -.5); e(.5, .5); e(-.5, -.5); e(.5, .5); e(-.5, .5); };
  cara([1, 0, 0], [0, 1, 0], [0, 0, 1]); cara([-1, 0, 0], [0, -1, 0], [0, 0, 1]); cara([0, 1, 0], [-1, 0, 0], [0, 0, 1]); cara([0, -1, 0], [1, 0, 0], [0, 0, 1]); cara([0, 0, 1], [1, 0, 0], [0, 1, 0]);
  const estelas = junto([0, -1, 1, -1, 0, 1, 1, 1], [2], [4, 4, 2]), cajas = junto(caras, [3, 3], [4, 4, 2]), letreros = junto([-1, -1, 1, -1, -1, 1, 1, 1], [2], [4, 4, 2]), camino = junto([0, -1, 1, -1, 0, 1, 1, 1], [2], [4, 4, 2]);
  const mete = (L, ...v) => { if ((L.n + 1) * L.w > L.d.length) { const d = new Float32Array(L.d.length * 2); d.set(L.d); L.d = d; } L.d.set(v, L.n++ * L.w); };
  const sube = (L) => { gl.bindVertexArray(L.vao); gl.bindBuffer(gl.ARRAY_BUFFER, L.b); gl.bufferData(gl.ARRAY_BUFFER, L.d.subarray(0, L.n * L.w), gl.DYNAMIC_DRAW); };

  // letreros: cada código se pinta una vez en una hoja y de ahí se copia
  const AH = 36, hoja = document.createElement("canvas"); hoja.width = 2048; hoja.height = 2048; const x2 = hoja.getContext("2d"), placas = []; let px = 0, py = 0;
  await document.fonts?.ready; x2.textBaseline = "middle"; x2.textAlign = "center";
  I.rutas.forEach(([cod, , s]) => { const ya = placas.find((q) => q.cod === cod && q.s === s); if (ya) { placas.push(ya); return; } x2.font = '700 23px system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'; const w = Math.ceil(x2.measureText(cod).width) + 20; if (px + w + 4 > 2048) { px = 0; py += AH + 4; }
    x2.fillStyle = "#fff"; x2.beginPath(); x2.roundRect(px + 1, py + 1, w - 2, AH - 2, 8); x2.fill(); x2.fillStyle = I.sistemas[s].color; x2.beginPath(); x2.roundRect(px + 3.5, py + 3.5, w - 7, AH - 7, 6); x2.fill(); x2.fillStyle = claro[s] ? "#0c1e2c" : "#fff"; x2.fillText(cod, px + w / 2, py + AH / 2 + 1);
    placas.push({ cod, s, w, u: [px / 2048, py / 2048, (px + w) / 2048, (py + AH) / 2048] }); px += w + 4; });
  const Th = gl.createTexture(); gl.activeTexture(gl.TEXTURE13); gl.bindTexture(gl.TEXTURE_2D, Th); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, hoja); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.activeTexture(gl.TEXTURE0); hoja.width = 1;

  const TOPE = chico ? 45 : 110, SIETE = chico ? 3 : 4; let tocables = [], pintado = 0;
  // la Línea 3 va por el viaducto donde lo hay; bajo tierra no se dibujan los carros, sólo su letrero y una estela tenue
  const alza = (s, x, y) => (s === 2 && C.tren?.pega(x, y)?.[2]) || altura(x, y), hondo = (s, x, y) => s < 3 && !!C.tren?.bajo(s, x, y);
  // un camión sube por la rampa de un puente o baja a la zanja si por ahí va su ruta. Se acuerda de la altura a la que venía; si apenas aparece o movieron el reloj, regresa hasta donde hay un solo piso y de ahí la sigue
  const pisa = (e, m, x, y) => { const N = C.niveles; if (!N?.piso) return altura(x, y); let s = e.hm, h = e.h; if (!(m - s > -30 && m - s < 1500)) for (s = m;; s -= 12) { en(e.p.f, s); h = N.piso(O[0], O[1], -1e9); if (h === N.piso(O[0], O[1], 1e9)) break; if (s <= 0 || m - s > 1500) { s = Math.max(0, s); h = altura(O[0], O[1]); break; } }
    for (s += 12; s < m; s += 12) { en(e.p.f, s); h = N.piso(O[0], O[1], h); } e.hm = m; return e.h = N.piso(x, y, h); };
  // la línea de una ruta de camión sube con él: donde el piso va por un puente se parte cada doce metros; en una zanja se queda en el suelo, que ahí la taparía
  const porArriba = (f, s) => { const N = C.niveles; let ax = f.x[0], ay = f.y[0], h = altura(ax, ay), az = h; for (let i = 1; i < f.n; i++) { const x0 = f.x[i - 1], y0 = f.y[i - 1], dx = f.x[i] - x0, dy = f.y[i] - y0, n = Math.max(1, Math.ceil(Math.hypot(dx, dy) / 12)); let sube = false;
    for (let k = 1; k <= n; k++) { const x = x0 + dx * k / n, y = y0 + dy * k / n, g = altura(x, y); h = N.piso(x, y, h); const z = Math.max(g, h), va = z > g + .5; if (k < n && !va && !sube) continue; mete(camino, ax, ay, az + 4, .5, x, y, z + 4, .5, s, 1); ax = x; ay = y; az = z; sube = va; } } };
  const traza = (fs, s) => { for (const f of fs) if (s > 2 && C.niveles?.piso) porArriba(f, s); else for (let i = 1; i < f.n; i++) mete(camino, f.x[i - 1], f.y[i - 1], alza(s, f.x[i - 1], f.y[i - 1]) + 4, .5, f.x[i], f.y[i], alza(s, f.x[i], f.y[i]) + 4, .5, s, 1); };
  let caminoDe = null; const preparaCamino = () => { const clave = sel ? "f" + sel.p.nf + !!C.niveles : sola >= 0 ? "r" + sola + tipo + !!C.niveles : ""; if (clave === caminoDe) return; caminoDe = clave; camino.n = 0; if (sel) traza([sel.p.f], sel.p.s); else if (sola >= 0) traza(new Set(V.filter((e) => e.p.ruta === sola).map((e) => e.p.f)), I.rutas[sola][2]); if (camino.n) sube(camino); };
  const pinta = ({ vp, ojo, noche, pixel }) => { if (!prende) return; activos(); preparaCamino();
    const an = lienzo.width / 2, al = lienzo.height / 2, dpr = lienzo.width / escena.clientWidth, t0 = performance.now(), dt = Math.min(200, t0 - pintado); pintado = t0; const mpp = pixel * cam.d, lejos = suave(1300, 4200, cam.d), largo = lim(13 * dpr * mpp / 6, 3, 150), grueso = mez(4.2, 2.1, suave(4000, 30000, cam.d)) * dpr;
    estelas.n = cajas.n = letreros.n = 0; nPorS.fill(0); tocables = []; const cand = [], soloT = cam.d > 7500 && sola < 0; let hay = false;
    for (const e of act) { const p = e.p, s = p.s; nPorS[s]++; if (!seVe(e)) continue; const S = I.sistemas[s], f = p.f, m = metros(p, T - e.q); en(f, m); const x = O[0], y = O[1], w = vp[3] * x + vp[7] * y + vp[11] * 1550 + vp[15]; if (w < 1) continue;
      const z = s < 3 || cam.d > 4200 ? alza(s, x, y) : pisa(e, m, x, y), W = vp[3] * x + vp[7] * y + vp[11] * z + vp[15], X = (vp[0] * x + vp[4] * y + vp[8] * z + vp[12]) / W, Y = (vp[1] * x + vp[5] * y + vp[9] * z + vp[13]) / W; if (W < 1 || Math.abs(X) > 1.15 || Math.abs(Y) > 1.2) continue;
      const dist = Math.hypot(x - ojo[0], y - ojo[1], z - ojo[2]), es = Math.max(1, dist * pixel * 17 * dpr / 11.5), of = S.grupo === "Mi Tren" ? 1.9 * Math.min(es, 3) : 3.2 * Math.min(es, 6), marca = e === sel;
      en(f, m + 6); const x1 = O[0], y1 = O[1]; en(f, m - 6); let dx = x1 - O[0], dy = y1 - O[1]; const k = Math.hypot(dx, dy) || 1; dx /= k; dy /= k; const cx = x + dy * of, cy = y - dx * of;
      if (es < 7 && (lejos < 1 || dist < 4500)) { const L = S.largo, n = S.vagones; let mm = m, zj = z; for (let j = 0; j < n; j++, mm -= (L + .5) * es) { const u = Math.min(L * es * .36, 14); en(f, mm + u); const ax = O[0], ay = O[1]; en(f, mm - u); let hx = ax - O[0], hy = ay - O[1]; const h = Math.hypot(hx, hy); if (h < .5) { if (j) break; hx = dx; hy = dy; } else { hx /= h; hy /= h; } let bx = (ax + O[0]) / 2, by = (ay + O[1]) / 2; if (hondo(s, bx, by)) continue; const riel = s === 2 && C.tren?.pega(bx, by); if (riel) [bx, by] = riel; else if (s > 2 && j) zj = C.niveles?.piso ? C.niveles.piso(bx, by, zj + Math.min(3, L * es * .1)) : altura(bx, by); bx += hy * of; by -= hx * of; mete(cajas, bx, by, riel ? riel[2] - .1 : (s < 3 ? altura(bx, by) : zj) + .15, es, hx, hy, s, L, S.ancho, n === 1 ? 2 : j === 0 ? 1 : j === n - 1 ? 0 : -1); } }
      const br = Math.max(lejos, es > 5 ? 1 : .55 * noche) * (hondo(s, x, y) ? .4 : 1); if (br > .02) { const g = grueso * (S.grupo === "Mi Tren" ? 2.1 : troncal(s) ? 1.45 : 1) * (marca ? 1.6 : 1), sobre = mez(1.4, 12, lejos); let ax = cx, ay = cy, az = z + sobre; for (let j = 1; j <= SIETE; j++) { en(f, metros(p, T - e.q - largo * j / SIETE)); let bx = O[0] + dy * of, by = O[1] - dx * of; const quietoAqui = Math.abs(bx - ax) + Math.abs(by - ay) < .5; if (quietoAqui) { if (j > 1) break; bx = ax - dx; by = ay - dy; } const bz = (s === 2 ? alza(s, bx, by) : z) + sobre; mete(estelas, ax, ay, az, br * (1 - (j - 1) / SIETE) ** 1.4, bx, by, bz, br * (1 - j / SIETE) ** 1.4, s, g); ax = bx; ay = by; az = bz; if (quietoAqui) break; } }
      const X1 = (X + 1) / 2 * an * 2 / dpr, Y1 = (1 - Y) / 2 * al * 2 / dpr; tocables.push([X1, Y1, e, dist]);
      const puede = marca || sola >= 0 || (soloT ? troncal(s) : dist < 9000 && dist < cam.d * 5 + 700); if (puede || e.ve > 0) cand.push({ e, x: cx, y: cy, z: z + 3.5 * Math.min(es, 7) + 1, X: X1, Y: Y1, puede, pr: marca ? -1 : dist * (e.ve > .3 ? .6 : 1) * (soloT ? s < 4 ? .2 : 1 : troncal(s) ? .7 : 1) }); }
    // los letreros que caben: primero los cercanos, y los que ya estaban, para que no parpadeen
    cand.sort((a, b) => a.pr - b.pr); const puestos = C.ocupado(); let n = 0; const ALTO = chico ? 15 : 16;
    for (const c of cand) { const q = placas[c.e.p.ruta], w = q.w * ALTO / AH, r = [c.X - w / 2 - 3, c.Y - 26, c.X + w / 2 + 3, c.Y - 3], ok = c.puede && n < TOPE && c.X > -20 && c.Y > 10 && c.X < escena.clientWidth + 20 && !puestos.some((p) => r[0] < p[2] && r[2] > p[0] && r[1] < p[3] && r[3] > p[1]); if (ok) { puestos.push(r); n++; }
      const va = ok ? 1 : 0; c.e.ve = quieto.matches || !corre ? va : lim(c.e.ve + (va ? 1 : -1) * dt / 180, 0, 1); if (c.e.ve !== va) hay = true; if (c.e.ve > 0) mete(letreros, c.x, c.y, c.z, c.e.ve, ...q.u, w * dpr, ALTO * dpr); }
    gl.disable(gl.CULL_FACE); const con = (P) => { gl.useProgram(P.p); gl.uniformMatrix4fv(P.u.uVP, false, vp); gl.uniform2f(P.u.uR, an, al); gl.uniform1f(P.u.uN, noche); if (P.u.uC) gl.uniform3fv(P.u.uC, rgb.flat()); return P.u; };
    if (cajas.n) { con(PC); sube(cajas); gl.drawArraysInstanced(gl.TRIANGLES, 0, 30, cajas.n); }
    gl.enable(gl.BLEND); gl.depthMask(false); const u = con(PE), premul = () => gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); if (lejos > .4) gl.disable(gl.DEPTH_TEST);
    if (camino.n) { premul(); gl.disable(gl.DEPTH_TEST); gl.uniform1f(u.uB, 0); gl.uniform1f(u.uG, 2.6 * dpr); gl.bindVertexArray(camino.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, camino.n); if (lejos <= .4) gl.enable(gl.DEPTH_TEST); }
    if (estelas.n) { sube(estelas); if (noche > .02) { gl.uniform1f(u.uB, 1); gl.uniform1f(u.uG, 3.2); gl.blendColor(0, 0, 0, .28 * noche); gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, estelas.n); } premul(); gl.uniform1f(u.uB, 0); gl.uniform1f(u.uG, 1); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, estelas.n); }
    if (letreros.n) { gl.disable(gl.DEPTH_TEST); const u = con(PL); gl.uniform1f(u.uE, dpr); gl.activeTexture(gl.TEXTURE13); gl.bindTexture(gl.TEXTURE_2D, Th); gl.uniform1i(u.uT, 13); gl.activeTexture(gl.TEXTURE0); premul(); sube(letreros); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, letreros.n); }
    gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.disable(gl.BLEND); gl.bindVertexArray(null); return hay; };

  // ---- leyenda y controles ----
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]), num = (n) => n.toLocaleString("es-MX"), hhmm = (t) => { const m = Math.floor(t / 60) % 1440; return `${Math.floor(m / 60)}:${String(m % 60).padStart(2, "0")}`; };
  const panel = C.panel("transporte", "Transporte"), cuerpo = panel.querySelector(".cuerpo"), grupos = [...new Set(I.sistemas.map((s) => s.grupo))], ndia = () => I.tipos.indexOf(tipo);
  const placa = (i) => { const [cod, , s] = I.rutas[i]; return `<b class="placa${claro[s] ? " clara" : ""}" style="background:${I.sistemas[s].color}">${esc(cod)}</b>`; };
  cuerpo.innerHTML = `<p class="hora"><b></b> <select class="dia" aria-label="Horario">${Object.entries(DIAS).map(([k, n]) => `<option value="${k}">${n}</option>`).join("")}</select></p><p class="viajes"></p>
    <div class="mandos"><button type="button" class="corre"></button><button type="button" class="hoy">Ahora</button><select class="vel" aria-label="Velocidad"><option value="auto">Velocidad auto</option><option value="1">Velocidad real</option><option value="10">Velocidad × 10</option><option value="60">Velocidad × 60</option></select></div>
    <input class="reloj" type="range" min="${INI}" max="${FIN - 60}" step="60" aria-label="Hora del día">
    <div class="ficha" hidden></div>
    <input class="busca" type="search" placeholder="Busca tu ruta: C01, T13, Línea 3" aria-label="Busca una ruta" autocomplete="off"><p class="dice" role="status"></p>
    ${grupos.map((g) => `<h3>${esc(g)}</h3>` + I.sistemas.map((s, k) => s.grupo !== g ? "" : `<div class="sis" data-s="${k}"><button type="button" class="ver" aria-pressed="true" title="Mostrar u ocultar"><i style="background:${s.color}"></i><span>${esc(s.nombre)}</span><em></em></button>${I.rutas.filter((r) => r[2] === k).length > 1 ? `<details><summary>${I.rutas.filter((r) => r[2] === k).length} rutas</summary><div class="rutas">${I.rutas.map((r, i) => r[2] !== k ? "" : `<button type="button" data-r="${i}" aria-pressed="false">${placa(i)}${r[1] ? `<span>${esc(r[1])}</span>` : ""}</button>`).join("")}</div></details>` : ""}</div>`).join("")).join("")}
    <p class="nota">Son viajes programados en el horario oficial de SETRAN, no la posición real de cada camión. <a href="#datos">De dónde salen</a></p>`;
  const q = (s) => cuerpo.querySelector(s), tHora = q(".hora b"), tViajes = q(".viajes"), dice = q(".dice"), bCorre = q(".corre"), rReloj = q(".reloj"), tDia = q(".dia"), ficha = q(".ficha"), filas = [...cuerpo.querySelectorAll(".sis")], chips = [...cuerpo.querySelectorAll("[data-r]")];
  let sigo = false, contado = 0;
  const cuenta = () => { const n = ndia(); for (const c of chips) { const hoy = I.rutas[c.dataset.r][3][n]; c.classList.toggle("sin", !hoy); c.title = hoy ? `${num(hoy)} viajes ese día` : "Sin viajes ese día"; } contado = 0; };
  const alDia = () => { const n = ahora(), t = tipoDe(n.f); T = n.t; fecha = n.f; hecho = -1; if (t !== tipo) cambia(t); else pedido++; tDia.value = t; };
  const boton = () => { bCorre.textContent = corre ? "Pausar" : "Mover"; };
  let arrastra = false; const muestra = () => { const total = nPorS.reduce((a, b) => a + b, 0); tHora.textContent = hhmm(T); const rap = corre ? rapidez() : 0; tViajes.textContent = `${num(total)} viajes en curso${rap > 1 ? `, a ${rap} veces la velocidad real` : ""}`; if (!arrastra) rReloj.value = T; rReloj.setAttribute("aria-valuetext", hhmm(T));
    filas.forEach((f, k) => { const n = nPorS[k], em = f.querySelector("em"), t = n ? num(n) : I.rutas.some((r) => r[2] === k && r[3][ndia()]) ? "0" : "hoy no"; if (em.textContent !== t) em.textContent = t; }); };
  const deja = () => { sel = null; sigo = false; ficha.hidden = true; };
  const llena = () => { if (sel && !(T >= sel.q && T < sel.q + sel.p.dura)) deja(); if (!sel && sola < 0) { ficha.hidden = true; return; } const i = sel ? sel.p.ruta : sola, [, va, s, dias] = I.rutas[i];
    ficha.innerHTML = `<p>${placa(i)} <strong>${esc(I.sistemas[s].nombre)}</strong>${va ? ` · ${esc(va)}` : ""}</p>` + (sel ? `<p>Hacia ${esc(I.destinos[sel.p.dest])}<br>Sale ${hhmm(sel.q)}, llega ${hhmm(sel.q + sel.p.dura)}</p><p><button type="button" class="seguir" aria-pressed="${sigo}">Seguir</button> <button type="button" class="suelta">Quitar</button></p>` : `<p>${num(dias[ndia()])} viajes ese día</p><p><button type="button" class="suelta">Ver todas</button></p>`); ficha.hidden = false; };
  const elige = (i) => { sola = i; sel = null; sigo = false; for (const c of chips) c.setAttribute("aria-pressed", +c.dataset.r === i); llena(); if (i >= 0) { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const f of new Set(V.filter((e) => e.p.ruta === i).map((e) => e.p.f))) for (let k = 0; k < f.n; k++) { a = Math.min(a, f.x[k]); c = Math.max(c, f.x[k]); b = Math.min(b, f.y[k]); d = Math.max(d, f.y[k]); } if (c > a) C.vuela([[(a + c) / 2, (b + d) / 2], lim(Math.max(c - a, d - b) * 1.25, 1500, 40000), 0, 55]); } C.sucia(); };
  const suelta = () => { if (sel) { deja(); llena(); } else elige(-1); C.sucia(); };
  cuerpo.addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; if (b.dataset.r) { const i = +b.dataset.r; elige(sola === i ? -1 : i); if (sola >= 0) cuerpo.scrollTop = 0; } else if (b.classList.contains("ver")) { const k = +b.parentElement.dataset.s; if (sola >= 0) elige(-1); apagado.has(k) ? apagado.delete(k) : apagado.add(k); b.setAttribute("aria-pressed", !apagado.has(k)); if (sel && apagado.has(sel.p.s)) deja(); C.sucia(); } else if (b.classList.contains("suelta")) suelta(); else if (b.classList.contains("seguir")) { sigo = !sigo; b.setAttribute("aria-pressed", sigo); if (sigo) { C.detiene(); cam.d = Math.min(cam.d, 420); } C.sucia(); }
    else if (b === bCorre) { corre = !corre; if (!corre) vivo = false; boton(); C.sucia(); } else if (b.classList.contains("hoy")) { alDia(); vivo = true; corre = !quieto.matches; vel = "auto"; q(".vel").value = "auto"; dice.textContent = ""; boton(); luz(); C.sucia(); } });
  q(".vel").addEventListener("change", (e) => { vel = e.target.value; vivo = false; corre = true; boton(); });
  rReloj.addEventListener("input", () => { T = +rReloj.value; vivo = false; luz(); contado = 0; C.sucia(); }); rReloj.addEventListener("pointerdown", () => { arrastra = true; }); for (const e of ["pointerup", "pointercancel"]) rReloj.addEventListener(e, () => { arrastra = false; });
  tDia.addEventListener("change", () => { vivo = false; dice.textContent = ""; cambia(tDia.value); });
  const limpio = (s) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]/g, "").replace(/([a-z])0+(?=\d)/g, "$1");
  q(".busca").addEventListener("input", (e) => { const t = limpio(e.target.value); filas.forEach((f, k) => { const mios = chips.filter((c) => f.contains(c)); let n = 0; for (const c of mios) { const r = I.rutas[c.dataset.r], ok = !t || limpio(r[0]).includes(t) || limpio(r[1]).includes(t); c.hidden = !ok; n += ok; } const si = !t || n > 0 || limpio(I.sistemas[k].nombre).includes(t); f.hidden = !si; const d = f.querySelector("details"); if (d) d.open = !!t && n > 0; });
    for (const h of cuerpo.querySelectorAll("h3")) { let s = h.nextElementSibling, si = false; while (s && s.classList.contains("sis")) { si ||= !s.hidden; s = s.nextElementSibling; } h.hidden = !si; } dice.textContent = t && filas.every((f) => f.hidden) ? "Ninguna ruta se llama así." : ""; });
  // tocar un camión o su letrero lo elige
  const cual = (x, y) => { let m = null, d = chico ? 26 : 16; for (const [X, Y, e, l] of tocables) { const k = Math.min(Math.hypot(X - x, Y - y), e.ve > .5 && Math.abs(X - x) < placas[e.p.ruta].w * .24 && Y - y > 0 && Y - y < 27 ? 6 : 99) + l * 1e-5; if (k < d) { d = k; m = e; } } return m; };
  let abajo = null; const donde = (e) => { const r = lienzo.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  lienzo.addEventListener("pointerdown", (e) => { abajo = e.isPrimary ? [...donde(e), performance.now()] : null; if (sigo) { sigo = false; llena(); } });
  lienzo.addEventListener("pointerup", (e) => { if (!prende || !abajo) return; const [x, y] = donde(e), [a, b, t] = abajo; abajo = null; if (Math.hypot(x - a, y - b) > 6 || performance.now() - t > 500) return; const m = cual(x, y); if (m) { sel = m; llena(); C.despliega(panel); cuerpo.scrollTop = 0; } else if (sel) { deja(); llena(); } C.sucia(); });
  lienzo.addEventListener("pointermove", (e) => { if (e.pointerType === "mouse" && !e.buttons) lienzo.style.cursor = prende && cual(...donde(e)) ? "pointer" : ""; });

  let dibujado = 0, movido = 0, hayMas = true;
  const avanza = (t, dt) => { if (!prende) return false; if (corre) { if (vivo) { const n = ahora(); if (Math.abs(n.t - T) > 90 && n.t !== T) { T = n.t; const k = tipoDe(n.f); if (k !== tipo && +n.f !== +fecha) { fecha = n.f; cambia(k); } } }
      const paso = dt / 1000 * rapidez(); T += paso; movido += paso; if (T >= FIN) { T = INI; hecho = -1; } }
    if (t - contado > 500) { contado = t; luz(); if (sel || !ficha.hidden) { if (sel && T >= sel.q + sel.p.dura) llena(); } muestra(); }
    if (sigo && sel) { en(sel.p.f, metros(sel.p, T - sel.q)); cam.x = O[0]; cam.y = O[1]; }
    // de lejos y a velocidad real no vale la pena redibujar hasta que algo se mueva un tercio de pixel
    if (t - dibujado < (chico ? 30 : 14) || !(hayMas || sigo || movido * 14 / (C.pixel() * cam.d) > .33)) return false; dibujado = t; movido = 0; return true; };
  cuenta(); boton(); tDia.value = tipo; C.sucia();
  return { panel, avanza, pinta: (x) => { hayMas = pinta(x) || false; return hayMas; }, prende: (si) => { prende = si; if (si) { era = null; if (vivo) alDia(); luz(); } else lienzo.style.cursor = ""; C.sucia(); }, datos: () => ({ T, tipo, enCurso: act.length, cajas: cajas.n, estelas: estelas.n, letreros: letreros.n, rutas: I.rutas, V, metros, en, ponHora: (t) => { T = t; vivo = false; hecho = -1; C.sucia(); }, elige, sel: (e) => { sel = e; llena(); C.sucia(); } }) };
};
