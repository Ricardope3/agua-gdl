// Los recados: qué pasa en cada uno, paso por paso. Aquí no se dibuja nada: H (misiones.js) lo enseña.
// Cada recado es una función que se detiene en cada cuadro («yield») y sigue en el otro con los segundos que pasaron; si se le da una promesa, espera a que llegue.
// Lo que diga del agua sale del calendario del SIAPA (zones.json) o trae su fuente. Ninguno dice que en una colonia de verdad hoy no hay agua.
window.__recados = (J, H) => {
  "use strict";
  const { yo } = J, { hypot, min, max, abs, sin, cos, random, PI } = Math, DIAS = ["domingo", "lunes", "martes", "miércoles", "jueves", "viernes", "sábado"], LOS = DIAS.map((d) => /o$/.test(d) ? d + "s" : d), lejos = (a, b) => hypot(a.x - b.x, a.y - b.y), corto = (n) => n.replace(/\s*\(.*\)/, ""), junta = (l) => l.length < 2 ? l.join("") : l.slice(0, -1).join(", ") + " y " + l.at(-1);
  const baraja = (l) => { l = [...l]; for (let i = l.length - 1; i > 0; i--) { const k = random() * (i + 1) | 0; [l[i], l[k]] = [l[k], l[i]]; } return l; }, una = (l) => l[random() * l.length | 0];
  class Fallo extends Error { constructor(titulo, dice) { super(titulo); this.dice = dice; } }

  // ---- lo que comparten: llegar, esperar, el vehículo prestado, la carga que se cae ----
  const espera = function* (s) { while (s > 0) s -= yield; }, quieto = (p, r = 10, v = 2) => lejos(p, yo) < r && hypot(yo.vx, yo.vy) < v;
  // dónde pararse: ruta.js da el carril de la orilla, y al acercarse, ya con la ciudad cargada, se revisa que quepa el coche; si hay un poste o alguien estacionado, se corre por la misma calle
  const LUGARES = [], cabe = (x, y, dx, dy) => { let ok = true; const z = J.C.altura(x, y); for (const a of [-2.2, 0, 2.2]) J.mundo.contra(x + dx * a, y + dy * a, 1, z + .35, z + 1.6, (T) => { if (T.que !== 1 && T.que !== 4) ok = false; }); return ok; };
  const despeja = (p) => { if (p.visto || !p.dx && !p.dy || lejos(p, yo) > 230 || !J.mundo.listo(p.x, p.y)) return false; p.visto = true; for (const [x, y, dx, dy] of [[p.x, p.y, p.dx, p.dy], ...p.otros || []]) if (cabe(x, y, dx, dy)) { if (x === p.x && y === p.y) return false; Object.assign(p, { x, y, dx, dy, n: (p.n || 0) + 1 }); return true; } return false; };
  const lugar = function* (x, y) { const o = yield H.orilla(x, y); if (!o) throw new Fallo("Por aquí no hay a dónde ir", "Prueba otra vez desde otro rumbo."); LUGARES.push(o); return o; };
  // un lugar para pararse en esa colonia, del lado que mira hacia p
  const puerta = function* (c, p = c, k = .5) { const d = lejos(c, p) || 1, m = min(k * c.radio, d) / d, o = yield* lugar(c.x + (p.x - c.x) * m, c.y + (p.y - c.y) * m); return Object.assign(o, { nombre: corto(c.nombre), zona: c.zona, dias: c.dias }); };

  const TRAE = [];
  const presta = (A) => { TRAE.push(A); return A; };
  // cambia el coche de quien juega por el del recado; al terminar se lo regresa ahí donde quedó
  const enAuto = function* (...tipos) { const t = tipos.find((n) => J.manejo.TIPOS[n]) || Object.keys(J.manejo.TIPOS)[0], suyo = yo.auto; let A = null; yield H.tapa(() => { const { x, y, r } = yo; if (suyo) { J.manejo.baja(); J.autos.splice(J.autos.indexOf(suyo), 1); } A = presta(J.manejo.nuevo(t, x, y, r)); A.recado = true; J.manejo.sube(A); J.pon(x, y, suyo ? r : undefined); }); A.suyo = suyo; return A; };
  const devuelve = () => { for (const A of TRAE.splice(0)) { const aqui = yo.auto === A, { x, y, r } = A; if (aqui) J.manejo.baja(); const k = J.autos.indexOf(A); if (k >= 0) J.autos.splice(k, 1); if (!A.suyo) continue; const B = A.suyo, planta = (x, y, r) => J.manejo.planta ? J.manejo.planta(B, x, y, r) : Object.assign(B, { x, y, r }); planta(x, y, r); J.autos.push(B); if (aqui) { J.manejo.sube(B); J.pon(x, y, r); } else { const o = J.mundo.calle(x, y); if (o) planta(o.x, o.y, Math.atan2(o.dx, o.dy)); } } };
  // que no se deje tirado el vehículo del recado
  let solo = 0; const cuida = (dt, A, quien, dice, titulo = "Dejaste sola la camioneta") => { solo = lejos(A, yo) > 45 ? solo + dt : 0; if (solo > 12 && solo - dt <= 12) H.habla(quien, dice); if (solo > 45) throw new Fallo(titulo); };

  // cosas sueltas en la calle: vuelan, botan, ruedan cuesta abajo y se quedan
  const COSAS = []; const suelta = (que, x, y, z, vx = 0, vy = 0, vz = 0, r = 0) => { const c = { que, x, y, z, vx, vy, vz, r, gira: random() * 6, lx: 0, w: 5 * (random() - .5), t: 0, quieta: false }; COSAS.push(c); return c; }, quita = (c) => { const k = COSAS.indexOf(c); if (k >= 0) COSAS.splice(k, 1); };
  const mueveCosas = (dt) => { for (const c of COSAS) { c.t += dt; if (c.abordo) { acomoda(c, dt); continue; } if (c.va) { c.va.t = min(1, c.va.t + dt / c.va.dura); const t = c.va.t, a = c.va.de, b = c.va.a(); c.x = a[0] + (b[0] - a[0]) * t; c.y = a[1] + (b[1] - a[1]) * t; c.z = a[2] + (b[2] - a[2]) * t + 4 * (c.va.alto || 1.1) * t * (1 - t); c.lx = c.va.lx + ((c.va.lx1 || 0) - c.va.lx) * t; if (t >= 1) { const f = c.va.fin; c.va = null; c.quieta = true; f?.(); } continue; }
    if (c.quieta) continue; const R = .14, z = J.mundo.piso(c.x, c.y, c.z + .5) + R; c.vz -= 9.81 * dt; c.x += c.vx * dt; c.y += c.vy * dt; c.z += c.vz * dt; if (c.z < z) { c.z = z; if (c.vz < -1.2) { c.vz *= -.34; c.vx *= .72; c.vy *= .72; } else { c.vz = 0; const e = 1.5, g = -6 * dt / (2 * e); c.vx += (J.mundo.piso(c.x + e, c.y, c.z + .5) - J.mundo.piso(c.x - e, c.y, c.z + .5)) * g; c.vy += (J.mundo.piso(c.x, c.y + e, c.z + .5) - J.mundo.piso(c.x, c.y - e, c.z + .5)) * g; const f = max(0, 1 - dt * 1.1); c.vx *= f; c.vy *= f; } }
    J.mundo.contra(c.x, c.y, .2, c.z - .1, c.z + .3, (T) => { if (T.que === 1) return; c.x += T.nx * T.hondo; c.y += T.ny * T.hondo; const n = c.vx * T.nx + c.vy * T.ny; if (n < 0) { c.vx -= 1.4 * n * T.nx; c.vy -= 1.4 * n * T.ny; } });
    const v = hypot(c.vx, c.vy); c.lx += (PI / 2 - c.lx) * min(1, dt * 7); if (v > .3) { c.r = Math.atan2(c.vx, c.vy) + PI / 2; c.gira += v / R * dt; } if (v < .12 && c.vz === 0 && c.t > 1.5) { c.quieta = true; if (c.carga) { c.caida = true; H.marcas(); } } } };

  // un punto del coche (metros hacia el frente, a la izquierda y arriba), puesto en la ciudad
  const deAuto = (A, x, y, z) => { const P = A.pose; if (!P) { const s = sin(A.r), c = cos(A.r); return [A.x + s * x - c * y, A.y + c * x + s * y, A.z + z]; } const R = P.R; return [P.x + R[0] * x + R[3] * y + R[6] * z, P.y + R[1] * x + R[4] * y + R[7] * z, P.z + R[2] * x + R[5] * y + R[8] * z]; };
  // dónde va cada bulto en la caja de la camioneta: como el cinco del dado, para contarlos de un vistazo
  const CAJAS = { pickup2: { piso: .6, lugares: [[-.5, .3], [-.5, -.3], [-.93, 0], [-1.36, .3], [-1.36, -.3]] } };
  // la carga va suelta: se corre y se ladea con cada vuelta y cada enfrenón, y si no se le afloja, brinca uno
  const acomoda = (b, dt) => { const Q = b.abordo, S = b.S, k = [min(.11, max(-.11, -Q.af * .016)), min(.11, max(-.11, Q.al * .016))], t = b.t * 19 + b.fase; for (const i of [0, 1]) { S[i + 2] += ((k[i] - S[i]) * 110 - S[i + 2] * 9) * dt; S[i] += S[i + 2] * dt; } if (!b.lugar) return;
    const g = Q.susto * .08, lf = S[0] * 1.3 + g * sin(t), li = S[1] * 1.3 + g * cos(t * .83), P = Q.A.pose, R = P ? P.R : [sin(Q.A.r), cos(Q.A.r), 0, -cos(Q.A.r), sin(Q.A.r), 0, 0, 0, 1], u = [0, 1, 2].map((i) => R[6 + i] + R[3 + i] * li + R[i] * lf), nu = hypot(...u); for (const i of [0, 1, 2]) u[i] /= nu;
    let e = [0, 1, 2].map((i) => R[i] * cos(b.r) + R[3 + i] * sin(b.r)); const d = e[0] * u[0] + e[1] * u[1] + e[2] * u[2]; e = e.map((v, i) => v - d * u[i]); const ne = hypot(...e); e = e.map((v) => v / ne); const f = [u[1] * e[2] - u[2] * e[1], u[2] * e[0] - u[0] * e[2], u[0] * e[1] - u[1] * e[0]], p = deAuto(Q.A, b.lugar[0] + S[0], b.lugar[1] + S[1], Q.caja.piso + .13 * hypot(li, lf)); b.x = p[0] + u[0] * ALTO; b.y = p[1] + u[1] * ALTO; b.z = p[2] + u[2] * ALTO; b.m.set([...e, 0, ...f, 0, ...u, 0, b.x, b.y, b.z, 1]); }, ALTO = .245;
  // lo que siente lo que va a bordo de A: Q.al hacia un lado y Q.af hacia el frente, en m/s² y sin brincos
  const siente = (A, Q) => { let vx = yo.vx, vy = yo.vy; Q.al = Q.af = 0; return (dt) => { if (yo.auto !== A || dt <= 0) { vx = yo.vx; vy = yo.vy; Q.al *= .9; Q.af *= .9; return false; } const s = sin(yo.r), c = cos(yo.r), tope = (a) => max(-14, min(14, a)), ax = tope((yo.vx - vx) / dt), ay = tope((yo.vy - vy) / dt), k = min(1, dt * 7); vx = yo.vx; vy = yo.vy; Q.al += (ax * c - ay * s - Q.al) * k; Q.af += (ax * s + ay * c - Q.af) * k; return true; }; };
  const carga = (A, que, n) => { const T = A.t, lado = (T.lado || .9 * T.agarre || .8) * 9.81 * .66, frena = min(5.2, (T.frena || .8) * 9.81 * .62), caja = CAJAS[A.tipo]; let susto = 0, cae = 0, golpe = 0; const caidas = [], bultos = [], libre = () => caja?.lugares.find((l) => !bultos.some((b) => b.lugar === l));
    const sube = (r = random() * 6) => { const b = { que, abordo: Q, lugar: libre(), r, S: [0, 0, 0, 0], fase: random() * 6, t: 0, m: new Float32Array(16), quieta: true }; bultos.push(b); if (b.lugar) { acomoda(b, 0); COSAS.push(b); } return b; }, saca = (b) => { bultos.splice(bultos.indexOf(b), 1); quita(b); return b.lugar ? [b.x, b.y, b.z] : null; };
    const tira = () => { if (!bultos.length) return; const s = sin(yo.r), c = cos(yo.r), k = Q.al > 0 ? -1 : 1, b = bultos.reduce((a, b) => (b.lugar?.[1] ?? 0) * k < (a.lugar?.[1] ?? 0) * k ? b : a), p = saca(b) || [yo.x - s * T.l * .35 + c * (T.w + .35) * k, yo.y - c * T.l * .35 - s * (T.w + .35) * k, yo.z + 1.25]; susto = 0; cae = 1.4; const q = suelta(que, ...p, yo.vx * .88 + c * k * 1.9, yo.vy * .88 - s * k * 1.9, b.lugar ? 3.4 : .8, b.r); q.carga = true; caidas.push(q); Q.cayo?.(q, caidas.length); };
    const Q = { A, caja, get n() { return bultos.length; }, de: n, susto: 0, al: 0, af: 0, caidas, tira, cayo: null, recoge: null,
      // de la caja a la banqueta: el que quede más a la mano
      baja: (p) => { const b = bultos.reduce((a, b) => (b.lugar?.[1] ?? 0) < (a.lugar?.[1] ?? 0) ? b : a); return baja(que, p, saca(b)); },
      cuadro: (dt) => { if (!va(dt)) return; golpe -= dt; cae -= dt;
        const pasa = max(0, abs(Q.al) - lado) / lado + max(0, abs(Q.af) - frena) / frena; susto = pasa > 0 ? susto + pasa * dt * 2.6 : max(0, susto - dt * .7); Q.susto = min(1, susto); if (susto > 1 && cae <= 0) tira();
        for (const b of [...caidas]) if (b.quieta && !b.va && Q.n < n && lejos(b, yo) < T.l + 2.4 && hypot(yo.vx, yo.vy) < 3) { b.quieta = b.caida = false; H.marcas(); const l = libre() || [-2, 0]; b.va = { t: 0, dura: .7, de: [b.x, b.y, b.z], lx: b.lx, a: () => deAuto(A, ...l, (caja?.piso ?? 1.05) + ALTO), fin: () => { quita(b); caidas.splice(caidas.indexOf(b), 1); sube(b.r); Q.recoge?.(); } }; } } };
    const va = siente(A, Q); for (let i = 0; i < n; i++) sube(); choca = (f) => { if (f < 3 || yo.auto !== A || golpe > 0) return; golpe = 1.5; tira(); if (f > 8) tira(); }; return Q; };
  let choca = null; J.oye("choque", (c) => choca?.(c.fuerza)); J.oye("atropella", () => choca?.(4));
  // de la camioneta a la banqueta, de un brinco
  const baja = (que, p, de = null) => { const o = (p.medio ?? 3) + .9 - (p.fuera ?? 0), a = 1.1, x = p.x + (p.dy ?? 0) * o + (p.dx ?? 0) * a, y = p.y - (p.dx ?? 1) * o + (p.dy ?? 0) * a; de ||= [yo.x, yo.y, yo.z + 1.3]; const b = suelta(que, ...de); b.va = { t: 0, dura: .75, de, lx: 0, a: () => [x, y, J.mundo.piso(x, y, 1e4) + ALTO], alto: 1.4 }; return b; };

  // ---- los recados: cada uno vive en su archivo (recado-ID.js) y llega cuando se pide ----
  const LISTA = [
    { id: "garrafones", cara: "mago", nombre: "Los garrafones de doña Mago", sobre: "Ve con doña Mago", pide: "Busca quien reparta", x: -2262, y: 118, ni: "Ni modo. Mañana van amarrados." },
  ], K = { J, H, yo, Fallo, DIAS, LOS, lejos, corto, junta, baraja, una, espera, quieto, lugar, puerta, enAuto, cuida, siente, COSAS, suelta, quita, deAuto, carga, baja };
  const juega = function* (m) { const D = window.__recadosDe ||= {}; if (!D[m.id]) yield J.C.trae(`/juego/recado-${m.id}.js`); if (!D[m.id]) throw new Fallo("No llegó el recado", "Revisa tu internet y vuelve a intentar."); return yield* D[m.id](K); };

  // ---- el que los lleva de principio a fin: pase lo que pase, al terminar todo queda como estaba ----
  let ahora = null, hace = null, aguarda = null; const limpia = () => { devuelve(); COSAS.length = LUGARES.length = 0; choca = null; solo = 0; hace = aguarda = null; ahora = null; H.limpia(); };
  const acaba = (m, bien, r) => { const f = { id: m.id, nombre: m.nombre, cara: m.cara, bien, ...r }; J.avisa("mision", { id: m.id, estado: bien ? "ganada" : "perdida" }); H.fin(f); };
  const avanza = (v) => { const m = ahora; try { const q = hace.next(v); if (q.done) { hace = null; acaba(m, true, q.value); } else if (q.value?.then) { const e = aguarda = {}; q.value.then((r) => { e.r = r; e.ya = true; }, () => { e.ya = true; }); } } catch (e) { hace = null; if (!(e instanceof Fallo)) console.warn(e); acaba(m, false, { titulo: e instanceof Fallo ? e.message : "Algo se descompuso", dice: e.dice || m.ni }); } };
  return { LISTA, COSAS, Fallo, DIAS, junta, despeja, get ahora() { return ahora; }, get corre() { return !!hace; }, empieza: (id) => { if (ahora) limpia(); ahora = LISTA.find((m) => m.id === id); hace = juega(ahora); J.avisa("mision", { id, estado: "empieza" }); avanza(); }, deja: () => { if (ahora) { J.avisa("mision", { id: ahora.id, estado: "dejada" }); limpia(); } }, limpia,
    cuadro: (dt) => { if (COSAS.length) mueveCosas(min(.05, dt)); if (!hace) return; let movio = false; for (const p of LUGARES) if (despeja(p)) movio = true; if (movio) H.marcas(); if (aguarda) { if (!aguarda.ya) return; const r = aguarda.r; aguarda = null; avanza(r); return; } if (dt > 0) avanza(dt); } };
};
