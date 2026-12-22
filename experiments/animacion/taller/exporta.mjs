/* exporta.mjs: lo lanza servidor.mjs con un trabajo en JSON por la entrada. Abre la película en un Chrome sin ventana, le pone los ajustes,
   toma cada cuadro y lo pasa a ffmpeg. Un cuadro colgado termina el trabajo con su número; no lo deja esperando. Si el taller se apaga, también termina. */
import { spawn } from "node:child_process"; import { writeFileSync, writeSync, renameSync, unlinkSync } from "node:fs"; import { chrome, esta } from "./chrome.mjs";
process.stdin.setEncoding("utf8"); let s = ""; for await (const c of process.stdin) s += c;   // con setEncoding, una letra con acento partida en dos trozos no se rompe
const J = JSON.parse(s), di = o => { try { writeSync(1, JSON.stringify(o) + "\n"); } catch { if (!o.error) fin(1); } }, parcial = J.salida.replace(/\.(mp4|png)$/, ".parcial.$1"); let C = null, ff = null;
const fin = (c, error) => { if (error) di({ error }); C?.cierra(); try { ff?.kill("SIGKILL"); } catch {} if (c) try { unlinkSync(parcial); } catch {} process.exit(c); };
for (const x of ["SIGTERM", "SIGINT", "SIGHUP"]) process.on(x, () => fin(1)); for (const x of ["uncaughtException", "unhandledRejection"]) process.on(x, e => fin(1, String(e?.message || e)));
const FFMPEG = J.tipo === "png" ? "" : esta(process.env.FFMPEG || "/opt/homebrew/bin/ffmpeg", "ffmpeg", "FFMPEG");
C = await chrome({ w: J.w, h: J.h, escala: J.escala }); await C.va(J.url, "window.__taller && __taller.lista"); await C.ev("__taller.lista");
const mal = await C.ev(`JSON.stringify(__taller.carga(${JSON.stringify(J.estado || {})}))`); if (mal !== "[]") throw new Error("Estos ajustes ya no existen en la película: " + mal);
await C.imagenes(); const n = J.tipo === "png" ? 1 : Math.max(1, Math.round((J.a - J.de) * J.fps)); di({ total: n });
const toma = async i => { C.donde = `en el cuadro ${i}`; const e = await C.ev(`(async () => { const r = __taller.pinta(${J.de + i / J.fps}); await Promise.all(window.__listo || []); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); return r.err || ""; })()`); if (e) throw new Error(`Cuadro ${i}: ${String(e).split("\n")[0]}`);
  const m = await C.manda("Page.captureScreenshot", J.tipo === "png" ? { format: "png" } : { format: "jpeg", quality: 96 }); if (!m.result?.data) throw new Error(`Chrome no dio el cuadro ${i}`); return Buffer.from(m.result.data, "base64"); };
if (J.tipo === "png") { writeFileSync(parcial, await toma(0)); renameSync(parcial, J.salida); di({ hecho: 1 }); fin(0); }
ff = spawn(FFMPEG, ["-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", String(J.fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", parcial], { stdio: ["pipe", "ignore", "pipe"] });
let fe = "", todos = false; ff.stderr.setEncoding("utf8").on("data", d => { fe = (fe + d).slice(-800); }); ff.on("error", e => fin(1, "ffmpeg: " + e.message)); ff.stdin.on("error", () => {});
const acabo = new Promise(r => ff.on("close", c => c === 0 && todos ? r() : fin(1, "ffmpeg: " + (fe.trim() || "terminó antes de tiempo"))));   // «close» llega cuando su mensaje ya está completo; si se cae a medio video, tampoco se queda esperando
for (let i = 0; i < n; i++) { if (!ff.stdin.write(await toma(i))) await new Promise(r => ff.stdin.once("drain", r)); di({ hecho: i + 1 }); }
todos = true; ff.stdin.end(); await acabo; ff = null; renameSync(parcial, J.salida); fin(0);
