// Five data pieces in the cartel-japon look. build.py puts this file inside the skill's template, after its
// helpers (rampa, campo, rnd, ss, mix, pinta, granea, granoSobreTipo, nucleo, gota, u, LOGO, W, H, ctx, tipo, R) and after D, the data.
// Every figure in the copy comes from D or is a constant quoted from the page named beside it.

const mil = n => n.toLocaleString("en-US");
const MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"];
const fecha = iso => `${+iso.slice(8)} de ${MESES[+iso.slice(5, 7) - 1]}`;
const firma = (color, ruta = "") => `<div class="marca" style="left:4.2%;bottom:2.4%;width:${u(2.1)};color:${color}">${LOGO}</div>
  <div class="got" style="right:4.2%;bottom:2.8%;font-size:${u(1.15)};letter-spacing:.14em;color:${color}">AGUAGDL.COM${ruta}</div>`;

// Rules these follow (SKILL.md, «Data pieces»): the data is the shape of one phenomenon of light, never a chart
// with a glow; no axes, legends or value labels at reading size: figures go in the title or in the tiny text.
const titulo = (lineas, extra = "") => `<div class="min vert" style="font-size:${u(4.7)};font-weight:700;line-height:1.14${extra}">${lineas.join("<br>")}</div>`;
const fino = (tx, alto, baja) => `<div class="vert chico" style="color:rgba(244,244,244,.86);height:${u(alto)};margin-top:${u(baja)};font-size:${u(.9)};line-height:1.5">${tx}</div>`;

// MAPA — the city as one cloud of light: every colonia named in a publication adds light where it is, and the
// light burns to white where publications pile up. Halo ramp of sato-01, read from the dark end.
R.mapa = t => {
  const M = D.mapa, bw = Math.min(.98 * W, .66 * H / M.asp), bh = bw * M.asp, bx = .5 * W - bw / 2, by = .57 * H - bh / 2;
  const acc = new Float32Array(W * H);
  const luz = (px, py, sig, a) => {
    const r = Math.ceil(sig * 3), x0 = Math.max(0, Math.floor(px - r)), x1 = Math.min(W - 1, Math.ceil(px + r)), y0 = Math.max(0, Math.floor(py - r)), y1 = Math.min(H - 1, Math.ceil(py + r)), k = 1 / (2 * sig * sig);
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const dx = x - px, dy = y - py; acc[y * W + x] += a * Math.exp(-(dx * dx + dy * dy) * k); }
  };
  for (const [x, y] of M.polvo) luz(bx + x * bw, by + y * bw, .03 * W, .0035);
  for (const [x, y, n] of M.pts) { const f = n / M.max, px = bx + x * bw, py = by + y * bw; luz(px, py, .075 * W, .02 + .16 * f); luz(px, py, .024 * W, .05 + .9 * f); }
  let mx = 0; for (let i = 0; i < acc.length; i++) if (acc[i] > mx) mx = acc[i];
  const ramp = rampa([[0, "#0b0b0e"], [.1, "#141220"], [.22, "#262542"], [.33, "#363668"], [.43, "#5b5e97"], [.52, "#6d8bc3"], [.6, "#59a6d7"], [.68, "#66b5db"], [.76, "#90c9dd"], [.84, "#abd8e5"], [.91, "#dfeeee"], [.96, "#f7f7f7"], [1, "#f7f7f7"]]);
  pinta((x, y, o) => { const v = 1 - Math.exp(-acc[y * W + x] / mx * 3.4); ramp(v + jit(x, y, 3) * (.03 + .14 * v * (1 - v)), o); });
  granea(GRANO ?? 2.6, 2.8, .15);
  const etiquetas = M.top.slice(0, 3).map(([n, x, y, v], i) => `<div style="left:${bx + x * bw}px;top:${by + y * bw}px;display:flex;align-items:center;gap:${u(.5)};color:#f7f7f7;filter:drop-shadow(0 0 3px #0b0b0e) drop-shadow(0 0 7px rgba(11,11,14,.9));white-space:nowrap;transform:translateY(-50%)">
      <i style="width:${u(.5)};height:${u(.5)};border-radius:50%;background:currentColor;margin-left:-${u(.25)}"></i><i style="width:${u([4, 7, 10][i])};border-top:1px solid currentColor"></i><span class="mini" style="letter-spacing:.08em;font-weight:700;font-size:${u(.8)}">${n.toUpperCase()} · ${v}</span></div>`).join("");
  tipo.innerHTML = `
    <div class="col" style="right:2.6%;top:1.8%;color:#f4f2ee;gap:${u(.7)}">
      ${titulo(["¿Hay agua", "en tu", "colonia?"])}
      ${fino(`${M.colonias} colonias nombradas en ${mil(M.entradas)} publicaciones y comentarios de medios y vecinos sobre el agua en su colonia, del ${fecha(M.desde)} al ${fecha(M.hasta)} de 2026.`, 19, 9)}
      ${fino(`La luz es donde se publicó: más blanca, más publicaciones. La bruma son las demás colonias del mapa del SIAPA. No es una medición oficial ni una muestra; cada publicación tiene su enlace en aguagdl.com/reportes.`, 19, 10.5)}
    </div>
    ${etiquetas}
    <div class="marca" style="left:calc(50% - ${u(1.3)});bottom:4%;width:${u(2.6)};color:#f4f2ee">${LOGO}</div>
    <div class="got" style="left:0;right:0;bottom:2.3%;text-align:center;font-size:${u(.82)};letter-spacing:.16em;color:#f4f2ee">AGUAGDL.COM/REPORTES</div>`;
  granoSobreTipo(GRANO ?? 2.6, 2.8);
};

// SEMANA — the rotation punched out of a spectrum: a row per zone, a column per weekday, a hole of bare paper
// where the zone has a cut. The day letters and zone numerals straddle the panel's edge and change ink there
// (law 9). Paper and panel ramp measured on lusso-07.
R.semana = t => {
  const S = D.semana, papel = hex("#f1ece7"), px0 = .15 * W, px1 = .91 * W, py0 = .16 * H, py1 = .845 * H, cw = (px1 - px0) / 7, ch = (py1 - py0) / 7, r = .24 * Math.min(cw, ch);
  const ramp = rampa([[0, "#271874"], [.07, "#261b79"], [.13, "#202c89"], [.2, "#1d479d"], [.27, "#296dac"], [.33, "#5495ae"], [.4, "#8ec79a"], [.47, "#cae688"], [.53, "#eaed81"], [.6, "#f9e67b"], [.67, "#fdc278"], [.73, "#fd8f6b"], [.8, "#fd605e"], [.87, "#fe4550"], [.93, "#fe2f4d"], [1, "#fe2253"]]);
  const corte = S.zonas.map(z => { const f = new Uint8Array(7); for (const c of z.cols) f[c] = 1; return f; });
  const c = [0, 0, 0];
  pinta((x, y, o) => {
    const mo = (rnd(x >> 2, y >> 2, 9) - .5) * 2.4; o[0] = papel[0] + mo; o[1] = papel[1] + mo; o[2] = papel[2] + mo;
    if (x < px0 || x >= px1 || y < py0 || y >= py1) return;
    ramp((y - py0) / (py1 - py0) + jit(x, y, 3) * .014, c);
    const i = Math.min(6, Math.floor((x - px0) / cw)), j = Math.min(6, Math.floor((y - py0) / ch));
    if (!corte[j][i]) { o[0] = c[0]; o[1] = c[1]; o[2] = c[2]; return; }
    const dx = x - (px0 + (i + .5) * cw), dy = y - (py0 + (j + .5) * ch); mix(c, o, ss(r + .7, r - .7, Math.sqrt(dx * dx + dy * dy)), o);
  });
  granea(GRANO ?? 1.3);
  const dias = ["L", "M", "M", "J", "V", "S", "D"], fs = .054 * H, dentro = ["#e0457f", "#e8588a", "#f58a6a", "#f9c58a", "#b9dfa0", "#7fc0b4", "#5a8fd0"];
  const letras = (col) => dias.map((d, i) => `<b style="position:absolute;left:${px0 + (i + .5) * cw}px;top:${py0}px;transform:translate(-50%,-52%);font-weight:inherit;color:${col || "inherit"}">${d}</b>`).join("") +
    S.zonas.map((z, j) => `<b style="position:absolute;left:${px0}px;top:${py0 + (j + .5) * ch}px;transform:translate(-50%,-50%);font-weight:inherit;color:${col ? dentro[j] : "inherit"}">${z.z}</b>`).join("");
  const fut = `font-family:Futura,sans-serif;font-weight:500`;
  tipo.innerHTML = `
    <div class="geo" style="inset:0;font-weight:500;font-size:${fs}px;color:#0b0a0c">${letras("")}</div>
    <div class="geo" style="inset:0;font-weight:500;font-size:${fs}px;clip-path:inset(${py0}px ${W - px1}px ${H - py1}px ${px0}px)">${letras("#e0457f")}</div>
    <div class="geo" style="left:4.2%;top:2.6%;font-size:${u(1.8)};letter-spacing:.03em;color:#0b0a0c">LA ROTACIÓN DEL AGUA</div>
    <div style="left:4.2%;top:5.2%;${fut};font-size:${u(1.2)};letter-spacing:.04em;color:#0b0a0c">SIETE ZONAS DEL SIAPA · DESDE EL ${fecha(S.inicio).toUpperCase()} DE 2026</div>
    <div style="left:0;right:0;top:${(py1 / H * 100 + 2.6).toFixed(2)}%;text-align:center;color:#0b0a0c">
      <div class="geo" style="font-size:${u(1.8)};letter-spacing:.03em">AGUA GDL</div>
      <div style="${fut};font-size:${u(1.2)};margin-top:${u(.45)};letter-spacing:.04em">CADA HUECO ES UN DÍA DE CORTE EN ESA ZONA · AVISOS POR TELEGRAM: aguagdl.com/avisos</div>
      <div class="mini" style="margin-top:${u(.35)};font-size:${u(.62)}">Calendario del SIAPA (rotaciondeserviciosiapa.jalisco.gob.mx), revisado el ${fecha(S.revisado)} de 2026. Servicio ciudadano, no oficial y sin partido.</div>
    </div>`;
  granoSobreTipo(GRANO ?? 1.3);
};

// RELOJ — an eclipse whose corona reaches farther at the hours with more reports: midnight at the top, clockwise.
// One continuous ring (law 1), ramp of sato-01, the drop as the dark core.
R.reloj = t => {
  const K = D.reloj, cx = .47 * W, cy = .52 * H, rc = .075 * W, r0 = .15 * W, r1 = .47 * W;
  const ramp = rampa([[0, "#f7f7f7"], [.16, "#f7f7f7"], [.26, "#dfeeee"], [.36, "#abd8e5"], [.46, "#90c9dd"], [.56, "#7ec2da"], [.66, "#66b5db"], [.75, "#59a6d7"], [.84, "#6d8bc3"], [.93, "#5b5e97"], [1.03, "#363668"], [1.13, "#262542"], [1.3, "#141220"], [1.6, "#0c0b0e"]]);
  const L = K.h.map(v => r0 + (r1 - r0) * v / K.max);
  pinta((x, y, o) => {
    const dx = x - cx, dy = y - cy, r = Math.sqrt(dx * dx + dy * dy); let a = Math.atan2(dx, -dy); if (a < 0) a += 2 * Math.PI;
    const hf = a / (2 * Math.PI) * 24 - .5, h0 = Math.floor(hf), f = hf - h0, s = f * f * (3 - 2 * f), l = L[(h0 + 24) % 24] * (1 - s) + L[(h0 + 1) % 24] * s;
    ramp(Math.max(0, r - rc * .6) / (l - rc * .6) + jit(x, y, 3) * .04, o);
  });
  nucleo(cx, cy + .012 * W, .06 * W);
  granea(GRANO ?? 2.4, 2.8, .15);
  const marca = (h) => { const a = h / 24 * 2 * Math.PI, d = Math.min(r1 + .035 * W, L[h] * 1.32 + .03 * W), x = cx + Math.sin(a) * d, y = cy - Math.cos(a) * d; return `<div class="mini" style="left:${x}px;top:${y}px;transform:translate(-50%,-50%);color:rgba(244,242,238,.9);letter-spacing:.1em;white-space:nowrap">${h} H</div>`; };
  tipo.innerHTML = `
    <div class="col" style="right:2.6%;top:1.8%;color:#f4f2ee;gap:${u(.7)}">
      ${titulo(["La hora", "de los", "reportes"])}
      ${fino(`${mil(K.total)} reportes de falta de agua en la lista que el Ayuntamiento de Guadalajara entregó por transparencia (folio ${K.folio}), del ${fecha(K.rango[0])} al ${fecha(K.rango[1])} de 2026, por la hora que da la lista.`, 25, 12)}
      ${fino(`La luz llega más lejos a la hora con más reportes: las ${K.hmax} (${mil(K.max)}). La que menos: las ${K.hmin} de la mañana (${K.min}). Un reporte no es una casa: una casa puede reportar varias veces y muchas no reportan.`, 25, 13.5)}
    </div>
    ${marca(0)}${marca(6)}${marca(12)}${marca(18)}
    <div class="marca" style="left:calc(50% - ${u(1.3)});bottom:4%;width:${u(2.6)};color:#f4f2ee">${LOGO}</div>
    <div class="got" style="left:0;right:0;bottom:2.3%;text-align:center;font-size:${u(.82)};letter-spacing:.16em;color:#f4f2ee">AGUAGDL.COM/SIAPABOT-REPORTES</div>`;
  granoSobreTipo(GRANO ?? 2.4, 2.8);
};

// PIPAS — a curtain of light over one hard horizon, as tall each day as that day's pipas; a hairline where 45
// would reach; its reflection is the curtain mirrored, 2.4 times shorter. Colours of sato-02 (sky, gold, the pink and slate
// of the reflection).
R.pipas = t => {
  const P = D.pipas, n = P.n.length, x0 = .09 * W, x1 = .91 * W, yb = .7 * H, yt = .2 * H, paso = (x1 - x0) / n, c = [0, 0, 0];
  const luz = rampa([[0, "#f6f1cf"], [.07, "#e9e2a4"], [.16, "#e4cf7e"], [.3, "#e5b775"], [.46, "#cb925a"], [.62, "#a3776a"], [.78, "#5f6f75"], [.9, "#1f5a55"], [1, "#0a4c44"]]);
  const cielo = rampa([[0, "#0c2622"], [.35, "#072e25"], [.7, "#06352d"], [1, "#0a4038"]]), suelo = hex("#12241d");
  const refl = rampa([[0, "#e9d9a0"], [.18, "#e5c797"], [.4, "#d99996"], [.62, "#8a6f8f"], [.84, "#28404d"], [1, "#12241d"]]);
  const alto = fx => { const q = (fx * W - x0) / paso - .5, i = Math.floor(q), f = q - i, s = f * f * (3 - 2 * f), v = k => P.n[Math.min(n - 1, Math.max(0, k))]; return (v(i) * (1 - s) + v(i + 1) * s) / P.anunciadas; };
  pinta((x, y, o) => {
    const g = jit(x, y, 3), fx = x / W, h = alto(fx), lado = ss(x0 - .05 * W, x0 + .03 * W, x + g * .02 * W) * ss(x1 + .05 * W, x1 - .03 * W, x + g * .02 * W);
    const raya = .8 + .2 * Math.cos(((x - x0) / paso - .5) * 2 * Math.PI);
    if (y < yb) {
      cielo(y / yb, o); const q = (yb - y) / (yb - yt) / h + g * .05;                      // 0 at the horizon, 1 at this day's height
      luz(q * .92, c); mix(o, c, ss(1.22, .45, q) * lado * raya, o);
    } else {
      o[0] = suelo[0]; o[1] = suelo[1]; o[2] = suelo[2];
      const d = (y - yb) / (yb - yt) / h * 2.4 + g * .06, m = lado * raya * ss(1.15, .15, d) * .78; refl(Math.min(1, d * .9), c); mix(o, c, m, o);
    }
  });
  granea(GRANO ?? .7, 3.4, 1.3);
  const dia = iso => +iso.slice(8);
  tipo.innerHTML = `
    <div class="regla" style="left:${x0 - .03 * W}px;right:${W - x1 - .03 * W}px;top:${yt}px;color:rgba(238,240,232,.8)"></div>
    <div class="mini" style="left:${x0 - .03 * W}px;top:${yt - .019 * H}px;color:#eef0e8;letter-spacing:.12em">HASTA AQUÍ LLEGARÍAN LAS ${P.anunciadas} PIPAS ANUNCIADAS</div>
    <div class="min" style="left:4.2%;top:2.6%;font-size:${u(4.7)};font-weight:700;color:#eef0e8;letter-spacing:-.02em">Anunció ${P.anunciadas} pipas.</div>
    <div class="min" style="left:4.2%;top:8.6%;font-size:${u(2)};font-weight:600;color:rgba(238,240,232,.62)">El día con más, Zapopan sacó ${P.max}.</div>
    <div style="left:${x0}px;width:${x1 - x0}px;top:${yb + .225 * H}px;display:flex;color:rgba(238,240,232,.9)">${P.n.map((v, i) => `<div class="mini" style="flex:1;text-align:center;line-height:1.5">${dia(P.dias[i])}<br><b>${v}</b></div>`).join("")}</div>
    <div class="mini" style="left:${x0}px;top:${yb + .252 * H}px;right:${W - x1}px;color:rgba(238,240,232,.86)">Arriba, el día (del ${fecha(P.dias[0])} al ${fecha(P.dias[n - 1])} de 2026); abajo, las pipas participantes esa jornada, según la gráfica anexa al oficio 011300/2026/0150 de Protección Civil y Bomberos de Zapopan, entregada por transparencia. Los números son nuestra lectura de sus etiquetas; los del ${P.dudas.map(dia).join(" y el ")} de octubre pueden estar al revés.</div>
    <div class="got" style="left:${x0}px;bottom:1.5%;font-size:${u(1.02)};letter-spacing:0;color:#eef0e8">Agua GDL · aguagdl.com/zapopan</div>
    <div class="marca" style="right:3.2%;bottom:2.2%;width:${u(2.3)};color:#3fb6c9">${LOGO}</div>`;
  granoSobreTipo(GRANO ?? .7, 3.4);
};

// PROMESAS — one keylined ring per commitment in the ink of its verdict, the first at the centre; flat inks and
// black keylines only (hard-edged family, inks measured on lusso-06). The rings run off the sheet.
R.promesas = t => {
  const Pm = D.promesas, n = Pm.lista.length, cx = .5 * W, cy = .545 * H, r0 = .085 * W, paso = .0312 * W, k = Math.max(1.5, .0018 * W);
  const TINTA = { en_riesgo: "#e83013", sin_pruebas: "#f9b407", en_curso: "#0575bb", se_cumple: "#009c44", incumplida: "#e81487", se_contradice: "#e81487" };
  const NOMBRE = { en_riesgo: "EN RIESGO", sin_pruebas: "SIN PRUEBAS", en_curso: "EN CURSO" };
  ctx.fillStyle = "#050305"; ctx.fillRect(0, 0, W, H);
  for (let i = n - 1; i >= 0; i--) { ctx.beginPath(); ctx.arc(cx, cy, r0 + (i + 1) * paso, 0, 7); ctx.fillStyle = TINTA[Pm.lista[i][1]]; ctx.fill(); ctx.lineWidth = k; ctx.strokeStyle = "#050305"; ctx.stroke(); }
  ctx.beginPath(); ctx.arc(cx, cy, r0, 0, 7); ctx.fillStyle = "#050305"; ctx.fill();
  ctx.save(); ctx.translate(cx, cy + .012 * W); ctx.fillStyle = "#f1ece7"; ctx.fill(gota(.034 * W)); ctx.restore();
  granea(GRANO ?? 1.2);
  const cuenta = q => Pm.cuenta[q] || 0, orden = ["en_riesgo", "sin_pruebas", "en_curso"];
  tipo.innerHTML = `
    <div class="min" style="left:2.4%;top:1.5%;font-size:${u(5.6)};font-weight:700;color:#f1ece7;letter-spacing:-.03em">¿Cumplen su palabra?</div>
    <div class="got" style="left:2.6%;top:8.6%;font-size:${u(1.25)};letter-spacing:.06em;color:#f1ece7">${orden.map(q => `<span style="color:${TINTA[q]}">${cuenta(q)} ${NOMBRE[q]}</span>`).join(" · ")} · ${cuenta("se_cumple")} SE CUMPLEN</div>
    ${Pm.lista.map(([cod], i) => `<div class="got" style="left:${cx}px;top:${cy - r0 - (i + .5) * paso}px;transform:translate(-50%,-50%);font-size:${u(.82)};letter-spacing:.04em;color:#050305">${cod}</div>`).join("")}
    <div class="mini" style="left:2.6%;bottom:1.6%;width:${u(40)};color:#f1ece7">${n} compromisos públicos sobre el acueducto o la crisis del agua en Jalisco, al ${fecha(Pm.actualizado)} de 2026. Cada anillo es uno, con la calificación que tiene en aguagdl.com/promesas: la frase exacta, quién la dijo y lo que dicen los documentos.</div>
    <div class="got" style="right:2.6%;bottom:1.7%;font-size:${u(.9)};letter-spacing:.14em;color:#f1ece7">AGUAGDL.COM/PROMESAS</div>`;
  granoSobreTipo(GRANO ?? 1.2);
};
