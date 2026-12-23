/* Taller: el editor local de las animaciones de Agua GDL.   node experiments/animacion/taller/servidor.mjs   →  http://localhost:7140
   Solo escucha en esta máquina. Nunca escribe en una película: la lee, le cambia en memoria los «const» del principio de renglón por «let»
   (así cualquier número se puede mover en vivo), le agrega adaptadores.js y puente.js, y la sirve en /peli/. Escribe nada más en ajustes/, fotos/ y salidas/, y lo que escoges para cada Día, junto a sus tomas (dias.mjs; ahí armar.py deja también su .cache). */
import { createServer } from "node:http"; import { pipeline } from "node:stream"; import { readFile, writeFile, readdir, mkdir, unlink, rename, realpath, stat } from "node:fs/promises"; import { createReadStream, readFileSync, existsSync } from "node:fs";
import { join, resolve, extname, dirname, sep } from "node:path"; import { fileURLToPath } from "node:url"; import { spawn } from "node:child_process"; import { createHash, randomUUID } from "node:crypto"; import { tmpdir } from "node:os";
import { FOTOS, PLACAS, apodo, consulta, todas } from "./catalogo.mjs"; import { dias } from "./dias.mjs";

const AQUI = dirname(fileURLToPath(import.meta.url)), ANIM = resolve(AQUI, ".."), REPO = resolve(ANIM, "../.."), PUERTO = +(process.env.PORT || 7140);
const TIPO = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".mjs": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".json": "application/json; charset=utf-8", ".svg": "image/svg+xml",
  ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif", ".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".mp4": "video/mp4", ".mov": "video/mp4", ".m4v": "video/mp4", ".webm": "video/webm" };
const IMAGEN = new Set([".png", ".jpg", ".jpeg", ".webp", ".svg", ".gif"]);
const HUESPED = new Set([`localhost:${PUERTO}`, `127.0.0.1:${PUERTO}`]);

/* ---------- la película, preparada en memoria ---------- */
/* Los nombres que declara un «const a = …, b = …» del principio de un renglón: con ellos el taller arma «Todos los valores». */
function nombres(js) { const out = [];
  for (const m of js.matchAll(/^(?:const|let|var) /gm)) { let i = m.index + m[0].length, n = 0, esperando = true;
    for (; i < js.length && n < 4000; i++, n++) { const c = js[i];
      if (esperando) { const id = /^\s*([A-Za-z_$][\w$]*)\s*=/.exec(js.slice(i, i + 80)); if (!id) break; out.push(id[1]); i += id[0].length - 1; esperando = false; continue; }
      if (c === '"' || c === "'" || c === "`") { const q = c; for (i++; i < js.length && js[i] !== q; i++) if (js[i] === "\\") i++; continue; }
      if ("([{".includes(c)) { let h = 1; for (i++; i < js.length && h; i++) { const d = js[i]; if (d === '"' || d === "'" || d === "`") { for (i++; i < js.length && js[i] !== d; i++) if (js[i] === "\\") i++; } else if ("([{".includes(d)) h++; else if (")]}".includes(d)) h--; } i--; continue; }
      if (c === ",") esperando = true; else if (c === ";" || c === "\n") break; } }
  return out; }
const suelta = js => js.replace(/^const /gm, "let ");
async function pelicula(ruta, p) {
  let html = await readFile(ruta, "utf8"); const nom = [], huella = createHash("sha1").update(html);   // huella: con ella el taller sabe si la película cambió desde tus ajustes
  html = html.replaceAll(`file://${REPO}/`, "/repo/");
  html = html.replace(/(<script)([^>]*)(>)([\s\S]*?)(<\/script>)/g, (todo, a, at, b, js, z) => { if (/\ssrc=/.test(at)) { const s = /src="([^":?]+)"/.exec(at); if (s) { const f = resolve(dirname(ruta), s[1]); if (existsSync(f)) { const x = readFileSync(f, "utf8"); nom.push(...nombres(x)); huella.update(x); } } return todo; }
    if (/type="(?!module|text\/javascript)/.test(at)) return todo; nom.push(...nombres(js)); return a + at + b + suelta(js) + z; });
  const cabeza = `<script>window.__ERR=[];addEventListener("error",e=>__ERR.push(e.message||("no carga "+(e.target.src||e.target.href||e.target.tagName))),true);addEventListener("unhandledrejection",e=>__ERR.push(String(e.reason)));</script>`;
  const cola = `<script>window.__TALLER=${JSON.stringify({ id: p.id, ad: p.ad, w: p.w, h: p.h, fps: p.fps || 30, version: huella.digest("hex").slice(0, 12), nombres: [...new Set(nom)] }).replace(/</g, "\\u003c")};</script><script src="/taller/adaptadores.js"></script><script src="/taller/puente.js"></script>`;
  html = /<meta charset[^>]*>/i.test(html) ? html.replace(/<meta charset[^>]*>/i, m => m + cabeza) : cabeza + html;
  const fin = html.lastIndexOf("</html>"); return fin < 0 ? html + cola : html.slice(0, fin) + cola + html.slice(fin); }

/* ---------- archivos: solo de estas carpetas, y nunca por un enlace que salga de ellas ---------- */
const limpio = s => { try { s = decodeURIComponent(s); } catch { return null; } return s.includes("\0") || s.split("/").some(x => x === ".." || x === ".") ? null : s; };
async function dentro(base, rel) { try { const b = await realpath(base), r = await realpath(join(base, rel)); return r === b || r.startsWith(b + sep) ? r : null; } catch { return null; } }
async function busca(url, q) {
  if (url === "/" || url === "/index.html") return { f: join(AQUI, "index.html") };
  let m;
  if (m = /^\/taller\/([\w.-]+\.(?:js|mjs|css|svg))$/.exec(url)) return { f: await dentro(AQUI, m[1]) };
  if (m = /^\/placas\/(params\.json|[a-z0-9]+\.png)$/.exec(url)) return { f: await dentro(PLACAS, m[1]) };
  if (m = /^\/fotos\/([a-z0-9-]+\.png)$/.exec(url)) return { f: await dentro(FOTOS, m[1]) };
  if (m = /^\/dias\/([\w.\/-]+)$/.exec(url)) return D.archivo(m[1]);
  if (m = /^\/salidas\/([\w.-]+\.(?:mp4|png))$/.exec(url)) return { f: await dentro(join(AQUI, "salidas"), m[1]) };
  if (m = /^\/peli\/(.+)$/.exec(url)) { const rel = limpio(m[1]); if (!rel || rel.split("/").some(x => x.startsWith("."))) return {}; const f = await dentro(ANIM, rel); return { f, peli: todas().find(p => p.archivo === rel && (!p.v || String(p.v) === (q.get("v") || "1")) && (!p.foto || q.get("foto") === "/fotos/" + p.foto)), js: extname(rel) === ".js" }; }
  if (m = /^\/repo\/(.+)$/.exec(url)) { const rel = limpio(m[1]); if (!rel) return {}; const ok = /^(web|experiments)\//.test(rel) || /^\.claude\/worktrees\/[\w-]+\/experiments\//.test(rel); if (!ok || !IMAGEN.has(extname(rel).toLowerCase())) return {}; return { f: await dentro(REPO, rel) }; }
  return {}; }

/* ---------- ajustes guardados: ajustes/<película>/<nombre>.json ---------- */
const NOMBRE = /^[\p{L}\p{N}][\p{L}\p{N} ._-]{0,59}$/u, esPeli = id => todas().some(p => p.id === id), esCajon = id => id === "grano" || esPeli(id);   // las fotos comparten sus ajustes guardados: ajustes/grano/
async function ajustes(id) { try { const d = join(AQUI, "ajustes", id), l = (await readdir(d)).filter(x => x.endsWith(".json")); return Promise.all(l.map(async x => ({ nombre: x.slice(0, -5), fecha: (await stat(join(d, x))).mtimeMs }))).then(a => a.sort((p, q) => q.fecha - p.fecha)); } catch { return []; } }

/* ---------- fotos: la ventana las manda ya en PNG y a su tamaño; la que Chrome no sabe abrir (HEIC) pasa antes por sips ---------- */
const FIRMA = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
async function bytes(req, tope) { const l = []; let n = 0; for await (const c of req) { n += c.length; if (n > tope) throw new Error("La foto pesa demasiado."); l.push(c); } return Buffer.concat(l); }
async function guardaFoto(nombre, b) { if (!b.subarray(0, 8).equals(FIRMA)) return null; const base = apodo(nombre); await mkdir(FOTOS, { recursive: true });
  for (let i = 1; ; i++) { const x = base + (i > 1 ? "-" + i : ""); try { await writeFile(join(FOTOS, x + ".png"), b, { flag: "wx" }); return "foto-" + x; } catch (e) { if (e.code !== "EEXIST") throw e; } } }
async function convierte(b) { const t = join(tmpdir(), "taller-" + randomUUID()), e = t + ".img", s = t + ".jpg"; try { await writeFile(e, b); const c = await new Promise(si => { const h = spawn("/usr/bin/sips", ["-s", "format", "jpeg", "-s", "formatOptions", "best", e, "--out", s], { stdio: "ignore", timeout: 30000 }); h.on("close", si); h.on("error", () => si(1)); }); return c === 0 && existsSync(s) ? await readFile(s) : null; } finally { for (const f of [e, s]) await unlink(f).catch(() => {}); } }

/* ---------- exportar: un trabajo a la vez ---------- */
let trabajo = null; const dados = new Set();   // dados: los nombres que ya usó, para que dos salidas en el mismo segundo no compartan archivo
function exporta(b) { const p = todas().find(x => x.id === b.pelicula), n = ++exporta.n; const sello = new Date().toLocaleString("sv-SE").replace(/[-: ]/g, "").slice(2, 14);
  const base = `${p.id}${b.escena ? "-" + String(b.escena).replace(/[^\w-]/g, "") : ""}-${sello}`; let nombre; for (let i = 1; !nombre || dados.has(nombre) || existsSync(join(AQUI, "salidas", nombre)); i++) nombre = `${base}${i > 1 ? "-" + i : ""}.${b.tipo === "png" ? "png" : "mp4"}`; dados.add(nombre);
  const t = trabajo = { id: n, estado: "corre", hecho: 0, total: 0, archivo: nombre, error: null, desde: Date.now() };
  const h = t.h = spawn(process.execPath, [join(AQUI, "exporta.mjs")], { stdio: ["pipe", "pipe", "pipe"] }); let resto = "", err = "";
  h.on("error", e => { Object.assign(t, { estado: "error", error: `No pude lanzar ${process.execPath} (${e.code}). Apaga el taller y vuelve a prenderlo.`, hasta: Date.now() }); }); h.stdin.on("error", () => {}); h.stdout.setEncoding("utf8"); h.stderr.setEncoding("utf8");
  h.stdin.end(JSON.stringify({ url: `http://127.0.0.1:${PUERTO}/peli/${p.archivo}${consulta(p, undefined, b.escala === 2 ? p.w * 2 : 0)}`, w: p.w, h: p.h, fps: p.fps || 30, estado: b.estado, tipo: b.tipo, de: b.de, a: b.a, escala: b.escala === 2 ? 2 : 1, salida: join(AQUI, "salidas", nombre) }));
  h.stdout.on("data", d => { resto += d; const l = resto.split("\n"); resto = l.pop(); for (const x of l) { try { Object.assign(t, JSON.parse(x)); } catch {} } });
  h.stderr.on("data", d => { err = (err + d).slice(-1200); });
  h.on("close", c => { if (t.estado !== "corre") return; if (c === 0) t.estado = "listo"; else { t.estado = "error"; t.error = t.error || err.trim() || `terminó con código ${c}`; } t.hasta = Date.now(); });
  return t; }
exporta.n = 0;
const vista = t => t && { id: t.id, estado: t.estado, hecho: t.hecho, total: t.total, archivo: t.archivo, error: t.error, ms: (t.hasta || Date.now()) - t.desde };

/* ---------- el servidor ---------- */
const json = (res, c, o) => { res.writeHead(c, { "content-type": TIPO[".json"], "cache-control": "no-store" }); res.end(JSON.stringify(o)); };
const D = dias({ REPO, json, bytes, cuerpo: r => cuerpo(r) });
async function cuerpo(req) { req.setEncoding("utf8"); let s = ""; for await (const c of req) { s += c; if (s.length > 4e6) throw new Error("demasiado grande"); } return JSON.parse(s || "{}"); }
async function api(req, res, url) {
  if (req.headers["sec-fetch-site"] === "cross-site") return json(res, 403, { error: "solo desde el taller" });   // otra página no puede ni ponerlo a trabajar
  if (req.method !== "GET") {   // solo la propia página puede escribir
    const o = req.headers.origin; if (!o || !HUESPED.has(o.replace(/^http:\/\//, "")) || !(/^\/api\/(dias\/[a-z0-9-]+\/)?fotos\//.test(url) ? /^application\/octet-stream/ : /^application\/json/).test(req.headers["content-type"] || "")) return json(res, 403, { error: "solo desde el taller" }); }
  if (url === "/api/peliculas") return json(res, 200, await Promise.all(todas().map(async p => ({ ...p, url: "/peli/" + p.archivo + consulta(p), limpia: p.foto && "/peli/" + p.archivo + consulta(p) + "&sin=1", falta: p.falta || (existsSync(join(ANIM, p.archivo)) ? null : "No está su archivo: " + p.archivo) }))));
  if (/^\/api\/dias(\/|$)/.test(url)) return D.api(req, res, url);
  let m;
  if (url === "/api/fotos/convierte" && req.method === "POST") { const b = await convierte(await bytes(req, 8e7)); if (!b) return json(res, 415, { error: "No pude abrir esa foto." }); res.writeHead(200, { "content-type": "image/jpeg", "cache-control": "no-store" }); return res.end(b); }
  if (m = /^\/api\/fotos\/([^/]+)$/.exec(url)) { let nom; try { nom = decodeURIComponent(m[1]); } catch { nom = ""; }
    if (req.method === "PUT") { const id = await guardaFoto(nom, await bytes(req, 8e7)); return id ? json(res, 200, { id }) : json(res, 415, { error: "Eso no es una foto." }); }
    if (req.method === "DELETE") { if (!/^[a-z0-9-]+\.png$/.test(nom)) return json(res, 400, { error: "No es una foto del taller." }); await unlink(join(FOTOS, nom)).catch(() => {}); return json(res, 200, { ok: true }); } }
  if (m = /^\/api\/ajustes\/([\w-]+)$/.exec(url)) return esCajon(m[1]) ? json(res, 200, await ajustes(m[1])) : json(res, 404, {});
  if (m = /^\/api\/ajustes\/([\w-]+)\/([^/]+)$/.exec(url)) { const nom = limpio(m[2]); if (!esCajon(m[1]) || !nom || !NOMBRE.test(nom)) return json(res, 400, { error: "Usa letras, números, espacios o guiones en el nombre." }); const d = join(AQUI, "ajustes", m[1]), f = join(d, nom + ".json");
    if (req.method === "PUT") { const b = await cuerpo(req), c = b.cambios, igualito = x => x.normalize("NFC").toLowerCase(); if (!c || typeof c !== "object" || Array.isArray(c) || !Object.keys(c).length) return json(res, 400, { error: "No hay cambios que guardar." });
      await mkdir(d, { recursive: true }); const t = join(d, `.${randomUUID()}.tmp`);   // entero o nada: se escribe aparte y luego toma su nombre
      try { await writeFile(t, JSON.stringify({ pelicula: m[1], version: b.version, cambios: c }, null, 1) + "\n"); for (const x of await readdir(d)) if (x !== nom + ".json" && igualito(x) === igualito(nom + ".json")) await unlink(join(d, x)); await rename(t, f); } catch (e) { await unlink(t).catch(() => {}); throw e; }
      return json(res, 200, { ok: true }); }
    if (req.method === "DELETE") { await unlink(f).catch(() => {}); return json(res, 200, { ok: true }); }
    try { return json(res, 200, JSON.parse(await readFile(f, "utf8"))); } catch { return json(res, 404, { error: "No existe ese ajuste." }); } }
  if (url === "/api/exportar" && req.method === "POST") { const b = await cuerpo(req); if (!esPeli(b.pelicula) || !(b.a >= b.de)) return json(res, 400, { error: "Falta qué exportar." }); await mkdir(join(AQUI, "salidas"), { recursive: true });
    if (trabajo?.estado === "corre") return json(res, 409, { error: "Ya hay un video saliendo. Espera a que termine o cancélalo." }); return json(res, 200, vista(exporta(b))); }   // se pregunta hasta el final: mientras llegaba el cuerpo pudo empezar otro
  if (url === "/api/exportar" && req.method === "GET") return json(res, 200, vista(trabajo));
  if (url === "/api/exportar" && req.method === "DELETE") { if (trabajo?.estado === "corre") { trabajo.estado = "cancelado"; trabajo.h.kill("SIGTERM"); } return json(res, 200, vista(trabajo)); }
  json(res, 404, { error: "no existe" }); }

const manda = (de, a) => pipeline(de, a, () => {});   // si el navegador corta un video a medias, su archivo se cierra
createServer(async (req, res) => {
  const [url, q] = req.url.split("?");
  try {
    if (!HUESPED.has(req.headers.host)) { res.writeHead(403); return res.end("solo en esta máquina"); }
    if (url.startsWith("/api/")) return await api(req, res, url);
    const { f, peli, js, fijo } = await busca(url, new URLSearchParams(q)); if (!f || !existsSync(f)) { res.writeHead(404, { "content-type": "text/plain; charset=utf-8" }); return res.end("no existe"); }
    const st = await stat(f); if (!st.isFile()) { res.writeHead(404); return res.end(); }
    const cab = { "content-type": TIPO[extname(f).toLowerCase()] || "application/octet-stream", "cache-control": fijo ? "private, max-age=86400, immutable" : "no-store", "x-content-type-options": "nosniff" };
    if (peli) { res.writeHead(200, cab); return res.end(await pelicula(f, peli)); }
    if (js) { res.writeHead(200, cab); return res.end(suelta(await readFile(f, "utf8"))); }
    const r = /^bytes=(\d+)-(\d*)$/.exec(req.headers.range || ""); if (r && +r[1] < st.size) { const a = +r[1], b = Math.min(r[2] ? +r[2] : st.size - 1, st.size - 1); res.writeHead(206, { ...cab, "content-range": `bytes ${a}-${b}/${st.size}`, "accept-ranges": "bytes", "content-length": b - a + 1 }); return manda(createReadStream(f, { start: a, end: b }), res); }
    res.writeHead(200, { ...cab, "content-length": st.size, "accept-ranges": "bytes" }); manda(createReadStream(f), res);
  } catch (e) { if (!res.headersSent) json(res, 500, { error: String(e.message || e) }); else res.end(); }
}).on("error", async e => { if (e.code !== "EADDRINUSE") throw e;   // el puerto ya está ocupado: casi siempre, por el propio taller
  const mio = await fetch(`http://127.0.0.1:${PUERTO}/`, { signal: AbortSignal.timeout(4000) }).then(r => r.text()).then(t => t.includes("<title>Taller")).catch(() => false);
  if (mio) { console.log(`El taller ya estaba prendido. Ábrelo en http://localhost:${PUERTO}`); process.exit(0); }
  console.error(`Otro programa está usando el puerto ${PUERTO}. Prende el taller en otro: PORT=${PUERTO + 1} node ${fileURLToPath(import.meta.url)}`); process.exit(1);
}).listen(PUERTO, "127.0.0.1", () => console.log(`Taller en http://localhost:${PUERTO}`));
for (const s of ["SIGINT", "SIGTERM", "SIGHUP"]) process.on(s, () => { trabajo?.h?.kill("SIGTERM"); process.exit(0); });
