// El coche: motor, frenos, llantas y golpes. Modelo de bicicleta: una llanta adelante y otra atrás, cada una con el agarre que le da el peso que carga.
(window.__partes ||= {}).manejo = (J) => {
  "use strict";
  const { C, V, yo, entrada: E } = J, G = 9.81, lim = (x, a, b) => Math.min(b, Math.max(a, x));
  // fig: figura; m: kilos; a y b: del centro a cada eje; l y w: medio largo y medio ancho; fuerza en newtons, potencia en watts; vuelta: lo más que giran las llantas; aire: resistencia
  const TIPOS = {
    sedan: { fig: "car_sedan", m: 1250, a: 1.25, b: 1.35, l: 2.3, w: .95, fuerza: 5600, potencia: 85000, freno: 12500, agarre: 1, vuelta: .6, aire: .8 },
    compacto: { fig: "car_hatchback", m: 1050, a: 1.15, b: 1.25, l: 2.1, w: .92, fuerza: 4700, potencia: 66000, freno: 11000, agarre: .98, vuelta: .64, aire: .75 },
    vagoneta: { fig: "car_stationwagon", m: 1450, a: 1.3, b: 1.45, l: 2.4, w: .97, fuerza: 5400, potencia: 82000, freno: 13500, agarre: .95, vuelta: .56, aire: .9 },
    camion: { fig: "camion", m: 11000, a: 2.6, b: 3, l: 5.2, w: 1.25, fuerza: 26000, potencia: 175000, freno: 70000, agarre: .8, vuelta: .62, aire: 3.4 },
  };
  const nuevo = (tipo, x, y, r = 0, tinte = V.PINTURA[4]) => { const A = { t: TIPOS[tipo], tipo, tinte, x, y, z: J.mundo.piso(x, y, 1e4), r, volante: 0, golpes: 0 }; J.autos.push(A); return A; };
  const sube = (A) => { yo.auto = A; Object.assign(yo, { x: A.x, y: A.y, z: A.z, r: A.r, vx: 0, vy: 0, vz: 0, w: 0 }); J.avisa("sube", A); }, baja = () => { const A = yo.auto; yo.auto = null; yo.vx = yo.vy = yo.w = 0; J.avisa("baja", A); return A; };

  // cuánto agarra una llanta según el ángulo con el que se arrastra: sube, llega a su tope y luego patina
  const curva = (a) => Math.sin(1.45 * Math.atan(1.3 * a / .11)); let px = 0, py = 0, A = null, I = 1; const R = .92;
  const golpe = (T) => { if (T.que === 1) { T.cosa.caido = true; yo.vx *= .94; yo.vy *= .94; J.avisa("tumba", T.cosa); return; }
    yo.x += T.nx * T.hondo; yo.y += T.ny * T.hondo; const m = A.t.m, rx = px - T.nx * R - yo.x, ry = py - T.ny * R - yo.y, vx = yo.vx + yo.w * ry, vy = yo.vy - yo.w * rx, vn = vx * T.nx + vy * T.ny; if (vn >= 0) return;
    const g = ry * T.nx - rx * T.ny, j = -(vn < -3 ? 1.2 : 1) * vn / (1 / m + g * g / I), tx = -T.ny, ty = T.nx, gt = ry * tx - rx * ty, jt = lim(-(vx * tx + vy * ty) / (1 / m + gt * gt / I), -.3 * j, .3 * j);
    yo.vx += (j * T.nx + jt * tx) / m; yo.vy += (j * T.ny + jt * ty) / m; yo.w += (j * g + jt * gt) / I; if (vn < -1.5) { A.golpes += -vn; J.avisa("choque", { fuerza: -vn, que: T.que, cosa: T.cosa }); } };

  const paso = (h) => { A = yo.auto; if (!A) return; const T = A.t, m = T.m, L = T.a + T.b, s = Math.sin(yo.r), c = Math.cos(yo.r), u = yo.vx * s + yo.vy * c, v = yo.vx * c - yo.vy * s, pisa = J.mundo.piso(yo.x, yo.y, yo.z), aire = yo.z > pisa + .12; I = m * (T.l * T.l + T.w * T.w) / 3 * 1.1;
    A.volante += lim(E.gira * Math.min(T.vuelta, L * T.agarre * G / (u * u + 1) + .09) - A.volante, -h * 3, h * 3);
    if (!aire) { const cd = Math.cos(A.volante), sd = Math.sin(A.volante), mu = T.agarre, Nf = m * G * T.b / L, Nr = m * G * T.a / L; let F = 0, freno = 0;
      if (u > -.5) F = E.acelera * Math.min(T.fuerza, T.potencia / Math.max(4, u)); else freno = E.acelera; if (u > .6) freno = Math.max(freno, E.frena); else if (u > -9) F -= E.frena * T.fuerza * .6;
      F -= T.aire * u * Math.abs(u) + m * G * (J.mundo.piso(yo.x + s * T.a, yo.y + c * T.a, yo.z) - J.mundo.piso(yo.x - s * T.b, yo.y - c * T.b, yo.z)) / L;
      const para = Math.min(Math.abs(u) * m / h, freno * T.freno + E.mano * T.freno * .4 + m * G * (E.acelera || E.frena ? .012 : .035)); F -= Math.sign(u) * para;
      // de lado: cada eje empuja contra lo que se arrastra, hasta donde agarra y nunca más de lo que lo detendría
      const f = v + T.a * yo.w, qf = f * cd - u * sd, qr = v - T.b * yo.w, af = Math.atan2(Math.abs(qf), Math.abs(u * cd + f * sd) + .4), ar = Math.atan2(Math.abs(qr), Math.abs(u) + .4), jala = Math.sqrt(1 - Math.min(.9, (F / (mu * m * G)) ** 2));
      const Ff = -Math.sign(qf) * Math.min(mu * Nf * curva(af), Math.abs(qf) * .5 / h / (1 / m + T.a * T.a / I)), Fr = -Math.sign(qr) * Math.min(mu * Nr * curva(ar) * (E.mano ? .38 : 1) * jala, Math.abs(qr) * .5 / h / (1 / m + T.b * T.b / I));
      const X = lim(F, -mu * m * G, mu * m * G) - Ff * sd, Y = Ff * cd + Fr; yo.vx += (X * s + Y * c) / m * h; yo.vy += (X * c - Y * s) / m * h; yo.w += (T.a * Ff * cd - T.b * Fr) / I * h; A.patina = Math.max(af > .2 && Math.abs(u) > 4 ? af : 0, ar > .2 && Math.abs(u) > 4 ? ar : 0); }
    yo.r += yo.w * h; yo.x += yo.vx * h; yo.y += yo.vy * h; const z = J.mundo.piso(yo.x, yo.y, yo.z); yo.vz -= G * h; yo.z += yo.vz * h; if (yo.z <= z) { yo.vz = Math.max(0, Math.min(6, (z - pisa) / h)); yo.z = z; }
    const s1 = Math.sin(yo.r), c1 = Math.cos(yo.r), n = Math.max(2, Math.ceil(T.l / R)); for (let i = 0; i <= n; i++) { const d = (T.l - R) * (2 * i / n - 1); px = yo.x + s1 * d; py = yo.y + c1 * d; J.mundo.contra(px, py, R, yo.z + .3, yo.z + 1.3, golpe); }
    A.x = yo.x; A.y = yo.y; A.z = yo.z; A.r = yo.r; };

  // se dibujan con las figuras de la calle; desde el volante no se ve el propio
  V.extras.push((ojo) => { if (!J.marcha) return; for (const q of J.autos) { q.xp = q.x; q.yp = q.y; if (!(q === yo.auto && J.jugador.adentro) && V.cerca2(q.x, q.y, ojo, 900)) V.mete(V.movil(q.t.fig), q.x, q.y, q.z + .03, 1, Math.sin(q.r), Math.cos(q.r), 0, 0, q.tinte); } });
  return { TIPOS, nuevo, sube, baja, paso, entra: () => { if (!J.autos.length) { const c = J.mundo.calle(yo.x, yo.y); sube(nuevo("sedan", c ? c.x : yo.x, c ? c.y : yo.y, c ? Math.atan2(c.dx, c.dy) : 0)); } }, datos: () => ({ auto: yo.auto ? yo.auto.tipo : null, volante: +(yo.auto?.volante || 0).toFixed(3), golpes: +(yo.auto?.golpes || 0).toFixed(1) }) };
};
