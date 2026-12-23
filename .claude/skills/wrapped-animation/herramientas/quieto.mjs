// quieto.mjs <film.html> <tiempos.json> [huellas.txt [huellas-antes.txt]]: stretches where the film stands dead still, without one screenshot.
// One headless Chrome calls renderAt(f/30) for every frame and fingerprints the stage's markup on show (an element with display: none is left
// out with all it holds) and what its canvases show (each drawn at 216x384; #grain left out). It prints every run of 15 or more identical frames
// (0.5 s) with its scene and where in the scene it starts.
// 5,310 frames at 1080x1920 took 204 s while a 4K shoot was running (5 Dec 2026). Written because six stills per scene cannot show a
// background that stops: on wrapped-2026 it found the collage still for its last 3.2 s and the grid's reveal for its last 1.2 s (their traced
// backgrounds are as long as the template's slides, ours are longer), the card holds and the sources card. The frames shot at 4K had the
// same runs (revisar-pelicula.py reads them there), but for one frame: b12b's run from 4928 ends at 4991 here and at 4992 in the PNGs.
// Portrait stage only: it draws at 1080x1920.
// With huellas.txt it writes one fingerprint per frame; with a second file from an earlier build it also prints which frames changed: after a
// fix, those are the frames to shoot again, and every other frame of the last shoot stays (wrapped-2026: 382 of 5,310). Until 5 Dec 2026 the
// fingerprint took the stage's whole markup, hidden scenes included, so a change to one scene's markup marked every frame (wrapped-2026 after
// render b: n3's new tiles marked all 5,220; on show, n3's 330 alone). Files written before then (render a's and b's huellas.txt) compare only
// with files written the same way.
// A still stretch is not always a fault: a card waiting to be read, a slide the script marks «sin animar». Say which ones stay and why.
// Not seen: a canvas that changes only between the points sampled, anything that moves by less than the markup or the pixels show, a change
// to the CSS alone (the style sheet is not in the stage's markup) and a picture re-made under the same file name (an <img>'s src stays the same:
// wrapped-2026's video tiles, written by videos_b.py).
import { spawn } from "node:child_process"; import { mkdtempSync, readFileSync, rmSync } from "node:fs"; import { tmpdir } from "node:os"; import { join, resolve } from "node:path";
const [html0, tj] = process.argv.slice(2);
if (!tj) { console.error("uso: node quieto.mjs <film.html> <tiempos.json> [huellas.txt [huellas-antes.txt]]"); process.exit(1); } const html = resolve(html0), T = JSON.parse(readFileSync(tj, "utf8"));
const total = Math.round(T.orden.reduce((a, e) => a + T.dur[e], 0) * 30), esc = f => T.orden.find(e => f >= Math.round(T.inicio[e] * 30) && f < Math.round((T.inicio[e] + T.dur[e]) * 30)) || "?";
const dir = mkdtempSync(join(tmpdir(), "hu-"));
const ch = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--window-size=1080,1920", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const salir = c => { try { ch.kill("SIGKILL"); } catch {} try { rmSync(dir, { recursive: true, force: true }); } catch {} process.exit(c); };
for (const s of ["SIGTERM", "SIGINT", "SIGHUP"]) process.on(s, () => salir(1));
for (const s of ["uncaughtException", "unhandledRejection"]) process.on(s, e => { console.log("ERROR " + (e?.stack || e)); salir(2); });
const plazo = (p, ms = 30000) => Promise.race([p, new Promise(r => setTimeout(r, ms))]).then(v => { if (v === undefined) { console.log("COLGADO"); salir(3); } return v; });
const wsUrl = await plazo(new Promise(r => { let b = ""; ch.stderr.on("data", d => { b += d; const m = b.match(/ws:\/\/\S+/); if (m) r(m[0]); }); }));
const tabs = await plazo(fetch(`http://127.0.0.1:${new URL(wsUrl).port}/json`).then(r => r.json())); const ws = new WebSocket(tabs.find(t => t.type === "page").webSocketDebuggerUrl); await plazo(new Promise(r => ws.onopen = () => r(true)));
let id = 0; const pend = {}; ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend[m.id]) { pend[m.id](m); delete pend[m.id]; } };
const send = (method, params = {}, ms) => plazo(new Promise(r => { const i = ++id; pend[i] = r; ws.send(JSON.stringify({ id: i, method, params })); }), ms);
await send("Emulation.setDeviceMetricsOverride", { width: 1080, height: 1920, deviceScaleFactor: 1, mobile: false });
await send("Runtime.enable"); await send("Page.enable"); await send("Page.navigate", { url: "file://" + html + "?f=0" }, 30000); await new Promise(r => setTimeout(r, 2500));
const hs = []; const PASO = 60;
for (let f0 = 0; f0 < total; f0 += PASO) {
  const r = await send("Runtime.evaluate", { returnByValue: true, expression: `(() => { window.__vis = window.__vis || function vis(n) { if (n.nodeType === 3) return n.data; if (n.nodeType !== 1) return "";
      if (n.style && n.style.display === "none") return "<hidden>"; let s = "<" + n.tagName; for (const a of n.attributes) s += " " + a.name + "=" + JSON.stringify(a.value); s += ">"; for (const c of n.childNodes) s += vis(c); return s + "</>"; };
    const out = []; const tc = window.__hc || (window.__hc = Object.assign(document.createElement("canvas"), { width: 216, height: 384 })), tx = tc.getContext("2d", { willReadFrequently: true });
    for (let f = ${f0}; f < ${Math.min(total, f0 + PASO)}; f++) { window.__err = null; renderAt(f / 30); let h = 2166136261; const s = window.__vis(document.getElementById("stage")); for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
      for (const c of document.querySelectorAll("canvas")) { if (c.id === "grain" || !c.width || !c.offsetParent && getComputedStyle(c).position !== "fixed" && !c.getClientRects().length) continue; tx.clearRect(0, 0, 216, 384); tx.drawImage(c, 0, 0, 216, 384); const d = tx.getImageData(0, 0, 216, 384).data; for (let i = 0; i < d.length; i += 4) h = Math.imul(h ^ (d[i] << 16 | d[i + 1] << 8 | d[i + 2]), 16777619); }
      out.push((h >>> 0) + (window.__err ? "E" : "")); } return out.join(","); })()` }, 120000);
  if (r.result.exceptionDetails) { console.log("ERROR " + (r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text)); salir(2); }
  hs.push(...r.result.result.value.split(","));
}
if (process.argv[4]) (await import("node:fs")).writeFileSync(process.argv[4], hs.join("\n") + "\n");
if (process.argv[5]) { const old = readFileSync(process.argv[5], "utf8").trim().split(/\s+/), ch = []; hs.forEach((h, i) => { if (h !== old[i]) { if (ch.length && ch[ch.length - 1][1] === i - 1) ch[ch.length - 1][1] = i; else ch.push([i, i]); } });
  console.log(`cambiaron ${ch.reduce((a, [x, y]) => a + y - x + 1, 0)} cuadros de ${hs.length}` + (old.length !== hs.length ? ` (antes eran ${old.length}: los tiempos cambiaron)` : "") + ": " + ch.map(([x, y]) => `${x}-${y} (${esc(x)})`).join(", "));
  if (ch.length === 1 && ch[0][0] === 0 && ch[0][1] === hs.length - 1) console.log("every frame changed: something on every frame (the footer, the grain, a shared background), or the earlier file was written before 5 Dec 2026 with the whole markup (see the top of this file)"); }
console.log(`${hs.length} cuadros; con error: ${hs.filter(h => h.endsWith("E")).length}`);
let n = 0; for (let i = 0; i < hs.length;) { let j = i; while (j + 1 < hs.length && hs[j + 1] === hs[i]) j++; if (j - i + 1 >= 15) { n++; console.log(`quieto ${i}-${j} (${esc(i)}${esc(j) !== esc(i) ? "→" + esc(j) : ""}, ${((j - i + 1) / 30).toFixed(2)} s; empieza a los ${(i / 30 - T.inicio[esc(i)]).toFixed(2)} s de la escena de ${T.dur[esc(i)]} s)`); } i = j + 1; }
if (!n) console.log("ningún tramo quieto de 0.5 s o más");
salir(0);
