// El mundo sólido del juego: qué hay bajo las llantas, contra qué se choca y por qué calle se va.
(window.__partes ||= {}).mundo = (J) => {
  "use strict";
  const { C, V } = J, { LADO, losas, altura } = C, K = 64, N = Math.ceil(LADO / K), lim = (x, a, b) => Math.min(b, Math.max(a, x));
  const losaEn = (x, y) => { const i = Math.floor((x - losas[0].x) / LADO), j = Math.floor((losas[0].y - y) / LADO); return i < 0 || j < 0 || i > 24 ? null : losas[j * 25 + i]; };

  // las casas de una losa por cuadros de 64 m: primero las cajas (datos) y luego los contornos (planos). Se arma la primera vez que alguien se acerca
  const indice = (g) => { const D = g.datos, P = g.planos, nb = D ? g.nc : 0, np = P ? P.pn.length : 0, ini = new Uint32Array(np + 1), m = new Uint32Array(N * N + 1), c = [0, 0, 0, 0]; for (let i = 0; i < np; i++) ini[i + 1] = ini[i] + P.pn[i];
    const marco = (k) => { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; if (k < nb) { const a = D.an[k] * Math.PI / 256, co = Math.abs(Math.cos(a)), s = Math.abs(Math.sin(a)), l = D.l[k] / 20, w = D.w[k] / 20, x = D.cx[k] / 32, y = D.cy[k] / 32; x0 = x - co * l - s * w; x1 = x + co * l + s * w; y0 = y - s * l - co * w; y1 = y + s * l + co * w; }
      else for (let i = ini[k - nb]; i < ini[k - nb + 1]; i++) { const x = 1000 + P.xy[2 * i] / 16, y = 1000 + P.xy[2 * i + 1] / 16; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
      c[0] = lim(x0 / K | 0, 0, N - 1); c[1] = lim(y0 / K | 0, 0, N - 1); c[2] = lim(x1 / K | 0, 0, N - 1); c[3] = lim(y1 / K | 0, 0, N - 1); };
    for (let k = 0; k < nb + np; k++) { marco(k); for (let j = c[1]; j <= c[3]; j++) for (let i = c[0]; i <= c[2]; i++) m[j * N + i + 1]++; } for (let i = 0; i < N * N; i++) m[i + 1] += m[i]; const q = new Uint32Array(m[N * N]), va = m.slice();
    for (let k = 0; k < nb + np; k++) { marco(k); for (let j = c[1]; j <= c[3]; j++) for (let i = c[0]; i <= c[2]; i++) q[va[j * N + i]++] = k; }
    return { D, P, nb, ini, m, q, visto: new Uint32Array(nb + np), turno: 0 }; };

  // lo que declaran los demás en C.solidos, también por cuadros de 64 m. Cada cosa vive en el cuadro de su centro (suyos); lo largo, que se sale más de 6 m, se apunta además en los cuadros vecinos que pisa (otros), y visto evita tocarlo dos veces
  const suyos = new Map(), otros = new Map(); let turno = 0;
  const propios = (i, j) => { const k = i * 4096 + j; let a = suyos.get(k); if (!a) { a = []; for (const f of C.solidos) f(i * K, j * K, i * K + K, j * K + K, (x, y, l, w, co, s, h, que) => a.push({ x, y, l, w, co, s, h, que, visto: 0 })); if (suyos.size > 600) suyos.clear(); suyos.set(k, a); } return a; };
  const cuadra = (i, j) => { const k = i * 4096 + j; let a = otros.get(k); if (!a) { a = propios(i, j); let mas = null;
    for (let e = -1; e < 2; e++) for (let f = -1; f < 2; f++) if (e || f) for (const q of propios(i + e, j + f)) { if (q.que === 3 || q.l < 6 && q.w < 6) continue; const dx = Math.abs(q.co) * q.l + Math.abs(q.s) * q.w, dy = Math.abs(q.s) * q.l + Math.abs(q.co) * q.w; if (q.x + dx > i * K && q.x - dx < i * K + K && q.y + dy > j * K && q.y - dy < j * K + K) (mas ||= []).push(q); }
    if (mas) a = a.concat(mas); if (otros.size > 300) otros.clear(); otros.set(k, a); } return a; };

  // quien mueve o agrega algo de pie avisa aquí, y esos cuadros se vuelven a preguntar
  C.solidos.olvida = (x0, y0, x1, y1) => { for (let i = Math.floor(x0 / K); i <= Math.floor(x1 / K); i++) for (let j = Math.floor(y0 / K); j <= Math.floor(y1 / K); j++) { suyos.delete(i * 4096 + j); for (let e = -1; e < 2; e++) for (let f = -1; f < 2; f++) otros.delete((i + e) * 4096 + j + f); } };

  // contra(x, y, radio, z0, z1, fn): fn recibe cada cosa que toca el círculo, con la normal hacia afuera, cuánto se encimó y qué es (0 detiene, 1 se tumba, 2 coche parado, 3 poste, 4 coche de la ciudad en marcha). El objeto se reusa
  const T = { nx: 0, ny: 0, hondo: 0, que: 0, alto: 0, cosa: null };
  const caja = (x, y, R, bx, by, l, w, co, s, fn) => { const dx = x - bx, dy = y - by, u = dx * co + dy * s, v = dy * co - dx * s, au = Math.abs(u) - l, av = Math.abs(v) - w; if (au > R || av > R) return; let nu = 0, nv = 0, h;
    if (au <= 0 && av <= 0) { if (au > av) { nu = Math.sign(u) || 1; h = R - au; } else { nv = Math.sign(v) || 1; h = R - av; } } else { nu = au > 0 ? Math.sign(u) * au : 0; nv = av > 0 ? Math.sign(v) * av : 0; const d = Math.hypot(nu, nv); if (d >= R) return; nu /= d; nv /= d; h = R - d; }
    T.nx = nu * co - nv * s; T.ny = nu * s + nv * co; T.hondo = h; fn(T); };
  const contorno = (x, y, R, P, a, b, ox, oy, fn) => { let mejor = 1e9, qx = 0, qy = 0, dentro = false; for (let i = a, j = b - 1; i < b; j = i++) { const ax = ox + P[2 * j] / 16, ay = oy - P[2 * j + 1] / 16, bx = ox + P[2 * i] / 16, by = oy - P[2 * i + 1] / 16, ex = bx - ax, ey = by - ay, k = lim(((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey || 1), 0, 1), px = ax + ex * k, py = ay + ey * k, d = (x - px) ** 2 + (y - py) ** 2; if (d < mejor) { mejor = d; qx = px; qy = py; } if ((ay > y) !== (by > y) && x < ax + (y - ay) / ey * ex) dentro = !dentro; }
    const d = Math.sqrt(mejor); if (!dentro && d >= R || d < 1e-6) return; const g = dentro ? -1 : 1; T.nx = (x - qx) / d * g; T.ny = (y - qy) / d * g; T.hondo = R - d * g; fn(T); };
  const contra = (x, y, R, z0, z1, fn) => { const suelo = altura(x, y);
    for (const L of new Set([losaEn(x - R, y - R), losaEn(x + R, y - R), losaEn(x - R, y + R), losaEn(x + R, y + R)])) { if (!L || !L.g) continue; const I = L.g.solido ||= indice(L.g), n = ++I.turno, X = x - L.x, Y = L.y - y, i1 = lim((X + R) / K | 0, 0, N - 1), j1 = lim((Y + R) / K | 0, 0, N - 1);
      for (let j = lim((Y - R) / K | 0, 0, N - 1); j <= j1; j++) for (let i = lim((X - R) / K | 0, 0, N - 1); i <= i1; i++) for (let e = I.m[j * N + i]; e < I.m[j * N + i + 1]; e++) { const k = I.q[e]; if (I.visto[k] === n) continue; I.visto[k] = n; const h8 = k < I.nb ? I.D.h[k] : I.P.ph[k - I.nb], h = h8 * h8 / 256; if (z0 > suelo + h) continue; T.que = 0; T.alto = h; T.cosa = null;
        if (k < I.nb) { const D = I.D, a = D.an[k] * Math.PI / 256; caja(x, y, R, L.x + D.cx[k] / 32, L.y - D.cy[k] / 32, D.l[k] / 20, D.w[k] / 20, Math.cos(a), Math.sin(a), fn); } else contorno(x, y, R, I.P.xy, I.ini[k - I.nb], I.ini[k - I.nb + 1], L.x + 1000, L.y - 1000, fn); } }
    const vez = ++turno; if (C.solidos.length) for (let i = Math.floor((x - R - 6) / K); i <= Math.floor((x + R + 6) / K); i++) for (let j = Math.floor((y - R - 6) / K); j <= Math.floor((y + R + 6) / K); j++) for (const q of cuadra(i, j)) { if (q.visto === vez) continue; q.visto = vez; if (q.caido || z0 > suelo + q.h) continue; T.que = q.que; T.alto = q.h; T.cosa = q; q.que === 3 ? caja(x, y, R + q.l, q.x, q.y, 0, 0, 1, 0, fn) : caja(x, y, R, q.x, q.y, q.l, q.w, q.co, q.s, fn); }
    for (const q of J.cuerpos) { if (q.z > z1 || q.z + 1.4 < z0) continue; T.que = 4; T.alto = 1.4; T.cosa = q; caja(x, y, R, q.x, q.y, q.l, q.w, q.co, q.s, fn); } };

  // piso(x, y, z): a qué altura está el suelo para quien viene a la altura z. Los puentes cuentan sólo si ya se va sobre ellos
  const puentes = V.rutas.filter((r) => r.h && r.h.some((h) => h > .3)), sobre = [0, 0, 0, 0];
  const cercaDe = (r, x, y) => { let m = 1e9; for (let i = 0; i + 3 < r.p.length; i += 2) { const ax = r.p[i], ay = r.p[i + 1], ex = r.p[i + 2] - ax, ey = r.p[i + 3] - ay, k = lim(((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey || 1), 0, 1), d = Math.hypot(x - ax - ex * k, y - ay - ey * k); if (d < m) { m = d; sobre[0] = i / 2; sobre[1] = k; sobre[2] = ex; sobre[3] = ey; } } return m; };
  const piso = (x, y, z) => { const suelo = altura(x, y); let p = suelo; for (const r of puentes) { const c = r.caja; if (x < c[0] - 8 || x > c[2] + 8 || y < c[1] - 8 || y > c[3] + 8 || cercaDe(r, x, y) > V.MEDIO[r.clase] + .8) continue; const q = suelo + r.h[sobre[0]] + (r.h[sobre[0] + 1] - r.h[sobre[0]]) * sobre[1]; if (q > p && q < z + 1) p = q; } return p; };

  // calle(x, y): el punto más cercano de una calle para coches, a menos de 90 m, con su sentido y su nombre
  const calle = (x, y) => { let m = 90, s = null; for (const r of V.rutas) { const c = r.caja; if (x < c[0] - m || x > c[2] + m || y < c[1] - m || y > c[3] + m) continue; const d = cercaDe(r, x, y); if (d < m) { m = d; const l = Math.hypot(sobre[2], sobre[3]) || 1, i = sobre[0], dx = sobre[2] / l, dy = sobre[3] / l, o = r.uno ? 0 : Math.min(1.8, V.MEDIO[r.clase] / 2); s = { x: r.p[2 * i] + sobre[2] * sobre[1] + dy * o, y: r.p[2 * i + 1] + sobre[3] * sobre[1] - dx * o, dx, dy, clase: r.clase, nombre: V.J.nombres[r.nombre], d }; } } return s; };

  // rayo(a, b): qué parte del camino de a hasta b está libre, de 0 a 1
  const rayo = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = Math.ceil(l / .35); for (let i = 1; i <= n; i++) { const k = i / n, x = a[0] + (b[0] - a[0]) * k, y = a[1] + (b[1] - a[1]) * k, z = a[2] + (b[2] - a[2]) * k; let toca = z < altura(x, y) + .25; if (!toca) contra(x, y, .3, z, z, (T) => { if (T.que === 0) toca = true; }); if (toca) return (i - 1) / n; } return 1; };
  return { contra, piso, calle, rayo, listo: (x, y) => { const L = losaEn(x, y); return !L || !L.n || !!L.g; } };
};
