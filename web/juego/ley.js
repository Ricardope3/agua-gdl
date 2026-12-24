// Lo que la ciudad le contesta a quien juega: los coches y la gente de alrededor, y qué tan mal te estás portando.
(window.__partes ||= {}).ley = (J) => {
  "use strict";
  const { V, yo } = J, COCHES = { car_sedan: [2.3, .95], car_hatchback: [2.1, .92], car_stationwagon: [2.4, .97], car_taxi: [2.3, .95], cochito: [2.2, .9], camion: [5.2, 1.25] };
  let nivel = 0, calma = 0;
  // los coches que se dibujaron en el cuadro anterior a menos de 40 m: contra ellos se choca (mundo.contra). Los del juego se reconocen por donde quedaron dibujados (xp, yp)
  const mira = () => { let n = 0; for (const k in COCHES) { const m = V.mov[k]; if (!m) continue; for (let i = 0; i < m.n; i++) { const o = i * 10, x = m.f[o], y = m.f[o + 1]; if (Math.abs(x - yo.x) > 40 || Math.abs(y - yo.y) > 40 || m.f[o + 3] < .5 || J.autos.some((A) => Math.abs(A.xp - x) + Math.abs(A.yp - y) < .4)) continue; const q = J.cuerpos[n] ||= {}; n++; q.x = x; q.y = y; q.z = m.f[o + 2]; q.co = m.f[o + 4]; q.s = m.f[o + 5]; q.l = COCHES[k][0]; q.w = COCHES[k][1]; q.fig = k; } } J.cuerpos.length = n; };
  // la gente se hace a un lado del coche que pasa: se recorre a la orilla más cercana y corre
  V.extras.push(() => { if (!J.marcha || !yo.auto) return; const m = V.mov.persona, s = Math.sin(yo.r), c = Math.cos(yo.r), v = yo.vx * s + yo.vy * c, W = yo.auto.t.w + .55; if (Math.abs(v) < .6) return; for (let i = 0; i < m.n; i++) { const o = i * 10, x = m.f[o] - yo.x, y = m.f[o + 1] - yo.y; if (x * x + y * y > 400) continue; const a = (x * s + y * c) * Math.sign(v), d = x * c - y * s, ve = yo.auto.t.l + 1 + Math.abs(v) * .9; if (a < -yo.auto.t.l - 1 || a > ve || Math.abs(d) > W) continue; const k = Math.min(1, (ve - a) / (Math.abs(v) * .5 + .5)), l = (Math.sign(d) || 1) * W * k + d * (1 - k) - d; m.f[o] += c * l; m.f[o + 1] -= s * l; m.f[o + 7] = 16; } });
  J.oye("choque", ({ fuerza, que }) => { if (fuerza < 2.5) return; calma = 0; nivel = Math.min(5, nivel + (que === 4 ? .5 : .2) * Math.min(2, fuerza / 6)); }); J.oye("tumba", () => { calma = 0; nivel = Math.min(5, nivel + .15); });
  return { get nivel() { return Math.ceil(nivel - .5); }, paso: (h) => { calma += h; if (calma > 12) nivel = Math.max(0, nivel - h * .08); }, cuadro: mira, datos: () => ({ nivel: +nivel.toFixed(2), cuerpos: J.cuerpos.length }) };
};
