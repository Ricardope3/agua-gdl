// Filtra fotos/ con un ajuste de Taller y dibuja cada estilo en cuatro momentos. Uso: node vistas.mjs ["../taller/ajustes/grano/Talavera suave.json"]
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
import { abreChrome } from "../../../.claude/skills/guiones/video/chrome.mjs";
const A = path.dirname(fileURLToPath(import.meta.url)), RAIZ = path.dirname(A), aj = JSON.parse(fs.readFileSync(path.resolve(A, process.argv[2] || "../taller/ajustes/grano/Talavera suave.json"))).cambios;
const TIPO = { ".html": "text/html", ".js": "text/javascript", ".png": "image/png", ".jpg": "image/jpeg" };
const s = http.createServer((q, r) => { const p = path.join(RAIZ, decodeURIComponent(new URL(q.url, "http://x").pathname)); if (!p.startsWith(RAIZ + path.sep) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": TIPO[path.extname(p)] || "application/octet-stream" }); fs.createReadStream(p).pipe(r); });
await new Promise(ok => s.listen(0, "127.0.0.1", ok)); const U = `http://127.0.0.1:${s.address().port}`;
const n = await abreChrome("vistas", ["--enable-webgl", "--ignore-gpu-blocklist", "--use-angle=metal", "--enable-gpu"]);
const foto = async f => fs.writeFileSync(f, Buffer.from((await n.P("Page.captureScreenshot", { format: "jpeg", quality: 93 })).data, "base64"));
for (const x of ["cubeta", "pozo", "calle", "lavadero"]) { await n.va(`${U}/filtro-grano/film.html?foto=${encodeURIComponent(`${U}/estilo-dia/fotos/${x}.png`)}`); await n.evalua("ready", x);
  await n.evalua(`(()=>{const o={GRANO,LUZ,COLOR};for(const [k,v] of Object.entries(${JSON.stringify(aj)})){const [a,b]=k.split(".");if(!(b in o[a]))throw Error(k);o[a][b]=v}renderAt(0)})()`, "ajuste"); await foto(`${A}/fotos/${x}-grano.jpg`); }
await n.va(`${U}/estilo-dia/estilos.html`);
for (const e of "ABCDE") for (const i of [0, 1, 2, 3]) { console.log(await n.evalua(`pinta("${e}",${i})`, e + i)); await foto(`${A}/salida/${e}${i + 1}.jpg`); }
if (n.errores.length) console.log(n.errores); await n.cierra(); n.limpia(); s.close(); process.exit(0);
