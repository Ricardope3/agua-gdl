// rodar-x.mjs <html> <outdir> <framesfile> [escala]: un Chrome para muchos cuadros (rodar-h.mjs con opciones). Lo usan rodar-rapido.py y banco/banco.py.
// GPU=1 quita --disable-gpu y pide ANGLE sobre Metal; FMT=jpeg toma JPEG (calidad Q, 95 por omisión); INFO=1 imprime el renderer de WebGL.
// Imprime «ms <f> <milisegundos>» por cuadro. Toda llamada a Chrome tiene plazo (el 2 dic un toDataURL sin plazo se colgó 2 h):
// si una pasa de 20 s imprime «COLGADO <f>» y sale con 3; el que llama toma ese cuadro de otra forma.
import { spawn } from "node:child_process"; import { mkdtempSync, writeFileSync, readFileSync, rmSync } from "node:fs"; import { tmpdir } from "node:os"; import { join } from "node:path";
const [html, out, list, esc = "1"] = process.argv.slice(2); const frames = readFileSync(list, "utf8").trim().split(/\s+/).filter(Boolean).map(Number);
const GPU = process.env.GPU === "1", FMT = process.env.FMT || "png", Q = +(process.env.Q || 95), PLAZO = 20000;
const gpu = GPU ? ["--use-angle=metal", "--enable-gpu-rasterization", "--ignore-gpu-blocklist"] : ["--disable-gpu"];
const dir = mkdtempSync(join(tmpdir(), "fs-"));
const ch = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", ...gpu, "--hide-scrollbars", "--allow-file-access-from-files", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--window-size=1920,1080", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
let actual = "inicio";
const salir = c => { try { ch.kill("SIGKILL"); } catch {} try { rmSync(dir, { recursive: true, force: true }); } catch {} process.exit(c); };
const plazo = (p, ms = PLAZO) => Promise.race([p, new Promise(r => setTimeout(r, ms))]).then(v => { if (v === undefined) { console.log("COLGADO " + actual); salir(3); } return v; });
const wsUrl = await plazo(new Promise(r => { let b = ""; ch.stderr.on("data", d => { b += d; const m = b.match(/ws:\/\/\S+/); if (m) r(m[0]); }); }));
const port = new URL(wsUrl).port; const tabs = await plazo(fetch(`http://127.0.0.1:${port}/json`).then(r => r.json())); const page = tabs.find(t => t.type === "page");
const ws = new WebSocket(page.webSocketDebuggerUrl); await plazo(new Promise(r => ws.onopen = () => r(true)));
let id = 0; const pend = {}; const errs = [];
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend[m.id]) { pend[m.id](m); delete pend[m.id]; } else if (m.method === "Runtime.exceptionThrown") errs.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text); };
const send = (method, params = {}, ms) => plazo(new Promise(r => { const i = ++id; pend[i] = r; ws.send(JSON.stringify({ id: i, method, params })); }), ms);
await send("Emulation.setDeviceMetricsOverride", { width: 1920, height: 1080, deviceScaleFactor: +esc, mobile: false });
await send("Runtime.enable"); await send("Page.enable"); await send("Page.navigate", { url: "file://" + html + "?f=0" }, 30000); await new Promise(r => setTimeout(r, 3000));
if (process.env.INFO) { const g = await send("Runtime.evaluate", { expression: "(() => { const c = document.createElement('canvas').getContext('webgl'); const d = c && c.getExtension('WEBGL_debug_renderer_info'); return d ? c.getParameter(d.UNMASKED_RENDERER_WEBGL) : 'sin webgl'; })()" }); console.log("gl " + g.result.result.value); }
for (const f of frames) {
  const t0 = Date.now(); actual = f;
  const r = await send("Runtime.evaluate", { expression: `renderAt(${f}/30); new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))`, awaitPromise: true });
  if (r.result.exceptionDetails) errs.push(`f${f}: ` + (r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text));
  const p = { format: FMT, clip: { x: 0, y: 0, width: 1920, height: 1080, scale: 1 } }; if (FMT === "jpeg") p.quality = Q;
  const m = await send("Page.captureScreenshot", p);
  writeFileSync(join(out, String(f).padStart(6, "0") + (FMT === "jpeg" ? ".jpg" : ".png")), Buffer.from(m.result.data, "base64"));
  console.log(`ms ${f} ${Date.now() - t0}`);
}
if (errs.length) console.log("ERRORES:\n" + [...new Set(errs)].slice(0, 10).join("\n"));
salir(0);
