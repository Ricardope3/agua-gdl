// Corre dentro de la página: pone la cámara, camina el reloj y manda cada cuadro.
window.__toma = (() => {
  const SIMIS = window.__SIMIS;
  const C = window.__ciudad, G = Math.PI / 180, z = (ms) => new Promise((r) => setTimeout(r, ms)), lienzo = document.querySelector("#lienzo");
  const l2 = document.createElement("canvas"), x2 = l2.getContext("2d", { willReadFrequently: true });
  // { x, y, d, r, a, h } gira alrededor de un punto, como en la página; fov (grados) cambia el lente. { ojo, mira, fov, gira } la pone donde sea
  // { simi: número, dist, lado (grados a su izquierda), alto, mira (altura que se ve), corre (metros a la derecha) } la pone frente a uno de los Simis
  const frente = (q) => { const s = window.__simis?.[q.simi], [X, Y, r, w, , l, lejos] = SIMIS[q.simi], g = r * G; const b = s?.b ?? l * (w / 2 - 1.3), x = s?.x ?? X + Math.cos(g) * lejos - Math.sin(g) * b, y = s?.y ?? Y + Math.sin(g) * lejos + Math.cos(g) * b, z = s?.z ?? C.altura(x, y), e = g + (q.lado || 0) * G, c = q.corre || 0, D = [Math.sin(e) * -c, Math.cos(e) * c];
    return { ...q, ojo: [x + Math.cos(e) * q.dist - D[0], y + Math.sin(e) * q.dist - D[1], z + q.alto], mira: [x - D[0], y - D[1], z + (q.mira ?? 1)] }; };
  const pon = (q) => { const c = C.cam; if (q.simi !== undefined) q = frente(q); if (q.t !== undefined) window.__simiT = q.t; if (q.baile) window.__baile = q.baile;
    if (q.piso !== undefined) { const z = C.altura(q.ojo[0], q.ojo[1]) + q.piso, d = z - q.ojo[2]; q = { ...q, ojo: [q.ojo[0], q.ojo[1], z], mira: [q.mira[0], q.mira[1], q.mira[2] + d] }; } // piso: a cuántos metros del suelo va la cámara, sin saber su altitud
    if (q.ojo) { const [a, b, e] = q.ojo, [m, n, o] = q.mira, v = [m - a, n - b, o - e], L = Math.hypot(...v); Object.assign(c, { x: m, y: n, d: Math.max(11, L), r: Math.atan2(v[0], v[1]), a: Math.asin(-v[2] / L), h: o - C.altura(m, n) }); C.ctx.mando = { ojo: q.ojo, f: v.map((k) => k / L), gira: (q.gira || 0) * G, fov: (q.fov || 45) * G, cerca: q.cerca || .3 }; }
    else { const r = q.r * G, a = q.a * G, ca = Math.cos(a), zt = C.altura(q.x, q.y) + (q.h || 0); Object.assign(c, { x: q.x, y: q.y, d: q.d, r, a, h: q.h || 0 });
      const o = [q.x - Math.sin(r) * ca * q.d, q.y - Math.cos(r) * ca * q.d, zt + Math.sin(a) * q.d], f = [q.x - o[0], q.y - o[1], zt - o[2]], L = Math.hypot(...f); C.ctx.mando = { ojo: o, f: f.map((k) => k / L), gira: (q.gira || 0) * G, fov: (q.fov || 45) * G, cerca: q.cerca || Math.max(.2, Math.min(q.d * .05, 60)) }; }
    C.pinta(); };
  const noche = (n) => C.ponNoche(n), listo = () => { const e = C.estado(); return !e.faltan && !e.vivos && !(C.ctx.monte?.datos().faltan > 0); };
  // deja que la ciudad cargue y se acomode antes de grabar. A veces una o dos losas lejanas no llegan nunca: si en 150 cuadros no cambia nada, sigue
  const espera = async (q, min = 90, max = 900) => { let bien = 0, i = 0, igual = 0, antes = ""; for (; i < max && (i < min || bien < 40 && igual < 150); i++) { pon(typeof q === "function" ? q(i) : q); __reloj.paso(1000 / 60); await z(listo() ? 0 : 12); bien = listo() ? bien + 1 : 0; const e = C.estado(), va = [e.faltan, e.losas, e.suelos, e.trazos, C.ctx.monte?.datos().faltan].join(); igual = e.faltan < 4 && va === antes ? igual + 1 : 0; antes = va; } return i; };
  const manda = async (w, h) => { if (l2.width !== w || l2.height !== h) { l2.width = w; l2.height = h; } x2.imageSmoothingQuality = "high"; x2.drawImage(lienzo, 0, 0, w, h); await fetch(T.a, { method: "POST", body: x2.getImageData(0, 0, w, h).data }); };
  // un cuadro de una toma: i, en cuadros de la toma; el Simi baila a la hora de la película
  const cuadro = (t, i) => { const q = window.__TOMAS, n = t.l * q.COMPAS * 60, u = i / n; return { ...t.cam(Math.max(0, u), J?.marcha ? J.yo.auto : null, t.l), t: t.c * q.COMPAS + i / 60 + 1e-4, baile: q.BAILE }; };
  const toma = (n) => window.__TOMAS.T.find((t) => t.n === n);
  // recorre la toma a saltos para que lo de adelante ya esté cargado, vuelve al principio y deja correr un segundo
  const prepara = async (n) => { const t = toma(n), N = t.l * 150, k = t.l > 1.5 ? 7 : t.l < 1 ? 2 : 4; let v = 0; for (let j = k; j >= 0; j--) { noche(t.no(j / k)); v += await espera(cuadro(t, N * j / k), 30, 500); } if (t.coche) { pon(cuadro(t, 0)); await sube(t); } for (let j = -70; j < 0; j++) { noche(t.no(0)); if (t.coche) conduce(t, j); pon(cuadro(t, j)); __reloj.paso(1000 / 60); await z(0); } return v; };
  // el coche: se planta 70 cuadros antes de donde empieza la toma y sigue su carril a la velocidad que diga la toma. baja() lo quita
  let J = null; const vuelta = (a) => Math.atan2(Math.sin(a), Math.cos(a));
  const lugar = (t, m) => { const { x, y, r, v, via } = t.coche, g = r * G; return via ? via.en(via.s0 + m) : { x: x + Math.sin(g) * m, y: y + Math.cos(g) * m, g }; };
  const sube = async (t) => { const { tipo, tinte, tinte2, v } = t.coche, q = lugar(t, -v * 70 / 60); J ||= await C.ctx.trae("/juego/juego.js").then(() => window.__juego(C.ctx)); if (!J.marcha) { C.cam.x = q.x; C.cam.y = q.y; const A = J.manejo.nuevo(tipo, q.x, q.y, q.g, tinte, tinte2); J.manejo.sube(A); J.entra(); } J.manejo.planta(J.yo.auto, q.x, q.y, q.g, v); };
  // sigue su carril: la línea recta de la toma o, si trae «via», la curva. Lo que se salió del carril se corrige apuntando unos metros adelante; en una curva, además, lo que ella dobla
  const conduce = (t, i) => { const A = J.yo.auto, v = t.coche.v, via = t.coche.via, q = via ? via.en(via.donde(A.x, A.y)) : lugar(t, 0), e = via ? via.en(q.s + v * .45) : q, fuera = (A.x - q.x) * Math.cos(q.g) - (A.y - q.y) * Math.sin(q.g), u = Math.hypot(J.yo.vx, J.yo.vy), pide = vuelta(e.g - Math.atan2(fuera, 9) - A.r), E = J.entrada; E.gira = Math.max(-1, Math.min(1, pide * (via ? 3.2 : 5))); const d = v - u; E.acelera = Math.max(0, Math.min(1, .25 + d * .5)); E.frena = d < -1 ? Math.min(1, -d * .2) : 0; };
  const baja = () => { if (J?.marcha) { J.manejo.baja(); J.autos.length = 0; J.sale(); } };
  // graba los cuadros [a, b): con sub > 1 promedia varios instantes dentro de medio cuadro, como un obturador de 180 grados
  const viva = () => { if (document.querySelector("#lienzo").getContext("webgl2").isContextLost()) throw new Error("se perdió la tarjeta de video"); };
  const graba = async (n, a, b, w, h) => { const t = toma(n), s = t.sub || 1; if (l2.width !== w) { l2.width = w; l2.height = h; } x2.imageSmoothingQuality = "high"; let va = null;
    for (let i = a; i < b; i++) { for (let j = 0; j < s; j++) { noche(t.no(i / (t.l * 150))); if (t.coche) conduce(t, i); pon(cuadro(t, i + j / s * .5)); __reloj.paso(1000 / 60 * (s === 1 ? 1 : j < s - 1 ? .5 / s : 1 - .5 * (s - 1) / s)); x2.globalAlpha = 1 / (j + 1); x2.drawImage(lienzo, 0, 0, w, h); } x2.globalAlpha = 1; window.__VERTICAL?.encima(x2, t, i, w, h);
      const d = x2.getImageData(0, 0, w, h).data; await va; va = fetch(T.a, { method: "POST", body: d }); } await va; viva(); return 1; };
  const T = { baja, sube, get J() { return J; }, conduce, prepara, graba, toma, cuadro, a: "", pon, noche, espera, manda, listo, frente }; return T;
})();
