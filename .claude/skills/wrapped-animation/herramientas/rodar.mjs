// rodar.mjs <html> <outdir> <framesfile> [escala]: one headless Chrome, renderAt(f/30) per frame, PNG via CDP.
// Portrait 1080x1920 unless ANCHO / ALTO say otherwise (ANCHO=1920 ALTO=1080 for a 16:9 film); escala 2 shoots 4K-class frames.
// FMT=jpeg Q=95 for JPEG; FMT=webp Q=100 for lossless WebP (5 Dec 2026: the same pixels as a PNG capture, and it shoots the 4K frames whose PNG
// capture hangs, at 1.8-5.6 s a frame against PNG's 1.3 in render b); GPU=1 drops --disable-gpu and asks for ANGLE on Metal; MS=1 prints each frame's milliseconds.
// REVISAR=1 also reads the layout of every frame shot and prints, each once with its first frame and how many frames had it:
//   «ENCIMADO» two texts, or a text and a picture, whose ink overlaps; «PEGADO» two blocks' lines less than 16 px or .45 of a line apart (a headline
//   that wrapped onto the block under it); «FUERA» text past the frame's edge; «PIE» text on the footer; «BAJO CONTRASTE» a text, the footer's included,
//   with 12 % or more of its length under 3:1 against what is behind it (a second screenshot with the letters hidden gives the background).
// It reads positioned blocks at full opacity only, clipped to any overflow:hidden ancestor; pictures are img and svg elements and boxes with a CSS
// background picture (not the scene's own, not one of 60 % of the frame or more). A line's ink is the middle 64 % of its box, taken before clipping, so
// the hidden next digit of a rolling number is not a sliver of ink at the box's edge; the digit that rolls past does show in the whole line box, so
// keep neighbours a gap away. Text inside an svg belongs to the picture. A subtree whose pieces overlap or leave the frame on purpose is skipped: the
// template's #crate, #deck, #pack and #strip, and anything marked data-libre (a skewed box's rectangle is bigger than its ink: the intro's year).
// Advisory: it does not change the exit code. Tested 5 Dec 2026 on wrapped-2026: on the first stills it listed the five faults found by eye (two
// headlines on the block under them, two logo rows on a sentence, one number cut by both edges) and the year chips; on the second build, with pictures
// as backgrounds and contrast added, a label on a colour band (n1, b12), a photo and scan tiles over a question (b8), a label cut by a ring (m4) and the
// footer's address over bright bands on nine slides. Not seen: balance; a picture over a picture; anything drawn in a canvas (a needle crossing a
// sentence passes unless it costs the text its contrast); a shape that is not text on the footer's mark (the pack's corner, the fallen pack's edge at
// the bottom of the frame: both found by eye on 5 Dec); and what a slide lacks beside the reference. Looking at the sheets (seis.py, junto.py) is
// still required.
// Three things the first version did not do, each learnt from a lost run:
//   - every call to Chrome has a deadline (20 s): a hung frame prints «COLGADO <f>» and exits 3 instead of waiting for hours;
//   - page errors are printed («ERRORES», exit 2). Without this a scene that throws shoots as an empty stage and looks like a layout bug.
//     A film whose renderAt catches its own errors reports them in window.__err, read here after every frame;
//   - every picture the page names (img src, url(...) in a style) is loaded and decoded before the first frame,
//     so a tile inside a scene that starts hidden is not blank on that scene's first frame.
// A picture renderAt changes per frame (a video tile as numbered JPEG frames, wrapped-2026 render b) is not known before: the film pushes each new
// picture's img.decode() into window.__listo, emptied here before every frame and awaited before the capture, so a frame never shows the last one's.
import { spawn } from "node:child_process"; import { mkdtempSync, writeFileSync, readFileSync, rmSync, mkdirSync, renameSync } from "node:fs"; import { tmpdir } from "node:os"; import { join, resolve } from "node:path";
const [html0, out, list, esc = "1"] = process.argv.slice(2);
if (!list) { console.error("uso: node rodar.mjs <film.html> <carpeta> <archivo con cuadros> [escala]"); process.exit(1); }
const html = resolve(html0), frames = readFileSync(list, "utf8").trim().split(/\s+/).filter(Boolean).map(Number);
const W = +(process.env.ANCHO || 1080), H = +(process.env.ALTO || 1920), GPU = process.env.GPU === "1", FMT = process.env.FMT || "png", Q = +(process.env.Q || 95), PLAZO = 20000;
mkdirSync(out, { recursive: true });
const dir = mkdtempSync(join(tmpdir(), "fs-"));
const gpu = GPU ? ["--use-angle=metal", "--enable-gpu-rasterization", "--ignore-gpu-blocklist"] : ["--disable-gpu"];
const ch = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", ...gpu, "--hide-scrollbars", "--allow-file-access-from-files", "--remote-debugging-port=0", `--user-data-dir=${dir}`, `--window-size=${W},${H}`, "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
let actual = "inicio";
const salir = c => { try { ch.kill("SIGKILL"); } catch {} try { rmSync(dir, { recursive: true, force: true }); } catch {} process.exit(c); };
for (const s of ["SIGTERM", "SIGINT", "SIGHUP"]) process.on(s, () => salir(1));   // stopped by its PID: take its Chrome along
for (const s of ["uncaughtException", "unhandledRejection"]) process.on(s, e => { console.log("ERRORES:\n" + (e?.stack || e)); salir(2); });
const plazo = (p, ms = PLAZO) => Promise.race([p, new Promise(r => setTimeout(r, ms))]).then(v => { if (v === undefined) { console.log("COLGADO " + actual); salir(3); } return v; });
const wsUrl = await plazo(new Promise(r => { let b = ""; ch.stderr.on("data", d => { b += d; const m = b.match(/ws:\/\/\S+/); if (m) r(m[0]); }); }));
const port = new URL(wsUrl).port; const tabs = await plazo(fetch(`http://127.0.0.1:${port}/json`).then(r => r.json())); const page = tabs.find(t => t.type === "page");
const ws = new WebSocket(page.webSocketDebuggerUrl); await plazo(new Promise(r => ws.onopen = () => r(true)));
let id = 0; const pend = {}; const errs = [];
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend[m.id]) { pend[m.id](m); delete pend[m.id]; } else if (m.method === "Runtime.exceptionThrown") errs.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text); };
const send = (method, params = {}, ms) => plazo(new Promise(r => { const i = ++id; pend[i] = r; ws.send(JSON.stringify({ id: i, method, params })); }), ms);
await send("Emulation.setDeviceMetricsOverride", { width: W, height: H, deviceScaleFactor: +esc, mobile: false });
await send("Runtime.enable"); await send("Page.enable"); await send("Page.navigate", { url: "file://" + html + "?f=0" }, 30000); await new Promise(r => setTimeout(r, 1500));
const pre = await send("Runtime.evaluate", { awaitPromise: true, returnByValue: true, expression: `(async () => {
  if (typeof renderAt !== "function") return "sin renderAt";
  const u = new Set(); document.querySelectorAll("img[src]").forEach(i => u.add(i.src));
  document.querySelectorAll("[style*='url(']").forEach(n => { for (const m of n.getAttribute("style").matchAll(/url\\((['"]?)(.*?)\\1\\)/g)) if (!m[2].startsWith("data:")) u.add(new URL(m[2].replace(/&quot;/g, ""), location.href).href); });
  const mal = []; await Promise.all([...u].map(s => { const i = new Image(); i.src = s; return i.decode().catch(() => mal.push(s.split("/").slice(-2).join("/"))); }));
  await document.fonts.ready; return u.size + " imágenes" + (mal.length ? "; NO CARGAN: " + mal.join(", ") : ""); })()` }, 60000);
const info = pre.result.result?.value || "sin respuesta"; console.log("pre " + info);
if (info === "sin renderAt") { console.log("ERRORES:\n" + (errs.join("\n") || "la página no define renderAt (¿error de sintaxis en el script?)")); salir(2); }
if (info.includes("NO CARGAN")) errs.push(info);
const REVISAR = `(async (png) => { const st = document.getElementById("stage") || document.body, S0 = st.getBoundingClientRect(), K = S0.width / ${W} || 1, out = [];
  const sc = [...document.querySelectorAll("#scenes > *")].filter(s => getComputedStyle(s).display !== "none"), foot = document.getElementById("foot");
  const seen = n => { for (let e = n; e && e !== st; e = e.parentElement) { const c = getComputedStyle(e); if (c.display === "none" || c.visibility === "hidden" || +c.opacity < .99 || e.hasAttribute("data-libre") || /^(crate|deck|pack|strip)$/.test(e.id)) return false; } return true; };
  const clip = (r, n) => { for (let e = n; e && e !== st; e = e.parentElement) { const c = getComputedStyle(e); if (c.overflow !== "visible") { const q = e.getBoundingClientRect(); r = { ...r, l: Math.max(r.l, q.left), t: Math.max(r.t, q.top), r: Math.min(r.r, q.right), b: Math.min(r.b, q.bottom) }; } } return r; };
  const own = (n, root) => { for (let e = n.parentElement; e && e !== root; e = e.parentElement) if (getComputedStyle(e).position === "absolute") return false; return true; };
  const rgba = s => { const m = /rgba?\\(([^)]+)\\)/.exec(s); if (!m) return null; const v = m[1].split(/[,\\s\\/]+/).filter(Boolean).map(Number); return [v[0], v[1], v[2], v.length > 3 ? v[3] : 1]; };
  const norm = r => ({ l: (r.l - S0.left) / K, t: (r.t - S0.top) / K, r: (r.r - S0.left) / K, b: (r.b - S0.top) / K });
  const box = (root, tag) => { const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n, rs = [], txt = "";
    while (n = w.nextNode()) { if (!n.nodeValue.trim() || !own(n, root) || !seen(n.parentElement) || n.parentElement.closest("svg")) continue;   /* a chart's own labels belong to the svg, which is a picture here */ const g = document.createRange(); g.selectNodeContents(n); const col = rgba(getComputedStyle(n.parentElement).color);
      for (const q of g.getClientRects()) { const h = (q.bottom - q.top) * .18;        // a line box is taller than its ink: compare the middle 64 %,
        const r = clip({ l: q.left, t: q.top + h, r: q.right, b: q.bottom - h, col }, n.parentElement); if (r.r - r.l < 1 || r.b - r.t < 1) continue;   // taken before clipping, or the hidden rows of a rolling number leave a sliver
        rs.push(r); }
      txt += n.nodeValue.trim() + " "; }
    return rs.length ? { raw: rs, rs: rs.map(norm), txt: (tag || "") + txt.trim().slice(0, 38) } : null; };
  const bl = []; for (const s of sc) for (const e of [s, ...s.querySelectorAll("*")]) { if (!seen(e)) continue; const cs = getComputedStyle(e), fondo = e !== s && /url\\(/.test(cs.backgroundImage);
    if (e.tagName === "IMG" || e.tagName === "svg" || fondo) { const q = e.getBoundingClientRect(), r = clip({ l: q.left, t: q.top, r: q.right, b: q.bottom }, e.parentElement);   // a picture: an img, an svg, or a box with a picture as its CSS background (not one that fills the frame: that is a backdrop)
      if (r.r - r.l > 1 && r.b - r.t > 1 && !(fondo && (r.r - r.l) * (r.b - r.t) > .6 * S0.width * S0.height)) bl.push({ rs: [norm(r)], txt: e.tagName === "svg" ? "svg" : "imagen " + ((e.getAttribute("src") || cs.backgroundImage.replace(/^.*url\\(["']?|["']?\\).*$/g, "")).split("/").pop().slice(0, 30)), img: e });
      if (!fondo) continue; }
    if (e !== s && cs.position !== "absolute") continue; const b = box(e); if (b) { b.el = e; bl.push(b); } }
  const pie = foot && seen(foot) ? [...foot.children].map(c => { const q = c.getBoundingClientRect(); return { l: (q.left - S0.left) / K, t: (q.top - S0.top) / K, r: (q.right - S0.left) / K, b: (q.bottom - S0.top) / K }; }).filter(q => q.r > q.l) : [];
  const hit = (a, b) => Math.min(a.r, b.r) - Math.max(a.l, b.l) > 3 && Math.min(a.b, b.b) - Math.max(a.t, b.t) > 3;
  const suyo = (a, b) => a.img && b.el && (b.el.contains(a.img) || a.img.contains(b.el));                  // a picture beside its own caption, or a label set on its own picture
  for (let i = 0; i < bl.length; i++) { const a = bl[i];
    for (const r of a.rs) { const d = Math.max(-r.l, r.r - ${W}, -r.t, r.b - ${H}); if (d > 2 && !a.img) { out.push("FUERA «" + a.txt + "» " + Math.round(d) + " px"); break; } }
    if (!a.img && a.rs.some(r => pie.some(p => hit(r, p)))) out.push("PIE «" + a.txt + "»");
    for (let j = i + 1; j < bl.length; j++) { const b = bl[j]; if (suyo(a, b) || suyo(b, a) || (a.img && b.img)) continue;   // two pictures are not this check's business
      if (a.rs.some(r => b.rs.some(q => hit(r, q)))) out.push("ENCIMADO «" + a.txt + "» y «" + b.txt + "»");
      else if (!a.img && !b.img && a.rs.some(r => b.rs.some(q => { const g = Math.max(q.t - r.b, r.t - q.b); return Math.min(r.r, q.r) - Math.max(r.l, q.l) > 3 && g < Math.max(16, .45 * Math.min(r.b - r.t, q.b - q.t)); }))) out.push("PEGADO «" + a.txt + "» y «" + b.txt + "»"); } }
  if (png) { const im = new Image(); im.src = png; await im.decode(); const cv = document.createElement("canvas"); cv.width = im.naturalWidth; cv.height = im.naturalHeight; const cx = cv.getContext("2d", { willReadFrequently: true }); cx.drawImage(im, 0, 0);
    const kx = cv.width / innerWidth, lin = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }, lum = c => .2126 * lin(c[0]) + .7152 * lin(c[1]) + .0722 * lin(c[2]);
    const pies = foot && seen(foot) ? [foot, ...foot.querySelectorAll("*")].filter(e => e === foot || getComputedStyle(e).position === "absolute").map(e => box(e)).filter(Boolean) : [];
    for (const b of [...bl.filter(b => !b.img), ...pies]) { let n = 0, bajo = 0, peor = 99;                 // png is the same frame shot with its letters hidden: what is behind each stretch of text
      for (const r of b.raw) { if (!r.col || r.col[3] < .5) continue; const w = r.r - r.l, h = r.b - r.t, m = Math.max(1, Math.round(w / Math.max(24, h))), y0 = Math.round(r.t * kx), y1 = Math.round(r.b * kx);
        for (let i = 0; i < m; i++) { const x0 = Math.round((r.l + w * i / m) * kx), x1 = Math.round((r.l + w * (i + 1) / m) * kx); if (x1 - x0 < 2 || y1 - y0 < 2 || x0 < 0 || y0 < 0 || x1 > cv.width || y1 > cv.height) continue;
          const d = cx.getImageData(x0, y0, x1 - x0, y1 - y0).data; let R = 0, G = 0, B = 0; for (let k = 0; k < d.length; k += 4) { R += d[k]; G += d[k + 1]; B += d[k + 2]; }
          const N = d.length / 4, bg = [R / N, G / N, B / N], fg = bg.map((v, j) => r.col[j] * r.col[3] + v * (1 - r.col[3])), la = lum(fg), lb = lum(bg), c = (Math.max(la, lb) + .05) / (Math.min(la, lb) + .05);
          n++; if (c < 3) bajo++; peor = Math.min(peor, c); } }
      if (n && bajo >= Math.max(2, .12 * n)) out.push("BAJO CONTRASTE «" + b.txt + "» " + peor.toFixed(1) + ":1, " + Math.round(100 * bajo / n) + " % del texto"); } }
  return out.join("\\n"); })`;
const avisos = new Map();
for (const f of frames) {
  const t0 = Date.now(); actual = f;
  const r = await send("Runtime.evaluate", { expression: `window.__err = null; window.__listo = []; renderAt(${f}/30); Promise.all(window.__listo).then(() => new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(window.__err || "")))))`, awaitPromise: true, returnByValue: true });
  if (r.result.exceptionDetails) errs.push(`f${f}: ` + (r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text));
  else if (r.result.result?.value) errs.push(`f${f}: ` + String(r.result.result.value).split("\n").slice(0, 3).join(" | "));
  if (errs.at(-1)?.startsWith(`f${f}: no carga`)) { console.log("ERRORES:\n" + errs.at(-1)); salir(2); }   // a picture that failed to decode: stop before saving a stale frame
  const p = { format: FMT, clip: { x: 0, y: 0, width: W, height: H, scale: 1 } }; if (FMT !== "png") p.quality = Q;
  const m = await send("Page.captureScreenshot", p);
  const nombre = String(f).padStart(6, "0") + (FMT === "jpeg" ? ".jpg" : "." + FMT);   // written aside, then renamed: a frame stopped halfway never counts as shot
  writeFileSync(join(out, "." + nombre), Buffer.from(m.result.data, "base64")); renameSync(join(out, "." + nombre), join(out, nombre));
  if (process.env.REVISAR) {
    await send("Runtime.evaluate", { expression: `(() => { const s = document.createElement("style"); s.id = "__rev"; s.textContent = "* { -webkit-text-fill-color: transparent !important; text-shadow: none !important; }"; document.head.appendChild(s); })()` });
    const sin = await send("Page.captureScreenshot", { format: "png", clip: { x: 0, y: 0, width: W, height: H, scale: 1 / +esc } });   // the frame without its letters, for the contrast check
    await send("Runtime.evaluate", { expression: `document.getElementById("__rev").remove()` });
    const v = await send("Runtime.evaluate", { expression: REVISAR + `("data:image/png;base64,${sin.result.data}")`, awaitPromise: true, returnByValue: true }, 30000);
    if (v.result.exceptionDetails) errs.push(`f${f}: REVISAR ` + (v.result.exceptionDetails.exception?.description || v.result.exceptionDetails.text));
    else for (const a of String(v.result.result?.value || "").split("\n").filter(Boolean)) { const x = avisos.get(a) || [f, 0]; x[1]++; avisos.set(a, x); } }
  if (process.env.MS) console.log(`ms ${f} ${Date.now() - t0}`);
}
if (process.env.REVISAR) console.log(avisos.size ? [...avisos].map(([a, [f, n]]) => `${a}  (cuadro ${f}${n > 1 ? `, ${n} cuadros` : ""})`).join("\n") : "revisar: ningún texto encimado, pegado, fuera del cuadro, sobre el pie ni con bajo contraste");
if (errs.length) { console.log("ERRORES:\n" + [...new Set(errs.map(e => e.replace(/^f\d+: /, "")))].slice(0, 12).join("\n") + `\n(${errs.length} en total; primer cuadro con error: ${errs[0].match(/^f\d+/)?.[0] || "carga"})`); salir(2); }
salir(0);
