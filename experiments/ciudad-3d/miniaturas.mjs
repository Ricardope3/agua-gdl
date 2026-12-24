// La foto de cada lugar en el cajón «Explorar» de /guadalajara-3d: abre el mapa, va a la vista de cada botón y la guarda en web/img/mapa-3d/NOMBRE.webp (320 × 200).
//   node experiments/ciudad-3d/miniaturas.mjs --base http://localhost:7100              las que faltan
//   --solo catedral,udg   esas, aunque ya estén      --todas   todas otra vez      --parte 1/3   un tercio, para correr tres a la vez
// Las de un lugar que cambió no se rehacen solas. Míralas antes de subirlas.
import { existsSync, mkdirSync, writeFileSync } from "node:fs"; import { join } from "node:path"; import { abreChrome, opciones, reposa, z } from "./juego/pruebas/chrome.mjs";
const O = opciones({ base: "http://localhost:7100", solo: "", todas: false, parte: "1/1" }, ["todas"]), DIR = new URL("../../web/img/mapa-3d", import.meta.url).pathname; mkdirSync(DIR, { recursive: true });
const X = await abreChrome({ w: 960, h: 600, dpr: 1 }), { ev, ws } = X; let mal = 0, n = 0;
try { await ws.q("Page.navigate", { url: O.base + "/guadalajara-3d" }); for (let i = 0; i < 400 && !await ev("!!(window.__ciudad&&__ciudad.estado().vida)"); i++) { if (X.avisos.some((a) => a.startsWith("excepción"))) throw new Error(X.avisos[0]); await z(100); }
  // sólo el dibujo, a toda la ventana; los menús siguen en la página para poder tocarlos
  await ev(`(()=>{const s=document.createElement("style");s.textContent="body>.wrap,#escena>:not(#lienzo){visibility:hidden!important}#escena{position:fixed!important;inset:0;height:100vh!important;z-index:9999}";document.head.append(s);return 1})()`); await z(800);
  const [k, m] = O.parte.split("/").map(Number), todas = await ev(`[...document.querySelectorAll("#lugares [data-vista]")].map((b)=>b.dataset.vista)`), van = (O.solo ? O.solo.split(",") : todas.filter((v) => O.todas || !existsSync(join(DIR, v + ".webp")))).filter((_, i) => i % m === k - 1);
  for (const v of van) { X.tope(60); if (!await ev(`(()=>{const b=document.querySelector('#lugares [data-vista="${v}"]');b?.click();return !!b})()`)) { mal++; console.log("✗", v, "sin botón"); continue; }
    for (let i = 0; i < 80 && await ev("!!__ciudad.ctx.vuelo"); i++) await z(100);
    // de frente, sin correrse por la leyenda, y más cerca las que se ven desde muy alto, para que se reconozcan en chico
    await ev(`(()=>{const C=__ciudad;C.vuela("${v}",1);return 1})()`); await z(200); await ev("(()=>{const c=__ciudad.cam;if(c.d>900)c.d*=.5;__ciudad.pinta();return 1})()"); await reposa(X, v === "simi" ? 3500 : 700);
    const { data } = await ws.q("Page.captureScreenshot", { format: "webp", quality: 72, clip: { x: 0, y: 0, width: 960, height: 600, scale: 1 / 3 } }); if (!data) { mal++; console.log("✗", v, "sin foto"); continue; } writeFileSync(join(DIR, v + ".webp"), Buffer.from(data, "base64")); n++; }
  console.log(`${mal ? "✗" : "✓"} ${n} fotos, ${mal} con problemas`); } catch (e) { mal++; console.log("✗", e.message); } finally { await X.termina(); } process.exit(mal ? 1 : 0);
