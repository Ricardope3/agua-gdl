// Un Chrome sin ventana, con la tarjeta de verdad, para las pruebas del juego (ritmo.mjs, memoria.mjs, costo.mjs e igual.mjs).
// Con --con DIR, todas toman de DIR los archivos de web/ que haya ahí en vez de los de la página: así la prueba no cambia si uno sigue editando, y se puede medir la rama de otro.
import { execFileSync, spawn } from "node:child_process"; import { existsSync, mkdtempSync, readFileSync, readdirSync, rmSync } from "node:fs"; import { tmpdir } from "node:os"; import { join } from "node:path"; import { fileURLToPath } from "node:url";

export const MODOS = { escritorio: { w: 1440, h: 900, dpr: 1 }, telefono: { w: 390, h: 844, dpr: 3, movil: true }, lento: { w: 1440, h: 900, dpr: 1, lento: 4 } };
export const z = (ms) => new Promise((r) => setTimeout(r, ms));
export const opciones = (O, banderas) => { const B = new Set(banderas), a = process.argv.slice(2); for (let i = 0; i < a.length; i++) { const k = a[i].replace(/^--/, ""); O[k] = B.has(k) ? true : a[++i]; } return O; };

const conecta = async (url) => { const s = new WebSocket(url); await new Promise((r, no) => { s.onopen = r; s.onerror = no; }); let id = 0; const espera = new Map();
  s.q = (method, params = {}) => new Promise((r) => { if (s.readyState !== 1) return r({}); espera.set(++id, r); s.send(JSON.stringify({ id, method, params })); }); s.onclose = () => { for (const r of espera.values()) r({}); espera.clear(); };
  s.onmessage = (e) => { const d = JSON.parse(e.data); if (d.id) { espera.get(d.id)?.(d.result || { error: d.error }); espera.delete(d.id); } else for (const f of s.oyen) f(d); }; s.oyen = []; return s; };

// M: un MODO. Devuelve { ev, ws, wsB, avisos, termina, otra }: ev corre algo en la página, avisos junta sus errores, termina cierra todo y otra() abre una página más en el mismo Chrome ({ ev, ws })
export const abreChrome = async (M) => {
  const perfil = mkdtempSync(join(tmpdir(), "juego-")), avisos = []; let ws, wsB;
  const c = spawn(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--remote-debugging-port=0", "--no-first-run", "--hide-scrollbars", "--use-angle=metal", "--enable-gpu", "--mute-audio", "--enable-precise-memory-info", "--autoplay-policy=no-user-gesture-required", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows", "--user-data-dir=" + perfil, `--window-size=${M.w},${M.h}`, "about:blank"], { stdio: "ignore" });
  const termina = async () => { try { ws?.close(); wsB?.close(); } catch { /* ya cerró */ } c.kill(); await z(500); try { rmSync(perfil, { recursive: true, force: true, maxRetries: 5 }); } catch { /* lo borra el sistema */ } };
  try {
    const f = join(perfil, "DevToolsActivePort"); for (let i = 0; !existsSync(f) || !readFileSync(f, "utf8").includes("\n"); i++) { if (i > 200) throw new Error("Chrome no abrió"); await z(100); } const puerto = readFileSync(f, "utf8").split("\n")[0], pide = async (r) => (await fetch(`http://127.0.0.1:${puerto}/json${r}`)).json();
    const prepara = async (ws) => { ws.oyen.push((d) => { if (d.method === "Runtime.exceptionThrown") avisos.push("excepción: " + (d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text).slice(0, 400)); else if (d.method === "Runtime.consoleAPICalled" && ["error", "warning"].includes(d.params.type)) avisos.push("consola: " + d.params.args.map((a) => a.value || a.description).join(" ").slice(0, 300)); else if (d.method === "Log.entryAdded" && ["error", "warning"].includes(d.params.entry.level)) avisos.push("navegador: " + d.params.entry.text.slice(0, 300)); });
    const ev = async (x) => { if (ws.readyState !== 1) throw new Error("Chrome cerró la página"); const r = await ws.q("Runtime.evaluate", { expression: x, awaitPromise: true, returnByValue: true }); if (r?.exceptionDetails) throw new Error((r.exceptionDetails.exception?.description || r.exceptionDetails.text).slice(0, 500)); return r?.result?.value; };
    await ws.q("Page.enable"); await ws.q("Runtime.enable"); await ws.q("Log.enable"); await ws.q("Emulation.setFocusEmulationEnabled", { enabled: true }); await ws.q("Emulation.setDeviceMetricsOverride", { width: M.w, height: M.h, deviceScaleFactor: M.dpr, mobile: !!M.movil }); if (M.movil) await ws.q("Emulation.setTouchEmulationEnabled", { enabled: true, maxTouchPoints: 5 });
    if (M.lento) await ws.q("Emulation.setCPUThrottlingRate", { rate: M.lento }); return ev; };
    ws = await conecta((await pide("")).find((q) => q.type === "page").webSocketDebuggerUrl); wsB = await conecta((await pide("/version")).webSocketDebuggerUrl); const ev = await prepara(ws);
    const otra = async () => { const { targetId } = await wsB.q("Target.createTarget", { url: "about:blank", newWindow: true, width: M.w, height: M.h }), w = await conecta(`ws://127.0.0.1:${puerto}/devtools/page/${targetId}`); return { ws: w, ev: await prepara(w) }; };
    return { ev, ws, wsB, avisos, termina, otra };
  } catch (e) { await termina(); throw e; }
};
const TIPO = { js: "text/javascript; charset=utf-8", css: "text/css; charset=utf-8", html: "text/html; charset=utf-8", json: "application/json; charset=utf-8" };
// los archivos de una carpeta, como «guadalajara-3d.js» → sus bytes
export const lee = (dir) => new Map(dir ? readdirSync(dir, { recursive: true, withFileTypes: true }).filter((q) => q.isFile()).map((q) => { const f = join(q.parentPath, q.name); return [f.slice(join(dir, "/").length), readFileSync(f)]; }) : []);
// los de un commit que son distintos de los de esta carpeta de trabajo (null: en ese commit no existía)
export const deCommit = (commit) => { const raiz = fileURLToPath(new URL("../../../..", import.meta.url)), git = (a, o) => execFileSync("git", ["-C", raiz, ...a], { maxBuffer: 1 << 30, ...o }), F = [...new Set([...git(["diff", "--name-only", "-z", commit, "--", "web"]).toString().split("\0"), ...git(["ls-files", "--others", "--exclude-standard", "-z", "--", "web"]).toString().split("\0")])].filter(Boolean), M = new Map(); if (!F.length) return M;
  const b = git(["cat-file", "--batch"], { input: F.map((f) => `${commit}:${f}\n`).join("") }); let o = 0; for (const f of F) { const n = b.indexOf(10, o), l = b.subarray(o, n).toString(); o = n + 1; if (/ missing$/.test(l)) { M.set(f.slice(4), null); continue; } const t = +l.split(" ").pop(); M.set(f.slice(4), b.subarray(o, o + t)); o += t + 1; } return M; };
// contesta esos archivos en vez del servidor (null: no existe)
export const cambia = async ({ ws }, base, F) => { if (!F.size) return; ws.oyen.push((d) => { if (d.method !== "Fetch.requestPaused") return; const requestId = d.params.requestId, p = decodeURI(new URL(d.params.request.url).pathname).slice(1), f = F.has(p) ? p : p + ".html"; if (!F.has(f)) return ws.q("Fetch.continueRequest", { requestId }); const b = F.get(f); ws.q("Fetch.fulfillRequest", { requestId, responseCode: b ? 200 : 404, responseHeaders: [{ name: "Content-Type", value: TIPO[f.split(".").pop()] || "application/octet-stream" }], body: (b || Buffer.alloc(0)).toString("base64") }); });
  await ws.q("Fetch.enable", { patterns: [...F.keys()].map((f) => ({ urlPattern: `${base}/${f.replace(/\.html$/, "")}*` })) }); };
// abre el juego y espera a que se pueda manejar; devuelve los segundos que tardó
export const abreJuego = async ({ ev, ws }, base) => { const t0 = Date.now(); await ws.q("Page.navigate", { url: base + "/guadalajara-3d#manejar" }); for (let i = 0; i < 900; i++) { await z(100); if (await ev("!!(window.__guia&&__guia.marcha&&__guia.mundo.listo(__guia.yo.x,__guia.yo.y))")) return (Date.now() - t0) / 1000; } throw new Error("el juego no abrió en 90 s"); };
// espera a que ya no falte nada por bajar ni por sembrar
export const reposa = async ({ ev }, ms = 2000) => { for (let i = 0, k = 0, antes; i < 300 && k < 8; i++) { await z(150); const q = await ev(`(()=>{const e=__ciudad.estado(),A=__ciudad.ctx.arboles;return e.faltan||e.crece&&${i}<40?'':[e.losas,e.suelos,e.trazos,A?A.datos().medios:0].join()})()`); k = q && q === antes ? k + 1 : 0; antes = q; } await z(ms); };
