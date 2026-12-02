// rodar.mjs <html> <outdir> <framesfile>: one headless Chrome, renderAt(f/30) per frame, PNG via CDP
import { spawn } from "node:child_process"; import { mkdtempSync, writeFileSync, readFileSync } from "node:fs"; import { tmpdir } from "node:os"; import { join } from "node:path";
const [html, out, list] = process.argv.slice(2); const frames = readFileSync(list, "utf8").trim().split(/\s+/).map(Number);
const dir = mkdtempSync(join(tmpdir(), "fs-"));
const ch = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--disable-gpu", "--hide-scrollbars", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--window-size=1080,1920", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const wsUrl = await new Promise(r => { let b = ""; ch.stderr.on("data", d => { b += d; const m = b.match(/ws:\/\/\S+/); if (m) r(m[0]); }); });
const port = new URL(wsUrl).port; const tabs = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); const page = tabs.find(t => t.type === "page");
const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let id = 0; const pend = {}; ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend[m.id]) { pend[m.id](m); delete pend[m.id]; } };
const send = (method, params = {}) => new Promise(r => { const i = ++id; pend[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
await send("Emulation.setDeviceMetricsOverride", { width: 1080, height: 1920, deviceScaleFactor: 1, mobile: false });
await send("Page.enable"); await send("Page.navigate", { url: "file://" + html + "?f=0" }); await new Promise(r => setTimeout(r, 1500));
for (const f of frames) {
  await send("Runtime.evaluate", { expression: `renderAt(${f}/30); new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))`, awaitPromise: true });
  const m = await send("Page.captureScreenshot", { format: "png", clip: { x: 0, y: 0, width: 1080, height: 1920, scale: 1 } });
  writeFileSync(join(out, String(f).padStart(6, "0") + ".png"), Buffer.from(m.result.data, "base64"));
}
ch.kill(); process.exit(0);
