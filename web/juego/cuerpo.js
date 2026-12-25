// Cómo se mueve la gente: quien juega, quien pasa cerca y quien se cae. Los pies se plantan en el suelo y el cuerpo pasa por encima de ellos, así que no resbalan.
// Metros y radianes. Cada cuerpo se calcula en su propio marco: x al frente, y a su izquierda, z arriba, con el origen en el suelo.
window.__cuerpo = (() => {
  "use strict";
  const { PI, sin, cos, min, max, abs, sqrt, sign, atan2, exp } = Math, TAU = 2 * PI, G = PI / 180, lim = (x, a, b) => min(b, max(a, x)), sube = (a, b, x) => { x = lim((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, mez = (a, b, k) => a + (b - a) * k, vuelta = (a) => atan2(sin(a), cos(a)), sigue = (h, k) => 1 - exp(-h * k), dist = (x, y) => sqrt(x * x + y * y);
  const tabla = (T, x) => { let i = 1; while (i < T.length - 1 && T[i][0] < x) i++; const a = T[i - 1], b = T[i]; return mez(a[1], b[1], sube(a[0], b[0], x)); };
  // las medidas y los huesos son los de toda la gente (guadalajara-3d-personas.js)
  const { M, H, REPOSO, PADRE, NH } = window.__personas, MUSLO = M.cadera - M.rodilla, PIERNA = M.rodilla - M.tobillo, LARGA = MUSLO + PIERNA;

  // ---- la pose: lo que se le suma al paso, o lo que manda en su lugar ----
  // cadera: px pl pz (al frente, a la izquierda, arriba) y pi pr py (se inclina, se ladea a la derecha, gira a la izquierda); lo mismo el pecho (c) y la cabeza (h)
  // manos: L y R, medidas desde el hombro: x al frente, y hacia afuera, z arriba; bl y br, cuánto mandan sobre el vaivén (0 a 1); Lc y Rc abren el codo; Lm y Rm cierran la mano
  // cara: bo abre la boca, ce sube las cejas o las frunce (−1 a 1), oj abre el ojo (1 normal, 0 cerrado, 1.6 de susto), ox y oz hacia dónde miran los ojos (a la izquierda y arriba, −1 a 1)
  // pies: con kf en 1 van donde diga la pose: A el izquierdo y B el derecho: x al frente, y hacia afuera, z arriba y p la punta hacia abajo
  const CANALES = "px pl pz pi pr py ci cr cy hi hr hy Lx Ly Lz Rx Ry Rz bl br bo ce oj kf Ax Ay Az Ap Bx By Bz Bp Lc Rc Lm Rm ox oz".split(" "), CAN = Object.fromEntries(CANALES.map((c, i) => [c, i])), NC = CANALES.length;
  const NADA = new Float32Array(NC); for (const [c, v] of [["oj", 1], ["Lz", -.5], ["Rz", -.5], ["Ly", .03], ["Ry", .03], ["Ay", .1], ["By", .1]]) NADA[CAN[c]] = v;
  // cómo va la mano: hacia dónde los dedos (d) y la palma (p) (al frente, hacia afuera, arriba), si se mide desde el pecho (c) o desde el cuerpo, y qué tan cerrada (m)
  // 0 sigue al brazo · 1 ¡alto! · 2 en el piso · 3 palma arriba · 4 sobre una mesa · 5 agarra lo que tiene al frente · 6 el teléfono · 7 en la oreja o la boca · 8 cuelga una bolsa
  const PALMAS = [null, { d: [.25, 0, 1], p: [1, 0, -.25], c: 1, m: -.25 }, { d: [1, .35, -.05], p: [0, 0, -1], c: 0, m: -.3 }, { d: [.6, .8, .1], p: [0, 0, 1], c: 1, m: .05 }, { d: [1, -.15, 0], p: [0, 0, -1], c: 0, m: .05 }, { d: [1, -.25, .05], p: [-.25, -1, 0], c: 1, m: .72 }, { d: [.15, -.55, .8], p: [-.9, -.1, .35], c: 1, m: .35 }, { d: [-.25, -.2, .95], p: [-.2, -1, -.1], c: 1, m: .45 }, { d: [.1, .02, -1], p: [0, -1, 0], c: 0, m: .95 }];

  // ---- huesos: matrices de 3 × 3 por renglones, y dónde queda cada articulación. Son de quien se está calculando ----
  const R = Array.from({ length: NH }, () => new Float64Array(9)), P = Array.from({ length: NH }, () => new Float64Array(3)), t2 = new Float64Array(9), t3 = new Float64Array(9), VA = REPOSO.map((a, i) => { const b = REPOSO[PADRE[i]] || a; return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; });
  const por = (o, a, b) => { for (let i = 0; i < 9; i += 3) { const x = a[i], y = a[i + 1], z = a[i + 2]; o[i] = x * b[0] + y * b[3] + z * b[6]; o[i + 1] = x * b[1] + y * b[4] + z * b[7]; o[i + 2] = x * b[2] + y * b[5] + z * b[8]; } return o; };
  // giro (a la izquierda), inclina (la cabeza hacia adelante) y ladea (sube el lado izquierdo), en ese orden
  const giro = (o, g, i, l) => { const a = cos(g), b = sin(g), c = cos(i), d = sin(i), e = cos(l), f = sin(l); o[0] = a * c; o[1] = a * d * f - b * e; o[2] = a * d * e + b * f; o[3] = b * c; o[4] = b * d * f + a * e; o[5] = b * d * e - a * f; o[6] = -d; o[7] = c * f; o[8] = c * e; return o; };
  const lleva = (h, de) => { const q = R[de], a = P[de], p = P[h], v = VA[h], x = v[0], y = v[1], z = v[2]; p[0] = a[0] + q[0] * x + q[1] * y + q[2] * z; p[1] = a[1] + q[3] * x + q[4] * y + q[5] * z; p[2] = a[2] + q[6] * x + q[7] * y + q[8] * z; }, cuelga = (h, g, i, l) => { const de = PADRE[h]; por(R[h], R[de], giro(t2, g, i, l)); lleva(h, de); };
  const V = [0, 0, 0], hacia = (m, x, y, z) => { V[0] = m[0] * x + m[1] * y + m[2] * z; V[1] = m[3] * x + m[4] * y + m[5] * z; V[2] = m[6] * x + m[7] * y + m[8] * z; return V; };
  // dos direcciones en reposo y la que las cruza; orienta lleva la primera a (ux, uy, uz) y acerca la segunda a (nx, ny, nz)
  const marco = (u, n) => { const l = sqrt(u[0] ** 2 + u[1] ** 2 + u[2] ** 2), a = u.map((v) => v / l), k = a[0] * n[0] + a[1] * n[1] + a[2] * n[2]; let b = n.map((v, i) => v - k * a[i]); const m = sqrt(b[0] ** 2 + b[1] ** 2 + b[2] ** 2); b = b.map((v) => v / m); return [...a, ...b, a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; };
  const orienta = (o, F, ux, uy, uz, nx, ny, nz) => { let l = sqrt(ux * ux + uy * uy + uz * uz) || 1; ux /= l; uy /= l; uz /= l; l = nx * ux + ny * uy + nz * uz; nx -= l * ux; ny -= l * uy; nz -= l * uz; l = sqrt(nx * nx + ny * ny + nz * nz) || 1; nx /= l; ny /= l; nz /= l; const bx = uy * nz - uz * ny, by = uz * nx - ux * nz, bz = ux * ny - uy * nx;
    o[0] = ux * F[0] + nx * F[3] + bx * F[6]; o[1] = ux * F[1] + nx * F[4] + bx * F[7]; o[2] = ux * F[2] + nx * F[5] + bx * F[8]; o[3] = uy * F[0] + ny * F[3] + by * F[6]; o[4] = uy * F[1] + ny * F[4] + by * F[7]; o[5] = uy * F[2] + ny * F[5] + by * F[8]; o[6] = uz * F[0] + nz * F[3] + bz * F[6]; o[7] = uz * F[1] + nz * F[4] + bz * F[7]; o[8] = uz * F[2] + nz * F[5] + bz * F[8]; };
  // brazos y piernas: dos huesos que llegan a un punto con el codo o la rodilla hacia (nx, ny, nz)
  const TRAMO = {}; for (const h of [H.brazoI, H.brazoD, H.musloI, H.musloD]) { const [a, b, c] = [REPOSO[h], REPOSO[h + 1], REPOSO[h + 2]], u = b.map((v, i) => v - a[i]), w = c.map((v, i) => v - b[i]), n = [h > 14 ? 1 : -1, 0, 0]; TRAMO[h] = { a: sqrt(u[0] ** 2 + u[1] ** 2 + u[2] ** 2), b: sqrt(w[0] ** 2 + w[1] ** 2 + w[2] ** 2), F: marco(u, n), Q: marco(w, n) }; }
  const alcanza = (h, x, y, z, nx, ny, nz, estira) => { const T = TRAMO[h], s = P[h], k = P[h + 1], m = P[h + 2]; let ux = x - s[0], uy = y - s[1], uz = z - s[2]; const L = sqrt(ux * ux + uy * uy + uz * uz) || 1e-6, l = lim(L, abs(T.a - T.b) + .04, (T.a + T.b) * .9995), e = estira ? max(1, L / l) : 1; ux /= L; uy /= L; uz /= L; let g = nx * ux + ny * uy + nz * uz; nx -= g * ux; ny -= g * uy; nz -= g * uz; g = sqrt(nx * nx + ny * ny + nz * nz) || 1; nx /= g; ny /= g; nz /= g;
    const c = lim((T.a * T.a + l * l - T.b * T.b) / (2 * T.a * l), -1, 1), a = T.a * e * c, b = T.a * e * sqrt(1 - c * c); k[0] = s[0] + ux * a + nx * b; k[1] = s[1] + uy * a + ny * b; k[2] = s[2] + uz * a + nz * b; m[0] = s[0] + ux * l * e; m[1] = s[1] + uy * l * e; m[2] = s[2] + uz * l * e;
    orienta(R[h], T.F, k[0] - s[0], k[1] - s[1], k[2] - s[2], nx, ny, nz); orienta(R[h + 1], T.Q, m[0] - k[0], m[1] - k[1], m[2] - k[2], nx, ny, nz); return L; };
  // hacia dónde se dobla el codo si la mano va a (X, Y, Z), medidos desde el hombro: al frente, hacia afuera y arriba; abre lo separa del cuerpo
  const N = [0, 0, 0], dobla = (l, X, Y, Z, abre) => { const g = 1 / (sqrt(X * X + Y * Y + Z * Z) || 1), a = X * g, c = Y * g, z = Z * g, y = .35 + abre * (1 - sube(.3, .7, c)), s = y * c - .6 * z, e = -a - .6 - s * z; N[0] = z - s * a; N[1] = l * (y - s * c); N[2] = e > 0 && z < 0 ? e * .3 : e; return N; };
  // un brazo parado y derecho: deja en o el codo y la muñeca
  const tiende = (l, X, Y, Z, abre, o) => { const h = l > 0 ? H.brazoI : H.brazoD, s = P[h], u = sube(-.08, .40, Z), r = REPOSO[h]; s[0] = r[0]; s[1] = r[1] - l * .022 * u; s[2] = r[2] + .055 * u; dobla(l, X, Y, Z, abre); alcanza(h, s[0] + X * 1.02, s[1] + l * (Y + .02) * 1.02, s[2] + Z * 1.02, N[0], N[1], N[2]); o[0] = P[h + 1]; o[1] = P[h + 2]; };
  const MANO = [1, -1].map((l) => marco([.09, l * .068, -.99], [0, -l, 0]));
  // gira un hueso sobre el eje (x, y, z), que mide uno
  const tuerce = (m, x, y, z, a) => { const c = cos(a), s = sin(a), d = 1 - c; t2[0] = c + x * x * d; t2[1] = x * y * d - z * s; t2[2] = x * z * d + y * s; t2[3] = x * y * d + z * s; t2[4] = c + y * y * d; t2[5] = y * z * d - x * s; t2[6] = x * z * d - y * s; t2[7] = y * z * d + x * s; t2[8] = c + z * z * d; t3.set(m); por(m, t2, t3); };

  // por velocidad: zancadas por segundo, parte del ciclo con el pie en el suelo, y ancho entre pies
  const Q = {}, ritmo = (v, o = {}) => { const c = sube(1.95, 2.7, v), an = .66 + .235 * min(v, 2.2), co = 1.12 + .075 * v; o.c = c; o.f = mez(max(.78, an), co, c); o.s = mez(.60, lim(.44 - .028 * v, .24, .5), c); o.ancho = mez(mez(.095, .046, sube(.2, 1, v)), .026, c); return o; };
  // cuánto se levanta el talón según lo que ya se adelantó la cadera
  const TALON = [[.12, 0], [.20, 3 * G], [.28, 8 * G], [.375, 21 * G], [.45, 41 * G], [.527, 64 * G], [.60, 74 * G]];
  // el tobillo de un pie plantado, con el talón o la punta arriba: gira sobre la bola o sobre el talón, que no se mueven. e es la talla
  const tobillo = (o, x, y, z, r, c, e) => { const q = c > 0 ? M.bola : M.talon, a = (q - q * cos(c) + M.tobillo * sin(c)) * e; o[0] = x + sin(r) * a; o[1] = y + cos(r) * a; o[2] = z + (q * sin(c) + M.tobillo * cos(c)) * e; return o; };
  const A = [0, 0, 0], B = [0, 0, 0], O = [[0, 0, 0], [0, 0, 0]], on = (f, d, m) => cos(TAU * m * (f - d)), tanL = (a) => sin(a) / max(.3, cos(a));
  // AG: a dónde va cada mano, vista desde el cuerpo, y cuánto manda. guino cierra el ojo un instante de cada vuelta
  const AG = [[0, 0, 0, 0], [0, 0, 0, 0]], guino = (x, a) => { x %= 1; return x < a ? sin(PI * x / a) : 0; }; let serie = 0;

  // ---- un cuerpo ----
  // suelo(x, y, z) dice a qué altura se pisa. yo trae x, y, z, vx, vy, r (0 al norte, crece al oriente) y w. talla: 1 mide 1.74 m; testa agranda la cabeza (los niños)
  const nuevo = (suelo, { talla: e = 1, testa = 1, cara = 1 } = {}) => {
    const huesos = new Float32Array(NH * 12), re = sqrt(e);
    // un pie: el marco en que está plantado (x, y, z bajo el tobillo y su rumbo) y, si va en el aire, de dónde salió
    const pie = (l) => ({ l, x: 0, y: 0, z: 0, r: 0, rr: 0, aire: false, w: 0, dur: .4, t: 9, fi: 0, cab: 0, baja: 0, sx: 0, sy: 0, sz: 0, sr: 0, sc: 0, svx: 0, svy: 0, svz: 0, vx: 0, vy: 0, vz: 0, bx: NaN, by: 0, bz: 0, tx: 0, ty: 0, tz: 0, tr: 0, g: 0, pu: 0, largo: 0 }), palma = () => ({ k: 0, m: 0, d: [1, 0, 0], p: [0, -1, 0], c: 0 });
    const S = { talla: e, testa, cara, pies: [pie(1), pie(-1)], palmas: [palma(), palma()], f: 0, t: 0, v: 0, va: 0, af: 0, al: 0, k: 0, corre: 0, quieto: 9, alt: 0, dz: 0, z0: 0, aliento: 0, mira: 0, miraZ: 0, cola: 0, colaY: 0, vCola: 0, vColaY: 0, panoF: 0, panoA: 0, falda: 0, azar: serie++ * .618 % 1, toma: [null, null], base: [0, 0, 0] };
    const planta = (p, yo, x, y, r) => { p.x = p.tx = x; p.y = p.ty = y; p.r = p.tr = r; p.z = suelo(x, y, yo.z); p.aire = false; p.w = 0; p.t = 9; p.cab = p.baja = 0; p.bx = NaN; p.vx = p.vy = p.vz = 0; };
    const pon = (yo) => { S.f = S.v = S.va = S.af = S.al = S.k = S.corre = S.alt = S.dz = 0; S.quieto = 9; S.z0 = yo.z; const s = sin(yo.r) * e, c = cos(yo.r) * e; for (const p of S.pies) planta(p, yo, yo.x - c * p.l * .095 + s * p.l * .02, yo.y + s * p.l * .095 + c * p.l * .02, yo.r - p.l * .12); };
    const despega = (p, dur) => { tobillo(A, p.x, p.y, p.z, p.r, p.cab, e); p.aire = true; p.w = 0; p.dur = dur; p.sx = A[0]; p.sy = A[1]; p.sz = A[2]; p.sr = p.r; p.sc = p.cab; p.svx = p.vx; p.svy = p.vy; p.svz = p.vz; };
    // con qué ángulo llega el talón
    const llega = () => -mez(5, mez(21, 6, S.corre), min(1, S.v / 1.3)) * G;
    // qué tan lejos está un pie de donde descansaría
    const falta = (p, yo, sr, cr) => dist(yo.x - (cr * .098 - sr * .022) * p.l * e - p.x, yo.y + (sr * .098 + cr * .022) * p.l * e - p.y) / e + abs(vuelta(yo.r - p.l * .12 - p.r)) * .16;

    // un paso del reloj: adelanta la zancada y planta o levanta los pies. pide es hacia dónde y qué tan rápido se quiere ir; q, la pose, por si es ella quien manda en los pies
    const paso = (h, yo, pide, q) => {
      const v = dist(yo.vx, yo.vy), sr = sin(yo.r), cr = cos(yo.r), I = S.pies[0], D = S.pies[1]; S.t += h; S.v = v / re; ritmo(S.v, Q); const zan = Q.f / re; S.corre = Q.c;
      if (q && q[23] > .5) { for (const p of S.pies) { const i = p.l > 0 ? 24 : 28, x = q[i] * e, y = p.l * q[i + 1] * e; planta(p, yo, yo.x + sr * x - cr * y, yo.y + cr * x + sr * y, yo.r - p.l * .12); } S.k = S.va = S.dz = 0; S.quieto = 9; S.z0 = yo.z; return; }
      const enAire = I.aire || D.aire, va = v > .12 || pide.v > .05, vf = yo.vx * sr + yo.vy * cr, af = (vf - S.va) / h, al = v * (yo.w || 0); S.va = vf; S.af += (lim(af, -9, 9) - S.af) * sigue(h, 9); S.al += (lim(al, -9, 9) - S.al) * sigue(h, 9);
      S.k += ((va ? 1 : 0) - S.k) * sigue(h, va ? 7 : 6); S.dz = (S.dz + yo.z - S.z0) * (1 - sigue(h, 11)); S.z0 = yo.z;
      if (va && S.quieto > 0) { const s = sin(pide.r), c = cos(pide.r); if (!enAire) S.f = ((I.x - D.x) * s + (I.y - D.y) * c <= 0 ? 0 : .5) + Q.s + .001; S.quieto = 0; } // arranca con el pie que quedó más atrás
      if (!va) S.quieto += h;
      if (va || enAire) S.f = (S.f + max(zan, va ? .8 / re : 1.05) * h) % 1;
      I.fi = S.f; D.fi = (S.f + .5) % 1;
      for (let i = 0; i < 2; i++) { const p = S.pies[i], otro = S.pies[1 - i];
        if (!p.aire) {
          p.t += h; const sp = sin(p.r), cp = cos(p.r), an = (yo.x - p.x) * sp + (yo.y - p.y) * cp, g = vuelta(yo.r - p.r);
          // recién plantado baja la punta; después sube el talón
          p.cab = p.t < .13 && p.baja ? p.baja * (1 - sube(0, .11, p.t)) : tabla(TALON, an / e - .06 * abs(g)); if (p.t >= .13) p.baja = 0;
          if (abs(g) > .75) { const bx = p.x + sp * M.bola * e, by = p.y + cp * M.bola * e; p.r = vuelta(p.r + (abs(g) - .75) * sign(g)); p.x = bx - sin(p.r) * M.bola * e; p.y = by - cos(p.r) * M.bola * e; p.cab = max(p.cab, .10); }
          tobillo(B, p.x, p.y, p.z, p.r, p.cab, e); if (p.bx === p.bx) { p.vx = (B[0] - p.bx) / h; p.vy = (B[1] - p.by) / h; p.vz = (B[2] - p.bz) / h; } p.bx = B[0]; p.by = B[1]; p.bz = B[2];
          if (va && p.fi >= Q.s && p.fi < .97 && (!otro.aire || Q.c > .3) || va && dist(yo.x - p.x, yo.y - p.y) > .74 * e && !otro.aire) despega(p, (1 - Q.s) / zan);
          else if (!va && !otro.aire && S.quieto > .02) { const d = falta(p, yo, sr, cr); if (d > .07 && d >= falta(otro, yo, sr, cr)) despega(p, .30 + min(.14, d * .2)); } // quieto: los pies se acomodan de uno en uno
        } else {
          const queda = (1 - p.w) * p.dur; if (va) p.dur = mez(p.dur, (1 - Q.s) / zan, sigue(h, 8)); p.w = min(1, p.w + h / p.dur); const k = va ? 1 : 0, T = Q.s / zan * .42 * k, dvx = sin(pide.r) * pide.v, dvy = cos(pide.r) * pide.v, u = exp(-queda * 7), a = (1 - u) / 7, x = yo.x + dvx * queda + (yo.vx - dvx) * a + (dvx + (yo.vx - dvx) * u) * T, y = yo.y + dvy * queda + (yo.vy - dvy) * a + (dvy + (yo.vy - dvy) * u) * T, r = yo.r + vuelta((pide.v > .05 ? pide.r : yo.r) - yo.r) * min(1, queda * 5);
          const sp = sin(r), cp = cos(r), d = p.l * (va ? Q.ancho : .098) * e, b = va ? 0 : p.l * .022 * e, tx = x + sp * b - cp * d, ty = y + cp * b + sp * d, tr = r - p.l * mez(.12, .09, k), s = p.w < .01 ? 1 : sigue(h, 30) * (1 - sube(.82, .96, p.w));
          if (s === 1) { p.tx = tx; p.ty = ty; p.tr = tr; } else { p.tx += (tx - p.tx) * s; p.ty += (ty - p.ty) * s; p.tr += vuelta(tr - p.tr) * s; } p.tz = suelo(p.tx, p.ty, yo.z);
          if (p.w >= 1) { p.aire = false; p.t = p.w = 0; p.x = p.tx; p.y = p.ty; p.z = p.tz; p.r = p.tr; p.baja = p.cab = llega(); p.bx = NaN; if (va && (S.f + (p.l > 0 ? 0 : .5)) % 1 > .5) S.f = p.l > 0 ? 0 : .5; }
        } }
    };

    // en el aire: del despegue al siguiente apoyo, con la punta libre del suelo
    const vuela = (p, o) => { const w = p.w, c = S.corre, k = min(1, S.v / 1.3), fin = llega(), q = tobillo(B, p.tx, p.ty, p.tz, p.tr, fin, e), D = p.dur, w2 = w * w, w3 = w2 * w, h00 = 2 * w3 - 3 * w2 + 1, h10 = (w3 - 2 * w2 + w) * D, h01 = 3 * w2 - 2 * w3, h11 = (w3 - w2) * D, sale = mez(.55, 1, k);
      o[0] = h00 * p.sx + h10 * lim(p.svx, -4, 7) * sale + h01 * q[0] + h11 * S.va * .4 * sin(p.tr); o[1] = h00 * p.sy + h10 * lim(p.svy, -4, 7) * sale + h01 * q[1] + h11 * S.va * .4 * cos(p.tr);
      const lomo = mez(mez(.030, .070, k), .20 + .035 * S.v, c) * e; o[2] = h00 * p.sz + h10 * lim(p.svz, -1, 3) + h01 * q[2] - h11 * .25 * k * mez(1, 3.2, c) + lomo * w2 * (1 - w) * (1 - w) * mez(45.6 * (1 - w) * (1 - w), 16 * (1.5 - w), c);
      const pico = max(p.sc + .12 * k + .55 * c, 0); p.cab = w < .14 ? mez(p.sc, pico, sube(0, .14, w)) : mez(pico, fin, sube(.10, mez(.84, 1.02, c), w)); p.rr = p.sr + vuelta(p.tr - p.sr) * sube(.05, .9, w);
      // lo más bajo de la suela no toca el piso
      const piso = mez(p.sz - M.tobillo * e, p.tz, w), sa = sin(p.cab), baja = min(-M.punta * .92 * sa, -M.talon * sa) - M.tobillo * cos(p.cab), libre = .022 * sube(0, .25, w) * sube(1, .8, w), z = (w < .3 ? max(p.tz, min(p.tz, piso)) : p.tz) + (libre - baja) * e; if (o[2] < z) o[2] = z; return o; };

    // la postura de este cuadro. q es la pose; oI y oD, cómo va cada mano (PALMAS)
    const postura = (dt, yo, q = NADA, oI = 0, oD = 0) => {
      const kf = lim(q[23], 0, 1), libre = 1 - kf, v = S.v, c = S.corre, k = S.k * min(1, v / 1.35) * libre, f = S.f, s = ritmo(v, Q).s, T = S.t, quieta = 1 - S.k, sopla = sin(T * (1.5 + 2 * S.aliento)) * (.5 + S.aliento), pi = q[3], ci = q[6], cae = ci + pi, sr = sin(yo.r), cr = cos(yo.r);
      const avanza = (lim(S.af / 9.81, -.45, .45) * .42 + mez(.02, .055, k) + c * (.05 + .012 * v)) * libre, ladea = lim(S.al / 9.81, -.4, .4) * .55 * libre;
      // cadera: baja con los dos pies en el suelo, sube al pasar sobre el que carga; corriendo, al revés
      const camina = -.0015 - .0255 * k + .019 * k * on(f, .30, 2), trota = -.045 - .036 * on(f, s / 2, 2), oz = mez(camina, trota, c) * libre + .003 * quieta * sopla, vaiven = (mez(.021 * k * on(f, .30, 1), .010 * on(f, s / 2, 1), c) + quieta * .012 * sin(T * .55)) * libre, ax = tanL(avanza) * .30 + q[0], ay = vaiven - tanL(ladea) * .55 + q[1];
      // los pies, vistos desde el cuerpo
      for (let i = 0; i < 2; i++) { const p = S.pies[i], o = O[i], n = i ? 28 : 24; if (kf < 1) { if (p.aire) vuela(p, o); else { tobillo(o, p.x, p.y, p.z, p.r, p.cab, e); p.rr = p.r; } const x = (o[0] - yo.x) / e, y = (o[1] - yo.y) / e; o[0] = x * sr + y * cr; o[1] = y * sr - x * cr; o[2] = (o[2] - yo.z) / e; p.g = -vuelta(p.rr - yo.r); p.pu = p.cab; } else p.g = p.pu = 0;
        if (kf > 0) { tobillo(A, q[n], 0, q[n + 2], PI / 2, q[n + 3], 1); o[0] = mez(o[0], A[0], kf); o[1] = mez(o[1], p.l * q[n + 1], kf); o[2] = mez(o[2], A[2], kf); p.g = mez(p.g, p.l * .2, kf); p.pu = mez(p.pu, q[n + 3], kf); } }
      const gp = mez(-.075 * k * on(f, 0, 1), -.13 * on(f, -.04, 1) * libre, c), lp = (mez(.065 * k * on(f, .18, 1), .05 * on(f, s / 2, 1), c) + quieta * .02 * sin(T * .55)) * libre - ladea * .6, R0 = R[0], P0 = P[0]; giro(R0, gp + q[5], .05 * libre + avanza * .5 + pi, lp - q[4]);
      // que las piernas alcancen
      let alto = M.cadera - S.dz / e + oz + q[2]; if (kf < 1) for (let i = 0; i < 2; i++) { const p = S.pies[i], o = O[i], y = p.l * M.medio, d = dist(o[0] - ax - R0[1] * y, o[1] - ay - R0[4] * y), l = LARGA * (.994 + .0045 * quieta), m = o[2] + sqrt(max(.02, l * l - d * d)) - R0[7] * y, u = (p.aire ? max(sube(.12, 0, p.w), sube(.78, .97, p.w)) : 1) * libre; if (u && m < alto) alto = mez(alto, m, u); }
      if (!(S.alt > 0) || dt <= 0) S.alt = alto; S.alt += (alto - S.alt) * sigue(max(dt, 1e-4), (alto < S.alt ? 26 : 12) + 30 * k); if (S.alt > alto + .012) S.alt = alto + .012;
      const zc = REPOSO[0][2] - M.cadera; P0[0] = ax + R0[2] * zc; P0[1] = ay + R0[5] * zc; P0[2] = S.alt + R0[8] * zc;
      // tronco: el pecho gira al revés que la cadera y la cabeza se queda derecha. Lo que no alcanza a voltear la cabeza lo voltea el pecho
      const gt = mez(.10 * k * on(f, .02, 1), .20 * on(f, 0, 1) * libre, c), mira = lim(S.mira, -1.05, 1.05), resto = lim(S.mira - mira, -.7, .7); cuelga(1, -gp * .5 + gt * .4 + q[8] * .4, avanza * .35 - .02 + ci * .45, -lp * .75 - q[7] * .5); cuelga(2, -gp * .5 + gt * .6 + q[8] * .6 + resto, avanza * .25 - .035 + .012 * sopla + ci * .55, -lp * .35 - q[7] * .5);
      cuelga(3, -gt * .5 + mira * .4 + q[11] * .4, .10 - avanza * .35 + q[9] * .4 - cae * .14, ladea * .3 - q[10] * .4); cuelga(4, -gt * .5 + mira * .6 + q[11] * .6, -.10 - avanza * .55 + S.miraZ + q[9] * .6 - cae * .21, ladea * .3 - q[10] * .6); if (testa !== 1) for (let i = 0; i < 9; i++) R[4][i] *= testa;
      for (let i = 0; i < 2; i++) { const t = S.toma[i], o = AG[i]; o[3] = t ? lim(t.k ?? 1, 0, 1) : 0; if (t) { const x = (t.x - yo.x) / e, y = (t.y - yo.y) / e; o[0] = x * sr + y * cr; o[1] = y * sr - x * cr; o[2] = (t.z - yo.z) / e; } }
      for (let i = 0; i < 2; i++) brazo(dt, i, q, i ? oD : oI, i ? on(f, .53, 1) : on(f, .03, 1), i ? on(f, .60, 1) : on(f, .10, 1), k, c, v);
      // cara: cada parte se corre un poco junto con la cabeza
      const g = cara, bo = lim(q[20], 0, 1.2), ce = lim(q[21], -1, 1), oj = q[22] * (1 - max(guino(T * .23 + S.azar, .028), guino(T * .137 + S.azar * 3, .0165)));
      if (dt > 0) { const h = min(dt, .04), a = lim(.03 * v + .05 * S.af, -.12, .6) + .07 * k * on(f, .25, 2), b = lim(-(yo.w || 0) * .12, -.5, .5) + .06 * k * on(f, .3, 1); S.vCola += ((a - S.cola) * 81 - S.vCola * 6.3) * h; S.cola = max(S.cola + S.vCola * h, -.16); S.vColaY += ((b - S.colaY) * 81 - S.vColaY * 6.3) * h; S.colaY += S.vColaY * h; }
      corre(H.parpado, .0006 * g, 0, (oj < 1 ? (max(oj, 0) - 1) * .0128 : min(oj - 1, .8) * .0056) * g); corre(H.boca, -.004 * bo * g, 0, -.0135 * bo * g); corre(H.ceja, 0, 0, (ce > 0 ? ce * .0085 : ce * .0050) * g); corre(H.sien, 0, 0, (ce > 0 ? ce * .0065 : -ce * .0012) * g); cuelga(H.mirada, lim(q[36] || 0, -1, 1) * .058, 0, 0); hacia(R[4], 0, 0, lim(q[37] || 0, -1, 1) * .0030 * g); for (let i = 0; i < 3; i++) P[H.mirada][i] += V[i]; cuelga(H.cola, 0, S.cola, S.colaY);
      // piernas
      for (let i = 0; i < 2; i++) { const p = S.pies[i], h = i ? H.musloD : H.musloI, o = O[i], y = p.l * M.medio, z = -zc, Pc = P[h], Pp = P[h + 2]; Pc[0] = P0[0] + R0[1] * y + R0[2] * z; Pc[1] = P0[1] + R0[4] * y + R0[5] * z; Pc[2] = P0[2] + R0[7] * y + R0[8] * z;
        const a = p.g * .55 + p.l * .03; p.largo = alcanza(h, o[0], o[1], o[2], mez(cos(a), 1, kf), mez(sin(a), p.l * .22, kf), (.65 - max(0, pi) * .5) * kf, true); giro(R[h + 2], p.g, p.pu, 0); Pp[0] = o[0]; Pp[1] = o[1]; Pp[2] = o[2]; cuelga(h + 3, 0, -min(max(0, p.pu) * (p.aire && kf < .5 ? 1 - sube(0, .22, p.w) : 1), 1.05), 0); }
      // la falda y el mandil: el muslo más adelantado empuja el paño de enfrente y el que se queda, el de atrás. La falda (S.falda: 1; larga, 2) tiene su holgura, y a la larga también la empujan las espinillas. La tela regresa sola, un poco después
      { let a = -9, b = 9, d = 0; const f = S.falda, suelto = (x) => f ? x - lim(x, -.15, .15) : x; for (let i = 0; i < 2; i++) { const h = i ? H.musloD : H.musloI, p = P[h], k = P[h + 1], t = P[h + 2], x = k[0] - p[0], y = k[1] - p[1], z = k[2] - p[2], u = x * R0[0] + y * R0[3] + z * R0[6], w = x * R0[2] + y * R0[5] + z * R0[8], m = atan2(u, -w); a = max(a, suelto(m)); b = min(b, suelto(m)); d += i ? -m : m;
          if (f > 1) { const x = (t[0] - k[0]) * .62, y = (t[1] - k[1]) * .62, z = (t[2] - k[2]) * .62, U = u + x * R0[0] + y * R0[3] + z * R0[6], W = w + x * R0[2] + y * R0[5] + z * R0[8]; if (W < -.3) { a = max(a, atan2(U + .05, -W) - .257); b = min(b, .243 - atan2(.065 - U, -W)); } } }
        const s = dt > 0 ? sigue(dt, 9) : 1; S.panoF = max(a - .02, S.panoF + (a - S.panoF) * s); S.panoA = min(b + .04, S.panoA + (b - S.panoA) * s); d = lim(d * -.22, -.2, .2); cuelga(H.panoF, d, -S.panoF, 0); cuelga(H.panoA, d, -S.panoA, 0); }
      for (let h = 0; h < NH; h++) { const r = R[h], p = P[h], b = REPOSO[h], o = 12 * h; for (let i = 0; i < 3; i++) { const x = r[3 * i], y = r[3 * i + 1], z = r[3 * i + 2]; huesos[o + 4 * i] = x; huesos[o + 4 * i + 1] = y; huesos[o + 4 * i + 2] = z; huesos[o + 4 * i + 3] = p[i] - x * b[0] - y * b[1] - z * b[2]; } }
      S.base[0] = yo.x; S.base[1] = yo.y; S.base[2] = yo.z; return huesos; };
    const corre = (h, x, y, z) => { R[h].set(R[4]); lleva(h, 4); hacia(R[4], x, y, z); P[h][0] += V[0]; P[h][1] += V[1]; P[h][2] += V[2]; };

    // un brazo: va contra su pierna y el codo cierra al ir al frente. Encima, la mano que pida la pose. w y wc: por dónde va el vaivén
    const brazo = (dt, i, q, o, w, wc, k, c, v) => { w = -w; wc = -wc; const l = i ? -1 : 1, b = i ? H.brazoD : H.brazoI, sw = mez(.04 + (-.11 + .33 * w) * k, -.20 + (.62 + .03 * v) * w, c), ab = mez(-.055 + .02 * k, .10, c), codo = mez(.20 + (.03 + .40 * (wc * .5 + .5)) * k, 1.62 + .22 * w, c), tw = mez(.10, .34 + .20 * w, c), ag = AG[i], ka = ag[3], m = max(lim(q[18 + i], 0, 1), ka), Ra = R[b + 1], Rm = R[b + 2], Pb = P[b], Pa = P[b + 1], Pm = P[b + 2], pecho = R[2];
      cuelga(b, l * -tw * .4, -sw, l * ab); cuelga(b + 1, l * -tw, -codo, 0); lleva(b + 2, b + 1);
      if (m > .004) { let X = q[12 + 3 * i], Y = q[13 + 3 * i], Z = q[14 + 3 * i]; const n = 1 - m;
        // la palma toca el punto: de ahí a la muñeca, y a como se miden las manos
        if (ka > .004) { const pa = S.palmas[i], g = ka / m; let dx = ag[0] - Pb[0], dy = ag[1] - Pb[1], dz = ag[2] - Pb[2], px = 0, py = 0, pz = 0; if (pa.k > .3) { if (pa.c) { hacia(pecho, pa.p[0], l * pa.p[1], pa.p[2]); px = V[0]; py = V[1]; pz = V[2]; hacia(pecho, pa.d[0], l * pa.d[1], pa.d[2]); dx = V[0]; dy = V[1]; dz = V[2]; } else { dx = pa.d[0]; dy = l * pa.d[1]; dz = pa.d[2]; px = pa.p[0]; py = l * pa.p[1]; pz = pa.p[2]; } }
          const a = .078 / (sqrt(dx * dx + dy * dy + dz * dz) || 1), b = .022 / (sqrt(px * px + py * py + pz * pz) || 1), x = ag[0] - dx * a - px * b - Pb[0], y = ag[1] - dy * a - py * b - Pb[1], z = ag[2] - dz * a - pz * b - Pb[2]; X = mez(X, (pecho[0] * x + pecho[3] * y + pecho[6] * z) / 1.02, g); Y = mez(Y, l * (pecho[1] * x + pecho[4] * y + pecho[7] * z) / 1.02 - .02, g); Z = mez(Z, (pecho[2] * x + pecho[5] * y + pecho[8] * z) / 1.02, g); }
        const u = m * sube(-.08, .40, Z); if (ka > .004) { Y += .0216 * u * ka / m; Z -= .0539 * u * ka / m; }
        // el codo de ahora, medido desde la línea del hombro a la muñeca
        let ex = Pa[0] - Pb[0], ey = Pa[1] - Pb[1], ez = Pa[2] - Pb[2], wx = Pm[0] - Pb[0], wy = Pm[1] - Pb[1], wz = Pm[2] - Pb[2], d = (ex * wx + ey * wy + ez * wz) / (wx * wx + wy * wy + wz * wz || 1); ex -= wx * d; ey -= wy * d; ez -= wz * d; d = n / (sqrt(ex * ex + ey * ey + ez * ez) || 1); wx = Pm[0] * n; wy = Pm[1] * n; wz = Pm[2] * n;
        // con la mano en alto también sube el hombro
        hacia(pecho, 0, l * -.022 * u, .055 * u); Pb[0] += V[0]; Pb[1] += V[1]; Pb[2] += V[2]; hacia(pecho, X * 1.02, l * (Y + .02) * 1.02, Z * 1.02); wx += (Pb[0] + V[0]) * m; wy += (Pb[1] + V[1]) * m; wz += (Pb[2] + V[2]) * m; dobla(l, X, Y, Z, q[32 + i]); hacia(pecho, N[0], N[1], N[2]); alcanza(b, wx, wy, wz, ex * d + V[0] * m, ey * d + V[1] * m, ez * d + V[2] * m); }
      por(Rm, Ra, giro(t2, 0, -.08 - .06 * w * k, l * -.05));
      // hacia dónde va la palma: se acerca poco a poco a lo que se le pide y el antebrazo tuerce la mitad
      const pa = S.palmas[i], de = o && o.d ? o : PALMAS[o], s = dt > 0 ? sigue(dt, 11) : 1; pa.k += ((de && m > .3 ? 1 : 0) - pa.k) * s; pa.m += ((de ? de.m : 0) - pa.m) * s; if (de) { const j = pa.k < .02 ? 1 : s; for (let a = 0; a < 3; a++) { pa.d[a] += (de.d[a] - pa.d[a]) * j; pa.p[a] += (de.p[a] - pa.p[a]) * j; } pa.c = de.c; }
      if (pa.k > .01) { const F = MANO[i], base = pa.c ? pecho : R[0], j = pa.k, n = 1 - j; hacia(Rm, F[0], F[1], F[2]); let dx = V[0] * n, dy = V[1] * n, dz = V[2] * n; hacia(Rm, F[3], F[4], F[5]); const ox = V[0], oy = V[1], oz = V[2]; let px = ox * n, py = oy * n, pz = oz * n;
        if (pa.c) { hacia(base, pa.d[0], l * pa.d[1], pa.d[2]); dx += V[0] * j; dy += V[1] * j; dz += V[2] * j; hacia(base, pa.p[0], l * pa.p[1], pa.p[2]); px += V[0] * j; py += V[1] * j; pz += V[2] * j; } else { dx += pa.d[0] * j; dy += l * pa.d[1] * j; dz += pa.d[2] * j; px += pa.p[0] * j; py += l * pa.p[1] * j; pz += pa.p[2] * j; } orienta(Rm, F, dx, dy, dz, px, py, pz);
        // cuánto giró la palma alrededor del antebrazo
        let ux = Pm[0] - Pa[0], uy = Pm[1] - Pa[1], uz = Pm[2] - Pa[2]; const L = sqrt(ux * ux + uy * uy + uz * uz) || 1; ux /= L; uy /= L; uz /= L; hacia(Rm, F[3], F[4], F[5]); const a = ox * ux + oy * uy + oz * uz, a2 = V[0] * ux + V[1] * uy + V[2] * uz, x1 = ox - a * ux, y1 = oy - a * uy, z1 = oz - a * uz, x2 = V[0] - a2 * ux, y2 = V[1] - a2 * uy, z2 = V[2] - a2 * uz, se = (y1 * z2 - z1 * y2) * ux + (z1 * x2 - x1 * z2) * uy + (x1 * y2 - y1 * x2) * uz, co = x1 * x2 + y1 * y2 + z1 * z2; if (se * se + co * co > .01) tuerce(Ra, ux, uy, uz, atan2(se, co) * .5); }
      const puno = lim(q[34 + i] || 0, 0, 1), cierra = pa.k * pa.m; cuelga(b + 3, 0, 0, l * -mez(mez(.30, .95, c) + cierra * 1.1, 1.45, puno)); cuelga(b + 4, 0, 0, l * -mez(mez(.38, 1.25, c) + cierra * 1.2, 1.55, puno)); };

    // dónde queda en el mundo un punto del cuerpo: (x, y, z) en reposo, pegado al hueso h
    const donde = (o, yo, h, x, y, z) => { const i = 12 * h, a = (huesos[i] * x + huesos[i + 1] * y + huesos[i + 2] * z + huesos[i + 3]) * e, b = (huesos[i + 4] * x + huesos[i + 5] * y + huesos[i + 6] * z + huesos[i + 7]) * e, s = sin(yo.r), c = cos(yo.r); o[0] = yo.x + a * s - b * c; o[1] = yo.y + a * c + b * s; o[2] = yo.z + (huesos[i + 8] * x + huesos[i + 9] * y + huesos[i + 10] * z + huesos[i + 11]) * e; return o; };
    // lo mismo, pero dejando los huesos en fuera, a partir de desde: renglones listos para la textura de posturas (guadalajara-3d-personas.js)
    const coloca = (q, fuera, yo, dt = 0, oI = 0, oD = 0, desde = 0) => { fuera.set(postura(dt, yo, q, oI, oD), desde); return fuera; };
    return { S, huesos, pon, paso, postura, coloca, donde };
  };

  return { M, H, REPOSO, NH, CANALES, CAN, NC, NADA, PALMAS, R, P, tiende, nuevo, ritmo, lim, sube, mez, vuelta, sigue };
})();
