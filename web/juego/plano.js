// El mapa del tablero: láminas de 500 m dibujadas una vez y luego sólo giradas y movidas por el navegador, con la ruta encima.
(window.__juegoMisiones ||= {}).plano = (J, caja) => {
  "use strict";
  const { C, yo, camara } = J, { LADO, losas, chico } = C, CELDA = 500, K = LADO / CELDA, BORDE = 1, PX = chico ? 1 : 1.3, TOPE = chico ? 20 : 36, lim = (x, a, b) => Math.min(b, Math.max(a, x)), nuevo = (t, c, p) => { const e = document.createElement(t); e.className = c; p?.append(e); return e; };
  caja.innerHTML = `<div class="j-gira"></div><svg class="j-yo" viewBox="-20 -24 40 48"><path d="M0 -21C3.5 -10 14 -3 14 7A14 14 0 0 1 -14 7C-14 -3 -3.5 -10 0 -21Z"/></svg><i class="j-meta" hidden><svg viewBox="0 0 200 200"><use href="#j-flor"/></svg></i><b class="j-norte">N</b>${[0, 90, 180, 270].map((a) => `<svg class="j-esquina" viewBox="0 0 60 60" style="transform:rotate(${a}deg)"><use href="#j-esquina"/></svg>`).join("")}`;
  const gira = caja.querySelector(".j-gira"), gota = caja.querySelector(".j-yo"), norte = caja.querySelector(".j-norte"), flor = caja.querySelector(".j-meta"), camino = nuevo("canvas", "j-camino", gira);

  // ---- láminas ----
  const ORDEN = [13, 14, 15, 12, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], ANCHO = [0, 2, 2, 3, 5, 5, 6.5, 9, 10.5, 13, 15, 17, 2.5, 4, 7, 16];
  const TINTAS = [{ agua: "#9ccbe0", tren: "#b9a894", pie: "#dfe3ee", chica: "#c3cfec", media: "#8ba1dc", grande: "#4767bd" }, { agua: "#2f6f93", tren: "#6b6350", pie: "#1c2c60", chica: "#2c4283", media: "#4f6cc0", grande: "#8ea6ee" }], cual = (c) => c > 12 ? "agua" : c === 12 ? "tren" : c < 4 ? "pie" : c < 7 ? "chica" : c < 9 ? "media" : "grande";
  const indices = new WeakMap(), laminas = new Map(); let turno = 0, luz = -1;
  const indice = (c) => { let I = indices.get(c); if (I) return I; const S = new Int16Array(c.tramos), B = new Uint8Array(c.tramos), n = c.tramos.byteLength / 12, q = Array.from({ length: K * K }, () => []), k = (v) => lim(v / CELDA | 0, 0, K - 1);
    for (let e = 0; e < n; e++) { const o = 6 * e, x0 = 1000 + S[o] / 16, y0 = 1000 - S[o + 1] / 16, x1 = 1000 + S[o + 2] / 16, y1 = 1000 - S[o + 3] / 16, i1 = k(Math.max(x0, x1) + 10), j1 = k(Math.max(y0, y1) + 10); for (let j = k(Math.min(y0, y1) - 10); j <= j1; j++) for (let i = k(Math.min(x0, x1) - 10); i <= i1; i++) q[j * K + i].push(e); }
    I = { S, B, q }; indices.set(c, I); return I; };
  const dibuja = (L, i, j) => { const { S, B, q } = indice(L.c), v = nuevo("canvas", "j-lamina"), w = Math.round((CELDA + 2 * BORDE) * PX), e = w / (CELDA + 2 * BORDE), g = v.getContext("2d"), P = [], ox = i * CELDA - BORDE, oy = j * CELDA - BORDE; v.width = v.height = w;
    for (const k of q[j * K + i]) { const o = 6 * k, c = B[12 * k + 8]; if (!ANCHO[c]) continue; const p = P[c] ||= new Path2D(); p.moveTo((1000 + S[o] / 16 - ox) * e, (1000 - S[o + 1] / 16 - oy) * e); p.lineTo((1000 + S[o + 2] / 16 - ox) * e, (1000 - S[o + 3] / 16 - oy) * e); }
    g.lineCap = "round"; for (const c of ORDEN) if (P[c]) { g.strokeStyle = TINTAS[luz][cual(c)]; g.lineWidth = Math.max(1, ANCHO[c] * e); g.stroke(P[c]); }
    Object.assign(v.style, { left: L.x + ox + "px", top: -L.y + oy + "px", width: CELDA + 2 * BORDE + "px", height: CELDA + 2 * BORDE + "px" }); return v; };
  const cubre = (R) => { turno++; let falta = null, md = 1e9; for (const L of losas) { if (yo.x + R < L.x || yo.x - R > L.x + LADO || yo.y - R > L.y || yo.y + R < L.y - LADO || !L.c?.tramos) continue;
      const i0 = lim((yo.x - R - L.x) / CELDA | 0, 0, K - 1), i1 = lim((yo.x + R - L.x) / CELDA | 0, 0, K - 1), j0 = lim((L.y - yo.y - R) / CELDA | 0, 0, K - 1), j1 = lim((L.y - yo.y + R) / CELDA | 0, 0, K - 1);
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const k = `${L.x},${L.y},${i},${j}`, T = laminas.get(k); if (T) { T.t = turno; continue; } const d = Math.hypot(L.x + (i + .5) * CELDA - yo.x, L.y - (j + .5) * CELDA - yo.y); if (d < md) { md = d; falta = [k, L, i, j]; } } }
    if (!falta) return; const [k, L, i, j] = falta, v = dibuja(L, i, j); laminas.set(k, { v, t: turno }); gira.prepend(v); if (laminas.size > TOPE) { let m = null; for (const [q, T] of laminas) if (!m || T.t < m[1].t) m = [q, T]; m[1].v.remove(); laminas.delete(m[0]); } };

  // ---- la ruta: amarilla con filo cobalto, sólo lo que falta por recorrer ----
  const RL = 1400; let ruta = null, desde = 0; const pintaRuta = () => { const e = PX, g = camino.getContext("2d"), w = RL * e; if (camino.width !== w) camino.width = camino.height = w; const ox = yo.x - RL / 2, oy = yo.y + RL / 2; Object.assign(camino.style, { left: ox + "px", top: -oy + "px", width: RL + "px", height: RL + "px" }); g.clearRect(0, 0, w, w); if (!ruta) return;
    const p = new Path2D(); let abierto = false; for (let i = desde; i < ruta.p.length / 2; i++) { const x = (ruta.p[2 * i] - ox) * e, y = (oy - ruta.p[2 * i + 1]) * e; if (abierto) p.lineTo(x, y); else p.moveTo(x, y); abierto = true; if (x < -w || x > 2 * w || y < -w || y > 2 * w) { if (i > desde + 4) break; } }
    g.lineCap = g.lineJoin = "round"; g.strokeStyle = luz ? "#0b1638" : "#142d75"; g.lineWidth = 19 * e; g.stroke(p); g.strokeStyle = "#f2c84b"; g.lineWidth = 12.5 * e; g.stroke(p); };

  let e = 0, rutaT = 0, letrero = 1; const mide = () => { letrero = getComputedStyle(caja.parentElement).flexDirection === "column-reverse" ? -1 : 1; }; addEventListener("resize", mide); mide(); const cuadro = (dt, meta) => { const css = caja.clientWidth, alto = caja.clientHeight; if (!css) return; const l = C.noche > .5 ? 1 : 0; if (l !== luz) { luz = l; for (const { v } of laminas.values()) v.remove(); laminas.clear(); rutaT = 0; }
    const v = Math.hypot(yo.vx, yo.vy), ver = yo.auto ? 300 + Math.min(1, v / 28) * 260 : 210, quiere = css / ver; e += e ? (quiere - e) * (1 - Math.exp(-dt * 1.4)) : quiere; const r = Math.atan2(camara.f[0], camara.f[1]), cy = alto * .62; cubre(Math.hypot(css / 2, cy) / e);
    if ((rutaT -= dt) <= 0) { rutaT = .4; pintaRuta(); }
    gira.style.transform = `translate(${css / 2}px,${cy}px) rotate(${(-r).toFixed(4)}rad) scale(${e.toFixed(4)}) translate(${(-yo.x).toFixed(2)}px,${yo.y.toFixed(2)}px)`; gota.style.transform = `translate(${css / 2}px,${cy}px) translate(-50%,-50%) rotate(${(yo.r - r).toFixed(3)}rad)`;
    const enBorde = (dx, dy, m, ma = m, mb = m) => { const c = Math.cos(r), s = Math.sin(r); let X = (dx * c - dy * s) * e, Y = -(dx * s + dy * c) * e; const k = Math.min(1, (css / 2 - m) / Math.max(1e-6, Math.abs(X)), (Y < 0 ? cy - ma : alto - cy - mb) / Math.max(1e-6, Math.abs(Y))); return [css / 2 + X * k, cy + Y * k, k < 1]; };
    const n = enBorde(0, 1e5, 12, letrero > 0 ? 20 : 12, letrero < 0 ? 20 : 12); norte.style.transform = `translate(${n[0].toFixed(1)}px,${n[1].toFixed(1)}px) translate(-50%,-50%)`; flor.hidden = !meta; if (meta) { const q = enBorde(meta.x - yo.x, meta.y - yo.y, 15); flor.style.transform = `translate(${q[0].toFixed(1)}px,${q[1].toFixed(1)}px) translate(-50%,-50%)`; flor.classList.toggle("lejos", q[2]); } };
  return { cuadro, get ruta() { return ruta; }, traza: (r, i = 0) => { ruta = r; desde = i; rutaT = 0; }, avanzo: (i) => { desde = i; }, laminas: () => laminas.size };
};
