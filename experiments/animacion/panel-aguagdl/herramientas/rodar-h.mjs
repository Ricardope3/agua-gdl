// rodar-h.mjs <html> <outdir> <framesfile> [escala]: como wrapped-animation/herramientas/rodar.mjs, en 1920×1080 (escala 2 = 4K)
import { spawn } from "node:child_process"; import { mkdtempSync, writeFileSync, readFileSync } from "node:fs"; import { tmpdir } from "node:os"; import { join } from "node:path";
const [html, out, list, esc = "1"] = process.argv.slice(2); const frames = readFileSync(list, "utf8").trim().split(/\s+/).map(Number);
const dir = mkdtempSync(join(tmpdir(), "fs-"));
const ch = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--window-size=1920,1080", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const wsUrl = await new Promise(r => { let b = ""; ch.stderr.on("data", d => { b += d; const m = b.match(/ws:\/\/\S+/); if (m) r(m[0]); }); });
const port = new URL(wsUrl).port; const tabs = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); const page = tabs.find(t => t.type === "page");
const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let id = 0; const pend = {}; const errs = [];
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend[m.id]) { pend[m.id](m); delete pend[m.id]; } else if (m.method === "Runtime.exceptionThrown") errs.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text); };
const send = (method, params = {}) => new Promise(r => { const i = ++id; pend[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
await send("Emulation.setDeviceMetricsOverride", { width: 1920, height: 1080, deviceScaleFactor: +esc, mobile: false });
await send("Runtime.enable"); await send("Page.enable"); await send("Page.navigate", { url: "file://" + html + "?f=0" }); await new Promise(r => setTimeout(r, 3000));
for (const f of frames) {
  const r = await send("Runtime.evaluate", { expression: `renderAt(${f}/30); new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))`, awaitPromise: true });
  if (r.result.exceptionDetails) errs.push(`f${f}: ` + (r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text));
  // a 4K, b21 (fotos con zoom) deja colgada la captura sin error: tras 20 s sale con 3 y la nombra, y el que llama la toma con shoot.sh
  const m = await Promise.race([send("Page.captureScreenshot", { format: "png", clip: { x: 0, y: 0, width: 1920, height: 1080, scale: 1 } }), new Promise(r => setTimeout(r, 20000))]);
  if (!m) { console.log("COLGADO " + f); ch.kill("SIGKILL"); process.exit(3); }
  writeFileSync(join(out, String(f).padStart(6, "0") + ".png"), Buffer.from(m.result.data, "base64"));
}
if (errs.length) console.log("ERRORES:\n" + [...new Set(errs)].slice(0, 10).join("\n"));
ch.kill(); process.exit(0);
