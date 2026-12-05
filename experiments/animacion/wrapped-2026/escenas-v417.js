/* Guadalajara Wrapped 2026, guion v4.17: the scenes. build.py puts this file after the template's head (styles, helpers, traced backgrounds and the
   measured tables MARK_*, SCAN*, FLY_*, COLLAGE, CR_*, FLIP_A); nothing here is measured again. Every word on screen comes from DATA (build.py checks it
   against the guion page). Scenes change by fading in place: the old one out in 0.10 s, the new one's pieces in with enter() (vetos.md, 2 Dec 2026). */
const S = {}, ORDER = [];
function scene(name, draw, opt) { const s = S[name] = { el: el(scenesEl, "scene"), opt: opt || {} }; ORDER.push([name, draw]); return s; }
const D = DATA;

/* ---------- backgrounds: the template's, kept to the top and the bottom ---------- */
const RAMP_A = ARC_K.map((k, i) => [k, ARC_A[i]]), RAMP_B = ARC_K.map((k, i) => [k, ARC_B[i]]);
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
/* post: what a traced background needs to sit under another accent or a dense slide. p swaps colour channels ("bgr": a coral trace reads lavender and a
   lavender one coral; "grb": coral reads lime). top and bot (stage px) keep the picture above top and below bot and fade it to the ground between,
   over 140 px each side: the 16:9 film's MASCARA, in portrait. k dims what is left. pie is how much of the picture stays behind the footer (from 1650 px
   down): the reference's footer always sits on dark ground (share video, clip 02), and ours was lost on the bottom lobes of nine slides (5 Dec 2026). */
function post({ p, top, bot, k = 1, pie = .22 } = {}) { const c = bx.canvas, W = c.width, H = c.height, im = bx.getImageData(0, 0, W, H), d = im.data, ix = p ? [..."rgb"].map(ch => p.indexOf(ch)) : [0, 1, 2];
  for (let y = 0; y < H; y++) { const Y = (y + .5) / H * 1960 - 20, m = (top == null ? 1 : Math.max(smooth(top, top - 140, Y), smooth(bot, bot + 140, Y))) * k * lerp(1, pie, smooth(1690, 1785, Y));
    for (let x = 0; x < W; x++) { const i = (y * W + x) * 4, r = d[i + ix[0]], g = d[i + ix[1]], b = d[i + ix[2]];
      d[i] = lerp(BG[0], r, m); d[i + 1] = lerp(BG[1], g, m); d[i + 2] = lerp(BG[2], b, m); } }
  bx.putImageData(im, 0, 0); }
const waves = off => t => bgRipple(PAL.lavender, t + off);   // the intro's waves after the mark has left: apart, still creeping and beating

/* Time tunnel (guion v4.7, TUNEL): the accent as fog in the corners and thin needles flying out from behind the circle.
   Each one: [angle in degrees (0 = right, 90 = down), seconds it lives, width at its widest in stage px, seconds of head start, where it is born (px from the
   circle's centre), 1 = colour fringes / 0 = the accent alone].
   M (referencia.md, the tunnel row of 2 Dec 2026, its px of 402 turned into stage px): the outer end moves at about 169 px/s and the inner end at about 62 px/s,
   so a needle lengthens 107 px/s; 10-12 at once, most at 235-325 degrees, others near 62-69, 114 and 190; big ones 32-67 px wide, thin ones 11-21.
   M (clip 11 at 2.73, 3.40, 4.10 and 5.23 s, 5 Dec 2026): a needle is pointed at both ends and widest near its outer end; it is born at the circle's rim, not at
   its centre (three needles: inner end 327, 392 and 437 px out with lengths of 169, 310 and 229 px, so born 212-304 px out; the circle's radius is 281); about
   half are the accent alone, dim; the rest are red down the middle with blue on one side and green on the other (the overlaps read pink and orange), never white.
   E: how long one lives and how it ends (here: it fades over its last quarter).
   Tried and dropped: the guion page's comets (22-40 % of the width, colours along the length), which read as short fat drops beside clip 11, and on 5 Dec a
   wedge with a round head and the three colours laid over each other, which read as white shooting stars. */
const COMETS = [[238, 9.5, 34, 0, 250, 0], [226, 8.8, 20, 4.0, 290, 1], [252, 8.6, 16, 5.1, 230, 0], [266, 10.4, 26, 2.2, 270, 0], [281, 9.0, 18, 7.3, 240, 1], [293, 8.4, 30, 3.9, 215, 1],
  [305, 10.0, 20, 6.2, 280, 1], [318, 9.2, 36, 1.1, 260, 1], [325, 10.6, 15, 8.0, 300, 0], [66, 9.4, 62, 4.4, 250, 1], [114, 9.8, 22, .6, 280, 0], [190, 9.0, 24, 6.9, 240, 1]];
const C_HEAD = 169, C_TAIL = 62, C_RGB = [["70,100,255", -.6], ["255,50,90", 0], ["70,235,100", .6]];   // blue, red, green, each half as wide as the needle and set .6 of its half-width apart: red alone down the middle, pink and orange where two overlap, never all three (white)
const TUN_CY = 881;   // the circle's centre on the stage
function bgTunnel2(pal, t) { res(540, 960); const W = 540, H = 960, K = W / 1120, ink = hex(pal.ink), cx = 560 * K, cy = (TUN_CY + 20) * K;
  bx.globalAlpha = 1; bx.fillStyle = `rgb(${BG})`; bx.fillRect(0, 0, W, H);
  const fog = (x, y, rx, ry, a, stop) => { bx.save(); bx.translate(x, y); bx.scale(rx, ry); const g = bx.createRadialGradient(0, 0, 0, 0, 0, 1);
    for (let i = 0; i <= 8; i++) g.addColorStop(i / 8 * stop, `rgba(${ink},${(a * Math.pow(1 - i / 8, 2.2)).toFixed(4)})`);   // a long soft tail: with two stops the fog read as discs with an edge
    g.addColorStop(1, `rgba(${ink},0)`); bx.fillStyle = g; bx.fillRect(-1, -1, 2, 2); bx.restore(); };
  fog(-.12 * W, -.04 * H, .8 * W, .36 * H, .8, 1); fog(1.12 * W, -.04 * H, .8 * W, .36 * H, .68, 1); fog(-.2 * W, .62 * H, .5 * W, .5 * H, .46, 1); fog(1.2 * W, .62 * H, .5 * W, .5 * H, .46, 1); fog(W / 2, 1.06 * H, .9 * W, .2 * H, .36, 1);
  const aguja = (x0, x1, hw, dy, col, al) => { const a = lerp(x0, x1, .5), b = lerp(x0, x1, .95), lg = bx.createLinearGradient(x0, 0, x1, 0);
    lg.addColorStop(0, `rgba(${col},0)`); lg.addColorStop(.4, `rgba(${col},${(al * .6).toFixed(3)})`); lg.addColorStop(.8, `rgba(${col},${al})`); lg.addColorStop(1, `rgba(${col},${(al * .75).toFixed(3)})`);
    bx.fillStyle = lg; bx.beginPath(); bx.moveTo(x0, dy); bx.bezierCurveTo(a, dy - hw * .7, b, dy - hw * 1.33, x1, dy); bx.bezierCurveTo(b, dy + hw * 1.33, a, dy + hw * .7, x0, dy); bx.fill(); };
  bx.globalCompositeOperation = "lighter"; bx.filter = "blur(1.2px)";                                   // the colours add where they overlap; the blur is the recording's soft edge
  for (const [g, life, w, o, r0, fr] of COMETS) { const a = (((t + o) % life) + life) % life, rad = g * Math.PI / 180, op = smooth(0, .5, a) * (1 - smooth(.75 * life, life, a)) * (Math.sin(rad) > .2 ? .6 : 1);   // those that cross the sentence are fainter
    const x0 = (r0 + C_TAIL * a) * K, x1 = (r0 + C_HEAD * a) * K, hw = w * K / 2 * lerp(.5, 1, clamp(a / 4));
    bx.save(); bx.translate(cx, cy); bx.rotate(rad); bx.globalAlpha = op;
    if (fr) for (const [col, d] of C_RGB) aguja(x0, x1, hw * .5, d * hw, col, .9); else aguja(x0, x1, hw * 1.15, 0, ink, .5);
    bx.restore(); }
  bx.filter = "none"; bx.globalCompositeOperation = "source-over"; bx.globalAlpha = 1;
  const pie = bx.createLinearGradient(0, 1710 * K, 0, 1805 * K); pie.addColorStop(0, `rgba(${BG},0)`); pie.addColorStop(1, `rgba(${BG},.78)`); bx.fillStyle = pie; bx.fillRect(0, 1710 * K, W, H - 1710 * K); }   // the footer's shade, as post() gives the traced backgrounds

/* A traced background of L seconds on a slide that lasts D: at the recording's speed at first, then slower, never stopped. The template's slides end with
   their traces; ours are longer, and b5c and b8 stood dead still for their last 3.2 and 1.2 s (found by the frame scan on 5 Dec 2026: six stills cannot show it). */
const rinde = (t, D, L) => D <= L ? t : L > D / 2 ? t - (D - L) / (D * D) * t * t : t * L / D;

/* ---------- pieces ---------- */
/* Rolling number: the template's odometer, with thousands commas. */
function roll(node, target, e) { const n = String(target).length; let h = "";
  for (let i = n - 1; i >= 0; i--) { const pos = target / Math.pow(10, i) * e, a = Math.floor(pos), p10 = Math.pow(10, i), f = i === 0 ? pos - a : clamp(target * e % p10 - (p10 - 1));
    const show = i === 0 || pos >= 1;
    h += `<span class="digit" style="opacity:${show ? 1 : 0}"><span style="transform:translateY(${-f * 100}%)">${a % 10}</span><span style="transform:translateY(${-f * 100}%)">${(a + 1) % 10}</span></span>`;
    if (i && i % 3 === 0) h += `<span style="opacity:${show ? 1 : 0}">,</span>`; }
  node.innerHTML = h; }
/* A slide made of blocks. Block: [class, html, top, enters at s, extra style]. top is stage px, or "+40": 40 px under the block above, by its measured
   height, so a headline that wraps to another line pushes the rest down instead of landing on it (n3, b8b, b9 and b12 overlapped with hand-set tops).
   mid, when given, moves the whole group so its middle is at that height (M: the reference's stat slides sit 47-49 % down).
   A <span class="num" data-n> rolls for 0.8 s from 0.2 s after its block comes in (M: label, then the number). A block with class "pop" comes in as
   the collage's tiles do (from 90 %, no rise). */
function stack(nodes, mid) { let y = 0; const tops = nodes.map(([d, top]) => { y = typeof top === "string" ? y + +top : top; const r = y; y += d.offsetHeight; return r; });
  const off = mid == null ? 0 : Math.round(mid - (tops[0] + y) / 2); nodes.forEach(([d], i) => d.style.top = tops[i] + off + "px"); return y + off; }
function blocks(name, pal, bg, list, more, mid) { const s = scene(name, t => { bg(t, s);
    s.bl.forEach(b => { if (b.pop) { const p = outC(prog(t, b.at, .2)); b.d.style.opacity = p; b.d.style.transform = `scale(${lerp(.9, 1, p)})`; } else enter(b.d, t, b.at);
      b.nums.forEach(n => roll(n, +n.dataset.n, outC(prog(t, b.at + .2, .8)))); });
    if (more) more(s, t); return pal; });
  s.bl = list.map(([cls, html, top, at, st]) => { const d = el(s.el, "abs " + cls, html, st || ""); return { d, at, top, pop: /\bpop\b/.test(cls), nums: [...d.querySelectorAll(".num")] }; });
  s.bl.forEach(b => b.nums.forEach(n => roll(n, +n.dataset.n, 1)));                                     // the digits give the line its height: fill them before measuring
  s.y1 = stack(s.bl.map(b => [b.d, b.top]), mid); s.y0 = parseFloat(s.bl[0].d.style.top); return s; }
/* Where a slide's bands may be: kept above its first block and below its last, so a change of copy moves the mask with it (the tops and bottoms were hand-set on eight slides until 5 Dec 2026
   and hid the lower band behind the footer's shade: beside clips 04 and 05, n1, n2 and b12 had lost their bottom lobe). */
const fit = (s, a = 36, b = 44) => ({ top: s.y0 - a, bot: s.y1 + b });
const wb = (txt, size, w = 730) => `<span class="wb" style="font-size:${size}px;width:${w}px">${txt}</span>`;
/* Logos in rows that are written out (a list of rows), each picture with its width: a row that wraps on its own depends on pictures that have not loaded when the slide is measured. */
const logo1 = p => p.img ? `<img src="${p.img}" style="height:${p.h}px;width:${p.w}px">` : `<span class="ochip">${p.txt}</span>`;
const logos = rows => (Array.isArray(rows[0]) ? rows : [rows]).map(r => `<div class="logos">${r.map(logo1).join("")}</div>`).join("");
/* Video tiles (render b): each tile plays its clip as numbered JPEG frames, one per 1/30 s from its entrance (t0, scene time), held on the first before
   and the last after. Each new frame's decode goes in window.__listo; rodar.mjs waits for them before the capture, so a frame never shows the last one's picture. */
const vtile = v => `<div class="vt"><img class="vf" src="${v.base}0000.jpg" data-base="${v.base}" data-n="${v.n}" data-k="0"></div>`;
function vidAt(s, t, t0) { s.el.querySelectorAll("img.vf").forEach((im, i) => {
  const k = Math.max(0, Math.min(+im.dataset.n - 1, Math.floor((t - t0(i)) * 30 + 1e-6)));
  if (+im.dataset.k === k) return; im.dataset.k = k; im.src = im.dataset.base + String(k).padStart(4, "0") + ".jpg";
  (window.__listo = window.__listo || []).push(im.decode().catch(() => { window.__err = "no carga " + im.src.split("/").slice(-2).join("/"); })); }); }
const circ = (src, z) => `<div class="face-c" style="width:${z}px;height:${z}px;background-image:url(${src})"></div>`;

// b1. The Agua GDL mark (Ricardo, 5 Dec 2026: «the logo agua gdl dropping with an expressive animation like the first version»; later the same day he
// kept it as it is: «i like the intro you created here keep this». The panel film is a different video; don't measure this intro against it): the drop,
// in its own colours, falls into the frame and lands where the intro's waves open; «Agua GDL» comes in under it with the template mark's
// entrance (growth about its lower right, the blur clearing, MARK_Y's colour sweep), 0.25 s late; the whole mark grows and leaves as the template's (MARK_O),
// then the title over the photo of the water, and the governor's photo. Ours, by eye: the fall (gravity, stretched as it speeds up), the squash on landing and
// the bob after it (a spring with damping ratio 0.5: two bounces), the pale flash on landing.
const GOTA_T = { cae: .1, llega: .5, alto: 1180 };   // seconds: starts to fall, lands; px it falls
{ const I = D.b1, s = scene("b1", t => { const pal = PAL.lavender;
    bgRipple(pal, t); post();
    const G = GOTA_T, u = clamp((t - G.cae) / (G.llega - G.cae)), tau = t - G.llega, zw = 12.9, wd = 22.4, amort = Math.exp(-zw * Math.max(tau, 0));
    let dy, sx, sy;
    if (tau < 0) { dy = -G.alto * (1 - u * u); sy = 1 + .2 * u; sx = 1 - .1 * u; }                                  // falling: speed grows as u, so does the stretch
    else { const q = .26 * amort * Math.cos(wd * tau); sy = 1 - q; sx = 1 + .75 * q; dy = 46 * amort * Math.sin(wd * tau); }   // squash, then it bobs and settles
    s.drop.style.transform = `translateY(${dy.toFixed(1)}px) scale(${sx.toFixed(4)},${sy.toFixed(4)})`;
    s.drop.style.visibility = t < G.cae ? "hidden" : "visible";
    const flash = tau < 0 ? 0 : Math.exp(-tau / .18), fall = tau < 0 ? 5 * u * u : 0;
    s.drop.style.filter = `blur(${fall.toFixed(2)}px) drop-shadow(0 0 ${(18 + 40 * flash).toFixed(1)}px rgba(190,225,235,${(.85 * flash).toFixed(3)}))`;
    s.drop.style.opacity = 1 - prog(t, 2.75, .25);
    const sh = .25 * (1 - prog(t, 1.2, 1.0)), tw = t - sh, sw = pw2(MARK_S, tw), wsh = smooth(.85 + sh, 1.0 + sh, t);          // the word's clock runs 0.25 s late, catching up by 2.2 s
    s.wi.style.backgroundImage = markGrad(MARK_Y, tw, "to bottom right", 10, 10);
    s.word.style.transform = `scale(${sw.toFixed(4)})`; s.word.style.opacity = sw <= 0 ? 0 : 1 - prog(t, 2.85, .19);
    s.word.style.filter = `blur(${(t < 2.4 ? pw2(MARK_BLUR, tw) : 0).toFixed(2)}px) drop-shadow(0 0 2px rgba(58,40,160,${wsh.toFixed(3)})) drop-shadow(8px 10px 12px rgba(76,55,203,${(.8 * wsh).toFixed(3)}))`;
    s.mark.style.opacity = pw2(MARK_O, t);
    s.mark.style.filter = t < 2.4 ? "" : `blur(${pw2(MARK_BLUR, t).toFixed(2)}px)`;
    s.mark.style.transform = `scale(${(.935 + .072 * Math.max(t - 1, 0) + .065 * smooth(.5, 1, t)).toFixed(4)})`;
    s.mark.style.visibility = t > 3.05 ? "hidden" : "visible";
    s.bgf.style.opacity = .42 * prog(t, 3.03, .6);
    enter(s.over, t, 3.03, .5, 100); enter(s.head, t, 3.03, .5, 100);          // M: the headline comes as the mark goes, rising about 100 px
    enter(s.sub, t, 3.93, .27, 0);
    const p = outC(prog(t, 4.4, .2)); s.ph.style.opacity = p; s.ph.style.transform = `scale(${lerp(.9, 1, p)})`;
    return pal; });
  s.bgf = el(s.el, "tile", null, `inset:0;background-image:url(${I.fondo});filter:brightness(.6) saturate(1.1);-webkit-mask-image:linear-gradient(180deg,transparent 12%,#000 34%,#000 70%,transparent 92%)`);
  s.mark = el(s.el, "", null, "position:absolute;inset:0;transform-origin:540px 930px"); s.mark.dataset.libre = "";   // the drop falls in from above the frame: not for the layout check
  s.drop = el(s.mark, "", I.svg, "position:absolute;left:399px;top:600px;width:282px;height:410px;transform-origin:50% 100%");   // web/logo.svg is 500 x 726
  s.word = el(s.mark, "", `<span style="display:inline-block;transform:scaleX(1.28);-webkit-background-clip:text;background-clip:text;color:transparent;padding:0 6px">${I.mark}</span>`,
    "position:absolute;left:0;width:1080px;top:1056px;text-align:center;font:800 112px/1.1 'Helvetica Neue',Arial,sans-serif;letter-spacing:-.01em;transform-origin:905px 112px");
  s.wi = s.word.firstChild;
  s.over = el(s.el, "abs small", `<b>${I.over}</b>`, "top:560px;letter-spacing:.12em;font-size:34px");
  s.head = el(s.el, "abs", wb(I.head, 88, 700), "top:620px");
  s.sub = el(s.el, "abs body", I.sub, "top:850px;font-size:46px");
  s.ph = el(s.el, "tile", null, `left:335px;top:960px;width:410px;height:547px;border-radius:32px;border:11px solid var(--ink);box-sizing:border-box;background-image:url(${I.foto});box-shadow:0 10px 40px #000a`); }

// n1. Rolling number (reference: the stat slide over rings, clip 04).
blocks("n1", PAL.coral, (t, s) => { bgRings(PAL.coral, t); post(fit(s)); }, [
  ["body", D.n1.lead, 0, .4, "font-size:46px"],
  ["", `<span class="giant"><span class="num" data-n="${D.n1.n}"></span></span>`, "+16", .6],
  ["body", D.n1.after, "+30", 1.4, "font-size:44px"],
  ["", wb(D.n1.b, 50, 700), "+70", 2.4],
  ["note", D.n1.note, "+80", 3.0]], null, 1030);

// n2. Rolling number and two video tiles (reference: the stat slide over petals, clip 05).
blocks("n2", PAL.coral, (t, s) => { bgPetals(PAL.coral, t, 1, 75); post(fit(s)); }, [
  ["body", D.n2.lead, 0, .4],
  ["", `<span class="giant" style="font-size:168px"><span class="num" data-n="${D.n2.n}"></span> ${D.n2.unit}</span>`, "+24", .6],
  ["", wb(D.n2.b, 50, 700), "+30", 1.4],
  ["", `<div class="vids">${D.n2.vids.map(vtile).join("")}</div>`, "+56", 2.0],
  ["note", D.n2.note, "+50", 2.8]], (s, t) => vidAt(s, t, () => 2.0), 985);

// b3b. New scene: question, statement, the chart drawing itself, the plant in a circle with where the ammonia comes from.
{ const C = D.b3b, s = blocks("b3b", PAL.coral, (t, s) => { bgArcsR(RAMP_B, t, .5); post(fit(s)); }, [
    ["", wb(C.head, 60, 720), 0, .3],
    ["", wb(C.b, 38, 740), "+34", 1.0, "line-height:1.2"],
    ["", C.svg, "+10", 2.2],
    ["", `<div class="lado">${circ(C.foto, 260)}<div class="body" style="padding:0;text-align:left;font-size:42px">${C.line}</div></div>`, "+30", 5.0],
    ["note", C.note, "+40", 5.8]], (s, t) => { const p = ioC(prog(t, 2.5, 1.6));       // ours: the line draws left to right in 1.6 s, then its peak is named
      s.el.querySelector("#clipr").setAttribute("width", (p * 90).toFixed(2)); s.el.querySelectorAll(".pk").forEach(n => n.style.opacity = prog(t, 4.1, .2)); }, 975); }   // clip to 88: the whole line and its stroke (p * 86 cut it short: Ricardo, 5 Dec 2026)

// n3. New scene: the date, Ricardo's two paragraphs and three video tiles, 76 % of the width: his police clip down the whole left column, where
// the officer beating the young man shows (Ricardo, 5 Dec 2026, after render b: the water cannon's tile went), the Colmena clip and the smoke on the right.
blocks("n3", PAL.lime, (t, s) => { bgArcsR(RAMP_A, t, .5); post(fit(s)); }, [
  ["", wb(D.n3.a, 56, 720), 0, .3],
  ["", wb(D.n3.b, 66, 720), "+8", .4],
  ["body", D.n3.p1, "+30", .9, "font-size:36px;line-height:1.3;padding:0 90px"],
  ["body", D.n3.p2, "+26", 1.6, "font-size:36px;line-height:1.3;padding:0 90px"],
  ["", `<div class="vids tres">${D.n3.vids.map(vtile).join("")}</div>`, "+40", 2.4]],
  (s, t) => { s.el.querySelectorAll(".vt").forEach((v, i) => { const p = outC(prog(t, 2.4 + i * .2, .2)); v.style.opacity = p; v.style.transform = `scale(${lerp(.9, 1, p)})`; });
    vidAt(s, t, i => 2.4 + i * .2); }, 965);

// b5c. Statement over the neighbours' photos: the collage's mosaic (template scene 4), ten photos, then the sentences.
{ const C = D.b5c, s = scene("b5c", t => { bgWhirl(PAL.lime, rinde(t, D.dur.b5c, 5.2)); post({ top: 1090, bot: 1900 });   // COL_S ends 5.21 s in
    s.tiles.forEach((k, i) => { const p = outC(prog(t, .31 + i * .05, .20)); k.d.style.opacity = p; k.d.style.transform = `rotate(${k.rot}deg) scale(${lerp(.9, 1, p)})`; });   // M: one every 50 ms, biggest first
    enter(s.a, t, .9); enter(s.b, t, 2.2); enter(s.note, t, 3.2); return PAL.lime; });
  s.tiles = C.fotos.map((src, i) => { const [x, y, w, rot] = COLLAGE[C.lugares[i]];
    return { rot, d: el(s.el, "tile", null, `left:${x * 1080}px;top:${240 + y * 1080}px;width:${w * 1080}px;height:${w * 1080}px;z-index:${20 - i};box-shadow:0 10px 30px #0008;background-image:url(${src})`) }; });
  s.a = el(s.el, "abs body", C.a, "font-size:40px;padding:0 90px"); s.b = el(s.el, "abs", wb(C.b, 44, 720), "");
  s.note = el(s.el, "abs note", C.note, ""); stack([[s.a, 1090], [s.b, "+44"], [s.note, "+44"]]); }

// b7. Rolling number, logos and the four bars.
{ const C = D.b7, max = Math.max(...C.bars.map(b => b.n)), s = blocks("b7", PAL.lavender, (t, s) => { bgRipple(PAL.lavender, t + 4); post(fit(s)); }, [
    ["", logos(C.logos), 0, .2],
    ["body", C.lead, "+44", .4, "font-size:38px"],
    ["", `<span class="giant" style="font-size:190px"><span class="num" data-n="${C.n}"></span></span>`, "+30", .6],
    ["", wb(C.unit, 48, 720), "+16", 1.4],
    ["", `<div class="bars">${C.bars.map(b => `<div><b>${b.name}</b><i><u></u></i><em>${b.txt}</em></div>`).join("")}</div>`, "+60", 2.0],
    ["note", C.note, "+50", 3.2]], (s, t) => s.el.querySelectorAll(".bars > div").forEach((r, i) => { enter(r, t, 2.0 + i * .1, .27, 24);                 // rows 0.10 s apart, as the ruled list's
      r.querySelector("u").style.width = (outC(prog(t, 2.2 + i * .1, .7)) * C.bars[i].n / max * 100).toFixed(2) + "%"; }), 975); }

// b8. Grid scan, then the fly-through into the chosen tile (template scene 2). The logos and the question wait above; the scan starts 1.2 s in.
// The reference's grid fills the frame and has no text over it (clip 02). Ours shares the frame with the logos and the question, so the grid is the
// template's at GK = 5/6 of its size and starts under the question; the measured path (SCAN), widths (SCAN_W) and growth curve (FLY_W) are kept.
{ const G = D.b8, COLS = 5, ROWS = 7, LEAD = 1.2, PIT = 150, GK = PIT / 180, CV = 580, s = scene("b8", t0 => { const pal = PAL.lavender, t = t0 - LEAD, Z0 = 61 / FPS - 1e-6, CUT = 83 / FPS - 1e-6;
    const pk = s.tiles[s.pick], px = 540 + (pk.i - 2) * PIT, py = s.gy + pk.j * PIT, ME = 1.38 * GK, DIM = .36 * GK;
    enter(s.logos, t0, .2); enter(s.q, t0, .4);
    if (t < CUT) { bgGridGlow(); post({ p: "bgr" });
      const [fc, fr] = scanAt(t), on = prog(t, .37, .16), fi = (t - Z0) * FPS, zoom = t >= Z0, w = zoom ? table(FLY_W, fi) : FLY_W[0], e = (w - FLY_W[0]) / (1 - FLY_W[0]);
      const sc = lerp(GK * FLY_W[0], 1, e) * 1080 / (120 * ME), cy = lerp(py, s.cvy + CV / 2, e);
      s.field.style.transform = `translate(${540 - px * sc}px,${cy - py * sc}px) scale(${sc})`; s.field.style.opacity = prog(t0, .3, .4);
      const gone = prog(t, 1.933, .3), lock = prog(t, 1.9, .133);
      for (const k of s.tiles) { const me = k === pk, wd = lerp(4, scanW(Math.hypot(k.i - fc, k.j - fr)), on), lit = clamp((wd - 4) / 8);
        let sz = wd * GK / (120 / 10.8), o = lerp(.15, 1, lit);
        if (me) { sz = lerp(sz, ME, lock); o = zoom ? table(FLY_O, fi) : lerp(o, 1, lock); } else { sz = lerp(sz, DIM, gone); o = lerp(o, .15, gone) * (1 - e); }
        k.d.style.opacity = o; k.d.style.transform = `scale(${sz})`; k.d.style.zIndex = me ? 99 : Math.round(lit * 50); }
      for (const n of [s.cover, s.title, s.by, s.stat, s.note]) n.style.opacity = 0;
    } else { bgReveal(rinde(t - CUT, D.dur.b8 - LEAD - CUT, 3.26)); post({ p: "bgr", top: 250, bot: 1700 }); s.field.style.opacity = 0;   // the trace is 99 frames
      s.cover.style.opacity = prog(t, CUT + .03, .13);                                                  // M: one bare frame, then 4 frames of fade, no movement
      enter(s.title, t, CUT + .10); s.stat.style.opacity = prog(t, CUT + .83, .1); roll(s.stat, G.n, outC(prog(t, CUT + .83, .8)));   // M: the number rolls 0.83-1.63 s after the cut
      enter(s.by, t, CUT + 1.7); enter(s.note, t, CUT + 2.3); }
    return pal; });
  s.logos = el(s.el, "abs", logos(G.logos), ""); s.q = el(s.el, "abs", wb(G.q, 40, 720), "");
  const qb = stack([[s.logos, 235], [s.q, "+26"]]);                                                       // where the question ends: the grid and the photo start under it
  s.gy = qb + 36 + Math.round(scanW(0) * 10.8 * GK / 2); s.cvy = qb + 44;
  s.tiles = []; s.pick = 22;
  const caja = el(s.el, "", null, `position:absolute;left:0;top:${qb + 12}px;width:1080px;height:${1920 - qb - 12}px;overflow:hidden`);   // beside clip 02: its grid has no text over it; ours is cut off under the question
  s.field = el(caja, "", null, `position:absolute;left:0;top:${-qb - 12}px;width:1080px;height:1920px;transform-origin:0 0`);
  for (let j = 0; j < ROWS; j++) for (let i = 0; i < COLS; i++) { const k = j * COLS + i, src = k === s.pick ? G.foto : G.tiles[(k * 3 + j) % G.tiles.length];
    s.tiles.push({ d: el(s.field, "tile", null, `width:120px;height:120px;left:${540 + (i - 2) * PIT - 60}px;top:${s.gy + j * PIT - 60}px;background-image:url(${src})`), i, j }); }
  s.cover = el(s.el, "tile", null, `left:${540 - CV / 2}px;top:${s.cvy}px;width:${CV}px;height:${CV}px;background-image:url(${G.foto})`);
  s.title = el(s.el, "abs big", `<span class="wide">${G.title}</span>`, "");
  s.stat = el(s.el, "abs", "", "font-size:120px;line-height:1.1;font-weight:800"); roll(s.stat, G.n, 1);
  s.by = el(s.el, "abs body", G.by, "font-size:36px"); s.note = el(s.el, "abs note", G.note, "");
  stack([[s.title, s.cvy + CV + 26], [s.stat, "+16"], [s.by, "+6"], [s.note, "+40"]]); }

// b8b. Rolling number and logos.
blocks("b8b", PAL.lavender, (t, s) => { bgRings(PAL.coral, t); post({ p: "bgr", ...fit(s) }); }, [
  ["", logos(D.b8b.logos), 0, .2, ""],
  ["", wb(D.b8b.q, 42, 720), "+40", .4],
  ["", wb(D.b8b.name, 78, 700), "+56", 1.6],
  ["", `<span class="giant" style="font-size:210px"><span class="num" data-n="${D.b8b.n}"></span></span>`, "+14", 1.8],
  ["body", D.b8b.by, "+30", 3.0, "font-size:36px"],
  ["note", D.b8b.note, "+70", 3.6]], null, 1000);

// b9. Two ruled lists, one per municipio (the ruled list's rules and rhythm; rows 0.10 s apart).
{ const C = D.b9, s = scene("b9", t => { bgArcsR(RAMP_B, t, .6); post({ top: 200, bot: 1740 });
    enter(s.head, t, .26, .27); s.rows.forEach((r, i) => enter(r, t, .5 + i * .10 + (i >= s.half ? .9 : 0), .27, 24)); enter(s.q, t, 2.9); enter(s.note, t, 3.5); return PAL.coral; });
  s.head = el(s.el, "abs", wb(C.head, 60, 720), "top:215px"); s.rows = []; let y = 215 + s.head.offsetHeight + 40;
  C.lists.forEach(L => {
    s.rows.push(el(s.el, "lhead", `<img src="${L.escudo}"><span class="wide">${L.name}</span>`, `top:${y}px`)); y += 100;
    L.rows.forEach((r, i) => { s.rows.push(el(s.el, "row", `<span class="n">${i + 1}</span><span class="nm"><span class="wide" style="font-size:44px">${r[0]}</span></span><span class="ct">${r[1]}</span>`, `top:${y}px;height:98px`)); y += 98; });
    s.rows.push(el(s.el, "ltail", `<span>${L.por}</span>${L.logo.img ? `<img src="${L.logo.img}" style="height:${L.logo.h}px">` : `<span class="ochip">${L.logo.txt}</span>`}`, `top:${y}px`)); y += 120; });
  s.half = s.rows.length / 2;
  s.q = el(s.el, "abs", wb(C.q, 40, 720), `top:${y + 10}px`); s.note = el(s.el, "abs note", C.note, `top:${y + 130}px`); }

// b10. Crate (template scene 5): the pile rises; each change slides the front cover away and shows the next number.
{ const C = D.b10, CH = C.ch, N = C.items.length + 6, s = scene("b10", t => { bgCrateH(PAL.lavender, t * 6.6 / D.dur.b10); post({ p: "bgr", top: 400, bot: 1560 });
    s.covers.forEach((c, j) => { const done = CH.reduce((a, x, i) => a + (i < j ? outC(prog(t, x + .07, .2)) : 0), 0), pos = Math.max(0, j - done);
      const up = crRise(t - table(CR_LAG, j)), k = j < CH.length ? clamp((t - CH[j]) * 30, 0, 8) : 0;
      c.style.zIndex = 20 - j; c.style.opacity = table(CR_SWO, k);
      c.style.transform = `translate(${(table(CR_PX, pos) + table(CR_SWX, k) * 10.8).toFixed(1)}px,${(table(CR_PY, pos) + up).toFixed(1)}px) rotate(${(table(CR_PR, pos) + (j % 2 ? 2.5 : -2.5) * clamp(up / 900) - 5 * clamp(k / 2)).toFixed(2)}deg)`; });
    const gone = 1 - prog(t, CH[0] + .333, .1);                                                         // M: the old texts leave 0.33 s after a change starts, the new come 0.70 s after it, over 0.23 s
    s.head.style.opacity = prog(t, .80, .3) * gone; s.head.style.transform = `translateY(${((1 - outC(prog(t, .80, .6))) * 75).toFixed(1)}px)`;
    s.txt.forEach((g, i) => { g.style.opacity = prog(t, CH[i] + .70, .23) * (i + 1 < CH.length ? 1 - prog(t, CH[i + 1] + .333, .1) : 1); });
    return PAL.coral; });
  s.box = el(s.el, "", null, ""); s.box.id = "crate"; s.covers = [];
  const dark = "background:radial-gradient(ellipse 50% 47% at 50% 51%,#120e0e 0 40%,#c0503c 49%,#66242a 58%,#301919 66%,#96402f 77%,#301a1a 87%,#782e24 96%,#181212)";
  const num = (x, z) => `<div class="abs" style="width:702px;top:${351 - z * .5}px;font:italic 900 ${z}px/1 'Helvetica Neue';font-stretch:condensed;color:#f6a79f">${x}</div>`;
  for (let j = N - 1; j >= 0; j--) s.covers[j] = j === 0 ? el(s.box, "tile", num(C.mark, 132), dark) : j <= C.items.length ? el(s.box, "tile", num(C.items[j - 1].n, 230), dark) : el(s.box, "tile", null, `background-image:url(${C.tiles[(j - 1) % C.tiles.length]})`);
  s.head = el(s.el, "abs", wb(C.head, 64, 720), "top:1270px");
  s.txt = C.items.map(it => el(s.el, "", `<div class="abs small" style="top:1185px;font-size:44px"><span class="wide">${it.rank}</span></div><div class="abs" style="top:1260px">${wb(it.name, 58, 720)}</div>
    <div class="abs body" style="top:${it.two ? 1420 : 1350}px;font-size:40px">${it.by}</div>`, "position:absolute;inset:0")); }

// b11. Statement (reference: a statement holds about 2 s before the content slide).
blocks("b11", PAL.lavender, t => { bgPetals(PAL.coral, t, 1, 0); post({ p: "bgr" }); }, [["", wb(D.b11.head, 76, 700), 820, .3]]);

// b12. Rolling number.
blocks("b12", PAL.coral, (t, s) => { bgRings(PAL.coral, t + 1); post(fit(s)); }, [
  ["", wb(D.b12.lead, 52, 720), 0, .4],
  ["", `<span class="giant" style="font-size:330px"><span class="num" data-n="${D.b12.n}"></span></span>`, "+34", .6],   // the digits that roll past show in the whole line box: keep the label clear of it
  ["", wb(D.b12.of, 96, 760), "+22", .7],
  ["", wb(D.b12.word, 62, 760), "+34", 1.4],
  ["body", D.b12.pct, "+20", 1.9, "font-size:46px"],
  ["body", D.b12.note, "+70", 2.6, "font-size:34px"]], null, 1030);

// m1. Statement and portrait in a circle.
blocks("m1", PAL.lavender, (t, s) => { bgRipple(PAL.lavender, t + 4); post(fit(s)); }, [
  ["pop", circ(D.m1.foto, 360), 0, .2],
  ["", wb(D.m1.a, 56, 720), "+70", .5],
  ["", wb(D.m1.b, 44, 720), "+90", 2.2],
  ["note", D.m1.note, "+90", 2.8]], null, 960);

// m2-m5. Year tunnel: one layout (year, circle, sentence, the film's own years as chips) and one move for every change of year
// (M, clip 11: the old content fades in place in 0.10 s and is gone on the frame the palette cuts; 0.13 s of background alone; the new fades in place in 0.33 s; the chips slide one step).
{ const Y = D.tunel, ACC = { cor: PAL.coral, lim: PAL.lime, lav: PAL.lavender };
  Y.forEach((y, n) => { const first = n === 0, last = n === Y.length - 1, pal = ACC[y.acc], idx = D.anios.indexOf(y.a), s = scene(y.id, (t, dur) => {
      bgTunnel2(pal, T[y.id][0] - T[Y[0].id][0] + t);
      const inn = first ? prog(t, .3, .33) : prog(t, .13, .33), out = 1 - prog(t, dur - .10, .10);
      s.g.style.opacity = inn * out; s.chips.style.opacity = first ? inn : last ? out : 1;
      const step = first ? 0 : 1 - outC(prog(t, 0, .3)); s.chips.style.transform = `translateX(${(-(idx - step) * 227 - 102.5).toFixed(1)}px)`;
      if (y.draw) TUN[y.draw](s, t); return pal; }, { own: true });
    s.g = el(s.el, "", null, "position:absolute;inset:0");
    el(s.g, "abs ty", y.a, ""); s.c = el(s.g, "tc", y.circ, ""); el(s.g, "abs tx", y.tx, y.txs || ""); el(s.g, "abs note", y.ast, "top:1655px;font-size:23px;padding:0 70px");
    s.chips = el(s.el, "ychips", D.anios.map(a => `<span${a === y.a ? ' class="on"' : ""}>${a}</span>`).join(""), ""); s.chips.dataset.libre = ""; }); }
const TUN = {
  /* m4 (guion: tunZoom, tunZl): the ring turns to show how much was used, then the frame goes into the white sliver that was not. */
  dona(s, t) { const z = s.c.querySelector(".zoom"), p = ioC(prog(t, D.t.zoom, .8)); z.style.transform = `translate(${33.2 * p}px,${194.2 * p}px) scale(${1 + 4 * p})`;
    const a = outC(prog(t, .5, 1.2)) * 94.6; z.style.background = `conic-gradient(var(--ink) 0 ${a.toFixed(2)}%, #fff 0 ${a > 94.5 ? 100 : a.toFixed(2)}%, #26262a 0)`;
    s.c.querySelector(".zl").style.opacity = prog(t, D.t.zoom + .8, .3); },
  /* m5: the 2025 bar starts as tall as 2018's and shrinks to 19 % of it in 1.5 s, slowing; the 81 % comes when it stops. */
  barras(s, t) { const p = outC(prog(t, D.t.barra, 1.5)); s.c.querySelector(".rojo").style.height = (259 * lerp(1, D.m5.queda, p)).toFixed(1) + "px";
    const w = s.g.querySelector(".tx .w"); w.style.opacity = prog(t, D.t.barra + 1.5, .2); } };

// m6. Statement.
blocks("m6", PAL.lavender, t => { bgPetals(PAL.coral, t + 1, 1, 0); post({ p: "bgr" }); }, [
  ["", wb(D.m6.head, 70, 720), 640, .3],
  ["small", `<span class="wide" style="font-size:44px">${D.m6.url}</span>`, 1280, 1.6]]);

// b13. Ruled list: the year in five lines (rules and rhythm of the template's list; no row is open).
{ const C = D.b13, H = 196, s = scene("b13", t => { bgArcsR(RAMP_B, t, .6); post({ p: "bgr", top: 260, bot: 1700 });
    enter(s.head, t, .26, .27); s.rows.forEach((r, i) => enter(r, t, .40 + i * .10, .27, 24)); s.end.style.opacity = prog(t, .9, .2); enter(s.note, t, 1.4); return PAL.lavender; });
  s.head = el(s.el, "abs", wb(C.head, 64, 720), "top:330px");
  s.rows = C.rows.map((r, i) => el(s.el, "row", `<span class="n">${i + 1}</span><span class="nm" style="font-size:38px;line-height:1.22">${r}</span>`, `top:${470 + i * H}px;height:${H}px`));
  s.end = el(s.el, "", null, `position:absolute;left:43px;width:993px;border-top:2px solid var(--ink);top:${470 + 5 * H}px`);
  s.note = el(s.el, "abs note", C.note, `top:${470 + 5 * H + 30}px`); }

// b12b. Card pack (template scene 6): the pack rips and drops, one card per person, each swiped away once read. The last card stays.
{ const C = D.b12b, RIP = 1.6, OPEN = 2.63, SW = C.sw, s = scene("b12b", t => { bgCards(); post({ p: "bgr" });
    const pin = outC(prog(t, .2, .27)), rip = outQ(prog(t, RIP, .30)), drift = prog(t, RIP + .3, OPEN - RIP), fall = Math.pow(prog(t, OPEN, .45), 2.2), up = inQ(prog(t, OPEN + .12, .25));   // M: rip 0.30 s, open 0.45 s
    s.pack.style.opacity = s.strip.style.opacity = pin;
    s.pack.style.transform = `translateY(${(1 - pin) * 36 - rip * 26 + fall * 1560}px) rotate(${rip * 1.5}deg) scale(${1 - rip * .08})`;
    s.strip.style.transform = `translateY(${(1 - pin) * 36 - rip * 225 - drift * 40 - up * 520}px) rotate(${-rip * 6 - drift * 4}deg)`;
    s.beam.style.opacity = prog(t, RIP + .07, .3) * (1 - prog(t, OPEN + .1, .3));
    const rise = outC(prog(t, OPEN, .45)); s.deck.style.opacity = t < OPEN ? 0 : 1; s.deck.style.transform = `translateY(${(1 - rise) * 95}px) scale(${lerp(.8, 1, rise)})`;
    s.edges.forEach((e, i) => e.style.opacity = 1 - prog(t, SW[i + 1], .15));
    s.head.style.opacity = outQ(prog(t, OPEN + .53, .45));                                             // M: the label over the cards comes 0.53 s after the pack starts to fall, over 0.45 s
    s.cards.forEach((c, k) => { const sw = k < SW.length ? inQ(prog(t, SW[k], .25)) : 0; c.style.opacity = sw < 1 ? 1 : 0; c.style.transform = `translate(${-sw * 1150}px,0) rotate(${-sw * 10}deg)`; });   // M: swipe 0.25 s, leaving left, tilting 10 degrees
    enter(s.note, t, OPEN + 1.2); return PAL.coral; });
  s.head = el(s.el, "abs", wb(C.head, 50, 720), "top:150px");
  s.deck = el(s.el, "", null, ""); s.deck.id = "deck"; s.deck.style.top = "330px";
  s.edges = ["#f8c058", "#a9d6c9", "#d0485b"].map((c, i) => el(s.deck, "edge", null, `background:${c};transform:translate(${(3 - i) * 25}px,${(3 - i) * 25}px)`));
  s.cards = C.list.map((c, i) => { const d = el(s.deck, "card", `<div class="face"><div class="tab"><b>${C.tab}</b></div><div class="pic" style="background-image:url(${c.foto})"></div>
    <div class="nm">${c.name}</div><div class="cl"><b>${c.rol}</b>${c.line}</div><div class="rk">${i + 1}</div></div>`); d.style.zIndex = 10 - i; return d; });
  s.beam = el(s.el, "", null, "position:absolute;left:110px;top:-18px;width:860px;height:420px;background:radial-gradient(ellipse at 50% 100%,rgba(244,144,136,.8),rgba(244,144,136,0) 68%)");
  s.pack = el(s.el, "", `<b>${C.pack}</b><u>${C.tab}</u>`); s.pack.id = "pack"; s.strip = el(s.el, ""); s.strip.id = "strip";
  s.note = el(s.el, "abs note", C.note, "top:1640px"); }

// b15. Sources: monospace, nothing moves.
{ const s = scene("b15", t => { res(108, 192); bx.fillStyle = `rgb(${BG})`; bx.fillRect(0, 0, 108, 192); return { ink: "#e4e4e4" }; });
  el(s.el, "abs", wb(D.b15.head, 64, 700), "top:200px"); el(s.el, "mono", D.b15.rows.map(r => `<p>${r}</p>`).join(""), "");
  el(s.el, "abs small", `<span class="wide" style="font-size:44px">${D.b15.url}</span>`, "top:1560px"); }

/* Timeline: each scene's seconds come from DATA.dur (build.py; a proposal until Ricardo approves it). */
const T = {}; let DUR = 0; ORDER.forEach(([n]) => { T[n] = [DUR, +(DUR + D.dur[n]).toFixed(3)]; DUR = T[n][1]; });
window.DUR = DUR; window.T = T;
const errBox = el(stage, "", null, "position:absolute;left:0;top:0;width:1080px;font:24px/1.3 Menlo,monospace;color:#fff;background:#b00;white-space:pre-wrap;z-index:99;display:none");
window.renderAt = function (t) {
  t = clamp(t, 0, DUR - 1 / FPS);
  const cur = ORDER.findIndex(([n]) => t >= T[n][0] - 1e-6 && t < T[n][1] - 1e-6), [name, draw] = ORDER[cur], [t0, t1] = T[name], lt = t - t0, s = S[name];
  ORDER.forEach(([n], i) => { S[n].el.style.display = i === cur ? "" : "none"; });
  lb.style.display = "none"; bx = bxA; let pal;
  try { pal = draw(lt, t1 - t0); errBox.style.display = "none"; } catch (e) { errBox.textContent = name + ": " + (e.stack || e); errBox.style.display = ""; pal = PAL.lavender; window.__err = String(e.stack || e); }   // rodar.mjs does not report page errors: show them on the stage
  s.el.style.setProperty("--ink", pal.ink); stage.style.setProperty("--ink", pal.ink);
  const last = cur === ORDER.length - 1;
  s.el.style.opacity = last || s.opt.own ? 1 : 1 - prog(t, t1 - .10, .10);   // M: scenes leave in 0.10 s without moving
};
const q = new URLSearchParams(location.search);
if (q.has("play")) { const s0 = performance.now(); (function loop(n) { renderAt(((n - s0) / 1000) % DUR); requestAnimationFrame(loop); })(s0); }
else renderAt((+q.get("f") || 0) / FPS);
