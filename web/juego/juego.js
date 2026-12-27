// El juego de /guadalajara-3d: manejar y caminar por la ciudad. Se descarga sólo cuando alguien lo pide: #manejar, o #a-pie=lugar y #en-coche=lugar, que empiezan ahí (los botones de cada lugar).
// Aquí están el reloj, lo que comparten las partes y las pruebas. Cada parte vive en su archivo y se anota en window.__partes: mundo, ley, manejo, jugador, misiones y fluidez.
// Metros, segundos y radianes. x al este, y al norte, z arriba. El rumbo r es 0 al norte y crece hacia el este, como cam.r: al frente es (sin r, cos r) y a la derecha (cos r, -sin r).
window.__juego = async (C) => {
  "use strict";
  const ORDEN = ["mundo", "ley", "manejo", "jugador", "misiones", "fluidez"], PASO = 1 / 120;
  await Promise.all([C.calle, ...ORDEN.map((p) => C.trae(`/juego/${p}.js`))]);

  const oyentes = {}, J = {
    C, V: C.V, t: 0, marcha: false, pausa: false,
    // quien juega: dónde está, su velocidad y su rumbo. auto es el que maneja; a pie es null
    yo: { x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, r: 0, w: 0, auto: null, dinero: 0 },
    // lo que pide, de 0 a 1; gira, lado y mira, de -1 a 1. pulsa trae lo que se apretó en este cuadro: "usa", "camara", "pausa"…
    entrada: { gira: 0, acelera: 0, frena: 0, mano: 0, corre: 0, lado: 0, adelante: 0, miraX: 0, miraY: 0, claxon: 0 }, pulsa: new Set(),
    // los coches del juego: el que se maneja y los que se dejaron parados
    autos: [],
    // los coches de la ciudad que están a la mano, para chocar contra ellos (los apunta ley, los lee mundo.contra)
    cuerpos: [],
    // lo que ve la página (C.mando)
    camara: { ojo: [0, 0, 0], f: [0, 1, 0], gira: 0, fov: 1.05, cerca: .3 },
    oye: (que, fn) => { (oyentes[que] ||= []).push(fn); }, avisa: (que, dato) => { for (const fn of oyentes[que] || []) fn(dato); },
  };
  const nodo = J.nodo = document.createElement("div"); nodo.id = "juego"; nodo.hidden = true; C.escena.append(nodo);
  await new Promise((ok) => { const l = document.createElement("link"); l.rel = "stylesheet"; l.href = "/juego/juego.css"; l.onload = l.onerror = ok; document.head.append(l); });

  // cada parte recibe J y regresa lo que necesite: lee(dt), paso(h), cuadro(dt), entra(), sale(), datos()
  const partes = ORDEN.map((p) => [p, window.__partes[p](J)]); for (const [p, q] of partes) J[p] = q; const de = (que) => partes.map(([, q]) => q[que]).filter(Boolean), leen = de("lee"), pasan = de("paso"), cuadran = de("cuadro");
  const paso = (dt) => { const n = Math.max(1, Math.ceil(dt / PASO - 1e-6)), h = dt / n; for (let i = 0; i < n; i++) { J.t += h; for (const f of pasan) f(h); } };
  let espera = false; const cuadro = (t, ms) => { const dt = Math.min(.1, ms / 1000); for (const f of leen) f(dt); let listo = J.mundo.listo(J.yo.x, J.yo.y); if (listo && llega) { llega.t += dt; if (llega.t > .4 && (C.niveles && (llega.modo === "pie" || hayCoches(llega)) || llega.t > 4)) ubica(); if (llega) listo = false; } if (listo === espera) { espera = !listo; C.escena.classList.toggle("espera", espera); } if (tarde && listo && hayCoches(J.yo)) { tarde = false; if (J.yo.auto) abre(); } if (!J.pausa && listo && dt > 0) paso(dt); for (const f of cuadran) f(dt); J.pulsa.clear(); };

  // lo que no es el juego deja de recibir teclas y dedos mientras se maneja
  let apartados = []; const aparta = (si) => { if (!si) { for (const e of apartados) e.inert = false; apartados = []; return; } apartados = [C.lienzo]; for (let e = C.escena; e !== document.body; e = e.parentElement) for (const h of e.parentElement.children) if (h !== e && !h.inert && h.tagName !== "SCRIPT") apartados.push(h); for (const e of apartados) e.inert = true; };
  const puesto = (id) => document.getElementById(id).getAttribute("aria-pressed") === "true";
  // llegar a un lugar, a pie o en coche: { modo: "pie" | "coche", x, y, r, cerca, fijo, alto }. Se espera a que estén sus casas y sus puestos, y entonces se busca dónde cabe: a pie, un punto libre y despejado, viendo hacia lo largo; en coche, la calle libre más cercana. cerca: el lugar está en la calle misma, como un tianguis; fijo: justo ahí; alto: en el piso de arriba
  let llega = null; const { sin, cos, PI, hypot } = Math, estorbo = (x, y, R, z) => { let n = false; J.mundo.contra(x, y, R, z + .35, z + 1.7, (T) => { if (T.que !== 4 && T.alto > .3) n = true; }); return n; };
  const suelo = (q, x, y) => J.mundo.piso(x, y, q.alto ? 1e4 : C.altura(x, y) + 1), despejado = (x, y, r, z, tope) => { let l = 0; while (l < tope && !estorbo(x + sin(r) * (l + .8), y + cos(r) * (l + .8), .35, z)) l += .8; return l; };
  const rumbea = (q, x, y, z) => { let m = -1, r = q.r, largo = 0; for (let i = 0; i < 16; i++) { const a = q.r + i * PI / 8, l = despejado(x, y, a, z, 24), k = l / 24 + .8 * cos(a - q.r); if (k > m) { m = k; r = a; largo = l; } } return [r, largo]; };
  const aPie = (q) => { let m = 1e9, s = null; for (let d = 0; d <= 90 && d < m; d += d < 12 ? 1.5 : 5) { const n = d ? Math.ceil(d < 12 ? d * 2.5 : 20) : 1; for (let i = 0; i < n; i++) { const a = q.r + PI + i * 2 * PI / n, x = q.x + sin(a) * d, y = q.y + cos(a) * d, z = suelo(q, x, y); if (d >= m || estorbo(x, y, .55, z)) continue; const c = J.mundo.calle(x, y), [r, l] = rumbea(q, x, y, z), k = d + max0(14 - l) * 3 + (!q.cerca && c && c.d < C.V.MEDIO[c.clase] + .4 ? 12 : 0); if (k < m) { m = k; s = { x, y, r, z }; } } } return s; }, max0 = (v) => v > 0 ? v : 0;
  const enCoche = (q) => { let m = 1e9, s = null; for (let d = 0; d <= 800 && d < m; d += d < 400 ? 20 : 50) for (let i = 0; i < (d ? 12 : 1); i++) { const a = i * PI / 6, c = J.mundo.calle(q.x + sin(a) * d, q.y + cos(a) * d); if (!c) continue; const e = hypot(c.x - q.x, c.y - q.y) + (c.nombre ? 0 : 40); if (e >= m) continue; const z = suelo(q, c.x, c.y); if ([0, 5, 10, -4].some((l) => estorbo(c.x + c.dx * l, c.y + c.dy * l, 1.3, z))) continue; m = e; s = { x: c.x, y: c.y, r: Math.atan2(c.dx, c.dy), z }; } return s; };
  // el tránsito de ahí ya llegó y ya corrió sus 70 segundos: antes, un coche aparecía encima de quien ya estaba puesto y lo empujaba a la banqueta. Si en 4 s no llega, se arranca sin él y tarde es que se vuelve a despejar cuando aparezca
  let tarde = false; const hayCoches = (q) => !!C.trafico?.asentado?.(q.x, q.y);
  // J.mundo.calle da la mitad de la calle, y en una de un solo sentido con dos carriles ésa es la raya: al centro del carril, el de la derecha si quedan igual de cerca
  // donde se juntan dos calles, como en La Minerva, el carril no cuadra con la calle: se busca unos metros adelante o atrás
  const alCarril = (s, fijo) => { const a = sin(s.r), b = cos(s.r); for (const d of fijo ? [0] : [0, 10, 20, 30, -10, -20]) { const x = s.x + a * d, y = s.y + b * d, k = C.trafico?.carril?.(x + b * .5, y - a * .5, a, b), e = k && C.trafico.carril(k.x, k.y, k.dx, k.dy); if (!e || hypot(k.x - x, k.y - y) > (fijo ? 2.2 : 5) || hypot(k.x - e.x, k.y - e.y) > .3) continue; const z = J.mundo.piso(k.x, k.y, s.z + 1); if (![0, 5, 10, -4].some((l) => estorbo(k.x + k.dx * l, k.y + k.dy * l, 1.1, z))) return { x: k.x, y: k.y, r: Math.atan2(k.dx, k.dy), z }; } return s; };
  // otra: la calle quedó lejos del lugar, como en el zoológico; se va ahí y se espera a que cargue lo suyo
  const ubica = () => { const q = llega; llega = null; const pie = q.modo === "pie"; let s = (q.fijo ? { x: q.x, y: q.y, r: q.r, z: suelo(q, q.x, q.y) } : pie ? aPie(q) : enCoche(q)) || q; if (!pie && !q.fijo && !q.otra && hypot(s.x - q.x, s.y - q.y) > 60) { pon(s.x, s.y, s.r); llega = { ...q, x: s.x, y: s.y, r: s.r, otra: true, t: 0 }; return; } if (!pie && (q.fijo || s !== q)) s = alCarril(s, q.fijo); pon(s.x, s.y, s.r, 0, s.z === undefined ? 1e4 : s.z + 1); if (J.yo.auto) { J.manejo.planta(J.yo.auto, s.x, s.y, s.r, 0, s.z === undefined ? 1e4 : s.z + 1); tarde = !hayCoches(s); abre(); } };
  // al empezar en coche, el tramo de enfrente queda libre: se van los coches que ya estén ahí, y a los demás los detiene ley.estorba con J.salida durante 5 s. Si no, uno que da la vuelta en la esquina se atraviesa y lo primero que pasa es un choque. J.idos: el tráfico tarda hasta 50 ms en borrarlos, y mientras tanto empujaban al que empieza hasta quedar entre dos carriles
  const abre = () => { const { x, y, z, r } = J.yo, s = sin(r), c = cos(r), T = C.trafico, fuera = []; J.salida = { x: x + s * 12, y: y + c * 12, z, r, hasta: J.t + 5 }; T?.carros?.(x, y, 30, (q) => { const a = (q.x - x) * s + (q.y - y) * c, l = Math.abs((q.x - x) * c - (q.y - y) * s); if (Math.abs(q.z - z) < 3 && a > -3 - q.largo / 2 && a < 22 + q.largo / 2 && l < 1.6 + Math.max(q.ancho, q.largo * Math.abs(q.dx * c - q.dy * s)) / 2) fuera.push(q.id); }); for (const id of fuera) T.saca(id); J.idos = new Set(fuera); J.cuerpos.length = 0; };
  J.entra = (q) => { J.aPie = q?.modo === "pie"; nodo.classList.toggle("paseo", J.aPie); if (J.marcha) { if (q) { J.jugador.pon(false); lleva(q); } return; } J.marcha = true; J.pausa = false; C.detiene(); C.escena.classList.add("jugando"); nodo.hidden = false; aparta(true); C.radio = C.chico ? 240 : 420; C.vida.prende(true); C.vida.mueve(true); const { x, y } = C.cam; if (J.autos.length && !q) pon(x, y); else Object.assign(J.yo, { x: q ? q.x : x, y: q ? q.y : y }); C.mando = J.camara; C.juego = cuadro; for (const f of de("entra")) f(); if (q) lleva(q); dispatchEvent(new Event("resize")); C.sucia(); };
  const lleva = (q) => { if (J.aPie) { if (J.yo.auto) J.manejo.baja(); } else J.manejo.arriba(); pon(q.x, q.y, J.yo.r); llega = { ...q, t: 0 }; }; // de una vez con los pies y la cámara: si no, mientras carga el lugar las piernas se estiran desde el anterior
  J.sale = () => { if (!J.marcha) return; J.marcha = false; llega = null; for (const f of de("sale")) f(); C.mando = C.juego = null; C.radio = 0; C.vida.prende(puesto("gente")); C.vida.mueve(puesto("mueve")); nodo.hidden = true; aparta(false); C.escena.classList.remove("jugando", "espera"); espera = false; Object.assign(C.cam, { x: J.yo.x, y: J.yo.y, d: 160, a: .5, h: 0 }); if (/^#(manejar|a-pie|en-coche)\b/.test(location.hash)) history.replaceState(null, "", location.pathname); dispatchEvent(new Event("resize")); C.lienzo.focus({ preventScroll: true }); C.sucia(); };

  // pon coloca a quien juega sobre el carril más cercano (o con el rumbo que se le dé), en el piso que haya debajo de «desde»; corre adelanta el juego sin esperar y regresa cómo quedó
  const pon = (x, y, r, v = 0, desde = 1e4) => { const c = r === undefined && J.mundo.calle(x, y); if (c) { x = c.x; y = c.y; r = Math.atan2(c.dx, c.dy); } r ||= 0; Object.assign(J.yo, { x, y, r, w: 0, z: J.mundo.piso(x, y, desde), vx: Math.sin(r) * v, vy: Math.cos(r) * v, vz: 0 }); if (J.yo.auto) Object.assign(J.yo.auto, { x, y, r, z: J.yo.z }); J.jugador.recentra?.(); };
  const corre = (s, pide = {}) => { Object.assign(J.entrada, pide); for (let k = Math.round(s / PASO); k > 0; k--) { J.t += PASO; for (const f of pasan) f(PASO); } for (const k in pide) J.entrada[k] = 0; for (const f of cuadran) f(PASO); C.sucia(); return datos(); };
  const datos = () => { const { x, y, z, vx, vy, r } = J.yo; return { x: +x.toFixed(1), y: +y.toFixed(1), z: +z.toFixed(2), r: +r.toFixed(2), kmh: +(Math.hypot(vx, vy) * 3.6).toFixed(1), ...Object.assign({}, ...de("datos").map((f) => f())) }; };
  Object.assign(J, { pon, corre, datos }); window.__guia = J; return J;
};
