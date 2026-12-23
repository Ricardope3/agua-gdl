// Sirve la página de prueba con el visor de /guadalajara-3d leído de web/ y modificado solo en memoria.
// node servidor.mjs VIAJES.json [puerto]
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { join, normalize, extname } from "node:path";
const aqui = fileURLToPath(new URL(".", import.meta.url)), web = join(aqui, "../../../web"), [viajes, puerto = "7155"] = process.argv.slice(2);
const cambia = (t, pares) => pares.reduce((s, [a, b]) => { if (s.split(a).length !== 2) throw new Error("el visor cambió, no encuentro una sola vez: " + a); return s.replace(a, () => b); }, t);
const visor = async () => cambia(await readFile(join(web, "guadalajara-3d.js"), "utf8"), [
  ['const chico = matchMedia("(max-width: 760px), (pointer: coarse)").matches;', "const chico = false;"],
  ["// faroles: puntos de luz sobre las calles\n", "if (window.__sobre) { window.__sobre({ gl, vp, ojo, noche, ejes, pixel, cam, altura, alto: lienzo.height, ancho: lienzo.width }); }\n"],
  ["const cuadro = (t) => { requestAnimationFrame(cuadro);", "const cuadro = (t) => { if (window.__manual) return; requestAnimationFrame(cuadro);"],
  ["dibuja: (t) => pinta(t),", "cuadro: (n) => { noche = nocheA = n; const t = performance.now(); coloca(); reparte(); const c = pinta(t); return { faltan, crece: c }; }, mide,"],
]);
const pagina = async () => cambia(await readFile(join(web, "guadalajara-3d.html"), "utf8"), [
  ['<script src="/guadalajara-3d.js"></script>', await readFile(join(aqui, "encima.html"), "utf8") + '<script>window.__manual = true</script><script src="/visor.js"></script><script src="/camiones.js"></script>'],
]);
const tipo = { ".js": "text/javascript", ".json": "application/json", ".css": "text/css", ".webp": "image/webp", ".svg": "image/svg+xml", ".html": "text/html", ".woff2": "font/woff2" };
createServer(async (q, r) => {
  try {
    const u = decodeURIComponent(new URL(q.url, "http://x").pathname); let d, t = tipo[extname(u)] || "application/octet-stream";
    if (u === "/") { d = await pagina(); t = "text/html"; } else if (u === "/visor.js") d = await visor(); else if (u === "/camiones.js") d = await readFile(join(aqui, "camiones.js")); else if (u === "/viajes.json") d = await readFile(viajes);
    else { const f = normalize(join(web, u)); if (!f.startsWith(normalize(web))) throw new Error("fuera"); d = await readFile(f); }
    r.writeHead(200, { "content-type": t + (t.startsWith("text") ? "; charset=utf-8" : "") }); r.end(d);
  } catch (e) { r.writeHead(404); r.end(String(e.message)); }
}).listen(+puerto, "127.0.0.1", () => console.log("http://localhost:" + puerto));
