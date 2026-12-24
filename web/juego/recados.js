// Los recados: qué pasa en cada uno, paso por paso. Aquí no se dibuja nada: H (misiones.js) lo enseña, y las pruebas ponen otro H y los juegan sin pantalla.
// Cada recado es una función que se detiene en cada cuadro («yield») y sigue en el otro con los segundos que pasaron; si se le da una promesa, espera a que llegue.
// Lo que diga del agua sale del calendario del SIAPA (zones.json) o trae su fuente. Ninguno dice que en una colonia de verdad hoy no hay agua.
window.__recados = (J, H) => {
  "use strict";
  const { yo } = J, { hypot, min, max, abs, sin, cos, random, PI } = Math, DIAS = ["domingo", "lunes", "martes", "miércoles", "jueves", "viernes", "sábado"], LOS = DIAS.map((d) => /o$/.test(d) ? d + "s" : d), lejos = (a, b) => hypot(a.x - b.x, a.y - b.y), corto = (n) => n.replace(/\s*\(.*\)/, ""), junta = (l) => l.length < 2 ? l.join("") : l.slice(0, -1).join(", ") + " y " + l.at(-1);
  const baraja = (l) => { l = [...l]; for (let i = l.length - 1; i > 0; i--) { const k = random() * (i + 1) | 0; [l[i], l[k]] = [l[k], l[i]]; } return l; }, una = (l) => l[random() * l.length | 0];
  class Fallo extends Error {}

  // ---- lo que comparten: llegar, esperar, el vehículo prestado, la carga que se cae ----
  const espera = function* (s) { while (s > 0) s -= yield; }, quieto = (p, r = 10, v = 2) => lejos(p, yo) < r && hypot(yo.vx, yo.vy) < v;
  // un lugar para pararse en esa colonia, del lado que mira hacia p
  const puerta = function* (c, p = c, k = .5) { const d = lejos(c, p) || 1, m = min(k * c.radio, d) / d, x = c.x + (p.x - c.x) * m, y = c.y + (p.y - c.y) * m, o = yield H.orilla(x, y); if (!o) throw new Fallo("Por aquí no hay a quién llevarle"); return { ...o, nombre: corto(c.nombre), zona: c.zona, dias: c.dias }; };

  const TRAE = [];
  const presta = (A) => { TRAE.push(A); return A; };
  // cambia el coche de quien juega por el del recado; al terminar se lo regresa ahí donde quedó
  const enAuto = function* (...tipos) { const t = tipos.find((n) => J.manejo.TIPOS[n]) || Object.keys(J.manejo.TIPOS)[0], suyo = yo.auto; let A = null; yield H.tapa(() => { const { x, y, r } = yo; if (suyo) { J.manejo.baja(); J.autos.splice(J.autos.indexOf(suyo), 1); } A = presta(J.manejo.nuevo(t, x, y, r)); A.recado = true; J.manejo.sube(A); J.pon(x, y, suyo ? r : undefined); }); A.suyo = suyo; return A; };
  const devuelve = () => { for (const A of TRAE.splice(0)) { const aqui = yo.auto === A, { x, y, r } = A; if (aqui) J.manejo.baja(); const k = J.autos.indexOf(A); if (k >= 0) J.autos.splice(k, 1); if (!A.suyo) continue; const B = A.suyo; Object.assign(B, { x, y, r }); J.autos.push(B); if (aqui) { J.manejo.sube(B); J.pon(x, y, r); } else { const o = J.mundo.calle(x, y); if (o) Object.assign(B, { x: o.x, y: o.y, r: Math.atan2(o.dx, o.dy) }); } } };
  // que no se deje tirado el vehículo del recado
  let solo = 0; const cuida = (dt, A, quien, dice) => { solo = lejos(A, yo) > 45 ? solo + dt : 0; if (solo > 12 && solo - dt <= 12) H.habla(quien, dice); if (solo > 45) throw new Fallo("Dejaste sola la camioneta"); };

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
  const carga = (A, que, n) => { const T = A.t, lado = (T.lado || .9 * T.agarre || .8) * 9.81 * .66, frena = min(5.2, (T.frena || .8) * 9.81 * .62), caja = CAJAS[A.tipo]; let vx = yo.vx, vy = yo.vy, susto = 0, cae = 0, golpe = 0; const caidas = [], bultos = [], libre = () => caja?.lugares.find((l) => !bultos.some((b) => b.lugar === l));
    const sube = (r = random() * 6) => { const b = { que, abordo: Q, lugar: libre(), r, S: [0, 0, 0, 0], fase: random() * 6, t: 0, m: new Float32Array(16), quieta: true }; bultos.push(b); if (b.lugar) { acomoda(b, 0); COSAS.push(b); } return b; }, saca = (b) => { bultos.splice(bultos.indexOf(b), 1); quita(b); return b.lugar ? [b.x, b.y, b.z] : null; };
    const tira = () => { if (!bultos.length) return; const s = sin(yo.r), c = cos(yo.r), k = Q.al > 0 ? -1 : 1, b = bultos.reduce((a, b) => (b.lugar?.[1] ?? 0) * k < (a.lugar?.[1] ?? 0) * k ? b : a), p = saca(b) || [yo.x - s * T.l * .35 + c * (T.w + .35) * k, yo.y - c * T.l * .35 - s * (T.w + .35) * k, yo.z + 1.25]; susto = 0; cae = 1.4; const q = suelta(que, ...p, yo.vx * .88 + c * k * 1.9, yo.vy * .88 - s * k * 1.9, b.lugar ? 3.4 : .8, b.r); q.carga = true; caidas.push(q); Q.cayo?.(q, caidas.length); };
    const Q = { A, caja, get n() { return bultos.length; }, de: n, susto: 0, al: 0, af: 0, caidas, tira, cayo: null, recoge: null,
      // de la caja a la banqueta: el que quede más a la mano
      baja: (p) => { const b = bultos.reduce((a, b) => (b.lugar?.[1] ?? 0) < (a.lugar?.[1] ?? 0) ? b : a); return baja(que, p, saca(b)); },
      cuadro: (dt) => { if (yo.auto !== A || dt <= 0) { vx = yo.vx; vy = yo.vy; Q.al *= .9; Q.af *= .9; return; } const s = sin(yo.r), c = cos(yo.r), tope = (a) => max(-14, min(14, a)), ax = tope((yo.vx - vx) / dt), ay = tope((yo.vy - vy) / dt), k = min(1, dt * 7); golpe -= dt; vx = yo.vx; vy = yo.vy; Q.al += (ax * c - ay * s - Q.al) * k; Q.af += (ax * s + ay * c - Q.af) * k; cae -= dt;
        const pasa = max(0, abs(Q.al) - lado) / lado + max(0, abs(Q.af) - frena) / frena; susto = pasa > 0 ? susto + pasa * dt * 2.6 : max(0, susto - dt * .7); Q.susto = min(1, susto); if (susto > 1 && cae <= 0) tira();
        for (const b of [...caidas]) if (b.quieta && !b.va && Q.n < n && lejos(b, yo) < T.l + 2.4 && hypot(yo.vx, yo.vy) < 3) { b.quieta = b.caida = false; H.marcas(); const l = libre() || [-2, 0]; b.va = { t: 0, dura: .7, de: [b.x, b.y, b.z], lx: b.lx, a: () => deAuto(A, ...l, (caja?.piso ?? 1.05) + ALTO), fin: () => { quita(b); caidas.splice(caidas.indexOf(b), 1); sube(b.r); Q.recoge?.(); } }; } } };
    for (let i = 0; i < n; i++) sube(); choca = (f) => { if (f < 3 || yo.auto !== A || golpe > 0) return; golpe = 1.5; tira(); if (f > 8) tira(); }; return Q; };
  let choca = null; J.oye("choque", (c) => choca?.(c.fuerza)); J.oye("atropella", () => choca?.(4));
  // de la camioneta a la banqueta, de un brinco
  const baja = (que, p, de = null) => { const o = (p.medio ?? 3) + .9 - (p.fuera ?? 0), a = 1.1, x = p.x + (p.dy ?? 0) * o + (p.dx ?? 0) * a, y = p.y - (p.dx ?? 1) * o + (p.dy ?? 0) * a; de ||= [yo.x, yo.y, yo.z + 1.3]; const b = suelta(que, ...de); b.va = { t: 0, dura: .75, de, lx: 0, a: () => [x, y, J.mundo.piso(x, y, 1e4) + ALTO], alto: 1.4 }; return b; };

  // ---- 1. los garrafones de doña Mago: el calendario dice a qué puertas ----
  const garrafones = function* () {
    const cal = yield H.calendario; if (!cal) throw new Fallo("No llegó el calendario"); const Z = cal.zones, K = (yield H.carta).colonias, dias = (z) => Z.find((q) => q.zone === z).weekdays, base = { x: yo.x, y: yo.y };
    const cerca = K.filter((c) => !/SIN NOMBRE/.test(c.nombre) && c.zonas && !(c.zonas & c.zonas - 1) && c.radio >= 120 && lejos(c, base) - c.radio * .5 < 2300).map((c) => { const zona = Math.log2(c.zonas) + 1; return { ...c, zona, dias: dias(zona) }; });
    let hoy = -1, si, no; for (const d of baraja([1, 2, 3, 4, 5, 6, 0])) { si = cerca.filter((c) => c.dias.includes(d)); no = cerca.filter((c) => c.dias.length && !c.dias.includes(d)); if (si.length > 3 && no.length) { hoy = d; break; } } if (hoy < 0) throw new Fallo("Por aquí no hay a quién llevarle");
    const orden = (l, p, m = 0) => [...l].sort((a, b) => abs(lejos(a, p) - a.radio * .5 - m) - abs(lejos(b, p) - b.radio * .5 - m)), saca = (l, c) => l.filter((q) => q !== c);
    const uno = orden(si, base, 420)[0]; si = saca(si, uno); const p1 = yield* puerta(uno, base), zonas = [...new Set(Z.filter((z) => z.weekdays.includes(hoy)).map((z) => z.zone))];
    H.habla("mago", "¡Qué bueno que llegaste! Mi sobrino fue por un tejuino y no volvió."); const A = yield* enAuto("pickup2", "vagoneta"); if (typeof A.tinte !== "number") A.tinte = [.13, .30, .60]; const Q = carga(A, "garrafon", 5); let dados = 0, tirados = 0, gana = 0;
    const golpes = ["¡Oí ese golpe hasta acá! Regresa por él, que está entero.", "¡Que son garrafones, no boliche!", "Voy a mandar a mi sobrino con la escoba."]; Q.cayo = () => { H.salta("mago", golpes[min(tirados++, 2)]); }; Q.recoge = () => H.salta("mago", una(["¡Ese! Límpialo tantito y como nuevo.", "Ese ya se sabe el camino."]));
    const cuadro = function* () { const dt = yield; cuida(dt, A, "mago", "¿Y mi camioneta? No me la dejes sola."); Q.cuadro(dt); H.medidor({ icono: "garrafon", n: Q.n, de: 5, susto: Q.susto }); if (Q.n < 1 && !Q.caidas.some((b) => lejos(b, yo) < 160)) throw new Fallo("Se acabaron los garrafones"); return dt; };
    const entrega = (p, quien, dice, paga) => { dados++; gana += paga; Q.baja(p); H.celebra(p); H.paga(paga, "Un garrafón"); J.avisa("entrega", p); H.salta(quien, dice); };
    H.habla("mago", "Son cuatro garrafones, y uno por si las moscas. Van sueltos: suave en las vueltas."); H.habla("mago", `Digamos que es ${DIAS[hoy]}. En el calendario del SIAPA, los ${LOS[hoy]} ${zonas.length > 1 ? "les toca racionamiento a las zonas" : "le toca racionamiento a la zona"} ${junta(zonas)}.`);
    H.cartel({ cara: "mago", sobre: "Lleva un garrafón a", titulo: p1.nombre }); H.puertas([p1], hoy); H.meta(p1); while (!(quieto(p1) && Q.n)) yield* cuadro(); entrega(p1, "abuela", "¡Bendito sea! Ya iba a hacer el café con agua mineral.", 60);
    // los otros los escoge quien juega: dos puertas les toca hoy y una no
    const dos = orden(si, p1, 500).slice(0, 2), otra = orden(no, p1, 500)[0], puertas = []; for (const c of baraja([...dos, otra])) puertas.push(yield* puerta(c, p1)); const gente = baraja([["joven", "¡A tiempo! Déjalo junto a la bici, que yo lo subo."], ["beto", "Aquí mero. Se agradece, yo ya no estoy para cargarlos."]]);
    H.meta(null); H.cartel({ cara: "mago", sobre: `Es ${DIAS[hoy]}`, titulo: "¿A quiénes les toca?" }); H.habla("mago", "Faltan dos, y tú los escoges: fíjate en la zona y en el día."); H.puertas(puertas, hoy);
    let faltan = 2; while (faltan) { yield* cuadro(); const p = Q.n && puertas.find((q) => !q.hecha && quieto(q)); if (!p) continue; p.hecha = true; if (p.dias.includes(hoy)) { faltan--; p.bien = true; entrega(p, ...gente.pop(), 60); } else H.salta("tubos", `¿En ${DIAS[hoy]}? No, corazón: a esta zona le tocan los ${junta(p.dias.map((d) => LOS[d]))}.`); H.puertas(puertas, hoy); }
    // la comadre
    const libres = si.filter((c) => !dos.includes(c)), casa = yield* puerta(orden(libres.length ? libres : [uno], yo, 650)[0], yo); H.llama("chelo", "¡Mago, auxilio! Se me acabó el garrafón y traigo champú en los ojos."); H.habla("mago", "Es mi comadre. Llévale uno, ¡córrele!");
    H.cartel({ cara: "chelo", sobre: "Corre con Chelo", titulo: casa.nombre }); H.puertas([casa], hoy); H.meta(casa); let reloj = 40 + lejos(casa, yo) * 1.4 / 8; while (!(quieto(casa) && Q.n)) { reloj -= yield* cuadro(); H.reloj(max(0, reloj)); }
    const pronto = reloj > 0, sobra = () => { H.paga(30); return 30; }; entrega(casa, "chelo", pronto ? "¡Ay, qué rápido! Toma, para tu tejuino." : "Ya me enjuagué con agua de jamaica. Quedé color de rosa.", pronto ? 110 : 60); H.reloj(null); H.puertas(null); H.meta(null); yield* espera(3.4);
    return { titulo: "Todos con su garrafón", cuentas: [[`${dados} garrafones`, gana - (pronto ? 50 : 0)], ...(pronto ? [["La propina de la comadre", 50]] : []), ...(Q.n ? [["El que sobró te lo quedas", sobra()]] : [])], dice: "Con gente así, a mi sobrino ya le quité el puesto.",
      dato: { texto: `El día fue de mentiras; el calendario, no: a la zona ${p1.zona} le tocan los ${junta(p1.dias.map((d) => LOS[d]))}, según el SIAPA.`, fuente: `Calendario del SIAPA (lo revisamos el ${new Date(cal.checked + "T12:00").toLocaleDateString("es-MX", { day: "numeric", month: "long", year: "numeric" })})`, liga: cal.source.match(/https:\S+/)[0] } };
  };

  const LISTA = [
    { id: "garrafones", cara: "mago", nombre: "Los garrafones de doña Mago", sobre: "Ve con doña Mago", pide: "Busca quien reparta", x: -2262, y: 118, corre: garrafones },
  ];

  // ---- el que los lleva de principio a fin: pase lo que pase, al terminar todo queda como estaba ----
  let ahora = null, hace = null, aguarda = null, toca = 0; const limpia = () => { devuelve(); COSAS.length = 0; choca = null; solo = 0; hace = aguarda = null; ahora = null; H.limpia(); };
  const acaba = (m, bien, r) => { const f = { id: m.id, nombre: m.nombre, cara: m.cara, bien, ...r }; J.avisa("mision", { id: m.id, estado: bien ? "ganada" : "perdida" }); H.fin(f); };
  const avanza = (v) => { const m = ahora; try { const q = hace.next(v); if (q.done) { hace = null; acaba(m, true, q.value); } else if (q.value?.then) { const e = aguarda = {}; q.value.then((r) => { e.r = r; e.ya = true; }, () => { e.ya = true; }); } } catch (e) { hace = null; if (!(e instanceof Fallo)) console.warn(e); acaba(m, false, { titulo: e instanceof Fallo ? e.message : "Algo se descompuso", dice: "Ni modo. Mañana van amarrados." }); } };
  return { LISTA, COSAS, Fallo, get ahora() { return ahora; }, get corre() { return !!hace; }, empieza: (id) => { if (ahora) limpia(); ahora = LISTA.find((m) => m.id === id); hace = ahora.corre(); toca++; J.avisa("mision", { id, estado: "empieza" }); avanza(); }, deja: () => { if (ahora) { J.avisa("mision", { id: ahora.id, estado: "dejada" }); limpia(); } }, limpia,
    cuadro: (dt) => { if (COSAS.length) mueveCosas(min(.05, dt)); if (!hace) return; if (aguarda) { if (!aguarda.ya) return; const r = aguarda.r; aguarda = null; avanza(r); return; } if (dt > 0) avanza(dt); } };
};
