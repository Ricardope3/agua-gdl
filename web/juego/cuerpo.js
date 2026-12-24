// El cuerpo de quien juega: huesos, piel y ropa, y cómo se mueve. Los pies se plantan en el suelo y el cuerpo pasa por encima de ellos, así que no resbalan.
// Metros y radianes. El cuerpo en reposo está de pie en el origen: x al frente, y a su izquierda, z arriba.
window.__cuerpo = (() => {
  "use strict";
  const { PI, sin, cos, min, max, abs, hypot, sqrt, sign, atan2, acos, exp } = Math, lim = (x, a, b) => min(b, max(a, x)), sube = (a, b, x) => { x = lim((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, mez = (a, b, k) => a + (b - a) * k, vuelta = (a) => atan2(sin(a), cos(a)), sigue = (h, k) => 1 - exp(-h * k), G = PI / 180;
  const tabla = (T, x) => { let i = 1; while (i < T.length - 1 && T[i][0] < x) i++; const [a, p] = T[i - 1], [b, q] = T[i]; return mez(p, q, sube(a, b, x)); };

  // las medidas, los huesos y la malla son los de toda la gente (guadalajara-3d-personas.js)
  const { M, H, HUESOS, REPOSO, NH } = window.__personas, MUSLO = M.cadera - M.rodilla, PIERNA = M.rodilla - M.tobillo, LARGA = MUSLO + PIERNA;

  // ---- matrices de 3 × 3 por renglones, en un arreglo de 9 ----
  const por = (o, a, b) => { for (let i = 0; i < 3; i++) { const x = a[3 * i], y = a[3 * i + 1], z = a[3 * i + 2]; o[3 * i] = x * b[0] + y * b[3] + z * b[6]; o[3 * i + 1] = x * b[1] + y * b[4] + z * b[7]; o[3 * i + 2] = x * b[2] + y * b[5] + z * b[8]; } return o; };
  // giro (a la izquierda), inclina (la cabeza hacia adelante) y ladea (sube el lado izquierdo), en ese orden
  const giro = (o, g, i, l) => { const a = cos(g), b = sin(g), c = cos(i), d = sin(i), e = cos(l), f = sin(l); o[0] = a * c; o[1] = a * d * f - b * e; o[2] = a * d * e + b * f; o[3] = b * c; o[4] = b * d * f + a * e; o[5] = b * d * e - a * f; o[6] = -d; o[7] = c * f; o[8] = c * e; return o; };

  // ---- quién camina: estado, pasos y postura ----
  // suelo(x, y, z) dice a qué altura se pisa. yo trae x, y, z, vx, vy, r y w
  const nuevo = (suelo) => {
    const R = Array.from({ length: NH }, () => new Float64Array(9)), P = Array.from({ length: NH }, () => new Float64Array(3)), sale = new Float32Array(NH * 12), t1 = new Float64Array(9), t2 = new Float64Array(9);
    // un pie: el marco en que está plantado (x, y, z bajo el tobillo y su rumbo) y, si va en el aire, de dónde salió
    const pie = (l) => ({ l, x: 0, y: 0, z: 0, r: 0, aire: false, w: 0, dur: .4, t: 9, cab: 0, sx: 0, sy: 0, sz: 0, sr: 0, sc: 0, svx: 0, svy: 0, svz: 0, svc: 0, mx: 0, my: 0, mz: 0, mr: 0, tx: 0, ty: 0, tz: 0, tr: 0, ax: 0, ay: 0, az: 0, dedos: 0 });
    const S = { pies: [pie(1), pie(-1)], f: 0, t: 0, v: 0, va: 0, af: 0, al: 0, k: 0, corre: 0, quieto: 9, alt: 0, dz: 0, z0: 0, aliento: 0, mira: 0, miraZ: 0, ojos: 0, boca: 0, cola: 0, colaY: 0, base: [0, 0, 0] };
    const lado = (p, r, d, a) => [p[0] + sin(r) * a - cos(r) * d, p[1] + cos(r) * a + sin(r) * d];

    // por velocidad: zancadas por segundo, parte del ciclo con el pie en el suelo, y ancho entre pies
    const ritmo = (v) => { const c = sube(1.95, 2.7, v), an = .66 + .235 * min(v, 2.2), co = 1.12 + .075 * v; return { c, f: mez(max(.78, an), co, c), s: mez(.60, lim(.44 - .028 * v, .24, .5), c), ancho: mez(mez(.095, .046, sube(.2, 1, v)), .026, c) }; };
    // cuánto se levanta el talón según lo que ya se adelantó la cadera
    const TALON = [[.12, 0], [.20, 3 * G], [.28, 8 * G], [.375, 21 * G], [.45, 41 * G], [.527, 64 * G], [.60, 74 * G]];

    const planta = (p, yo, x, y, r) => { Object.assign(p, { x, y, r, z: suelo(x, y, yo.z), aire: false, w: 0, t: 9, cab: 0 }); };
    const pon = (yo) => { Object.assign(S, { f: 0, quieto: 9, v: 0, va: 0, af: 0, al: 0, k: 0, corre: 0, alt: 0, dz: 0, z0: yo.z }); for (const p of S.pies) { const [x, y] = lado([yo.x, yo.y], yo.r, p.l * .095, p.l * .02); planta(p, yo, x, y, yo.r - p.l * .12); } };

    // el tobillo de un pie plantado, con el talón o la punta arriba: gira sobre la bola o sobre el talón, que no se mueven
    const tobillo = (o, x, y, z, r, c) => { const q = c > 0 ? M.bola : M.talon, dx = -q, dz = M.tobillo, a = q + dx * cos(c) + dz * sin(c), h = -dx * sin(c) + dz * cos(c); o[0] = x + sin(r) * a; o[1] = y + cos(r) * a; o[2] = z + h; return o; };
    const A = [0, 0, 0], B = [0, 0, 0];

    const despega = (p, dur) => { const [x, y, z] = tobillo(A, p.x, p.y, p.z, p.r, p.cab); Object.assign(p, { aire: true, w: 0, dur, sx: x, sy: y, sz: z, sr: p.r, sc: p.cab, svx: p.vx || 0, svy: p.vy || 0, svz: p.vz || 0, svc: p.vc || 0 }); };

    // un paso del reloj: adelanta la zancada y planta o levanta los pies. pide es hacia dónde y qué tan rápido se quiere ir
    const paso = (h, yo, pide) => {
      const v = hypot(yo.vx, yo.vy), q = ritmo(v), enAire = S.pies.some((p) => p.aire), va = v > .12 || pide.v > .05; S.t += h; S.v = v; S.corre = q.c;
      const af = (yo.vx * sin(yo.r) + yo.vy * cos(yo.r) - S.va) / h, al = v * (yo.w || 0); S.va = yo.vx * sin(yo.r) + yo.vy * cos(yo.r); S.af += (lim(af, -9, 9) - S.af) * sigue(h, 9); S.al += (lim(al, -9, 9) - S.al) * sigue(h, 9);
      S.k += ((va ? 1 : 0) - S.k) * sigue(h, va ? 7 : 6); S.dz = (S.dz + yo.z - S.z0) * (1 - sigue(h, 11)); S.z0 = yo.z;
      if (va && S.quieto > 0) { // arranca con el pie que quedó más atrás
        const [a, b] = S.pies.map((p) => (p.x - yo.x) * sin(pide.r) + (p.y - yo.y) * cos(pide.r)); if (!enAire) S.f = (a <= b ? 0 : .5) + q.s + .001; S.quieto = 0; }
      if (!va) S.quieto += h;
      if (va || enAire) S.f = (S.f + max(q.f, va ? .8 : 1.05) * h) % 1;
      const prox = S.pies.map((p) => { const fi = (S.f + (p.l > 0 ? 0 : .5)) % 1; p.fi = fi; return fi; });
      S.pies.forEach((p, i) => { const otro = S.pies[1 - i], fi = prox[i], falta = p.aire ? (1 - p.w) * p.dur : 0;
        if (!p.aire) {
          p.t += h; const an = (yo.x - p.x) * sin(p.r) + (yo.y - p.y) * cos(p.r), g = vuelta(yo.r - p.r), antes = p.cab, ha = [A[0], A[1], A[2]];
          // recién plantado baja la punta; después sube el talón
          const meta = p.t < .13 && p.baja ? p.baja * (1 - sube(0, .11, p.t)) : tabla(TALON, an - .06 * abs(g)); p.cab = meta; if (p.t >= .13) p.baja = 0;
          if (abs(g) > .75) { const d = (abs(g) - .75) * sign(g), bx = p.x + sin(p.r) * M.bola, by = p.y + cos(p.r) * M.bola; p.r = vuelta(p.r + d); p.x = bx - sin(p.r) * M.bola; p.y = by - cos(p.r) * M.bola; p.cab = max(p.cab, .10); }
          tobillo(B, p.x, p.y, p.z, p.r, p.cab); if (p.bx !== undefined) { p.vx = (B[0] - p.bx) / h; p.vy = (B[1] - p.by) / h; p.vz = (B[2] - p.bz) / h; p.vc = (p.cab - antes) / h; } p.bx = B[0]; p.by = B[1]; p.bz = B[2];
          const lejos = hypot(yo.x - p.x, yo.y - p.y);
          if (va && fi >= q.s && fi < .97 && (!otro.aire || q.c > .3) || va && lejos > .74 && !otro.aire) despega(p, (1 - q.s) / q.f);
          else if (!va && !otro.aire && S.quieto > .02) { // quieto: los pies se acomodan de uno en uno
            const [x, y] = lado([yo.x, yo.y], yo.r, p.l * .098, p.l * .022), e = hypot(x - p.x, y - p.y) + abs(vuelta(yo.r - p.l * .12 - p.r)) * .16, [x2, y2] = lado([yo.x, yo.y], yo.r, otro.l * .098, otro.l * .022), e2 = hypot(x2 - otro.x, y2 - otro.y) + abs(vuelta(yo.r - otro.l * .12 - otro.r)) * .16; if (e > .07 && e >= e2) despega(p, .30 + min(.14, e * .2)); }
        } else {
          p.dur = va ? mez(p.dur, (1 - q.s) / q.f, sigue(h, 8)) : p.dur; p.w = min(1, p.w + h / p.dur); const k = va ? 1 : 0, T = q.s / q.f, tau = 1 / 7, dvx = sin(pide.r) * pide.v, dvy = cos(pide.r) * pide.v, e = (1 - exp(-falta / tau)) * tau, x = yo.x + dvx * falta + (yo.vx - dvx) * e, y = yo.y + dvy * falta + (yo.vy - dvy) * e, vx = dvx + (yo.vx - dvx) * exp(-falta / tau), vy = dvy + (yo.vy - dvy) * exp(-falta / tau), r = yo.r + vuelta((pide.v > .05 ? pide.r : yo.r) - yo.r) * min(1, falta * 5);
          const [tx, ty] = lado([x + vx * T * .42 * k, y + vy * T * .42 * k], r, p.l * (va ? q.ancho : .098), va ? 0 : p.l * .022), tr = r - p.l * mez(.12, .09, k), s = p.w < .01 ? 1 : p.w < .82 ? sigue(h, 30) : sigue(h, 30) * (1 - sube(.82, .96, p.w));
          p.tx = p.w < .01 ? tx : mez(p.tx, tx, s); p.ty = p.w < .01 ? ty : mez(p.ty, ty, s); p.tr = p.w < .01 ? tr : p.tr + vuelta(tr - p.tr) * s; p.tz = suelo(p.tx, p.ty, yo.z);
          if (p.w >= 1) { const c = llega(); Object.assign(p, { aire: false, t: 0, w: 0, x: p.tx, y: p.ty, z: p.tz, r: p.tr, baja: c, cab: c, bx: undefined }); if (va) { const fase = (S.f + (p.l > 0 ? 0 : .5)) % 1; if (fase > .5) S.f = p.l > 0 ? 0 : .5; } }
        } });
    };

    // con qué ángulo llega el talón, y en el aire: del despegue al siguiente apoyo, con la punta libre del suelo
    const llega = () => -mez(5, mez(21, 6, S.corre), min(1, S.v / 1.3)) * G;
    const vuela = (p, o) => { const w = p.w, c = S.corre, k = min(1, S.v / 1.3), fin = llega(), q = tobillo(B, p.tx, p.ty, p.tz, p.tr, fin), D = p.dur, w2 = w * w, w3 = w2 * w, h00 = 2 * w3 - 3 * w2 + 1, h10 = w3 - 2 * w2 + w, h01 = 3 * w2 - 2 * w3, h11 = w3 - w2, e = mez(.55, 1, k);
      const vf = -.25 * k * mez(1, 3.2, c); o[0] = h00 * p.sx + h10 * D * lim(p.svx, -4, 7) * e + h01 * q[0] + h11 * D * (S.va * .4 * sin(p.tr)); o[1] = h00 * p.sy + h10 * D * lim(p.svy, -4, 7) * e + h01 * q[1] + h11 * D * (S.va * .4 * cos(p.tr));
      const lomo = mez(mez(.030, .070, k), .20 + .035 * S.v, c); o[2] = h00 * p.sz + h10 * D * lim(p.svz, -1, 3) + h01 * q[2] + h11 * D * vf + lomo * w * w * (1 - w) * (1 - w) * mez(45.6 * (1 - w) * (1 - w), 16 * (1.5 - w), c);
      const pico = max(p.sc + .12 * k + .55 * c, 0), cae = mez(.62, .80, c); p.cab = w < .14 ? mez(p.sc, pico, sube(0, .14, w)) : mez(pico, fin, sube(.10, cae + .22, w)); p.rr = p.sr + vuelta(p.tr - p.sr) * sube(.05, .9, w);
      // lo más bajo de la suela no toca el piso
      const piso = mez(p.sz - M.tobillo, p.tz, w) , ca = cos(p.cab), sa = sin(p.cab), baja = min(-M.punta * .92 * sa, -M.talon * sa) - M.tobillo * ca, libre = .022 * sube(0, .25, w) * sube(1, .8, w), z = max(p.tz, w < .3 ? min(p.tz, piso) : p.tz) + libre - baja; if (o[2] < z) o[2] = z; return o; };

    // rodilla: el muslo y la pierna que llevan de la cadera al tobillo, con la rodilla hacia donde apunta (fx, fy)
    const pierna = (im, x, y, z, fx, fy) => { const c = P[im], d = [x - c[0], y - c[1], z - c[2]], L = hypot(...d), l = lim(L, .3, LARGA * .9995), a = acos(lim((MUSLO * MUSLO + l * l - PIERNA * PIERNA) / (2 * MUSLO * l), -1, 1)), u = d.map((q) => q / L), g = fx * u[0] + fy * u[1]; let n = [fx - u[0] * g, fy - u[1] * g, -u[2] * g]; const m = hypot(...n) || 1; n = n.map((q) => q / m);
      const e = L / l, rx = c[0] + (u[0] * cos(a) + n[0] * sin(a)) * MUSLO * e, ry = c[1] + (u[1] * cos(a) + n[1] * sin(a)) * MUSLO * e, rz = c[2] + (u[2] * cos(a) + n[2] * sin(a)) * MUSLO * e; P[im + 1].set([rx, ry, rz]);
      const marco = (o, ax, ay, az, bx, by, bz, s) => { let k = [ax - bx, ay - by, az - bz], q = hypot(...k); k = k.map((v) => v / q); let j = [k[1] * n[2] - k[2] * n[1], k[2] * n[0] - k[0] * n[2], k[0] * n[1] - k[1] * n[0]]; q = hypot(...j); j = j.map((v) => v / q); const i = [j[1] * k[2] - j[2] * k[1], j[2] * k[0] - j[0] * k[2], j[0] * k[1] - j[1] * k[0]]; o.set([i[0], j[0], k[0], i[1], j[1], k[1], i[2], j[2], k[2]]); };
      marco(R[im], c[0], c[1], c[2], rx, ry, rz); marco(R[im + 1], rx, ry, rz, x, y, z); return L; };
    const cuelga = (h, de, m) => { por(R[h], R[de], m); const a = REPOSO[h], b = REPOSO[de], q = R[de], x = a[0] - b[0], y = a[1] - b[1], z = a[2] - b[2]; P[h][0] = P[de][0] + q[0] * x + q[1] * y + q[2] * z; P[h][1] = P[de][1] + q[3] * x + q[4] * y + q[5] * z; P[h][2] = P[de][2] + q[6] * x + q[7] * y + q[8] * z; };

    // la postura de este cuadro, en metros desde (yo.x, yo.y, yo.z)
    const postura = (dt, yo) => {
      const v = S.v, c = S.corre, k = S.k * min(1, v / 1.35), f = S.f, s = ritmo(v).s, on = (d, m = 1) => cos(2 * PI * m * (f - d)), T = S.t, quieta = 1 - S.k, sopla = sin(T * (1.5 + 2 * S.aliento)) * (.5 + S.aliento);
      const avanza = lim(S.af / 9.81, -.45, .45) * .42 + mez(.02, .055, k) + c * (.05 + .012 * v), ladea = lim(S.al / 9.81, -.4, .4) * .55;
      // cadera: baja con los dos pies en el suelo, sube al pasar sobre el que carga; corriendo, al revés
      const camina = -.0015 - .0255 * k + .019 * k * on(.30, 2), trota = -.045 - .036 * on(s / 2, 2), oz = mez(camina, trota, c) + .003 * quieta * sopla, vaiven = mez(.021 * k * on(.30), .010 * on(s / 2), c) + quieta * .012 * sin(T * .55), cz = M.cadera - S.dz, sr = sin(yo.r), cr = cos(yo.r), ax = sr * tanL(avanza) * .30 - cr * vaiven + cr * tanL(ladea) * .55, ay = cr * tanL(avanza) * .30 + sr * vaiven - sr * tanL(ladea) * .55;
      // los pies, desde yo
      const O = S.pies.map((p) => { const o = [0, 0, 0]; if (p.aire) vuela(p, o); else { tobillo(o, p.x, p.y, p.z, p.r, p.cab); p.rr = p.r; } o[0] -= yo.x; o[1] -= yo.y; o[2] -= yo.z; return o; });
      let alto = cz + oz; const gp = mez(-.075 * k * on(0), -.13 * on(-.04), c), lp = mez(.065 * k * on(.18), .05 * on(s / 2), c) + quieta * .02 * sin(T * .55) - ladea * .6; giro(t1, PI / 2 - yo.r + gp, .05 + avanza * .5, lp); R[0].set(t1);
      // que las piernas alcancen
      S.pies.forEach((p, i) => { const o = O[i], y = p.l * M.medio, hx = ax + t1[1] * y, hy = ay + t1[4] * y, hz = t1[7] * y, d = hypot(o[0] - hx, o[1] - hy), l = LARGA * (.994 + .0045 * quieta), m = o[2] + sqrt(max(.02, l * l - d * d)) - hz; const q = p.aire ? max(sube(.12, 0, p.w), sube(.78, .97, p.w)) : 1; if (q && m < alto) alto = mez(alto, m, q); });
      if (!(S.alt > 0) || dt <= 0) S.alt = alto; const sig = alto < S.alt ? 26 : 12; S.alt += (alto - S.alt) * sigue(max(dt, 1e-4), sig + 30 * k); if (S.alt > alto + .012) S.alt = alto + .012;
      const pz = S.alt; P[0][0] = ax + t1[2] * (REPOSO[0][2] - M.cadera); P[0][1] = ay + t1[5] * (REPOSO[0][2] - M.cadera); P[0][2] = pz + t1[8] * (REPOSO[0][2] - M.cadera);
      // tronco: el pecho gira al revés que la cadera y la cabeza se queda derecha
      const gt = mez(.10 * k * on(.02), .20 * on(0), c); cuelga(1, 0, giro(t2, -gp * .5 + gt * .4, avanza * .35 - .02, -lp * .75)); cuelga(2, 1, giro(t2, -gp * .5 + gt * .6, avanza * .25 - .035 + .012 * sopla, -lp * .35)); const mira = lim(S.mira, -1.1, 1.1);
      cuelga(3, 2, giro(t2, -gt * .5 + mira * .4, .10 - avanza * .35, ladea * .3)); cuelga(4, 3, giro(t2, -gt * .5 + mira * .6, -.10 - avanza * .55 + S.miraZ, ladea * .3));
      // brazos: cada uno contra su pierna; el codo cierra al ir al frente
      for (const l of [1, -1]) { const b = l > 0 ? H.brazoI : H.brazoD, o = l > 0 ? 0 : .5, w = -on(o + .03), wc = -on(o + .10), sw = mez(.04 + (-.11 + .33 * w) * k, -.20 + (.62 + .03 * v) * w, c), ab = mez(-.055 + .02 * k, .10, c), codo = mez(.20 + (.03 + .40 * (wc * .5 + .5)) * k, 1.62 + .22 * w, c), tw = mez(.10, .34 + .20 * w, c);
        cuelga(b, 2, giro(t2, l * -tw * .4, -sw, l * ab)); cuelga(b + 1, b, giro(t2, l * -tw, -codo, 0)); cuelga(b + 2, b + 1, giro(t2, 0, -.08 - .06 * w * k, l * -.05)); cuelga(b + 3, b + 2, giro(t2, 0, 0, l * -mez(.30, .95, c))); cuelga(b + 4, b + 3, giro(t2, 0, 0, l * -mez(.38, 1.25, c))); }
        cuelga(H.parpado, 4, giro(t2, 0, S.ojos, 0)); cuelga(H.boca, 4, giro(t2, 0, S.boca, 0)); cuelga(H.cola, 4, giro(t2, 0, S.cola, S.colaY));
      // piernas
      S.pies.forEach((p, i) => { const im = p.l > 0 ? H.musloI : H.musloD, o = O[i], y = p.l * M.medio; P[im][0] = P[0][0] + t1[1] * y + t1[2] * (M.cadera - REPOSO[0][2]); P[im][1] = P[0][1] + t1[4] * y + t1[5] * (M.cadera - REPOSO[0][2]); P[im][2] = P[0][2] + t1[7] * y + t1[8] * (M.cadera - REPOSO[0][2]);
        const rp = yo.r + vuelta(p.rr - yo.r) * .55 - p.l * .03; p.largo = pierna(im, o[0], o[1], o[2], sin(rp), cos(rp)); const g = PI / 2 - p.rr; giro(R[im + 2], g, p.cab, 0); P[im + 2].set(o); const d = p.aire ? -.25 * sube(.5, 0, p.w) * (p.cab > 0 ? 1 : 0) : 0, dobla = p.aire ? max(0, p.cab) * (1 - sube(0, .22, p.w)) : max(0, p.cab); giro(t2, 0, -min(dobla, 1.05) - d * 0, 0); cuelga(im + 3, im + 2, t2); });
      for (let h = 0; h < NH; h++) { const r = R[h], p = P[h], b = REPOSO[h]; for (let i = 0; i < 3; i++) { sale[12 * h + 4 * i] = r[3 * i]; sale[12 * h + 4 * i + 1] = r[3 * i + 1]; sale[12 * h + 4 * i + 2] = r[3 * i + 2]; sale[12 * h + 4 * i + 3] = p[i] - r[3 * i] * b[0] - r[3 * i + 1] * b[1] - r[3 * i + 2] * b[2]; } }
      S.base[0] = yo.x; S.base[1] = yo.y; S.base[2] = yo.z; return sale; };
    const tanL = (a) => sin(a) / max(.3, cos(a));
    return { S, R, P, huesos: sale, pon, paso, postura, ritmo };
  };

  return { M, H, HUESOS, REPOSO, NH, nuevo, lim, sube, mez, vuelta, sigue };
})();
