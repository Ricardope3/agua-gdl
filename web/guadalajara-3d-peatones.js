// La gente que cruza la calle en /guadalajara-3d: dónde corta cada camino a los carriles, cuándo se baja de la banqueta y qué coches se paran por ella. Lo usa guadalajara-3d-trafico.js; no dibuja nada.
// Quien cruza aparta el paso completo: solo se baja si cada coche que viene ya pasó, alcanza a parar o llega después; los coches ven ese paso como algo parado enfrente (est) y se quedan antes.
window.__peatones = (F) => {
  "use strict"; const { max, min, abs, hypot, ceil } = Math, COCHE = 1.05, version = { n: 0 }, hechos = { n: 0 };
  const punto = (r, s, q) => { const S = r.s; let i = q[4] || 1; if (i >= S.length || S[i - 1] > s) i = 1; while (i < S.length - 1 && S[i] < s) i++; const k = max(0, min(1, (s - S[i - 1]) / (S[i] - S[i - 1] || 1))), a = 2 * i - 2, p = r.p, dx = p[a + 2] - p[a], dy = p[a + 3] - p[a + 1], l = hypot(dx, dy) || 1; q[0] = p[a] + dx * k; q[1] = p[a + 1] + dy * k; q[2] = dx / l; q[3] = dy / l; q[4] = i; return q; };
  // los pasos de un camino w (con rueda, el de quien va en bici por una calle cerrada: ancho(s) dice cuánto ocupa a cada lado en cada metro, no se le pinta cebra ni espera a que apenas empiece su luz): tramos en que pisa carriles o caminos de un cruce, y con cada uno dónde estorba a los coches (ca, cb) y dónde está quien camina (wa, wb)
  function* pasos(w, v) {
    const an = min(w.an, .7), hw = an + .3 + COCHE, OS = w.rueda ? [0, 0, 0] : w.an > .8 ? Array.from({ length: ceil(w.an / .7) + 1 }, (_, i, n = ceil(w.an / .7)) => (2 * i / n - 1) * (w.an - .7)) : [0], q = [], m = [0, 0], toca = new Map(), PASO = w.rueda ? 1.2 : .8; let k = 0;
    // en una glorieta la banqueta acaba en la orilla: nadie anda por el arroyo ni por la fuente
    const fuera = []; if (w.t) w.t = w.t.filter((t) => !t.g); if (w.l && F.rondas.length) { let u = null; for (let s = w.a; s <= w.b; s += 1.5) { punto(w.r, s, q); if (F.dentro(q[0] - q[3] * w.l * w.o, q[1] + q[2] * w.l * w.o, .4)) { if (u) u[1] = s; else fuera.push(u = [s, s]); } else u = null; } if (fuera.length) w.t = [...(w.t || []), ...fuera.map(([a, b]) => Object.assign([a <= w.a ? -1e9 : a - 1.5, b + 1.6 > w.b ? 1e9 : b + 1.5], { g: 1 }))]; }
    const anota = (p, cs, s) => { let l = toca.get(p); if (!l) toca.set(p, l = []); const u = l[l.length - 1]; if (u && s - u.wb < 2.5 && abs(cs - (u.ca + u.cb) / 2) < 14) { u.wb = s; u.ca = min(u.ca, cs); u.cb = max(u.cb, cs); } else l.push({ p, ca: cs, cb: cs, wa: s, wb: s }); };
    for (let s = w.a; s <= w.b; s += PASO) { if (w.t?.some(([a, b]) => s > a && s < b)) continue; punto(w.r, s, q); if (w.rueda) { OS[2] = w.ancho(s) - .7; OS[0] = -OS[2]; } for (const os of OS) { const o = w.l * w.o + os, x = q[0] - q[3] * o, y = q[1] + q[2] * o; if (++k % 24 === 0) yield;
      F.cercaDe(x, y, 7, (e) => { if (!e.D || e.niv) return; const [d, se, lat] = F.proyecta(e, x, y), M = e.w * (e.n[0] + e.n[1]) / 2 - 1 + hw; if (d > M || se <= .01 || se >= e.L - .01) return;
        for (const D of e.D) if (D && F.vias.has(D)) { const u = D.g > 0 ? se : e.L - se; for (const f of D.F) if (abs(lat * D.g - f.o) < hw && u > f.a - .5 && u < f.b + 1) anota(f, u, s); } });
      for (const J of F.activos) if (J.K && x > J.caja[0] - hw && x < J.caja[2] + hw && y > J.caja[1] - hw && y < J.caja[3] + hw) for (const K of J.K) { const B = K.caja; if (K.niv < 0 || K.G.D.cerrada || K.F.D.cerrada) continue; if (x < B[0] - hw || x > B[2] + hw || y < B[1] - hw || y > B[3] + hw) continue; const n = K.P.length / 2 - 1; let me = hw, i0 = -1; for (let i = 0; i <= n; i++) { const d = hypot(K.P[2 * i] - x, K.P[2 * i + 1] - y); if (d < me) { me = d; i0 = i; } } if (i0 >= 0) anota(K, i0 * K.L / n, s); } } }
    // junta los tramos que se tocan en un solo cruce de banqueta a banqueta (o a camellón)
    // la Vía RecreActiva: un carril que acaba de llegar y le toca estar cerrado se cierra aquí. Si no, la calle de la ruta contaría como un cruce de cien metros y a la gente se la amontonaría en sus puntas
    if (w.rueda && F.alDia && F.alDia([...toca.keys()].filter((p) => p.carril && !p.D.cerrada).map((p) => p.D))) return yield* pasos(w, v);
    let cerro = false; if (!w.l && !w.rueda) for (const [p, l] of toca) if (p.carril && p.D.e.cl < 7 && !p.D.cerrada && l.reduce((s, t) => s + t.wb - t.wa, 0) > (p.D.e.cl < 6 ? 16 : 34)) { const t = l[0]; cerro = true; for (const D of t.p.D.e.D) if (D) F.cierra(D); } if (cerro) return yield* pasos(w, v);
    w.lo = -1e9; w.hi = 1e9; const l = [...toca.values()].flat().filter((t) => t.wb - t.wa < 34 && !(t.p.carril && t.p.D.cerrada)).sort((a, b) => a.wa - b.wa), Z = []; for (const t of l) { const m = COCHE * .55 + (t.p.carril ? 0 : .8) + (w.rueda ? .9 : 0); t.wa -= m; t.wb += m; t.ca -= hw; t.cb += hw; const u = Z[Z.length - 1]; const J = t.p.J, K = u && u.t[u.t.length - 1].p.J; if (u && t.wa < u.b + (J && J === K ? 7 : .9)) { u.b = max(u.b, t.wb); u.t.push(t); } else Z.push({ a: t.wa, b: t.wb, t: [t], q: new Set(), J: null, fase: -1 }); }
    // donde el camino empieza o acaba a media calle, la gente se queda en la orilla; por un andador no pasan coches
    for (const z of Z) { if (z.a < .5) { w.lo = z.b + .3; z.nada = true; } if (z.b > w.r.largo - .5) { w.hi = z.a - .3; z.nada = true; } } for (const t of w.t || []) if (t.g) { if (t[0] < -1e8) w.lo = max(w.lo, t[1]); if (t[1] > 1e8) w.hi = min(w.hi, t[0]); } if (w.lo > w.b - 1 || w.hi < w.a + 1 || w.lo > w.hi - 1) { w.t = [[-1e9, 1e9]]; w.zonas = []; w.zv = v; w.lo = -1e9; w.hi = 1e9; return; }
    for (const z of Z) { if (z.nada) continue; let J = null; for (const t of z.t) if (!t.p.carril) { J = t.p.J; break; } if (!J) for (const t of z.t) { const D = t.p.D; if (D.J1 && D.s1 - t.cb < 9) J = D.J1; else if (D.J0 && t.ca - D.s0 < 9) J = D.J0; } if (!J || J.fases < 1 || !J.br.some((B) => B.ctl === 3)) continue;
      // cruza el brazo del que salen o al que entran más de estos caminos
      const n = new Map(); for (const t of z.t) if (!t.p.carril) { for (const j of [t.p.j, t.p.o]) n.set(j, (n.get(j) || 0) + 1); } else { const j = t.p.D.J1 === J ? t.p.D.b1 : t.p.D.b0; n.set(j, (n.get(j) || 0) + 9); } const j = [...n].sort((a, b) => b[1] - a[1])[0][0], B = J.br[j]; if (B.ent && B.ctl === 3) { z.J = J; z.fase = B.fase; } else { const K = J.K && J.K.find((K) => K.o === j && !K.lado && J.br[K.j].ctl === 3); if (K) { z.J = J; z.fase = J.br[K.j].fase; } } }
    if (w.lo > 0) w.a = max(w.a, w.lo - .25); if (w.hi < 1e8) w.b = min(w.b, w.hi + .25); for (const z of Z) if (!z.nada) { if (w.a > z.a - .1 && w.a < z.b) w.a = z.b + .1; if (w.b > z.a && w.b < z.b + .1) w.b = z.a - .1; }
    // por dónde pisa la calle, para pintarle su paso de cebra
    for (const z of Z) { if (z.nada) continue; const o = w.l * w.o; punto(w.r, z.a, q); const x = q[0] - q[3] * o, y = q[1] + q[2] * o; punto(w.r, z.b, q); z.g = [x, y, q[0] - q[3] * o, q[1] + q[2] * o, an]; }
    w.zonas = Z; w.zv = v; hechos.n++; saca(w);
  }
  // quien ya cruzaba sigue apartando el paso; quien apareció a media calle se va a la orilla
  const saca = (w) => { for (const p of w.q || []) { const s = max(w.a, min(w.b, max(w.lo, min(w.hi, p.s)))), z = w.zonas.find((z) => !z.nada && s > z.a && s < z.b); if (z && p.z) { if (p.z !== z) p.z.q.delete(p); p.z = z; z.v = w.zv; z.q.add(p); } else { p.z = null; p.s = z ? s - z.a < z.b - s && z.a - .3 > w.a || z.b + .3 > w.b ? z.a - .3 : z.b + .3 : s; } } };
  // ¿se puede bajar? todo: también se aprovecha del coche que alcanza a parar
  const libre = (z, p, v, todo) => { const g = p.g, T0 = (t) => max(0, g > 0 ? t.wa - p.s : p.s - t.wb) / v, T1 = (t) => max(0, g > 0 ? t.wb - p.s : p.s - t.wa) / v;
    const ve = (t, h, c) => { const V = c.v; if (h > 70) return true; if (h < -(t.cb - t.ca) - c.L - .3) return true; const para = V * V / 4.6 + V * .7 + .6; if (h > para) return todo || V < .4 && h > 1 || h / max(V, 3) > T1(t) + .9; return V > 2.5 && (h + t.cb - t.ca + c.L) / V < T0(t) - .4; };
    for (const t of z.t) { const P = t.p; for (const c of P.l) { const h = F.sEn(c, P); if (h !== null && !ve(t, t.ca - h, c)) return false; }
      if (P.carril) { const J = P.D.J0; if (t.ca - P.a < 40 && J && J.K) for (const q of J.ok) if (q.K.G === P && !P.l.includes(q.c) && !ve(t, q.K.L - F.vaEn(q) + t.ca - P.a, q.c)) return false; }
      else for (const q of P.J.ok) if (q.K === P && !P.l.includes(q.c) && !ve(t, t.ca - F.vaEn(q), q.c)) return false; }
    return true; };
  // a media calle: si un vehículo largo todavía tapa el carril que sigue, lo deja acabar de pasar
  const tapado = (z, p) => { for (const t of z.t) { const d = p.g > 0 ? t.wa - p.s : p.s - t.wb; if (d < 0 || d > 1.5) continue; for (const c of t.p.l) { if (d > .8 && c.L < 7) continue; const h = F.sEn(c, t.p); if (h !== null && h > t.ca - .1 && h - c.L < t.cb + .3) return true; } } return false; };
  // ¿la luz del brazo que cruza seguirá en rojo todo el rato que tarda en pasar?
  const roja = (J, fase, T, t) => { for (let u = 0; u < t; u += 2) if (F.estado(J, fase, T + u)) return false; return !F.estado(J, fase, T + t); };
  // en una calle cerrada sin semáforo hay quien para a los coches: cada 56 s los detiene antes del cruce, 4 s después pasa la gente que alcanza y luego siguen ellos
  const turno = (z) => { if (z.turno === undefined) { const t = z.t.find((t) => t.p.J) || z.t[0], J = t.p.J || t.p.D.J1 || t.p.D.J0; z.turno = (J ? J.id : 0) * 7 % 56; } return (F.T + z.turno) % 56; };
  // de una calle cerrada nadie sale hasta que el cruce se vacía: un coche a media vuelta se quedaría encerrado entre la gente y los demás
  const vacio = (z) => z.t.every((t) => t.p.carril || t.p.l.every((c) => { const h = F.sEn(c, t.p); return h === null || h < .3 || h - c.L > t.cb; }));
  // el paso al que se cruza: a pie se apura el paso si la calle es muy ancha
  const ligero = (w, z, v) => max(v, 1.25, w.rueda ? (z.b - z.a) / (z.J ? 20 : 15) : 0);
  const cede = (w, p, v) => { const Z = w.zonas; if (!Z) return v; if (p.s < w.lo) { p.g = 1; p.s = w.lo; } else if (p.s > w.hi) { p.g = -1; p.s = w.hi; } const z0 = p.z; if (z0) { if (z0.v !== w.zv || p.s < z0.a - 1 || p.s > z0.b + 1 || (p.g > 0 ? p.s >= z0.b : p.s <= z0.a)) { z0.q.delete(p); z0.fin = F.T; p.z = null; } else if (tapado(z0, p)) { p.tp = (p.tp || 0) + 1; return 0; } else { p.tp = 0; return ligero(w, z0, v); } }
    for (const z of Z) { const d = p.g > 0 ? z.a - p.s : p.s - z.b; if (d < -.05 || d > .35 || z.nada) continue; const n = ligero(w, z, v), t = (z.b - z.a) / n; p.esp = (p.esp || 0) + 1;
      if (z.J) { const J = z.J, T = F.T; if (!roja(J, z.fase, T, t + .5) || !w.rueda && !F.estado(J, z.fase, T - 8)) return 0; }
      // si ya pasó mucha gente seguida y hay coches esperando, le toca a los coches
      // en los cruces grandes sin semáforo se pasa en grupos, todos los pasos del cruce al mismo tiempo
      if (!z.J && w.rueda) { z.quieren = F.T; const u = turno(z); if (u < 4 || u > 12) return 0; }
      else if (!z.J && z.grande === undefined) { const t = z.t.find((t) => t.p.J && (t.p.G.D.e.cl > 7 || t.p.F.D.e.cl > 7)); z.grande = t ? t.p.J.id : -1; } if (!z.J && !w.rueda && z.grande >= 0 && (F.T + z.grande * 7) % 36 > 6) return 0;
      if (!z.J && !w.rueda) { if (!z.q.size) { if (F.T - (z.fin || 0) > 1) z.desde = F.T; } else if (F.T - z.desde > 5) z.pausa = F.T + 14; if (F.T < (z.pausa || 0) || z.t.some((t) => t.p.J && F.T - t.p.J.resT < 1 && F.T - (z.fin || 0) < 25)) return 0; }
      if (p.esp % 9 !== 1 || w.rueda && !vacio(z) || !libre(z, p, n, z.J || p.esp > 420)) return 0; p.esp = 0; z.v = w.zv; z.q.add(p); p.z = z; return n; }
    return v; };
  const reune = (l) => { version.n++; for (const w of l) { const v = w.zt = version.n; F.tareas.push((function* () { if (w.zt !== v) return; yield* pasos(w, v); })()); if (w.zonas) saca(w); } vivas = l; };
  let vivas = [];
  // antes de cada paso del tráfico: lo apartado, en los carriles que todavía va a pisar quien cruza
  // los pasos a media cuadra, para que la cola no se pare encima
  let nl = -1, con = []; const libra = () => { nl = hechos.n; for (const p of con) p.limpia = null; con = []; for (const w of vivas) for (const z of w.zonas || []) if (!z.nada) for (const t of z.t) if (t.p.carril && t.p.D.e.cl > 6) { if (!t.p.limpia) { t.p.limpia = []; con.push(t.p); } t.p.limpia.push([t.ca - 1.2, t.cb + 1.2]); } };
  // a quien viene más lejos que esto le da tiempo de pasar al coche, pero sin pararse en la cebra; quien lleva 4 s esperando a que se quite un coche ya no lo detiene, si no está parado en su camino
  const LEJOS = 9;
  F.aparte = (mete) => { if (nl !== hechos.n) libra(); for (const w of vivas) if (w.zonas) for (const z of w.zonas) { if (w.rueda && !z.J && !z.nada && F.T - (z.quieren ?? -99) < 2 && (z.q.size || turno(z) < 12)) for (const t of z.t) mete(t.p, t.p.carril ? { a: t.ca, b: t.cb, v: 0, pie: true } : { a: 0, b: .1, v: 0, pie: true });
    if (!z.q.size) continue; const lejos = w.rueda ? 40 : LEJOS; for (const p of z.q) if (p.z !== z || !w.q.includes(p)) z.q.delete(p); for (const t of z.t) for (const p of z.q) if ((p.tp || 0) > 40 && !(p.s > t.wa - .4 && p.s < t.wb + .4)) continue; else if (p.g > 0 ? p.s < t.wb && p.s > t.wa - (t.p.carril ? 40 : lejos) : p.s > t.wa && p.s < t.wb + (t.p.carril ? 40 : lejos)) { mete(t.p, { a: t.ca, b: t.cb, v: 0, pie: true }); break; } } };
  return { cede, reune, hechos, zonas: () => vivas.flatMap((w) => w.rueda ? [] : w.zonas || []) };
};
