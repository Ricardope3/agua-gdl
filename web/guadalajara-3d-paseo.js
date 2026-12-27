// El Paseo Alcalde y 16 de Septiembre, de Libertad a Jesús García, para /guadalajara-3d.
// La sección es la de la ficha de ITDP México (2023): banqueta, un carril, andador de 10 m, un carril y banqueta; de Juárez a Independencia y de Manuel Acuña a Juan Álvarez sólo se camina.
// Los carriles están donde los tiene OpenStreetMap. Qué foto decidió cada cuadra está en experiments/ciudad-3d/README.md; el lugar de cada árbol, banca y piedra es dibujo.
{
  // la latitud (metros del mapa) y, ahí, el eje del carril de cada lado: el que va al norte y el que va al sur. Al norte de Juan Álvarez el mapa no trae el del sur y va supuesto, a la misma distancia
  const EJES = [[319, 170, 157], [402, 164, 152], [484, 158, 147], [572, 151, 141], [898, 130, 116], [981, 124, 111], [1064, 119, 106], [1147, 113, 100], [1233, 108, 94], [1319, 103, 89], [1418, 96, 83], [1504, 92, 79], [1605, 86, 73], [1707, 79, 66], [1806, 73, 60], [1863, 69, 56], [2007, 59, 46], [2114, 52, 39]];
  const en = (y) => { let i = 1; while (i < EJES.length - 1 && EJES[i][0] < y) i++; const [a, b] = [EJES[i - 1], EJES[i]], t = (y - a[0]) / (b[0] - a[0]); return [a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; };
  // las calles que lo cruzan, con la mitad de su ancho
  const CRUCES = [[319, 4.6], [403, 4.6], [484, 4.6], [576, 6.4], [900, 6], [981, 4.6], [1062, 4.6], [1147, 4.6], [1233, 4.6], [1319, 4.6], [1418, 4.6], [1506, 5], [1606, 5], [1709, 5], [1807, 4.6], [1863, 4.6], [2009, 4.6], [2108, 4.6]], SOLO = [[576, 900], [1506, 1606]];
  const CONCRETO = [.775, .745, .690], ADOQUIN = [.455, .435, .425], CARRIL = 1.6;
  // un tramo derecho como los de guadalajara-3d-avenidas.js: por dónde va y qué tan ancho es a la mitad
  const tramo = (L, mas) => { const p = new Float32Array(L.flatMap((q) => [q[0], q[1]])), an = new Float32Array(L.map((q) => q[2])), s = new Float32Array(L.length); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; L.forEach(([x, y], i) => { if (i) s[i] = s[i - 1] + Math.hypot(x - L[i - 1][0], y - L[i - 1][1]); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }); return { tipo: 5, p, an, s, caja: [x0, y0, x1, y1], largo: s[s.length - 1] || 0, por: 0, ...mas }; };
  const cortes = (a, b) => [a, ...EJES.map((q) => q[0]).filter((y) => y > a + 2 && y < b - 2), b];
  // los tabachines, en dos hileras; de Madero a López Cotilla se ven en flor desde el aire, y más al norte casi todos van en pura hoja, con la copa de «pluma», que es la que no trae flor
  const suerte = (x, y, n) => { const v = Math.sin(x * 12.9898 + y * 78.233 + n * 37.719) * 43758.5453; return v - Math.floor(v); };
  const arbol = (x, y, z) => { const a = suerte(x, y, 1), roja = suerte(x, y, 2) < (y > 319 && y < 484 ? .5 : .1); return [x, y, z, 7.4 + 1.8 * a, roja ? "tabachin" : "pluma", 3 + 1.3 * suerte(x, y, 3), 4 + 1.5 * suerte(x, y, 4)]; };
  const amuebla = (planta) => { const G = Math.PI / 2;
    planta(11, 6, (g, an, k, s) => { for (const l of [1, -1]) if (suerte(s, l, 9) > .16) g("paseo_ruedo", (l > 0 ? 0 : 5) + k * 1.4, l * (an - 1.75), 1); });
    planta(27, 10.4, (g, an, k) => { const l = k < .5 ? 1 : -1; g("paseo_banca", 0, l * (an - 1.1), 1, G); g("paseo_cubo", 1.9, l * (an - 1.15), 1, .1); g("paseo_banca", 13.5, -l * (an - 1.1), 1, G); if (k > .3) g("paseo_cubo", 15.3, -l * (an - 1.9), 1, .4); });
    planta(54, 24, (g, an, k) => g("paseo_mogote", 0, (k < .5 ? 1 : -1) * (an - 1.3), 1, G));
    planta(2.4, 3, (g, an) => { for (const l of [1, -1]) g("paseo_boya", 0, l * (an - .12), 1); }); };
  // el Santuario desde el aire: concreto parejo, dos hileras de cubos con arbolitos apenas plantados y los techos de vidrio de la estación, uno de cada lado. Su altura y lo que sostiene el vidrio son dibujo
  const santuario = (planta) => { planta(27, 13, (g, an) => { for (const l of [1, -1]) g("farol", 0, l * (an - .8), 1); }); planta(9, 5, (g, an, k, s) => { for (const l of [1, -1]) g(suerte(s, l, 5) < .5 ? "paseo_cubo" : "paseo_ruedo", k * 2, l * 4.9, 1, .1 - .2 * k); });
    const pon = (en, fig, al, l, e = 1) => planta(1e4, en, (g) => g(fig, al, l, e)); pon(76, "paseo_estacion", 0, -14.9); pon(21, "paseo_estacion", 0, 21.6, 1.08); };
  (window.__franjasMas ||= []).push((F) => {
    // los del mapa se quitan sin mover a los demás de su lugar: su número siembra plantas y puestos
    const nada = () => tramo([], { t: -1, amuebla: () => {} }); let quite = 0;
    F.forEach((f, i) => { if (f.tipo !== 5) return; const c = f.caja, x = (c[0] + c[2]) / 2; if (x < 60 || x > 175 || c[1] < 318 || c[3] > 2095 || c[3] - c[1] < 200) return; F[i] = nada(); quite++; });
    if (quite !== 3) console.warn("el Paseo Alcalde: se esperaban 3 tramos y se quitaron " + quite);
    for (let i = 1; i < CRUCES.length; i++) { const [ya, ha] = CRUCES[i - 1], [yb, hb] = CRUCES[i], a = ya + ha, b = yb - hb, solo = SOLO.some((q) => q[0] === ya), Y = cortes(a, b);
      F.push(tramo(Y.map((y) => { const [e, o] = en(y); return [(e + o) / 2, y, solo ? (e - o) / 2 + CARRIL : (e - o) / 2 - CARRIL]; }), { k: CONCRETO, t: 7, ...(ya > 1500 && solo ? { suyo: true, h: .07, amuebla: santuario, brota: "paseo_ruedo", arbol: (x, y, z) => [x, y, z, 2.7 + .9 * suerte(x, y, 1), "laurel", .7 + .3 * suerte(x, y, 3), 4 + suerte(x, y, 4)] } : solo ? { amuebla: (planta) => planta(27, 13, (g, an) => { for (const l of [1, -1]) g("farol", 0, l * (an - .8), 1); }) } : { amuebla: ya === 1147 ? (planta, f) => { amuebla(planta); planta(1e4, 4, (g, an) => g("paseo_bebedero", 0, an - 1.3, 1, -Math.PI / 2)); } : amuebla, brota: "paseo_ruedo", arbol }) }));
      if (solo && ya > 1500) for (const [l, an] of [[-10.6, 2.8], [12.5, 4.7]]) F.push(tramo(Y.map((y) => { const [e, o] = en(y); return [(e + o) / 2 + l, y, an]; }), { suyo: true, k: CONCRETO, t: 7, h: .065, amuebla: () => {} })); // hasta la plaza y hasta las casas
      if (!solo) F.push(tramo(Y.map((y) => [en(y)[0] + CARRIL + 1.9, y, 1.9]), { h: .045, amuebla: () => {} })); // la banqueta del oriente, donde el mapa seguía pintando el carril viejo
      if (!solo) for (const j of [0, 1]) F.push(tramo(Y.map((y) => [en(y)[j], y, CARRIL]), { k: ADOQUIN, t: 6, h: .02, amuebla: () => {} })); }
    for (const [y, h] of CRUCES) { const q = (y) => { const [e, o] = en(y); return [(e + o) / 2, y, (e - o) / 2 + CARRIL]; }; F.push(tramo([q(y - h), q(y + h)], { k: ADOQUIN, t: 8, h: .02, amuebla: () => {} })); }
    // quien camina: de corrido por en medio del andador, entre las dos hileras, y a sus anchas donde no pasan coches
    const camina = (a, b, an, por) => F.push(tramo(cortes(a, b).map((y) => { const [e, o] = en(y); return [(e + o) / 2, y, .5]; }), { t: -1, angosta: an, por, amuebla: () => {} }));
    camina(325, 2102, 1.5, 120); for (const [a, b] of SOLO) camina(a + 8, b - 8, 5.6, 130);
  });
  (window.__figurasMas ||= []).push(({ FIG, hoja, LUZ }) => { const P = [.80, .735, .625], Q = [.74, .675, .57];
    FIG.paseo_ruedo = () => { const h = hoja(), n = 10, a = (i) => [.95 * Math.cos(i * Math.PI * 2 / n), .95 * Math.sin(i * Math.PI * 2 / n), .035]; for (let i = 0; i < n; i++) h.cuad([0, 0, .035], a(i), a(i + 1), [0, 0, .035], i & 1 ? [.45, .35, .27] : [.42, .325, .25]); return h; };
    FIG.paseo_cubo = () => { const h = hoja(); h.caja(0, 0, -.08, .56, .52, .54, P, 0); return h; };
    FIG.paseo_banca = () => { const h = hoja(); h.caja(-.62, 0, -.08, 1.2, .56, .54, P, 0); h.caja(.62, 0, -.08, 1.2, .56, .54, Q, 0); return h; };
    // el bloque alto con su zoclo, como los de Guillermo Prieto
    FIG.paseo_mogote = () => { const h = hoja(); h.caja(0, 0, -.08, 1.9, 1, .46, Q, 0); h.caja(0, .06, .38, 1.72, .8, .92, P, 0); for (let i = 0; i < 6; i++) h.caja(0, -.36, .5 + i * .12, 1.3, .03, .06, [.36, .34, .32], 0); return h; };
    // las boyas que separan el andador de los carriles: negras con su vista blanca
    FIG.paseo_boya = () => { const h = hoja(), N = [.17, .17, .18], B = [.90, .89, .86]; h.caja(0, 0, 0, .62, .20, .07, N, 0); h.caja(0, 0, .07, .38, .15, .05, N, 0); for (const l of [-1, 1]) h.caja(l * .25, 0, .05, .09, .16, .035, B, 0); return h; };
    // la entrada de la estación: escalera que baja, barandal de vidrio y techo de vidrio en marcos de acero
    FIG.paseo_estacion = () => { const h = hoja(), A = [.33, .36, .38], VI = [.50, .60, .63], CL = [.62, .71, .73], C = [.70, .68, .64], L = 9, W = 3.7, Z = 3.5;
      for (let i = 0; i < 16; i++) { const f = Math.max(.10, 1 - i / 11), x = -7.6 + i * .9, k = [.62 * f, .60 * f, .56 * f]; h.cuad([x, -2.5, .05], [x + .9, -2.5, .05], [x + .9, 2.5, .05], [x, 2.5, .05], k); if (i < 10) h.cuad([x, -2.5, .055], [x + .07, -2.5, .055], [x + .07, 2.5, .055], [x, 2.5, .055], [.80 * f, .68 * f, .30 * f]); }
      for (const l of [-1, 1]) { h.caja(0, l * 2.65, 0, 15.4, .26, .32, C); h.caja(0, l * 2.65, .32, 15.2, .04, .78, CL); h.caja(0, l * 2.65, 1.1, 15.3, .07, .05, A); } h.caja(7, 0, 0, .26, 5.5, .32, C); h.caja(7, 0, .32, .04, 5.3, .78, CL); h.caja(7, 0, 1.1, .07, 5.4, .05, A); for (const l of [-.8, .8]) h.caja(0, l, .9, 14, .05, .05, [.72, .73, .74]); for (const l of [-.8, .8]) for (const x of [-6.8, -3.4, 0, 3.4, 6.8]) h.caja(x, l, .05, .05, .05, .86, [.72, .73, .74]);
      for (const x of [-7.4, -3.7, 0, 3.7, 7.4]) { for (const l of [-1, 1]) h.caja(x, l * 3.1, 0, .16, .16, Z, A); h.caja(x, 0, Z, .16, W * 2, .2, A); }
      for (const l of [-1, 1]) h.caja(0, l * 3.1, Z, L * 2, .14, .2, A);
      for (let i = 0; i < 6; i++) { const x = -L + i * 3, k = i & 1 ? VI : [.46, .56, .60]; h.caja(x + 1.5, 0, Z + .2, 2.9, W * 2, .05, k); h.caja(x, 0, Z + .2, .09, W * 2 + .06, .1, A); } h.caja(L, 0, Z + .2, .09, W * 2 + .06, .1, A); for (const x of [-5.5, 0, 5.5]) h.caja(x, 0, Z - .04, 2.4, .16, .05, [1, .95, .84], LUZ); return h; };
    // el bebedero de la esquina de Reforma: la losa alta con su placa, sin leer, y el cubo de enfrente
    FIG.paseo_bebedero = () => { const h = hoja(); h.caja(0, 0, -.08, 1.15, .42, 2.4, P, 0); h.caja(0, -.215, 1.35, .7, .02, .72, [.62, .55, .47], 0); h.caja(0, -.25, 1.12, .05, .1, .05, [.35, .33, .31], 0); h.caja(0, -.86, -.08, .95, .8, .6, Q, 0); h.caja(0, -.86, .525, .3, .12, .01, [.3, .28, .26], 0); return h; };
    return {}; });
  // de noche: los faroles del Santuario y las dos entradas de la estación
  (window.__vidaMas ||= []).push(({ C }) => { const c = []; for (let y = 1524; y < 1601; y += 27) { const [e, o] = en(y); for (const x of [e + .8, o - .8]) c.push([x, y, 14, .72]); } for (const [x, y] of [[96, 1587], [62, 1532]]) for (const d of [-5, 5]) c.push([x, y + d, 9, .8]); C.luces.push({ c, f: [] }); C.alumbra(); return () => ({}); });
}
