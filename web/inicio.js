/* Agua GDL · the landing (/): a video you can stop and touch. One clock drives every scene; a scene is a list of timed
   blocks (inicio.json, written by pipelines/inicio.py, which also checks every figure). While it plays, the
   map follows the script; paused, it can be dragged and zoomed, and play takes the camera back. */
(function () {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const suave = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
  const sale = (x) => 1 - Math.pow(1 - clamp(x), 3);
  const miles = (n) => Math.round(n).toLocaleString("en-US");
  const cifra = (b, v) => (b.dec ? v.toLocaleString("en-US", { minimumFractionDigits: b.dec, maximumFractionDigits: b.dec }) : miles(v));
  const reloj = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
  const ACC = { lavender: "#a0a0f4", coral: "#f49088", lime: "#c8e870" };
  const QUIETO = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const ENTRA = 0.25, SALE = 0.12;

  const marco = $("#rec"), esc = $(".rec-escenario", marco), capasEl = $(".rec-escenas", marco);
  const fondo = $(".rec-fondo", marco), luz = $(".rec-luz", marco), mapaCv = $(".rec-mapa", marco), cielo = $(".rec-cielo", marco);
  const cabecera = document.querySelector("header.top");
  const btnPlay = $(".rec-play", marco), barra = $(".rec-barra", marco), lleno = $(".rec-lleno", marco), globo = $(".rec-globo", marco);
  const tiempo = $(".rec-tiempo", marco), fuentesEl = $(".rec-fuentes", marco), aviso = $(".rec-aviso", marco), tip = $(".rec-tip", marco);
  const grande = $(".rec-grande", marco), capsEl = $(".rec-caps", marco), pie = $(".rec-pie", marco);
  const AVISO = aviso.textContent, avisar = (txt) => { aviso.textContent = txt; aviso.hidden = false; };
  $(".rec-cargando", marco).hidden = false;

  let D = null, E = [], inicio = [], total = 0, t = 0, jugando = false, vel = 1, actual = -1, ultimo = 0, sucio = true, raf = 0;
  // the frame loop runs only while something moves: playing, the camera going back, or a change to draw
  function pedir() { if (!raf) { ultimo = performance.now(); raf = requestAnimationFrame(cuadro); } }
  function ensucia() { sucio = true; pedir(); }
  let W = 0, H = 0, dpr = 1, retrato = false, autoPausa = false, lleva = null;

  // ---------- scenes ----------
  function bloque(b) {
    const el = document.createElement(b.k === "boton" ? "a" : "div");
    el.className = "b b-" + b.k + (b.c ? " " + b.c : "");
    if (b.k === "boton") { el.href = b.href; el.textContent = b.h; }
    else if (b.k === "num") {
      el.innerHTML = (b.pre || "") + `<span class="n">${cifra(b, b.n)}</span>` + (b.suf || "");
      // how wide the finished figure is, in digits (a suffix is set at .4 em), so a long one shrinks to fit a phone
      const sin = (h) => (h || "").replace(/<[^>]+>/g, "").length;
      el.style.setProperty("--cifras", (sin(b.pre) + cifra(b, b.n).length + 0.4 * sin(b.suf)).toFixed(1));
    }
    else if (b.k === "barra") el.innerHTML = `<span class="bn">${b.h}</span><span class="bt"><i></i></span><span class="bv">${miles(b.n)}</span>`;
    else el.innerHTML = b.h || "";
    el._b = b;
    return el;
  }

  function construir(e) {
    const el = document.createElement("section");
    el.className = "esc esc-" + e.tipo;
    el.dataset.id = e.id;
    el.hidden = true;
    const col = document.createElement("div");
    col.className = "col";
    el.append(col);
    e.anim = [];
    for (const b of e.b) {
      const n = bloque(b);
      (b.fuera ? el : col).append(n);
      e.anim.push(n);
    }
    // photos that open out of their point on the map (pintarPops)
    e.pops = ((e.mapa && e.mapa.fotos) || []).map((f) => {
      const fig = document.createElement("figure");
      fig.className = "rec-pop";
      fig.innerHTML = `<img decoding="async" width="${f.w}" height="${f.h}"><figcaption><b></b><span></span></figcaption>`;
      const im = fig.querySelector("img");
      im.alt = f.alt;
      im.onload = ensucia;
      fig.querySelector("b").textContent = f.pie;
      fig.querySelector("span").textContent = f.sub;
      el.append(fig);
      return { f, fig, im, k: "" };
    });
    capasEl.append(el);
    e.el = el;
  }

  function pintarBloques(e, lt) {
    for (const el of e.anim) {
      const b = el._b, en = b.en ?? 0;
      const p = sale((lt - en) / ENTRA), q = b.sal == null ? 0 : clamp((lt - b.sal) / 0.15);
      const o = p * (1 - q);
      if (el._o !== o) {
        el._o = o;
        el.style.opacity = o;
        el.style.visibility = o > 0.01 ? "" : "hidden";
        el.style.translate = QUIETO || p >= 1 ? "" : `0 ${((1 - p) * 3.4).toFixed(3)}cqmin`;
      }
      if (b.k === "num") {
        const r = sale((lt - en - 0.15) / 0.8), k = Math.pow(10, b.dec || 0), v = Math.round(b.n * r * k) / k;
        if (el._v !== v) { el._v = v; el.querySelector(".n").textContent = cifra(b, v); }
      } else if (b.k === "barra") {
        const r = sale((lt - en) / 0.8);
        if (el._r !== r) { el._r = r; el.querySelector("i").style.width = (100 * r * b.n / b.max).toFixed(2) + "%"; el.querySelector(".bv").textContent = miles(b.n * r); }
      } else if (b.k === "linea") {
        const r = suave((lt - en - 0.3) / (b.d || 2.4));
        if (el._r !== r) { el._r = r; const c = el.querySelector(".corte"); if (c) c.setAttribute("width", (r * 104).toFixed(2)); el.classList.toggle("pico", r >= 0.999); }
      } else if (b.k === "contador" && e.mapa && e.mapa.dias) {
        const d = diaDe(e.mapa.dias, lt), txt = b.dias[Math.min(b.dias.length - 1, Math.floor(d))];
        if (el._t !== txt) { el._t = txt; el.querySelector(".d").textContent = txt; }
        if (b.cuenta) { const v = Math.round(interp(b.cuenta, d)); if (el._v !== v) { el._v = v; el.querySelector(".v").textContent = miles(v); } }
      }
    }
    const fin = e.dur - lt;
    e.el.style.opacity = fin < SALE ? clamp(fin / SALE) : 1;
  }

  const interp = (serie, d) => { const i = Math.floor(clamp(d, 0, serie.length - 1)), f = d - i; return serie[i] + ((serie[Math.min(i + 1, serie.length - 1)] - serie[i]) * clamp(f)); };
  const diaDe = (w, lt) => clamp((lt - w[0]) / (w[1] - w[0])) * (w[2] - 1);

  // ---------- the map ----------
  const ventana = (w, lt) => (!w ? 0 : clamp((lt - w[0]) / 0.6) * (w[1] == null ? 1 : clamp((w[1] - lt) / 0.4)));
  let camUsr = null, vuelta = null;

  function camGuion(m, lt) {
    const k = m.cam;
    let i = 0;
    while (i < k.length - 1 && k[i + 1][0] <= lt) i++;
    const a = k[i], b = k[Math.min(i + 1, k.length - 1)], f = b === a ? 0 : suave((lt - a[0]) / (b[0] - a[0]));
    return { x: MAPA.X(a[1] + (b[1] - a[1]) * f), y: MAPA.Y(a[2] + (b[2] - a[2]) * f), km: Math.exp(Math.log(a[3]) + (Math.log(b[3]) - Math.log(a[3])) * f) };
  }

  function camara(e, lt) {
    const fx = retrato ? 0.5 : 0.63, fy = retrato ? 0.33 : 0.5;
    let c = camGuion(e.mapa, lt);
    if (camUsr) c = camUsr;
    else if (vuelta) {
      const f = sale((performance.now() - vuelta.t0) / 800);
      if (f >= 1) vuelta = null;
      else c = { x: vuelta.c.x + (c.x - vuelta.c.x) * f, y: vuelta.c.y + (c.y - vuelta.c.y) * f, km: Math.exp(Math.log(vuelta.c.km) + (Math.log(c.km) - Math.log(vuelta.c.km)) * f) };
    }
    return { ...c, fx, fy };
  }

  function capasMapa(e, lt) {
    const m = e.mapa, c = m.capas || {}, L = D.mapa, o = { base: 1 };
    o.relieve = ventana(c.relieve, lt);
    o.rios = ventana(c.rios, lt);
    if (c.reportes) o.reportes = { a: ventana(c.reportes, lt), dia: diaDe(m.dias, lt), lista: L.reportes };
    if (c.pubs) o.pubs = { a: ventana(c.pubs, lt), dia: diaDe(m.dias, lt), lista: L.pubs };
    if (c.cisternas) o.cisternas = { a: ventana(c.cisternas, lt), lista: L.cisternas };
    o.puntos = (c.puntos || []).map(([t0, t1, id, extra]) => ({ ...L.puntos[id], ...(extra || {}), a: ventana([t0, t1], lt) }));
    o.resalta = (c.resalta || []).map(([t0, t1, id]) => ({ ...L.colonias[id], a: ventana([t0, t1], lt) }));
    return o;
  }

  let necesitaRios = false, necesitaRelieve = false;
  function dibujarMapa(e, lt) {
    const ctx = mapaCv.getContext("2d"), cam = camara(e, lt);
    MAPA.dibujar(ctx, W, H, dpr, cam, capasMapa(e, lt), ACC[e.pal]);
    return cam;
  }

  // a photo that opens out of its point like a tooltip and closes back into it, following the point; to its right, or
  // its left when the right has no room
  function pintarPops(e, lt, cam) {
    if (!e.pops.length) return;
    const v = MAPA.vista(W, H, cam), m = Math.min(W, H) / 100, base = Math.max(11, Math.min(W, H) * 0.024);
    for (const p of e.pops) {
      const [t0, t1] = p.f.t;
      const s = clamp(Math.min(sale((lt - t0) / 0.45), 1 - Math.pow(clamp((lt - t1 + 0.3) / 0.3), 2)));
      const o = clamp(Math.min((lt - t0) / 0.12, (t1 - lt) / 0.12));
      const P = D.mapa.puntos[p.f.p], x = MAPA.X(P.lon) * v.s + v.ox, y = MAPA.Y(P.lat) * v.s + v.oy;
      const fuera = x < 0 || x > W || y < 0 || y > H || !p.im.complete || !p.im.naturalWidth;
      if (s <= 0.002 || o <= 0 || fuera) { if (p.o !== 0) { p.o = 0; p.fig.style.visibility = "hidden"; p.fig.style.opacity = 0; } continue; }
      const key = `${W}x${H}`;
      if (p.k !== key) {
        p.k = key;
        const ar = p.f.w / p.f.h;
        let wp, hp;
        if (retrato) { wp = 0.5 * W; hp = wp / ar; if (hp > 0.34 * H) { hp = 0.34 * H; wp = hp * ar; } }
        else { hp = 0.42 * H; wp = hp * ar; if (wp > 0.3 * W) { wp = 0.3 * W; hp = wp / ar; } }
        p.im.style.width = wp.toFixed(1) + "px"; p.im.style.height = hp.toFixed(1) + "px";
        p.bw = p.fig.offsetWidth; p.bh = p.fig.offsetHeight;
      }
      const g = base * 0.34 + 2 * m, izq = x + g + p.bw > W - 2 * m && x - g - p.bw >= 2 * m;
      const left = clamp(izq ? x - g - p.bw : x + g, 2 * m, Math.max(2 * m, W - 2 * m - p.bw)), top = clamp(y - p.bh / 2, 4 * m, Math.max(4 * m, H - 12 * m - p.bh));
      p.fig.classList.toggle("izq", izq);
      p.fig.style.left = left.toFixed(1) + "px";
      p.fig.style.top = top.toFixed(1) + "px";
      p.fig.style.setProperty("--cy", clamp(y - top, 2 * m, p.bh - 2 * m).toFixed(1) + "px");
      p.fig.style.transformOrigin = `${(x - left).toFixed(1)}px ${(y - top).toFixed(1)}px`;
      p.fig.style.transform = QUIETO ? "" : `scale(${s.toFixed(4)})`;
      p.fig.style.opacity = o;
      if (p.o !== 1) { p.o = 1; p.fig.style.visibility = "visible"; }
    }
  }

  // ---------- the glyph background ----------
  const G = window.GLIFOS;
  const fx = fondo.getContext("2d"), lx = luz.getContext("2d");
  let img = null, gw = 0, gh = 0, fw = 0, fh = 0, ultimoFondo = -1, CW = 1, CH = 1, OY = 0;
  let nvN = null, nvV = null, colI = null, colF = null;
  // map scenes have no glyph of their own: the bands around the map follow the scene's colour
  const GLIFO_PAL = { lavender: 0, coral: 1, lime: 2 };
  function medirFondo() {
    // the gradient also runs behind the menu bar above the player (none in fullscreen)
    const fs = document.fullscreenElement || document.webkitFullscreenElement;
    const cab = fs || !cabecera ? 0 : Math.max(0, Math.round(marco.getBoundingClientRect().top - cabecera.getBoundingClientRect().top));
    marco.style.setProperty("--cab", cab + "px");
    const rc = cielo.getBoundingClientRect();
    CW = Math.max(1, rc.width); CH = Math.max(1, rc.height);
    // the stage's top inside that strip: the field keeps its place on the stage and runs on past it
    OY = esc.getBoundingClientRect().top - rc.top;
    const k = CW / CH, m = Math.min(W, H);
    // the field costs up to 12 ms a frame on this coarse grid, so only its level is worked out there; the canvases are
    // finer (a cell of 2 px on a phone, about 4 on a big screen) and the ramp's colours are laid on them from that level,
    // so the thin rims between bands come out as lines and not as steps (Ricardo, 8 Dec 2026: «certain gradients look
    // very pixelated»)
    gw = Math.round(k >= 1 ? 150 : 84);
    gh = Math.max(40, Math.round(gw / k));
    const s = Math.max(2, m * 0.0045);
    fw = Math.max(gw, Math.round(CW / s));
    fh = Math.max(gh, Math.round(CH / s));
    fondo.width = luz.width = fw;
    fondo.height = luz.height = fh;
    img = fx.createImageData(fw, fh);
    nvN = new Float32Array(gw * gh); nvV = new Float32Array(gw * gh);
    // each fine column: the coarse column on its left and how far it lies towards the next
    colI = new Int32Array(fw); colF = new Float32Array(fw);
    for (let i = 0; i < fw; i++) {
      const u = clamp(((i + 0.5) * gw) / fw - 0.5, 0, gw - 1);
      colI[i] = Math.min(gw - 2, Math.floor(u)); colF[i] = u - colI[i];
    }
    fondo.style.filter = `blur(${(m * 0.006).toFixed(1)}px)`;
    luz.style.filter = `blur(${(m * 0.045).toFixed(1)}px)`;
  }
  // .rec-fondo and .rec-luz are drawn at scale(1.06) about their middle (inicio.css)
  const ESCALA = 1.06;
  // one scene's sky: its glyph and colours at time tg, its frame moved dy px down the strip
  function unCielo(e, tg, dy) {
    const g = G.G[e.fondo != null ? e.fondo : GLIFO_PAL[e.pal] || 0], T = G.fr(tg / 8);
    return { g, L: G.LUT[g.pal], T, T2: G.fr(T + 0.5), lat: 1 + 0.055 * G.golpe(T), dy: dy / ESCALA };
  }
  function pintarFondo(e, tg) {
    if (!G) return;
    // half the stage's height in the field's units: on a wide stage the bands sit further out, behind the menu and the controls
    const hy = clamp(0.6 + 0.25 * (H / W), 0.72, 0.8), kx = clamp((2 * hy * W) / H, 1, 1.6), N1 = G.NL - 1, d = img.data;
    // while a step slides, the scene leaving and the one coming share these two canvases, one sky above the other (or
    // fading into it, with less motion): the canvases never move and no copy of a sky is laid over them (with copies,
    // iOS showed the new scene's sky at once; Ricardo, 8 Dec 2026)
    const paso = tr && E[tr.i0] ? tr : null;
    const nuevo = unCielo(e, tg, paso && !QUIETO ? paso.px + paso.dir * paso.D : 0);
    const viejo = paso ? unCielo(E[paso.i0], paso.desde.t, QUIETO ? 0 : paso.px) : null;
    // where they meet, in the canvas's own rows, blended over a band on the incoming side, so the seam is soft and a
    // step that has not moved yet shows only the old sky (at px 0 the seam is the canvas's last visible row)
    const borde = viejo && !QUIETO ? CH / 2 + ((paso.dir > 0 ? paso.px + paso.D : paso.px) - CH / 2) / ESCALA : 0, banda = Math.max(24, CH * 0.07);
    // how much of the row yc px down the strip is the leaving sky's (it only grows or only shrinks down the strip)
    const peso = (yc) => (!viejo ? 0 : QUIETO ? 1 - clamp(Math.abs(paso.px) / paso.D) : clamp((paso.dir > 0 ? borde - yc : yc - borde) / banda + 1));
    const fila = (c, yc) => ((yc - c.dy - OY) / H - 0.5) * 2 * hy;
    const niveles = (c, nv, j, yc) => {
      const y = fila(c, yc), cen = G.centro(y), g = c.g, o = j * gw;
      for (let i = 0; i < gw; i++) {
        if (cen <= 0) { nv[o + i] = 0; continue; }
        const x = ((i + 0.5) / gw - 0.5) * kx;
        let h = g.f(x, y, c.T);
        if (g.espejo) h = Math.max(h, g.espejo * g.f(x, -y, c.T2));
        if (g.gira) h = Math.max(h, g.gira * g.f(-x, -y, c.T2));
        nv[o + i] = h * cen * c.lat;
      }
    };
    // the field's level on the coarse grid, in the rows where a fine row between them shows that sky
    const alto = CH / gh;
    for (let j = 0; j < gh; j++) {
      const yc = (j + 0.5) * alto, wa = peso(yc - alto), wb = peso(yc + alto);
      if (Math.min(wa, wb) < 1) niveles(nuevo, nvN, j, yc);
      if (Math.max(wa, wb) > 0) niveles(viejo, nvV, j, yc);
    }
    // the ramp's colours on the fine canvas, from the level carried between the four coarse cells around each point
    const idx = (v) => Math.min(N1, Math.max(0, (v * N1) | 0)) * 3;
    const L = nuevo.L, V = viejo ? viejo.L : null;
    for (let jj = 0; jj < fh; jj++) {
      const w = peso(((jj + 0.5) / fh) * CH);
      const v = clamp(((jj + 0.5) * gh) / fh - 0.5, 0, gh - 1), j0 = Math.min(gh - 2, Math.floor(v)), ty = v - j0, r0 = j0 * gw, r1 = r0 + gw;
      let k = jj * fw * 4;
      for (let ii = 0; ii < fw; ii++, k += 4) {
        const i0 = colI[ii], tx = colF[ii];
        let a = 0, b = 0;
        if (w < 1) {
          const p = nvN[r0 + i0] + (nvN[r0 + i0 + 1] - nvN[r0 + i0]) * tx, q = nvN[r1 + i0] + (nvN[r1 + i0 + 1] - nvN[r1 + i0]) * tx;
          a = idx(p + (q - p) * ty);
        }
        if (w > 0) {
          const p = nvV[r0 + i0] + (nvV[r0 + i0 + 1] - nvV[r0 + i0]) * tx, q = nvV[r1 + i0] + (nvV[r1 + i0 + 1] - nvV[r1 + i0]) * tx;
          b = idx(p + (q - p) * ty);
        }
        if (w <= 0) { d[k] = L[a]; d[k + 1] = L[a + 1]; d[k + 2] = L[a + 2]; }
        else if (w >= 1) { d[k] = V[b]; d[k + 1] = V[b + 1]; d[k + 2] = V[b + 2]; }
        else { d[k] = L[a] + (V[b] - L[a]) * w; d[k + 1] = L[a + 1] + (V[b + 1] - L[a + 1]) * w; d[k + 2] = L[a + 2] + (V[b + 2] - L[a + 2]) * w; }
        d[k + 3] = 255;
      }
    }
    fx.putImageData(img, 0, 0);
    lx.clearRect(0, 0, fw, fh);
    lx.drawImage(fondo, 0, 0);
  }

  // ---------- the clock ----------
  function escenaEn(tt) {
    let i = 0;
    while (i < E.length - 1 && inicio[i + 1] <= tt) i++;
    return i;
  }

  function mostrar(i) {
    if (i === actual) return;
    const prev = E[actual];
    if (prev) { prev.el.hidden = true; prev.anim.forEach((el) => (el._o = el._v = el._r = el._t = undefined)); }
    const e = E[i];
    actual = i;
    e.el.hidden = false;
    esc.style.setProperty("--acc", ACC[e.pal]);
    marco.dataset.tipo = e.tipo;
    const esMapa = !!e.mapa;
    marco.classList.toggle("con-mapa", esMapa);
    // this scene's map photos and the next one's start loading
    for (const x of [e, E[i + 1]]) for (const p of (x && x.pops) || []) if (!p.im.getAttribute("src")) p.im.src = p.f.src;
    camUsr = null; vuelta = null;
    marco.classList.remove("agarrado");
    aviso.hidden = true; tip.hidden = true;
    if (esMapa) {
      MAPA.cargar().then(ensucia, (err) => {
        console.error(err);
        if (E[actual] && E[actual].mapa) avisar("No se pudo cargar el mapa. Abajo está todo como texto.");
      });
      if (e.mapa.capas && e.mapa.capas.rios) MAPA.cargarRios().then(ensucia);
      if (e.mapa.capas && e.mapa.capas.relieve) MAPA.cargarRelieve().then(ensucia);
    }
    fuentesEl.innerHTML = (e.fuentes || []).map(([txt, url]) => url ? `<a href="${url}" target="_blank" rel="noopener">${txt}</a>` : `<span>${txt}</span>`).join(" · ");
    fuentesEl.classList.toggle("vacio", !(e.fuentes || []).length);
    if (!tr) cromo(i);
    ultimoFondo = -1;
    // preload what the next map scene needs
    const sig = E.slice(i + 1, i + 4).find((x) => x.mapa);
    if (sig) MAPA.cargar().catch(() => {});
  }

  // the player's colour and chapter, under the stage: in a step they change once the new scene has half the frame
  function cromo(i) {
    const e = E[i];
    if (!e) return;
    marco.style.setProperty("--acc", ACC[e.pal]);
    grande.style.setProperty("--acc", ACC[e.pal]);
    for (const b of capsEl.children) b.setAttribute("aria-current", b.dataset.cap === e.cap ? "true" : "false");
  }
  // the bar and the clock, likewise: the old scene's time until then
  function relojBarra() {
    const tb = tr && !tr.medio ? tr.desde.t : t;
    lleno.style.width = ((100 * tb) / total).toFixed(3) + "%";
    const txt = `${reloj(tb)} / ${reloj(total)}`;
    if (tiempo.textContent !== txt) tiempo.textContent = txt;
    barra.setAttribute("aria-valuenow", Math.round(tb));
    barra.setAttribute("aria-valuetext", `${reloj(tb)} de ${reloj(total)}: ${E[escenaEn(tb)].titulo || ""}`);
  }

  function cuadro(ahora) {
    raf = 0;
    const dt = Math.min(0.1, Math.max(0, (ahora - ultimo) / 1000));
    ultimo = ahora;
    if (jugando) {
      t += dt * vel;
      if (t >= total) { t = total - 0.001; pausar(); }
      sucio = true;
    }
    if (vuelta) sucio = true;
    if (sucio && D) pintar(ahora);
    // re-arm without touching the clock (pedir() would); a pause inside this frame may have armed it already
    if ((jugando || vuelta || sucio) && !raf) raf = requestAnimationFrame(cuadro);
  }
  // draws the frame at t now, so a step can change scene before the browser paints
  function pintar(ahora) {
    sucio = false;
    const i = escenaEn(t);
    mostrar(i);
    const e = E[i], lt = t - inicio[i];
    pintarBloques(e, lt);
    if (e.mapa) pintarPops(e, lt, dibujarMapa(e, lt));
    if (ahora - ultimoFondo > 50 || !jugando) { ultimoFondo = ahora; pintarFondo(e, t); }
    relojBarra();
  }

  function jugar() {
    if (!D) return;
    if (t >= total - 0.05) t = 0;
    if (camUsr) { vuelta = { c: camUsr, t0: performance.now() }; camUsr = null; }
    jugando = true; autoPausa = false; ensucia();
    marco.classList.add("jugando");
    marco.classList.remove("agarrado");
    btnPlay.setAttribute("aria-label", "Pausar");
    grande.hidden = true; aviso.hidden = true; tip.hidden = true;
  }
  function pausar() {
    jugando = false; ensucia();
    marco.classList.remove("jugando");
    btnPlay.setAttribute("aria-label", "Reproducir");
  }
  const alternar = () => (jugando ? pausar() : jugar());
  function ir(tt) { t = clamp(tt, 0, total - 0.001); camUsr = null; vuelta = null; marco.classList.remove("agarrado"); ensucia(); }

  // ---------- size ----------
  function medir() {
    // the window's width without a classic scrollbar, which 100vw includes
    marco.style.setProperty("--ancho", document.documentElement.clientWidth + "px");
    const r = esc.getBoundingClientRect();
    W = Math.max(1, r.width); H = Math.max(1, r.height);
    dpr = Math.min(2, window.devicePixelRatio || 1);
    retrato = W / H < 1.05;
    marco.classList.toggle("retrato", retrato);
    mapaCv.width = Math.round(W * dpr); mapaCv.height = Math.round(H * dpr);
    medirFondo();
    ultimoFondo = -1; ensucia();
  }

  // ---------- the rest of the page ----------
  // the landing doesn't scroll (Ricardo, 8 Dec 2026: «the whole screen is the video»): what used to sit under the
  // player opens over it as a sheet, from the last scene's «Todo como texto» or a link to one of its sections
  const hoja = document.getElementById("hoja"), raiz = document.documentElement;
  let hojaAbierta = false, abridor = null, fijo = null, fijoHasta = 0, pausoHoja = false;
  // the section it opened at stays under the bar while what's above it loads (5 s at most), until the visitor moves the sheet
  function alinear() {
    if (!fijo || !hojaAbierta || performance.now() > fijoHasta) return;
    const alto = $(".hoja-barra", hoja).offsetHeight;
    hoja.scrollTop = fijo.getBoundingClientRect().top - hoja.getBoundingClientRect().top + hoja.scrollTop - alto - 8;
  }
  // while it's open, the menu and the player behind it take no focus, keys or screen reader
  function aparte(si) { marco.inert = si; if (cabecera) cabecera.inert = si; }
  function abrirHoja(destino) {
    if (!hoja || !raiz.classList.contains("pantalla")) return false;
    soltar(false);
    // the sheet isn't part of the fullscreen player
    if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(() => {});
    else if (document.webkitFullscreenElement && document.webkitExitFullscreen) document.webkitExitFullscreen();
    if (!hojaAbierta) {
      hojaAbierta = true;
      abridor = document.activeElement;
      if (jugando) { pausar(); pausoHoja = true; }
      hoja.classList.add("abierta");
      aparte(true);
    }
    fijo = destino && destino !== hoja ? destino : null;
    fijoHasta = performance.now() + 5000;
    if (fijo) alinear(); else hoja.scrollTop = 0;
    $(".hoja-cerrar", hoja).focus({ preventScroll: true });
    return true;
  }
  function cerrarHoja(seguir = true) {
    if (!hojaAbierta) return;
    hojaAbierta = false;
    fijo = null;
    hoja.classList.remove("abierta");
    aparte(false);
    // a link to one of its sections (/#contacto) would open it again on reload
    if (enHoja()) history.replaceState(null, "", location.pathname + location.search);
    (abridor && marco.contains(abridor) ? abridor : esc).focus({ preventScroll: true });
    // it plays again only if the sheet is what paused it
    const seguia = pausoHoja;
    pausoHoja = false;
    if (seguir && seguia && !document.hidden) jugar();
  }
  const enHoja = () => {
    let el = null;
    try { el = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (_) {}
    return el && hoja && hoja.contains(el) ? el : null;
  };
  if (hoja) {
    $(".hoja-cerrar", hoja).addEventListener("click", () => cerrarHoja());
    for (const tipo of ["wheel", "touchstart", "pointerdown", "keydown"]) hoja.addEventListener(tipo, () => { fijo = null; }, { passive: true });
    if (window.ResizeObserver) { const ro = new ResizeObserver(alinear); for (const h of hoja.children) ro.observe(h); }
    document.addEventListener("click", (ev) => {
      const a = ev.target.closest && ev.target.closest('a[href^="#"]');
      if (!a) return;
      let el = null;
      try { el = document.getElementById(decodeURIComponent(a.getAttribute("href").slice(1))); } catch (_) {}
      if (el && hoja.contains(el) && abrirHoja(el)) ev.preventDefault();
    });
    // a link from elsewhere to one of its sections (/#contacto) opens it there
    if (enHoja()) abrirHoja(enHoja());
    addEventListener("hashchange", () => { const el = enHoja(); if (el) abrirHoja(el); });
  }

  // ---------- a step between scenes, like a feed ----------
  // a step the visitor asks for (a scroll, a swipe, ↑ or ↓) moves the whole frame, sky, map, text and sources: the scene leaves
  // upward and the next one rises from below, or the other way back (Ricardo, 8 Dec 2026: «like a TikTok video, and
  // the next section appears underneath»); a finger carries it and lets go. Scenes that follow each other while it
  // plays still fade in place (vetos.md, 2 Dec 2026). With less motion asked for, the step is a short fade.
  const MOVIL = [fondo, luz, mapaCv, capasEl, pie];
  // in a step the sky stays put: pintarFondo draws both scenes' skies where they are
  const PASA = [mapaCv, capasEl, pie];
  let tr = null;
  function copiaCv(cv) {
    const c = document.createElement("canvas");
    c.className = cv.className;
    c.style.cssText = cv.style.cssText;
    c.style.opacity = getComputedStyle(cv).opacity;
    c.style.transition = "none";
    c.width = cv.width; c.height = cv.height;
    if (cv.width && cv.height) c.getContext("2d").drawImage(cv, 0, 0);
    return c;
  }
  // the stage as it is (map, scene and its sources), laid over it while the real one changes scene
  function congelar() {
    const e = E[actual], capa = document.createElement("div");
    capa.className = "rec-viejo";
    capa.setAttribute("aria-hidden", "true");
    capa.inert = true;
    capa.style.setProperty("--acc", ACC[e.pal]);
    if (parseFloat(getComputedStyle(mapaCv).opacity) > 0) capa.append(copiaCv(mapaCv));
    capa.append(e.el.cloneNode(true), pie.cloneNode(true));
    esc.insertBefore(capa, capasEl.nextSibling);
    return { capa, i0: actual };
  }
  // where a scene shows itself in a step: once its first lines are in
  function asoma(j) {
    const e = E[j], ens = e.b.map((b) => b.en || 0).sort((a, b) => a - b);
    return ens.length ? Math.min(ens[Math.min(2, ens.length - 1)] + ENTRA, 1.5, e.dur * 0.3) : 0;
  }
  function empezar(dir, j, desde) {
    tr = { dir, j, desde, raf: 0, px: 0, medio: false, D: Math.max(1, cielo.getBoundingClientRect().height), ...congelar() };
    marco.classList.add("pasando");
    ir(inicio[j] + asoma(j));
    pintar(performance.now());
    poner(0);
  }
  // px: how far the old frame has gone (up is negative); the new one follows a whole frame behind it
  function poner(px) {
    px = Math.max(-tr.D, Math.min(tr.D, px));
    tr.px = px;
    const medio = Math.abs(px) > tr.D / 2;
    if (medio !== tr.medio) { tr.medio = medio; cromo(medio ? tr.j : tr.i0); relojBarra(); }
    if (QUIETO) {
      const k = clamp(Math.abs(px) / tr.D);
      tr.capa.style.opacity = 1 - k;
      pie.style.opacity = k;
    } else {
      const nuevo = `0 ${(px + tr.dir * tr.D).toFixed(1)}px`;
      for (const el of PASA) el.style.translate = nuevo;
      tr.capa.style.translate = `0 ${px.toFixed(1)}px`;
    }
    cieloPaso();
  }
  // the two skies cost a pass over every pixel: a finger moves 120 times a second on some phones
  function cieloPaso() {
    if (!img || !tr) return;
    const ahora = performance.now();
    if (ahora - (tr.cieloT || 0) >= 15) { tr.cieloT = ahora; pintarFondo(E[actual], t); }
    else if (!tr.cieloPend) { tr.cieloPend = true; requestAnimationFrame(() => { if (tr) { tr.cieloPend = false; cieloPaso(); } }); }
  }
  function deslizar(hasta, ms, fin) {
    cancelAnimationFrame(tr.raf);
    tr.sigue = hasta !== 0;
    const desde = tr.px, t0 = performance.now();
    const f = (ahora) => {
      if (!tr) return;
      const k = clamp((ahora - t0) / ms);
      poner(desde + (hasta - desde) * sale(k));
      if (k < 1) tr.raf = requestAnimationFrame(f); else fin();
    };
    tr.raf = requestAnimationFrame(f);
  }
  // seguir: stay on the new scene (whoever started the step already pressed play, and a tap since may have paused it);
  // otherwise back where it was, playing if it was
  function acabar(seguir, reanudar = true) {
    if (!tr) return;
    cancelAnimationFrame(tr.raf);
    const { desde, capa } = tr;
    if (!seguir) { ir(desde.t); pintar(performance.now()); }
    capa.remove();
    for (const el of PASA) el.style.translate = "";
    pie.style.opacity = "";
    marco.classList.remove("pasando");
    tr = null;
    cromo(actual);
    relojBarra();
    if (img && E[actual]) { ultimoFondo = performance.now(); pintarFondo(E[actual], t); }
    if (reanudar && !seguir && desde.jugando && !hojaAbierta && !document.hidden) jugar();
  }
  // nothing further that way: the frame gives a little and comes back
  function rebote(d) {
    if (QUIETO || !MOVIL[0].animate) return;
    const k = `0 ${(-d * Math.min(56, H * 0.08)).toFixed(1)}px`;
    for (const el of MOVIL) el.animate([{ translate: "0 0" }, { translate: k, offset: 0.35 }, { translate: "0 0" }], { duration: 380, easing: "ease-out" });
  }
  // one step of a scroll, ↑ or ↓, or a swipe: the next scene or the one before, playing
  function paso(d) {
    if (!D || lleva || hojaAbierta) return;
    if (tr) acabar(!!tr.sigue, false);
    const i = escenaEn(t), j = clamp(i + d, 0, E.length - 1);
    if (j === i) { rebote(d); if (d < 0) { ir(inicio[0]); jugar(); } return; }
    empezar(d, j, { t, jugando });
    jugar();
    deslizar(-d * tr.D, QUIETO ? 220 : 440, () => acabar(true));
  }

  // ---------- controls ----------
  btnPlay.addEventListener("click", alternar);
  grande.addEventListener("click", jugar);
  marco.querySelectorAll("[data-salto]").forEach((b) => b.addEventListener("click", () => ir(t + Number(b.dataset.salto))));
  marco.querySelectorAll("[data-esc]").forEach((b) => b.addEventListener("click", () => {
    const i = escenaEn(t), d = Number(b.dataset.esc);
    ir(d < 0 && t - inicio[i] > 1.5 ? inicio[i] : inicio[clamp(i + d, 0, E.length - 1)]);
  }));
  const velBtn = $("[data-vel]", marco), VELS = [1, 1.25, 1.5, 0.75];
  velBtn.addEventListener("click", () => { vel = VELS[(VELS.indexOf(vel) + 1) % VELS.length]; velBtn.textContent = vel + "×"; });
  const full = $(".rec-full", marco);
  if (!(document.fullscreenEnabled || document.webkitFullscreenEnabled)) full.hidden = true;
  full.addEventListener("click", () => {
    const f = document.fullscreenElement || document.webkitFullscreenElement;
    const p = f ? (document.exitFullscreen || document.webkitExitFullscreen).call(document) : (marco.requestFullscreen || marco.webkitRequestFullscreen).call(marco);
    if (p && p.catch) p.catch(() => {});
  });

  // the scrub bar
  let arrastrando = false, seguia = false;
  const tDe = (ev) => { const r = barra.getBoundingClientRect(); return (clamp((ev.clientX - r.left) / r.width) * total); };
  barra.addEventListener("pointerdown", (ev) => {
    arrastrando = true; seguia = jugando; pausar();
    barra.setPointerCapture(ev.pointerId); ir(tDe(ev));
  });
  barra.addEventListener("pointermove", (ev) => {
    const tt = tDe(ev);
    if (arrastrando) ir(tt);
    const e = E[escenaEn(tt)];
    globo.textContent = `${reloj(tt)} · ${e ? e.titulo : ""}`;
    globo.style.left = ((100 * tt) / total).toFixed(2) + "%";
    globo.hidden = false;
  });
  barra.addEventListener("pointerleave", () => { if (!arrastrando) globo.hidden = true; });
  const suelta = () => { if (!arrastrando) return; arrastrando = false; globo.hidden = true; if (seguia) jugar(); };
  barra.addEventListener("pointerup", suelta);
  barra.addEventListener("pointercancel", suelta);
  barra.addEventListener("keydown", (ev) => {
    const paso = { ArrowLeft: -5, ArrowRight: 5, PageDown: -30, PageUp: 30 }[ev.key];
    if (paso) { ev.preventDefault(); ir(t + paso); }
    else if (ev.key === "Home") { ev.preventDefault(); ir(0); }
    else if (ev.key === "End") { ev.preventDefault(); ir(total); }
  });

  // keys: in the player, the usual ones; elsewhere on the page, while it's on screen, only k, j and l (Space keeps scrolling)
  let enVista = true;
  document.addEventListener("keydown", (ev) => {
    if (hojaAbierta) { if (ev.key === "Escape") { ev.preventDefault(); cerrarHoja(); } return; }
    if (ev.metaKey || ev.ctrlKey || ev.altKey || !D) return;
    const a = document.activeElement, dentro = marco.contains(a);
    if (!dentro && a && a !== document.body) return;
    if (!dentro && !enVista) return;
    if (dentro && a.closest(".rec-barra") && /Arrow|Page|Home|End/.test(ev.key)) return;
    // the page doesn't scroll, so the keys act anywhere but in the menu; ↑ and ↓ change scene like a scroll
    const k = ev.key.toLowerCase();
    if (k === " " || k === "k") { if (a && a.tagName === "BUTTON" && k === " ") return; ev.preventDefault(); alternar(); }
    else if (k === "arrowleft" || k === "j") { ev.preventDefault(); ir(t - (k === "j" ? 10 : 5)); }
    else if (k === "arrowright" || k === "l") { ev.preventDefault(); ir(t + (k === "l" ? 10 : 5)); }
    else if (k === "arrowdown" || k === "pagedown") { ev.preventDefault(); if (!ev.repeat || !tr) paso(1); }
    else if (k === "arrowup" || k === "pageup") { ev.preventDefault(); if (!ev.repeat || !tr) paso(-1); }
    else if (k === "f" && !full.hidden) full.click();
    else if (/^[0-9]$/.test(k)) ir((Number(k) / 10) * total);
  });

  // a tap on the stage plays or pauses; on a map it pauses and grabs the map instead. A finger swiped up or down
  // changes scene, except on a map that is paused or taken sideways, which it drags
  const punteros = new Map(), activos = new Set();
  let movio = false, toque = null;
  esc.addEventListener("pointerdown", (ev) => {
    if (ev.target.closest("a, button")) return;
    activos.add(ev.pointerId);
    // a second finger makes it a pinch, never a tap or a swipe
    if (activos.size === 1 || !toque) { toque = { x: ev.clientX, y: ev.clientY, dedo: ev.pointerType !== "mouse", id: ev.pointerId }; movio = false; }
    else { toque.varios = true; soltar(false); }
    const e = E[actual];
    if (e && e.mapa) punteros.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
  });
  function agarrar(e) {
    if (jugando) { pausar(); avisar(AVISO); }
    if (!camUsr) camUsr = camara(e, t - inicio[actual]);
    marco.classList.add("agarrado");
  }
  esc.addEventListener("pointermove", (ev) => {
    const e = E[actual];
    if (!e || !e.mapa) return;
    const r = esc.getBoundingClientRect();
    if (!punteros.has(ev.pointerId)) { if (!jugando && ev.pointerType === "mouse") mostrarTip(ev.clientX - r.left, ev.clientY - r.top); return; }
    const p = punteros.get(ev.pointerId);
    if (!movio) {
      if (!toque || Math.hypot(ev.clientX - toque.x, ev.clientY - toque.y) < 6) return;
      if (jugando && toque.dedo && punteros.size === 1 && Math.abs(ev.clientY - toque.y) > Math.abs(ev.clientX - toque.x)) { punteros.delete(ev.pointerId); return; }
      movio = true;
      agarrar(e);
      try { esc.setPointerCapture(ev.pointerId); } catch (_) {}
    }
    const dx = ev.clientX - p.x, dy = ev.clientY - p.y;
    if (punteros.size === 1) {
      const v = MAPA.vista(W, H, camUsr);
      camUsr = { ...camUsr, x: camUsr.x - dx / v.s, y: camUsr.y - dy / v.s };
    } else if (punteros.size === 2) {
      const [a, b] = [...punteros.values()], d0 = Math.hypot(a.x - b.x, a.y - b.y);
      p.x = ev.clientX; p.y = ev.clientY;
      const [c, d] = [...punteros.values()], d1 = Math.hypot(c.x - d.x, c.y - d.y);
      if (d0 > 0 && d1 > 0) zoom(d0 / d1, (c.x + d.x) / 2 - r.left, (c.y + d.y) / 2 - r.top);
    }
    p.x = ev.clientX; p.y = ev.clientY;
    tip.hidden = true;
    ensucia();
  });
  // a finger moving up or down carries the frame, with the next scene (or the one before) under it
  esc.addEventListener("pointermove", (ev) => {
    if (QUIETO || !toque || !toque.dedo || toque.varios || toque.id !== ev.pointerId || movio || hojaAbierta) return;
    const dx = ev.clientX - toque.x, dy = ev.clientY - toque.y, e = E[actual];
    if (!lleva) {
      if (Math.abs(dy) < 8 || Math.abs(dy) <= Math.abs(dx)) return;
      if (e && e.mapa && (!jugando || camUsr)) return;
      const jugaba = tr && !tr.sigue ? tr.desde.jugando : jugando;
      if (tr) acabar(!!tr.sigue, false);
      lleva = { desde: { t, jugando: jugaba }, i: escenaEn(t), y: ev.clientY, ts: ev.timeStamp, vel: 0, borde: 0 };
      punteros.delete(ev.pointerId);
      if (jugando) pausar();
      tip.hidden = true;
      try { esc.setPointerCapture(ev.pointerId); } catch (_) {}
    }
    const dt = ev.timeStamp - lleva.ts;
    if (dt > 0) { lleva.vel = 0.6 * ((ev.clientY - lleva.y) / dt) + 0.4 * lleva.vel; lleva.y = ev.clientY; lleva.ts = ev.timeStamp; }
    const dir = dy < 0 ? 1 : -1, j = clamp(lleva.i + dir, 0, E.length - 1);
    if (j === lleva.i) {
      // the first or the last scene: it gives a little under the finger
      if (tr) acabar(false, false);
      lleva.borde = dy * 0.25;
      for (const el of MOVIL) el.style.translate = `0 ${lleva.borde.toFixed(1)}px`;
      return;
    }
    if (lleva.borde) { lleva.borde = 0; for (const el of MOVIL) el.style.translate = ""; }
    if (tr && tr.dir !== dir) acabar(false, false);
    if (!tr) empezar(dir, j, lleva.desde);
    poner(dy);
  });
  // the finger lets go: past a fifth of the frame, or flicked, it goes on to that scene; otherwise it goes back
  function soltar(vale, ts) {
    if (!lleva) return false;
    const l = lleva;
    lleva = null;
    if (ts == null || ts - l.ts > 80) l.vel = 0;
    if (l.borde) {
      for (const el of MOVIL) {
        el.style.translate = "";
        if (el.animate) el.animate([{ translate: `0 ${l.borde.toFixed(1)}px` }, { translate: "0 0" }], { duration: 260, easing: "ease-out" });
      }
      if (l.desde.jugando) jugar();
      return true;
    }
    if (!tr) { if (l.desde.jugando) jugar(); return true; }
    const sigue = vale && (Math.abs(tr.px) > 0.2 * tr.D || (Math.abs(l.vel) > 0.4 && -Math.sign(l.vel) === tr.dir));
    if (sigue) { jugar(); deslizar(-tr.dir * tr.D, 160 + 260 * (1 - Math.abs(tr.px) / tr.D), () => acabar(true)); }
    else deslizar(0, 220, () => acabar(false));
    return true;
  }
  const fuera = (ev) => {
    // the sheet opened while a finger was down: its lift is no tap and no swipe
    if (hojaAbierta) { activos.delete(ev.pointerId); if (!activos.size) toque = null; return; }
    if (lleva && (!toque || toque.id === ev.pointerId || toque.varios)) {
      activos.delete(ev.pointerId);
      soltar(ev.type === "pointerup" && toque && !toque.varios, ev.timeStamp);
      if (!activos.size) toque = null;
      return;
    }
    activos.delete(ev.pointerId);
    const e = E[actual], solo = toque && !toque.varios && toque.id === ev.pointerId;
    const dx = solo ? ev.clientX - toque.x : 0, dy = solo ? ev.clientY - toque.y : 0;
    const suelta = ev.type === "pointerup" && solo && !movio && !ev.target.closest("a, button");
    const tap = suelta && Math.hypot(dx, dy) < 10;
    const desliza = suelta && toque.dedo && Math.abs(dy) >= 40 && Math.abs(dy) > 1.3 * Math.abs(dx);
    if (punteros.has(ev.pointerId)) {
      punteros.delete(ev.pointerId);
      if (tap && e && e.mapa) { agarrar(e); const r = esc.getBoundingClientRect(); mostrarTip(ev.clientX - r.left, ev.clientY - r.top); }
    } else if (tap && !(e && e.mapa)) alternar();
    else if (desliza) paso(dy < 0 ? 1 : -1);
    if (!activos.size) toque = null;
  };
  esc.addEventListener("pointerup", fuera);
  esc.addEventListener("pointercancel", fuera);
  // the stage's capture of the finger lost without a pointerup (made inert under it): the frame falls back. A touch
  // starts captured by the element under it, which loses it, bubbling, when the stage takes it: that one doesn't count
  esc.addEventListener("lostpointercapture", (ev) => { if (ev.target === esc && lleva && toque && toque.id === ev.pointerId) { soltar(false); activos.delete(ev.pointerId); if (!activos.size) toque = null; } });
  esc.addEventListener("pointerleave", (ev) => { if (ev.pointerType === "mouse") tip.hidden = true; });
  // the page doesn't scroll: a wheel or a trackpad flick changes scene, one step per flick, its momentum included;
  // over a map, Ctrl/⌘ + wheel or a pinch zooms it, and so does a plain wheel once the map is grabbed
  let ruedaSuma = 0, ruedaUlt = 0, ruedaHasta = 0;
  addEventListener("wheel", (ev) => {
    if (!D || hojaAbierta || (ev.target instanceof Element && ev.target.closest("details[open]"))) return;
    const e = E[actual], sobre = ev.target instanceof Element && esc.contains(ev.target);
    if (e && e.mapa && sobre && (ev.ctrlKey || ev.metaKey || camUsr)) {
      ev.preventDefault();
      agarrar(e);
      const r = esc.getBoundingClientRect();
      zoom(Math.exp(ev.deltaY * (ev.ctrlKey ? 0.01 : 0.0018)), ev.clientX - r.left, ev.clientY - r.top);
      return;
    }
    if (ev.ctrlKey || ev.metaKey || Math.abs(ev.deltaX) > Math.abs(ev.deltaY)) return;
    ev.preventDefault();
    const ahora = performance.now();
    if (ahora < ruedaHasta) { ruedaHasta = Math.max(ruedaHasta, ahora + 200); return; }
    if (ahora - ruedaUlt > 300) ruedaSuma = 0;
    ruedaUlt = ahora;
    ruedaSuma += ev.deltaY * (ev.deltaMode === 1 ? 30 : ev.deltaMode === 2 ? 600 : 1);
    if (Math.abs(ruedaSuma) < 30) return;
    paso(Math.sign(ruedaSuma));
    ruedaSuma = 0;
    ruedaHasta = ahora + 650;
  }, { passive: false });

  function zoom(f, sx, sy) {
    const km = clamp(camUsr.km * f, 0.6, 90), [mx, my] = MAPA.aMapa(W, H, camUsr, sx, sy);
    const n = { ...camUsr, km }, [nx, ny] = MAPA.aMapa(W, H, n, sx, sy);
    camUsr = { ...n, x: n.x + (mx - nx), y: n.y + (my - ny) };
    ensucia();
  }

  function mostrarTip(sx, sy) {
    const e = E[actual];
    if (!e || !e.mapa || jugando) return;
    const c = camUsr || camara(e, t - inicio[actual]), i = MAPA.colonia(W, H, c, sx, sy);
    if (i < 0) { tip.hidden = true; return; }
    const g = MAPA.geo[i], lt = t - inicio[actual], capas = capasMapa(e, lt);
    const partes = [`<b>${g.n}</b>`, g.m];
    if (capas.reportes && capas.reportes.a > 0.3) {
      const fila = D.mapa.reportes.c.find(([ps]) => ps.includes(i));
      const d = Math.floor(clamp(capas.reportes.dia, 0, D.mapa.reportes.dias - 1));
      partes.push(`${miles(fila ? fila[1][d] : 0)} reportes en el mapa al ${D.mapa.dias_txt[d]}`);
    }
    tip.innerHTML = partes.join("<br>");
    tip.style.left = clamp(sx + 12, 8, W - 220) + "px";
    tip.style.top = clamp(sy + 12, 8, H - 90) + "px";
    tip.hidden = false;
  }

  // pause when the page or the player is out of sight, and pick up again when it's back
  document.addEventListener("visibilitychange", () => {
    if (document.hidden && jugando) { pausar(); autoPausa = true; }
    else if (!document.hidden && autoPausa && enVista && !hojaAbierta) jugar();
  });
  new IntersectionObserver(([en]) => {
    enVista = en.intersectionRatio >= 0.35;
    if (!enVista && jugando) { pausar(); autoPausa = true; }
    else if (enVista && autoPausa && !document.hidden && !hojaAbierta) jugar();
  }, { threshold: [0, 0.35, 0.6] }).observe(esc);

  addEventListener("resize", medir);
  // the menu bar can change height after load (fonts, a wrapped row): the gradient behind it follows
  if (cabecera && window.ResizeObserver) new ResizeObserver(() => { if (D) medir(); }).observe(cabecera);
  addEventListener("load", medir);
  document.addEventListener("fullscreenchange", medir);
  document.addEventListener("webkitfullscreenchange", medir);

  // the transcript's «ver» buttons
  document.addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-ir]");
    if (!b || !D) return;
    ev.preventDefault();
    const i = E.findIndex((e) => e.id === b.dataset.ir);
    if (i < 0) return;
    ir(inicio[i]);
    cerrarHoja(false);
    jugar();
  });

  // ---------- grain ----------
  // one dot per screen pixel, as fine on a 4K or phone screen as on a plain one (Ricardo, 8 Dec 2026: «a finer grain»);
  // the tile is resized when the window moves to a screen of another pixel ratio
  (function () {
    const N = 256, el = $(".rec-grano", marco), c = document.createElement("canvas");
    c.width = c.height = N;
    const x = c.getContext("2d"), im = x.createImageData(N, N);
    for (let i = 0; i < im.data.length; i += 4) { const v = Math.random() * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
    x.putImageData(im, 0, 0);
    el.style.backgroundImage = `url(${c.toDataURL()})`;
    let r0 = 0;
    const medida = () => {
      const r = window.devicePixelRatio || 1;
      if (r !== r0) { r0 = r; el.style.backgroundSize = `${(N / r).toFixed(3)}px`; }
    };
    medida();
    window.addEventListener("resize", medida);
  })();

  // ---------- start ----------
  fetch("/inicio.json").then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((d) => {
    D = d;
    E = d.escenas;
    let acc = 0;
    for (const e of E) { inicio.push(acc); acc += e.dur; construir(e); }
    total = acc;
    barra.setAttribute("aria-valuemax", Math.round(total));
    for (const c of d.capitulos) {
      const i = E.findIndex((e) => e.cap === c.id);
      if (i < 0) continue;
      const b = document.createElement("button");
      b.type = "button";
      b.dataset.cap = c.id;
      b.textContent = c.t;
      b.addEventListener("click", () => { ir(inicio[i]); jugar(); });
      capsEl.append(b);
      const m = document.createElement("span");
      m.className = "rec-marca-cap";
      m.style.left = ((100 * inicio[i]) / total).toFixed(3) + "%";
      $(".rec-marcas", marco).append(m);
    }
    medir();
    const q = new URLSearchParams(location.search).get("t") || (location.hash.match(/^#t=(\d+)/) || [])[1];
    const h = location.hash.slice(1), k = E.findIndex((e) => e.id === h);
    if (q) t = clamp(Number(q) || 0, 0, total - 0.001);
    else if (k >= 0) t = inicio[k];
    marco.classList.add("listo");
    if (QUIETO) { grande.hidden = false; ensucia(); }
    else if (hojaAbierta) { pausoHoja = true; ensucia(); }
    else jugar();
  }).catch((err) => {
    console.error(err);
    raiz.classList.remove("pantalla");
    $(".rec-cargando", marco).textContent = "No se pudo cargar el recorrido. Abajo está todo como texto.";
  });
})();
