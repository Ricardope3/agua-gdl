// La gente que ya andaba en la banqueta: cerca de quien juega cada quien ve lo que le viene encima, se quita, reclama y luego sigue su camino.
// El cuerpo es el de toda la ciudad (C.personas) y los sustos, los de ley.js; aquí se decide a quién le toca y a dónde vuelve.
window.__paseantes = (J, L) => {
  "use strict";
  const { C, yo } = J, { V } = C, { hypot, min, max, abs, sign, random, exp, sin, cos, atan2 } = Math, lim = (x, a, b) => min(b, max(a, x)), entre = (a, b) => a + random() * (b - a);
  const TOPE = C.chico ? 24 : 44, LEJOS = 40, actores = [], o = [], q = { x: 0, y: 0, dx: 0, dy: 1 }, paso = [0, 0]; let P = null, toma = null, turno = 0;
  // a quien ya se atiende aquí no lo mueve el paseo del mapa
  (C.personasPide ||= []).push((p) => { P = p; toma = p.toma; p.toma = (w, x, y, cx, cy, ojo) => w.actor ? true : toma(w, x, y, cx, cy, ojo); });

  // ---- del paseo del mapa a persona que ve, y de regreso ----
  const sitio = (w, p) => { V.en(o, p.s, w.r, p.i || 1); const l = w.l ? w.l * (w.o + p.l * w.an) : p.l * w.an; q.x = o[0] - o[3] * l; q.y = o[1] + o[2] * l; q.dx = o[2] * p.g; q.dy = o[3] * p.g; return q; };
  const levanta = (w, p) => { const { x, y, dx, dy } = sitio(w, p); if (!p.yo) toma(p, x, y, dx, dy, [x, y, C.altura(x, y) + 1]); const B = p.yo, S = L.gente(); if (!B) return; const R = B.receta, v = p.v0 ?? p.v;
    const a = S.nace({ que: "persona", cuerpo: B, trae: [], mujer: R.mujer, nino: R.nino, mayor: (R.tono || 0) > 2, s: B.talla, ve: p.v * 1.05, nervio: entre(.1, .5), torpe: random() < .12 });
    Object.assign(a, { x, y, z: L.suelo(x, y), r: atan2(dx, dy), vx: dx * v, vy: dy * v, gx: dx * v, gy: dy * v, gk: 7, est: "posa", e: 0, peso: 0, duerme: true, piensa: pasea, m: { w, p, B, s: p.s, g: p.g, x, y, dx, dy, v, para: false, hacia: 0, quita: 0, ver: null, hasta: 0, graba: false, ojo: { x: 0, y: 0, z: 0 } } });
    p.actor = a; B.paseo = null; B.siempre = true; B.piensa = L.mezcla(a); S.vivos.push(a); actores.push(a); };
  const suelta = (a) => { const m = a.m, { B, p } = m; if (m.ver) termina(a); if (a.globo) L.quita(a.globo); B.piensa = B.mira = null; B.siempre = false; if (m.w && p.yo === B) { p.s = m.s; p.g = m.g; p.actor = null; B.paseo = p; } else B.quita(); L.gente().quita(a); actores.splice(actores.indexOf(a), 1); };
  // el paseo va adelante y él lo sigue; asustado, parado a ver o atrasado, el paseo lo espera
  const guia = (a) => { const m = a.m, { w, p } = m; if (!w.q.includes(p)) return false; if (a.est !== "posa" || m.para || m.ver) { p.s = m.s; p.g = m.g; m.v = 0; return true; } if (abs(p.s - m.s) > 3) return false; sitio(w, p); m.x = q.x; m.y = q.y; m.dx = q.dx; m.dy = q.dy; m.v = p.v0 ?? p.v; m.s = p.s; m.g = p.g; return true; };
  const vuelve = (a) => { const m = a.m; a.est = "posa"; a.e = 0; a.solo = 0; a.susto = a.calla = a.dio = false; a.pose = "nada"; a.mira = null; if (!m.w) return; const { w, p } = m; sitio(w, p); p.s = m.s = lim(p.s + (lim((a.x - q.x) * o[2] + (a.y - q.y) * o[3], -10, 10)), w.a + .3, w.b - .3); sitio(w, p); m.x = q.x; m.y = q.y; m.dx = q.dx; m.dy = q.dy; };

  // ---- lo que hace cada quien ----
  // si iba atravesando, sigue o se regresa; si iba a lo largo, brinca hacia el lado que tenga libre
  const brinca = (a, p) => { const m = a.m; if (m.ver) termina(a); a.solo = 0; if (abs(m.dx * p.uy - m.dy * p.ux) > .5 && m.v > .3) { a.cx = m.dx; a.cy = m.dy; } else { const z = a.z + .9, hueco = (s) => { const n = p.w + 1.5 - s * p.lat; return J.mundo.rayo([a.x, a.y, z], [a.x + p.uy * s * n, a.y - p.ux * s * n, z]) > .98; }, s = sign(p.lat) || 1, k = hueco(s) || !hueco(-s) ? s : -s; a.cx = p.uy * k; a.cy = -p.ux * k; a.solo = 1; } a.est = "duda"; a.e = 0; a.dur = entre(.1, .42); a.vai = random() * 6; a.mira = yo; a.duerme = false; };
  const muro = (a) => J.mundo.contra(a.x, a.y, .28, a.z + .3, a.z + 1.5, (t) => { if (t.que !== 4 && t.que !== 1) { a.x += t.nx * t.hondo; a.y += t.ny * t.hondo; } });
  // rodea a quien juega a pie y a los coches parados en su paso; el lado que escoge lo sostiene. paso: hacia adelante y hacia su derecha
  const esquiva = (a, m, v) => { let c = 0, choca = false; const ve = (x, y, r, l, w) => { const X = x - a.x, Y = y - a.y; if (abs(X) + abs(Y) > 9) return; const s = abs(sin(r) * m.dx + cos(r) * m.dy), k = abs(sin(r) * m.dy - cos(r) * m.dx), hx = l * k + w * s, hy = l * s + w * k, lo = X * m.dx + Y * m.dy, la = X * m.dy - Y * m.dx; if (hx + .48 <= abs(la) || lo < -hy - .3 || lo > hy + 2.6) return; choca = true; m.hacia ||= -(sign(la) || 1); const n = m.hacia * la > 0 ? hx + .48 + abs(la) : hx + .48 - abs(la); c = m.hacia * min(1.3, n * 3); if (n > .25) v *= lim((lo - hy) / 1.1, .2, 1); };
    if (!yo.auto) ve(yo.x, yo.y, 0, .3, .3); for (const A of J.autos) ve(A.x, A.y, A.r, A.t.l, A.t.w); if (!choca) m.hacia = 0; paso[0] = v; paso[1] = c; return choca; };
  const pasea = (a, h) => { const m = a.m, p = L.respecto(a);
    if (a.est !== "posa") { if (a.est !== "cruza" && a.est !== "llego") L.piensa(a, h); muro(a); if (a.est === "cruza" || a.est === "llego" || a.est === "espera" && a.e > 2.4 && !(p.t < 3 && abs(p.lat) < p.w + 3)) vuelve(a); return; }
    // el coche que da vuelta barre la banqueta con su curva, no en línea recta
    a.e += h; const curva = abs(p.lat - .5 * (yo.w || 0) / max(3, p.v) * lim(p.d, 0, 26) ** 2), cerca = p.t < .8 ? min(abs(p.lat), curva) : curva; if (p.t < 2.25 - a.nervio * .7 && cerca < p.w + 1.05) return brinca(a, p);
    if (m.ver) { if (J.t > m.hasta) termina(a); else { L.pide(a, 0, 0, 7); L.voltea(a, m.ver.x - a.x, m.ver.y - a.y, 5); a.mira = m.ver; return; } }
    a.mira = p.t < 4 - a.nervio && abs(p.lat) < 7 && p.v > 9 ? yo : null; if (J.entrada.claxon && yo.auto && p.d > 0 && p.d < 14 && abs(p.lat) < p.w + 2.2) m.quita = 1.1; const f = (m.quita > 0 ? 1.1 : a.mira && p.t < 3 && abs(p.lat) < 4.5 ? .5 : 0) * (sign(p.lat) || 1); m.quita -= h;
    if (m.w) { m.x += m.dx * m.v * h; m.y += m.dy * m.v * h; } else { m.x = a.x; m.y = a.y; } const X = m.x - a.x, Y = m.y - a.y, lo = X * m.dx + Y * m.dy, la = X * m.dy - Y * m.dx, choca = esquiva(a, m, lim(m.v + lo * 1.6, 0, a.ve * 1.5)), v = paso[0], c = choca ? paso[1] : lim(la * 1.4, -.7, .7); m.para = m.para ? lo > 1 : lo > 2.2;
    const vx = m.dx * v + m.dy * c + p.uy * f, vy = m.dy * v - m.dx * c - p.ux * f; L.pide(a, vx, vy, 7); if (hypot(vx, vy) > .15) L.voltea(a, vx, vy, 6); };

  // un choque junta mirones, y alguno lo graba
  const termina = (a) => { const m = a.m, B = m.B; m.ver = null; if (m.graba) { m.graba = false; B.hace = "camina"; B.trae = null; B.brazos = [0, 0]; B.para = null; } };
  const mirones = (x, y) => { let n = 0, g = 0; for (const [d, a] of actores.map((a) => [hypot(a.x - x, a.y - y), a]).sort((a, b) => a[0] - b[0])) { const m = a.m, B = m.B; if (n > 6 || d > 22) break; if (d < 3 || a.est !== "posa" || m.ver) continue; n++; m.ver = { x, y, z: L.suelo(x, y) + 1 }; m.hasta = J.t + entre(4, 9); if (g < 3 && !B.receta.nino && random() < .45) { g++; m.graba = true; B.hace = "espera"; B.trae = [0, "cel"]; B.brazos = [0, [.33, -.12, .02, 0, 6]]; B.para = null; } } };
  J.oye("choque", ({ fuerza, que }) => { if (fuerza > 4 && que !== 1) mirones(yo.x, yo.y); }); J.oye("atropella", ({ x, y }) => mirones(x, y));

  // ---- a quién le toca: primero los que quedan en el camino del coche ----
  // qué tanto urge (menos es más): lo que le falta al coche para llegar, y lo que esté de lado; lo que ya quedó atrás, al final
  const urge = (X, Y, v) => { if (v < 1) return hypot(X, Y); const lo = (X * yo.vx + Y * yo.vy) / v, la = abs(X * yo.vy - Y * yo.vx) / v; return (lo > -3 ? abs(lo) * .5 : 30 - lo) + max(0, la - 1.5) * 1.6; };
  // si ya no caben más, a quien le urge menos le deja su lugar a quien tiene el coche encima: quien va tranquilo, o quien ya se levantó y quedó atrás, donde no se ve
  const cede = (u, v) => { let peor = null, k = u + 5; for (const a of actores) { const X = a.x - yo.x, Y = a.y - yo.y, n = urge(X, Y, v); if (a.est === "posa" ? a.m.ver || a.peso > .01 || a.m.para : a.est === "suelo" || a.h > 0 || X * yo.vx + Y * yo.vy > -14 * v) continue; if (n > k) { k = n; peor = a; } } if (peor) suelta(peor); return !!peor; };
  const busca = () => { const v = hypot(yo.vx, yo.vy), R = max(24, min(58, v * 2.6 + 8)), l = []; for (const w of V.paseos()) { const b = w.r.caja; if (!w.q || b[0] > yo.x + R || b[2] < yo.x - R || b[1] > yo.y + R || b[3] < yo.y - R) continue; for (const p of w.q) { if (p.actor || w.t?.some(([a, b]) => p.s > a && p.s < b)) continue; const { x, y } = sitio(w, p), X = x - yo.x, Y = y - yo.y, d = hypot(X, Y); if (d < R) l.push([urge(X, Y, v), w, p]); } } l.sort((a, b) => a[0] - b[0]); for (const [u, w, p] of l.slice(0, 8)) { if (actores.length >= TOPE && !cede(u, v) && (u > 12 || actores.length > TOPE * 1.5)) break; levanta(w, p); } };
  const cuadro = (dt) => { if (!P || !L.gente()) return; for (let i = actores.length; i--;) { const a = actores[i], m = a.m, B = m.B, d = hypot(a.x - yo.x, a.y - yo.y); if (m.w && !guia(a)) { m.p.actor = null; if (m.p.yo === B) m.p.yo = null; m.w = null; m.v = a.ve * .9; } // su paseo se acabó: sigue derecho
      const k = a.est !== "posa" || a.acto || a.h > 0 ? 1 : 0; if (!k && !m.ver && d > LEJOS || d > 90) { suelta(a); continue; } a.peso += (k - a.peso) * (1 - exp(-dt * (k ? 22 : 5))); a.duerme = !k && a.peso < .01; B.x = a.x; B.y = a.y; B.z = L.suelo(a.x, a.y) + max(0, a.h); B.r = a.r; if (a.mira === yo) { const e = m.ojo; e.x = yo.x; e.y = yo.y; e.z = yo.z + 1.1; B.mira = e; } else B.mira = a.mira || null; } if ((turno += dt) > .15) { turno = 0; busca(); } };

  return { cuadro, mirones, actores, sale: () => { while (actores.length) suelta(actores[0]); }, datos: () => ({ paseantes: actores.length, despiertos: actores.filter((a) => !a.duerme).length }) };
};
