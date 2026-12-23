/* Un Chrome sin ventana, propio, con plazo en cada llamada. Lo usan exporta.mjs y las dos pruebas. Solo cierra el que abrió.
   Habla con él por una tubería (fd 3 y 4) y no por WebSocket: el de node corta la conexión con mensajes de más de 4 MB, y un cuadro al doble de tamaño pesa más que eso. */
import { spawn } from "node:child_process"; import { mkdtempSync, rmSync, existsSync } from "node:fs"; import { tmpdir } from "node:os"; import { join } from "node:path";
export const esta = (f, que, variable) => { if (f.includes("/") && !existsSync(f)) throw new Error(`No encontré ${que} en ${f}. Prende el taller diciéndole dónde está: ${variable}=…`); return f; };
/* Si el proceso termina antes de tiempo, los que sigan abiertos se cierran y se borra su perfil. */
const abiertos = new Set(); process.on("exit", () => { for (const c of [...abiertos]) c(); });
export async function chrome({ w, h, escala = 1, plazo: P = 30000 }) {
  for (const s of ["SIGINT", "SIGTERM", "SIGHUP"]) if (!process.listenerCount(s)) process.on(s, () => process.exit(1));
  const exe = esta(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "Chrome", "CHROME"), dir = mkdtempSync(join(tmpdir(), "taller-")), C = { donde: "al abrir" }, pend = new Map(); let id = 0, sesion, murio = false, trozos = [];
  const ch = spawn(exe, ["--headless=new", "--hide-scrollbars", "--mute-audio", "--allow-file-access-from-files", "--remote-debugging-pipe", `--user-data-dir=${dir}`, `--window-size=${w},${h}`, "about:blank"], { stdio: ["ignore", "ignore", "ignore", "pipe", "pipe"] }), manda = ch.stdio[3], llega = ch.stdio[4];
  abiertos.add(C.cierra = () => { abiertos.delete(C.cierra); try { ch.kill("SIGKILL"); } catch {} try { rmSync(dir, { recursive: true, force: true, maxRetries: 3 }); } catch {} });
  const plazo = (p, ms = P) => { let r; return Promise.race([p, new Promise((_, no) => { r = setTimeout(() => no(new Error(`Chrome no contestó ${C.donde}`)), ms); })]).finally(() => clearTimeout(r)); };
  const seFue = () => { murio = true; for (const p of pend.values()) p.no(new Error(`Chrome se cerró ${C.donde}`)); pend.clear(); }; ch.on("exit", seFue); ch.on("error", seFue); manda.on("error", seFue); llega.on("error", seFue);
  /* cada mensaje es un JSON que termina en un byte cero; uno grande llega en muchos trozos */
  llega.on("data", d => { for (let i; (i = d.indexOf(0)) >= 0; d = d.subarray(i + 1)) { trozos.push(d.subarray(0, i)); const m = JSON.parse(Buffer.concat(trozos).toString()); trozos = []; pend.get(m.id)?.si(m); pend.delete(m.id); } if (d.length) trozos.push(d); });
  C.manda = (method, params = {}, ms) => plazo(new Promise((si, no) => { if (murio) return no(new Error(`Chrome se cerró ${C.donde}`)); pend.set(++id, { si, no }); manda.write(JSON.stringify({ id, method, params, sessionId: sesion }) + "\0"); }), ms);
  try {
    for (let i = 0; !sesion; i++) { const t = (await C.manda("Target.getTargets")).result?.targetInfos?.find(t => t.type === "page"); if (t) sesion = (await C.manda("Target.attachToTarget", { targetId: t.targetId, flatten: true })).result.sessionId; else if (i > 200) throw new Error("Chrome no abrió ninguna página."); else await new Promise(r => setTimeout(r, 50)); }
    C.ev = async (expression, ms) => { const r = await C.manda("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }, ms), x = r.result?.exceptionDetails; if (x) throw new Error(x.exception?.description || x.text); return r.result?.result?.value; };
    C.va = async (url, listo) => { await C.manda("Page.navigate", { url }); for (let i = 0; ; i++) { if (await C.ev(`!!(document.readyState === "complete" && location.href !== "about:blank" && (${listo}))`).catch(() => false)) return; if (murio) throw new Error("Chrome se cerró al abrir la película."); if (i > 300) throw new Error("La película no abrió."); await new Promise(r => setTimeout(r, 100)); } };
    /* todas las imágenes, también las de los fondos en CSS, decodificadas antes del primer cuadro */
    C.imagenes = () => C.ev(`(async () => { const u = new Set([...document.querySelectorAll("img[src]")].map(i => i.src)); document.querySelectorAll("[style*='url(']").forEach(n => { for (const m of n.getAttribute("style").matchAll(/url\\((['"]?)(.*?)\\1\\)/g)) if (!m[2].startsWith("data:")) u.add(new URL(m[2].replace(/&quot;/g, ""), location.href).href); }); await Promise.all([...u].map(s => { const i = new Image(); i.src = s; return i.decode().catch(() => {}); })); await document.fonts.ready; })()`, 60000);
    await C.manda("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: escala, mobile: false }); await C.manda("Page.enable");
    return C;
  } catch (e) { C.cierra(); throw e; } }
