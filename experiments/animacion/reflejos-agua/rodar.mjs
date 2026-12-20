// rodar.mjs <film.html> <tex dir> <variant> <out.mp4> [frames=600] [extra query]: shoots the WebGL canvas in one headless Chrome and pipes PNGs to ffmpeg
import { spawn } from "node:child_process"; import { mkdtempSync } from "node:fs"; import { tmpdir } from "node:os"; import { join } from "node:path";
const [html, texdir, v, out, nf = "600", extra = ""] = process.argv.slice(2);
const dir = mkdtempSync(join(tmpdir(), "ra-"));
const ch = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--hide-scrollbars", "--allow-file-access-from-files", "--enable-webgl", "--ignore-gpu-blocklist", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--window-size=1080,1528", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const wsUrl = await new Promise(r => { let b = ""; ch.stderr.on("data", d => { b += d; const m = b.match(/ws:\/\/\S+/); if (m) r(m[0]); }); });
const port = new URL(wsUrl).port; const tabs = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); const page = tabs.find(t => t.type === "page");
const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let id = 0; const pend = {};
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend[m.id]) { pend[m.id](m); delete pend[m.id]; } };
const send = (method, params = {}) => new Promise(r => { const i = ++id; pend[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async expression => { const r = await Promise.race([send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }), new Promise(r => setTimeout(() => r(null), +(process.env.RA_TIMEOUT || 30000)))]); if (!r) { console.log("COLGADO"); ch.kill("SIGKILL"); process.exit(3); } if (r.result.exceptionDetails) { console.log("ERROR " + (r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text)); ch.kill(); process.exit(2); } return r.result.result.value; };
await send("Runtime.enable"); await send("Page.enable");
await send("Page.navigate", { url: `file://${html}?v=${v}&tex=${encodeURIComponent("file://" + texdir)}${extra ? "&" + extra : ""}` }); await new Promise(r => setTimeout(r, 1500));
const tr = Date.now(); await ev("window.ready"); if (process.env.RA_DEBUG) { console.log("ready", Date.now() - tr, "ms"); let t1 = Date.now(); await ev("renderAt(0); 1"); console.log("draw", Date.now() - t1, "ms"); t1 = Date.now(); const n = await ev("document.getElementById('c').toDataURL('image/png').length"); console.log("png", Date.now() - t1, "ms", n, "chars"); t1 = Date.now(); const n2 = await ev("document.getElementById('c').toDataURL('image/jpeg',.97).length"); console.log("jpeg", Date.now() - t1, "ms", n2, "chars"); }
const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", "60", "-c:v", "png", "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", out], { stdio: ["pipe", "inherit", "inherit"] });
const t0 = Date.now(); const F0 = +(process.env.RA_F0 || 0), STEP = +(process.env.RA_STEP || 1); const CH = 3000000; // a full-size frame is too big for one message: it crosses in pieces

for (let f = 0; f < +nf; f++) { const n = await ev(`renderAt(${F0 + f * STEP}/60); (window.__d = document.getElementById('c').toDataURL('image/png').slice(22)).length`); let d = ""; for (let o = 0; o < n; o += CH) d += await ev(`__d.slice(${o},${o + CH})`); if (!ff.stdin.write(Buffer.from(d, "base64"))) await new Promise(r => ff.stdin.once("drain", r)); }
ff.stdin.end(); await new Promise(r => ff.on("close", r)); console.log(`ok ${nf} frames ${((Date.now() - t0) / 1000).toFixed(0)} s`); ch.kill(); process.exit(0);
