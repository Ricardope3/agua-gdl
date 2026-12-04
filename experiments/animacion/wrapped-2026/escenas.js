/* Guadalajara Wrapped 2026: the scenes. build.py puts this file after the template's head (styles, helpers, traced backgrounds) and the
   template's measured tables (MARK_*, SCAN*, FLY_*, COLLAGE, CR_*); nothing here is measured again. Texts and figures come from DATA (build.py).
   Scenes change by fading in place: the old one goes out in 0.10 s, the new one's pieces come in with enter() (vetos.md, 2 Dec 2026: no slide push). */
const S = {}, ORDER = [];
function scene(name, draw) { const s = S[name] = { el: el(scenesEl, "scene") }; ORDER.push([name, draw]); return s; }
const D = DATA;

/* Backgrounds: the template's own, with the ramp or the clock handed in. */
const RAMP_A = ARC_K.map((k, i) => [k, ARC_A[i]]), RAMP_B = ARC_K.map((k, i) => [k, ARC_B[i]]);
/* bgArcs with one ramp for the whole scene; k slows the trace so its 5 s cover a longer scene. */
function bgArcsR(ramp, t, k = 1) { const rec = t * k + 4.085, peak = 685 + 12.5 * (rec - 3.5);
  let k0 = 0; while (k0 < ARC_TT.length - 2 && rec >= ARC_TT[k0 + 1]) k0++; const k1 = k0 + 1, kf = clamp((rec - ARC_TT[k0]) / (ARC_TT[k1] - ARC_TT[k0]));
  drawRGB(270, 480, (u, v) => { const X = u * 402, Y = v * 874; let h = 0;
    if (Y > 560) { const rho = Math.hypot(X - 420, Y - 1458), p = (peak - rho) / 65, rip = pw2(ARC_P, p - Math.floor(p));
      h = lerp(.83, rip, smooth(630, 665, rho)) * smooth(748, 700, rho); }
    else if (Y < 250) { const gx = clamp(X / 4, 0, ARC_GW - 1.001), gy = clamp(Y / 4, 0, ARC_GH - 1.001), xi = Math.floor(gx), yi = Math.floor(gy), xf = gx - xi, yf = gy - yi, o = yi * ARC_GW + xi;
      const at = T => lerp(lerp(T[o], T[o + 1], xf), lerp(T[o + ARC_GW], T[o + ARC_GW + 1], xf), yf);
      h = lerp(at(ARC_T[k0]), at(ARC_T[k1]), kf) / 255; }
    return rampRGB(ramp, h); });
}
/* bgCrateH with another ramp (it is one height per pixel). */
function bgCrateR(ramp, t) { const f = clamp(t * CRH_FPS, 0, CRH_N - 1.001), i = Math.floor(f), g = f - i, n = CRH_BUF.length, W = CRH_GW;
  for (let j = 0; j < n; j++) CRH_BUF[j] = CRH_M[j] / 255;
  CRH_C.forEach((c, k) => { const a = lerp(c[i], c[i + 1], g) * CRH_K[k], o = k * n; for (let j = 0; j < n; j++) CRH_BUF[j] += a * CRH_V[o + j]; });
  const row = (b, a, fx) => { const o = clamp(b, 0, CRH_GH - 1) * W; return cub(CRH_BUF[o + Math.max(a - 1, 0)], CRH_BUF[o + a], CRH_BUF[o + Math.min(a + 1, W - 1)], CRH_BUF[o + Math.min(a + 2, W - 1)], fx); };
  drawRGB(405, 720, (u, v) => { const x = clamp((u * 402 - 1) / 3, 0, W - 1.001), y = clamp((((v * 1920 - 960) / 2349 + .5) * 874 - 104) / 3, 0, CRH_GH - 1.001);
    const a = Math.floor(x), b = Math.floor(y), fx = x - a, fy = y - b;
    return rampRGB(ramp, clamp(cub(row(b - 1, a, fx), row(b, a, fx), row(b + 1, a, fx), row(b + 2, a, fx), fy) * (1 - clamp((y - (CRH_GH - 13)) / 10)))); });
}

/* Rolling number: the template's odometer with thousands commas, or one decimal (dec = 1: 23 reads 2.3). */
function roll(node, target, e, dec = 0) { const n = String(target).length; let h = "";
  for (let i = n - 1; i >= 0; i--) { const pos = target / Math.pow(10, i) * e, a = Math.floor(pos), p10 = Math.pow(10, i), f = i === 0 ? pos - a : clamp(target * e % p10 - (p10 - 1));
    const show = i <= dec || pos >= 1;
    h += `<span class="digit" style="opacity:${show ? 1 : 0}"><span style="transform:translateY(${-f * 100}%)">${a % 10}</span><span style="transform:translateY(${-f * 100}%)">${(a + 1) % 10}</span></span>`;
    if (dec && i === dec) h += "."; else if (!dec && i && i % 3 === 0) h += `<span style="opacity:${show ? 1 : 0}">,</span>`; }
  node.innerHTML = h; }

/* A slide made of blocks. Block: [class, html, top px, enters at s, extra style, leaves at s]. A <span class="num" data-n data-dec> rolls for 0.8 s
   from 0.2 s after its block comes in (skill: label, then the number 0.2 s later). */
function blocks(name, pal, bg, list) { const s = scene(name, t => { bg(t);
    s.bl.forEach(b => { enter(b.d, t, b.at); if (b.out != null) b.d.style.opacity *= 1 - prog(t, b.out - .1, .1);
      b.nums.forEach(n => roll(n, +n.dataset.n, outC(prog(t, b.at + .2, .8)), +n.dataset.dec || 0)); });
    return pal; });
  s.bl = list.map(([cls, html, top, at, st, out]) => { const d = el(s.el, "abs " + cls, html, `top:${top}px;${st || ""}`); return { d, at, out, nums: [...d.querySelectorAll(".num")] }; });
  return s; }
const wb = (txt, size, w = 740) => `<span class="wb" style="font-size:${size}px;width:${w}px">${txt}</span>`;
const plates = list => `<div class="plates">${list.map(p => p.img ? `<span class="plate"><img src="${p.img}" style="height:${p.h || 56}px"></span>` : `<span class="plate">${p.txt}</span>`).join("")}</div>`;
const waves = off => t => bgRipple(PAL.lavender, t + off);   // the intro's waves after the mark has left: apart, still creeping and beating

// b1. Mark intro (template scene 1), then the title and the two photos as tiles (in like the collage's tiles).
{ const I = D.b1, s = scene("b1", t => { const pal = PAL.lavender;
    bgRipple(pal, t);
    const halo = .7 * smooth(.5, .62, t) * smooth(.92, .78, t), sh = smooth(.85, 1.0, t), sb = pw2(MARK_S, t), sy = pw2(MARK_S, t - .025);
    s.badge.style.backgroundImage = markGrad(MARK_B, t, "135deg", 21.7, 7.07); s.year.style.backgroundImage = markGrad(MARK_Y, t, "to bottom right", 10, 10);
    s.badge.style.transform = `scale(${sb.toFixed(4)})`;
    s.year.style.transform = `translate(506px,283px) scale(${sy.toFixed(4)}) translate(-506px,-283px) translate(0,162.5px) skewX(-12deg) scaleX(${s.yk.toFixed(4)}) translate(0,-162.5px)`;
    s.badge.style.opacity = sb <= 0 ? 0 : 1 - prog(t, 2.75, .25); s.year.style.opacity = sy <= 0 ? 0 : 1 - prog(t, 2.85, .19); s.mark.style.opacity = pw2(MARK_O, t);
    s.mark.style.filter = `blur(${pw2(MARK_BLUR, t).toFixed(2)}px) drop-shadow(0 0 22px rgba(190,225,235,${halo.toFixed(3)})) drop-shadow(0 0 2px rgba(58,40,160,${sh.toFixed(3)})) drop-shadow(10px 12px 14px rgba(76,55,203,${(.8 * sh).toFixed(3)}))`;
    s.mark.style.transform = `scale(${(.935 + .072 * (t - 1)).toFixed(4)})`;
    s.mark.style.visibility = t > 3.05 ? "hidden" : "visible";
    // The Agua GDL drop takes the badge's place: it falls stretched, squashes on landing and springs back.
    { const L = .55, f = inQ(prog(t, L - .37, .37)), u = Math.max(0, t - L), spring = Math.exp(-u * 7) * Math.cos(u * 21);
      const sy = t < L ? lerp(1, 1.3, f) : 1 - .38 * spring, sx = t < L ? lerp(1, .82, f) : 1 + .30 * spring;
      const hop = t < L ? 0 : -70 * Math.exp(-u * 5) * Math.abs(Math.sin(u * 9.5));
      s.drop.style.transform = `translateY(${((f - 1) * 1250 + hop).toFixed(1)}px) rotate(${((1 - f) * -14 + 5 * spring * (t < L ? 0 : 1)).toFixed(2)}deg) scale(${sx.toFixed(4)},${sy.toFixed(4)})`;
      s.drop.style.opacity = prog(t, L - .37, .06) * (1 - prog(t, 2.75, .25)); s.drop.style.visibility = t > 3.05 ? "hidden" : "visible";
      s.drop.style.filter = `drop-shadow(0 0 26px rgba(190,225,235,${(.55 * prog(t, L, .15) * (1 - prog(t, L + .25, .5)) + .15).toFixed(3)})) drop-shadow(10px 12px 14px rgba(76,55,203,.55))`; }
    s.ph.forEach((k, i) => { const p = outC(prog(t, 3.13 + i * .05, .2)); k.d.style.opacity = p; k.d.style.transform = `rotate(${k.rot}deg) scale(${lerp(.9, 1, p)})`; });
    enter(s.head, t, 3.03, .5, 100); enter(s.over, t, 3.03, .5, 100);
    enter(s.sub, t, 3.93, .27, 0);
    return pal; });
  s.mark = el(s.el, "", null, "position:absolute;inset:0;transform-origin:560px 922px");
  s.badge = el(s.mark, "", null, "position:absolute;left:47px;top:747px;width:350px;height:350px;border-radius:50%;transform-origin:86% 97.5%;display:none");
  s.drop = el(s.el, "", `<img src="${I.logo}" style="width:100%;height:100%;display:block">`, "position:absolute;left:92px;top:733px;width:262px;height:380px;transform-origin:50% 100%");
  const c = document.createElement("canvas").getContext("2d"); c.font = '900 condensed 400px "Helvetica Neue"'; const m = c.measureText(I.mark);
  const q = 325 / (m.actualBoundingBoxAscent + m.actualBoundingBoxDescent), inkW = (m.actualBoundingBoxLeft + m.actualBoundingBoxRight) * q, k = (684 - 69) / inkW;
  s.yk = k; s.year = el(s.mark, "", I.mark, `position:absolute;left:422.5px;top:759.5px;width:${inkW.toFixed(1)}px;height:325px;white-space:nowrap;font-family:"Helvetica Neue";font-weight:900;font-stretch:condensed;font-size:${(400 * q).toFixed(1)}px;line-height:${((2 * m.actualBoundingBoxAscent - m.fontBoundingBoxAscent + m.fontBoundingBoxDescent) * q).toFixed(1)}px;text-indent:${(m.actualBoundingBoxLeft * q).toFixed(1)}px;-webkit-background-clip:text;background-clip:text;color:transparent;transform-origin:0 0`);
  s.ph = I.fotos.map((f, i) => ({ rot: i ? 3 : -4, d: el(s.el, "tile", null, `left:${i ? 590 : 150}px;top:${i ? 400 : 330}px;width:${i ? 330 : 400}px;height:${i ? 440 : 533}px;background-image:url(${f});box-shadow:0 10px 30px #0008`) }));
  s.over = el(s.el, "abs small", `<b>${I.over}</b>`, "top:930px;letter-spacing:.08em");
  s.head = el(s.el, "abs", wb(I.head, 84, 700), "top:985px;line-height:1.08");
  s.sub = el(s.el, "abs body", I.sub, "top:1200px"); }

// b7b. Rolling number with the director's portrait in a circle.
blocks("b7b", PAL.lavender, waves(5), [
  ["", `<div class="face-c" style="width:250px;height:250px;background-image:url(${D.b7b.foto})"></div>`, 350, .1],
  ["", wb(D.b7b.lead, 46), 660, .3],
  ["", `<span class="giant"><span class="num" data-n="${D.b7b.n}" data-dec="1"></span></span>`, 790, .63],
  ["big", `<span class="wide">${D.b7b.unit}</span>`, 1040, .83],
  ["body", D.b7b.after, 1180, 1.7],
  ["note", D.b7b.note, 1420, 2.1]]);

// b12b. Ruled list, a face in a circle on each row (template scene 3's rows and rhythm; every row carries its line, so none is «open»).
function ruled(name, pal, bg, L, rowHtml, h, y0 = 490) { const s = scene(name, t => { bg(t); enter(s.head, t, .26, .27); let y = y0;
    s.rows.forEach((r, i) => { r.style.top = y + "px"; r.style.height = h + "px"; y += h; enter(r, t, .40 + i * .10, .27, 24); });
    s.end.style.top = y + "px"; s.end.style.opacity = prog(t, .9, .2); if (s.tail) enter(s.tail, t, 1.2); return pal; });
  s.head = el(s.el, "abs", wb(L.head, L.size || 64, 760), `top:${y0 - 125 - (L.lines || 1) * 70 + 70}px;line-height:1.1`);
  s.rows = L.rows.map((r, i) => el(s.el, "row", rowHtml(r, i)));
  s.end = el(s.el, "", null, "position:absolute;left:43px;width:993px;border-top:2px solid var(--ink)");
  if (L.tail) s.tail = el(s.el, "abs note", L.tail, `top:${y0 + h * L.rows.length + 22}px`); return s; }
ruled("b12b", PAL.coral, t => bgArcsR(RAMP_B, t, 5 / 6.5), D.b12b,
  r => `<span class="face-c" style="width:150px;height:150px;flex:none;margin-right:34px;background-image:url(${r.foto})"></span><span class="nm"><span class="wide" style="font-size:50px">${r.name}</span><small style="margin-top:12px;font-size:30px;line-height:1.25">${r.line}</small></span>`, 222, 520);

// b3b. New scene: statement with its chart, then where it comes from. The two swap in place (as the template's years do: out 0.10 s, in after 0.13 s).
{ const C = D.b3b, A = .8, B = 4.8, s = blocks("b3b", PAL.coral, t => bgPetals(PAL.coral, t, 1, 60), [
    ["", wb(C.head, 52, 760), 470, .3, "line-height:1.16", B],
    ["", C.svg, 810, A, "", B],
    ["", `<div class="face-c" style="width:300px;height:300px;background-image:url(${C.foto})"></div>`, 560, B + .13],
    ["small", `<b>${C.cap}</b>`, 895, B + .2, "font-size:34px"],
    ["", wb(C.line, 46, 740), 1000, B + .33, "line-height:1.16"],
    ["note", C.note, 1200, B + 1.0]]);
  const draw = ORDER[ORDER.length - 1][1]; ORDER[ORDER.length - 1][1] = t => { const pal = draw(t), p = ioC(prog(t, A + .3, 1.0));
    s.el.querySelector("#clipr").setAttribute("width", (p * 900).toFixed(1)); s.el.querySelectorAll(".pk").forEach(n => n.style.opacity = prog(t, A + 1.3, .2)); return pal; }; }

// b4. Cards (template scene 6): the deck rises, each card is swiped away after it has been read. Black faces, near-white type, the ramp tab names the outlet.
{ const C = D.b4, SW = [2.6, 5.0], s = scene("b4", t => { bgCards();
    enter(s.head, t, .2);
    const rise = outC(prog(t, .1, .45)); s.deck.style.opacity = prog(t, .1, .15); s.deck.style.transform = `translateY(${(1 - rise) * 95}px) scale(${lerp(.8, 1, rise)})`;
    s.edges.forEach((e, i) => e.style.opacity = 1 - prog(t, SW[i], .15));
    s.cards.forEach((c, k) => { const sw = k < SW.length ? inQ(prog(t, SW[k], .25)) : 0; c.style.opacity = sw < 1 ? 1 : 0; c.style.transform = `translate(${-sw * 1150}px,0) rotate(${-sw * 10}deg)`; });
    return PAL.lavender; });
  s.head = el(s.el, "abs h1", `<span class="wide">${C.head}</span>`, "top:210px");
  s.deck = el(s.el, "", null, ""); s.deck.id = "deck";
  s.edges = ["#a9d6c9", "#5b48d0"].map((c, i) => el(s.deck, "edge", null, `background:${c};transform:translate(${(2 - i) * 25}px,${(2 - i) * 25}px)`));
  s.cards = C.list.map((c, i) => { const d = el(s.deck, "card", `<div class="face"><div class="tab"><b style="font-size:44px">${c.tab}</b></div>
    <div class="nm" style="top:${300 + Math.round((260 - c.size) * .8)}px;font-size:${c.size}px;white-space:nowrap">${c.n}</div><div class="cl">${c.line}</div></div>`); d.style.zIndex = 10 - i; return d; }); }

// b5a. Statement (lime, over the collage slide's whirl, as the reference's lime statement).
blocks("b5a", PAL.lime, t => bgWhirl(PAL.lime, t), [["", wb(D.b5a.head, 60, 740), 760, .2, "line-height:1.14"], ["note", D.b5a.note, 1130, .9]]);

// b5b. Rolling number.
blocks("b5b", PAL.lime, t => bgArcsR(RAMP_A, t), [
  ["", wb(D.b5b.lead, 46), 610, .3],
  ["", `<span class="giant"><span class="num" data-n="${D.b5b.n}"></span></span>`, 700, .63],
  ["big", `<span class="wide" style="font-size:58px">${D.b5b.unit}</span>`, 955, .83],
  ["body", D.b5b.after, 1090, 1.7],
  ["note", D.b5b.note, 1260, 2.1]]);

// b5c. Collage (template scene 4): ten photos in the mosaic's first ten places.
{ const C = D.b5c, s = scene("b5c", t => { bgWhirl(PAL.lime, t);
    enter(s.head, t, .21, .15, 0); enter(s.sub, t, .4);
    s.tiles.forEach((k, i) => { const p = outC(prog(t, .31 + i * .05, .20)); k.d.style.opacity = p; k.d.style.transform = `rotate(${k.rot}deg) scale(${lerp(.9, 1, p)})`; });
    enter(s.line, t, 1.31); enter(s.note, t, 1.8); return PAL.lime; });
  s.head = el(s.el, "abs h1", `<span class="wide">${C.head}</span>`, "top:105px"); s.sub = el(s.el, "abs body", C.sub, "top:205px;white-space:nowrap;padding:0");
  s.tiles = C.fotos.map((src, i) => { const [x, y, w, rot] = COLLAGE[i];
    return { rot, d: el(s.el, "tile", null, `left:${x * 1080}px;top:${330 + y * 1080}px;width:${w * 1080}px;height:${w * 1080}px;z-index:${20 - i};box-shadow:0 10px 30px #0008;background-image:url(${src})`) }; });
  s.line = el(s.el, "abs", wb(C.line, 48, 740), "top:1270px;line-height:1.16"); s.note = el(s.el, "abs note", C.note, "top:1530px"); }

// b7. Rolling number + logo plates.
blocks("b7", PAL.lavender, waves(4), [
  ["", plates(D.b7.plates), 420, .1],
  ["", wb(D.b7.lead, 50), 600, .3],
  ["", `<span class="giant" style="font-size:210px"><span class="num" data-n="${D.b7.n}"></span></span>`, 690, .63],
  ["body", D.b7.after, 990, 1.7, "font-size:36px"],
  ["note", D.b7.note, 1330, 2.1]]);

// b8. Grid scan, then the fly-through into the chosen tile (template scene 2).
{ const G = D.b8, COLS = 5, ROWS = 8, s = scene("b8", t => { const pal = PAL.coral, Z0 = 61 / FPS - 1e-6, CUT = 83 / FPS - 1e-6;
    const pk = s.tiles[s.pick], px = 180 + pk.i * 180, py = 330 + pk.j * 180, ME = 1.38, DIM = .36;
    if (t < CUT) { bgGridGlow();
      const [fc, fr] = scanAt(t), on = prog(t, .37, .16), fi = (t - Z0) * FPS, zoom = t >= Z0, w = zoom ? table(FLY_W, fi) : FLY_W[0], e = (w - FLY_W[0]) / (1 - FLY_W[0]);
      const sc = w * 1080 / (120 * ME), cy = lerp(1050, 895, e);
      s.field.style.transform = `translate(${540 - px * sc}px,${cy - py * sc}px) scale(${sc})`; s.field.style.opacity = 1;
      const gone = prog(t, 1.933, .3), lock = prog(t, 1.9, .133);
      for (const k of s.tiles) { const me = k === pk, wd = lerp(4, scanW(Math.hypot(k.i - fc, k.j - fr)), on), lit = clamp((wd - 4) / 8);
        let sz = wd / (120 / 10.8), o = lerp(.15, 1, lit);
        if (me) { sz = lerp(sz, ME, lock); o = zoom ? table(FLY_O, fi) : lerp(o, 1, lock); } else { sz = lerp(sz, DIM, gone); o = lerp(o, .15, gone) * (1 - e); }
        k.d.style.opacity = o; k.d.style.transform = `scale(${sz})`; k.d.style.zIndex = me ? 99 : Math.round(lit * 50); }
      for (const n of [s.cover, s.label, s.title, s.by, s.statL, s.stat, s.note]) n.style.opacity = 0;
      s.plate.style.top = "70px"; enter(s.plate, t, .1); enter(s.q, t, .1); for (const n of [s.plate, s.q]) n.style.opacity *= 1 - prog(t, 1.933, .1);
    } else { bgReveal(t - CUT); s.field.style.opacity = 0; s.q.style.opacity = 0;
      s.cover.style.opacity = prog(t, CUT + .03, .13);
      s.plate.style.top = "190px"; enter(s.plate, t, CUT + .06); enter(s.label, t, CUT + .06); enter(s.title, t, CUT + .10); enter(s.by, t, CUT + .17);
      enter(s.statL, t, CUT + .63); s.stat.style.opacity = prog(t, CUT + .83, .1); roll(s.stat, G.n, outC(prog(t, CUT + .83, .8)));
      enter(s.note, t, CUT + 1.9); }
    return pal; });
  s.tiles = []; s.field = el(s.el, "", null, "position:absolute;inset:0;transform-origin:0 0"); s.pick = 22;
  for (let j = 0; j < ROWS; j++) for (let i = 0; i < COLS; i++) { const k = j * COLS + i, src = k === s.pick ? G.foto : G.tiles[(k * 3 + j) % G.tiles.length];
    s.tiles.push({ d: el(s.field, "tile", null, `width:120px;height:120px;left:${180 + i * 180 - 60}px;top:${330 + j * 180 - 60}px;background-image:url(${src})`), i, j }); }
  s.cover = el(s.el, "tile", null, `left:200px;top:330px;width:680px;height:680px;background-image:url(${G.foto})`);
  s.plate = el(s.el, "abs", plates(G.plates), "top:190px");
  s.q = el(s.el, "abs body", G.q, "top:150px");
  s.label = el(s.el, "abs small", `<b>${G.label}</b>`, "top:1075px;font-size:36px");
  s.title = el(s.el, "abs big", `<span class="wide">${G.title}</span>`, "top:1130px");
  s.by = el(s.el, "abs small", `<b>${G.by}</b>`, "top:1255px");
  s.statL = el(s.el, "abs small", G.statLabel, "top:1370px");
  s.stat = el(s.el, "abs", "", "top:1420px;font-size:76px;font-weight:800");
  s.note = el(s.el, "abs note", G.note, "top:1560px"); }

// b8b. Rolling number + logo plates.
blocks("b8b", PAL.lavender, waves(4), [
  ["", plates(D.b8b.plates), 330, .1],
  ["body", D.b8b.lead, 560, .3],
  ["", wb(D.b8b.name, 76, 700), 690, .5, "line-height:1.08"],
  ["", `<span class="giant" style="font-size:210px"><span class="num" data-n="${D.b8b.n}"></span></span>`, 880, .63],
  ["small", `<b>${D.b8b.by}</b>`, 1130, 1.5, "font-size:40px"],
  ["note", D.b8b.note, 1290, 2.1]]);

// b9. Ruled list, top five with their counts; the first row open (near-white, with its small line), as the template's.
ruled("b9", PAL.coral, t => bgArcsR(RAMP_B, t), D.b9,
  (r, i) => `<span class="n">${i + 1}</span><span class="nm"><span class="wide" style="font-size:44px">${r.name}</span>${i ? "" : `<small>${r.m}</small>`}</span><span class="ct">${r.n}</span>`, 0);
{ const s = S.b9, draw = ORDER[ORDER.length - 1][1]; ORDER[ORDER.length - 1][1] = t => { const pal = draw(t); let y = 490;
    s.rows.forEach((r, i) => { const h = i ? 196 : 290; r.style.top = y + "px"; r.style.height = h + "px"; y += h; if (!i) { r.style.color = "#f2f2f2"; r.querySelector("small").style.opacity = prog(t, .6, .2); } });
    s.end.style.top = y + "px"; s.tail.style.top = y + 40 + "px"; s.tail.style.fontSize = "36px"; s.tail.style.opacity = prog(t, 1.2, .2); return pal; }; }

// b10. Crate (template scene 5): the pile rises; each change slides the front cover away and shows the next number.
{ const C = D.b10, CH = [1.9, 4.3, 6.7], N = C.items.length + 7, s = scene("b10", t => { bgCrateR(RAMP_B, t * 6.6 / C.dur);
    s.covers.forEach((c, j) => { const done = CH.reduce((a, x, i) => a + (i < j ? outC(prog(t, x + .07, .2)) : 0), 0), pos = Math.max(0, j - done);
      const up = crRise(t - table(CR_LAG, j)), k = j < CH.length ? clamp((t - CH[j]) * 30, 0, 8) : 0;
      c.style.zIndex = 20 - j; c.style.opacity = table(CR_SWO, k);
      c.style.transform = `translate(${(table(CR_PX, pos) + table(CR_SWX, k) * 10.8).toFixed(1)}px,${(table(CR_PY, pos) + up).toFixed(1)}px) rotate(${(table(CR_PR, pos) + (j % 2 ? 2.5 : -2.5) * clamp(up / 900) - 5 * clamp(k / 2)).toFixed(2)}deg)`; });
    const gone = 1 - prog(t, CH[0] + .333, .1);
    s.head.style.opacity = prog(t, .80, .3) * gone; s.head.style.transform = `translateY(${((1 - outC(prog(t, .80, .6))) * 75).toFixed(1)}px)`;
    s.txt.forEach((g, i) => { g.style.opacity = prog(t, CH[i] + .70, .23) * (i + 1 < CH.length ? 1 - prog(t, CH[i + 1] + .333, .1) : 1); });
    return PAL.coral; });
  s.box = el(s.el, "", null, ""); s.box.id = "crate"; s.covers = [];
  const dark = "background:radial-gradient(ellipse 50% 47% at 50% 51%,#120e0e 0 40%,#c0503c 49%,#66242a 58%,#301919 66%,#96402f 77%,#301a1a 87%,#782e24 96%,#181212)";
  const num = (x, z) => `<div class="abs" style="width:702px;top:${351 - z * .5}px;font:italic 900 ${z}px/1 'Helvetica Neue';font-stretch:condensed;color:#f6a79f">${x}</div>`;
  for (let j = N - 1; j >= 0; j--) s.covers[j] = j === 0 ? el(s.box, "tile", num(C.mark, 132), dark) : j <= C.items.length ? el(s.box, "tile", num(C.items[j - 1].n, 230), dark) : el(s.box, "tile", null, `background-image:url(${C.tiles[(j - 1) % C.tiles.length]})`);
  s.head = el(s.el, "abs", wb(C.head, 64, 740), "top:1270px;line-height:1.1");
  s.txt = C.items.map(it => el(s.el, "", `<div class="abs small" style="top:1180px;font-size:38px"><span class="wide">${it.label}</span></div><div class="abs h1" style="top:1250px"><span class="wide">${it.name}</span></div>
    <div class="abs small" style="top:1350px;font-size:36px"><b>${it.by}</b></div><div class="abs body" style="top:1450px">${it.line}</div>`, "position:absolute;inset:0")); }

// b11. Statement.
blocks("b11", PAL.lavender, waves(4), [["", wb(D.b11.head, 72, 700), 840, .2, "line-height:1.12"]]);

// b12. Rolling number.
blocks("b12", PAL.coral, t => bgRings(PAL.coral, t), [
  ["", wb(D.b12.lead, 50), 640, .3, "line-height:1.14"],
  ["", wb(D.b12.word, 96, 760), 790, .63],
  ["", `<span class="giant" style="font-size:88px"><span class="num" data-n="${D.b12.n}"></span> ${D.b12.of}</span>`, 950, .83],
  ["note", D.b12.note, 1100, 2.1]]);

// b13. Ruled list: the year in five lines.
ruled("b13", PAL.lavender, t => bgArcsR(WAVE_RAMP, t), D.b13, (r, i) => `<span class="n">${i + 1}</span><span class="nm"><span class="wide" style="font-size:35px">${r}</span></span>`, 212);

// b14. Closing statement and the button.
blocks("b14", PAL.lime, t => bgArcsR(RAMP_A, t), [
  ["", wb(D.b14.a, 68, 740), 660, .2],
  ["", wb(D.b14.b, 110, 740), 780, .7],
  ["body", D.b14.body, 990, 1.3],
  ["", `<span class="btn">${D.b14.btn}</span>`, 1210, 1.7]]);

// b15. Sources: monospace, nothing moves.
{ const s = scene("b15", t => { bgCards(); return PAL.lime; });
  el(s.el, "abs h1", `<span class="wide">${D.b15.head}</span>`, "top:250px"); el(s.el, "mono", D.b15.rows.join("<br>"), ""); }

/* Timeline: each scene's seconds come from DATA.dur. */
const T = {}; let DUR = 0; ORDER.forEach(([n]) => { T[n] = [DUR, DUR + D.dur[n]]; DUR = +(DUR + D.dur[n]).toFixed(3); });
const tag = document.getElementById("tag"); tag.textContent = D.tag;
window.DUR = DUR; window.T = T;
window.renderAt = function (t) {
  t = clamp(t, 0, DUR - 1 / FPS);
  const cur = ORDER.findIndex(([n]) => t >= T[n][0] - 1e-6 && t < T[n][1] - 1e-6), [name, draw] = ORDER[cur], [t0, t1] = T[name], lt = t - t0;
  ORDER.forEach(([n], i) => { S[n].el.style.display = i === cur ? "" : "none"; });
  lb.style.display = "none"; bx = bxA; const pal = draw(lt), s = S[name];
  s.el.style.setProperty("--ink", pal.ink); stage.style.setProperty("--ink", pal.ink);
  const last = cur === ORDER.length - 1, o = last ? 1 : 1 - prog(t, t1 - .10, .10);   // M: scenes leave in 0.10 s without moving
  s.el.style.opacity = o; tag.style.opacity = name === "b1" || last ? 0 : .8 * Math.min(o, prog(lt, 0, .2));
};
const q = new URLSearchParams(location.search);
if (q.has("play")) { const s0 = performance.now(); (function loop(n) { renderAt(((n - s0) / 1000) % DUR); requestAnimationFrame(loop); })(s0); }
else renderAt((+q.get("f") || 0) / FPS);
