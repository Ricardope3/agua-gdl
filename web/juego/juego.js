// El juego de /guadalajara-3d: manejar y caminar por la ciudad. Se descarga sólo cuando alguien lo pide (#manejar).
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
  let espera = false; const cuadro = (t, ms) => { const dt = Math.min(.1, ms / 1000); for (const f of leen) f(dt); const listo = J.mundo.listo(J.yo.x, J.yo.y); if (listo === espera) { espera = !listo; C.escena.classList.toggle("espera", espera); } if (!J.pausa && listo && dt > 0) paso(dt); for (const f of cuadran) f(dt); J.pulsa.clear(); };

  // lo que no es el juego deja de recibir teclas y dedos mientras se maneja
  let apartados = []; const aparta = (si) => { if (!si) { for (const e of apartados) e.inert = false; apartados = []; return; } apartados = [C.lienzo]; for (let e = C.escena; e !== document.body; e = e.parentElement) for (const h of e.parentElement.children) if (h !== e && !h.inert && h.tagName !== "SCRIPT") apartados.push(h); for (const e of apartados) e.inert = true; };
  const puesto = (id) => document.getElementById(id).getAttribute("aria-pressed") === "true";
  J.entra = () => { if (J.marcha) return; J.marcha = true; J.pausa = false; C.detiene(); C.escena.classList.add("jugando"); nodo.hidden = false; aparta(true); C.radio = C.chico ? 240 : 420; C.vida.prende(true); C.vida.mueve(true); const { x, y } = C.cam; if (J.autos.length) pon(x, y); else Object.assign(J.yo, { x, y }); C.mando = J.camara; C.juego = cuadro; for (const f of de("entra")) f(); dispatchEvent(new Event("resize")); C.sucia(); };
  J.sale = () => { if (!J.marcha) return; J.marcha = false; for (const f of de("sale")) f(); C.mando = C.juego = null; C.radio = 0; C.vida.prende(puesto("gente")); C.vida.mueve(puesto("mueve")); nodo.hidden = true; aparta(false); C.escena.classList.remove("jugando", "espera"); espera = false; Object.assign(C.cam, { x: J.yo.x, y: J.yo.y, d: 160, a: .5, h: 0 }); if (location.hash === "#manejar") history.replaceState(null, "", location.pathname); dispatchEvent(new Event("resize")); C.lienzo.focus({ preventScroll: true }); C.sucia(); };

  // pon coloca a quien juega sobre el carril más cercano (o con el rumbo que se le dé), en el piso que haya debajo de «desde»; corre adelanta el juego sin esperar y regresa cómo quedó
  const pon = (x, y, r, v = 0, desde = 1e4) => { const c = r === undefined && J.mundo.calle(x, y); if (c) { x = c.x; y = c.y; r = Math.atan2(c.dx, c.dy); } r ||= 0; Object.assign(J.yo, { x, y, r, w: 0, z: J.mundo.piso(x, y, desde), vx: Math.sin(r) * v, vy: Math.cos(r) * v, vz: 0 }); if (J.yo.auto) Object.assign(J.yo.auto, { x, y, r, z: J.yo.z }); J.jugador.recentra?.(); };
  const corre = (s, pide = {}) => { Object.assign(J.entrada, pide); for (let k = Math.round(s / PASO); k > 0; k--) { J.t += PASO; for (const f of pasan) f(PASO); } for (const k in pide) J.entrada[k] = 0; for (const f of cuadran) f(PASO); C.sucia(); return datos(); };
  const datos = () => { const { x, y, z, vx, vy, r } = J.yo; return { x: +x.toFixed(1), y: +y.toFixed(1), z: +z.toFixed(2), r: +r.toFixed(2), kmh: +(Math.hypot(vx, vy) * 3.6).toFixed(1), ...Object.assign({}, ...de("datos").map((f) => f())) }; };
  Object.assign(J, { pon, corre, datos }); window.__guia = J; return J;
};
