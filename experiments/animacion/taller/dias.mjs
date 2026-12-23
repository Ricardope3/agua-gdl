/* dias.mjs: las tomas de cada Día de la serie y la foto que Ricardo pone en cada una.
   Cómo se ve una toma lo dice quien arma el video (armar.py --ficha) y lo que dice Ricardo en ella sale del guion. Escribe nada más en la carpeta «fotos» de cada Día, junto a sus tomas (armar.py deja al lado su «.cache»):
   las fotos y fotos.json, {"3-necesidad": {"archivo": "foto.jpg", "zoom": 1, "x": 0.5, "y": 0.5, "letrero": "…"}}. De ahí las toma armar.py. */
import { readFile, writeFile, readdir, mkdir, unlink, rename, stat } from "node:fs/promises"; import { existsSync, readdirSync } from "node:fs"; import { basename, dirname, extname, join, resolve } from "node:path"; import { fileURLToPath } from "node:url"; import { homedir } from "node:os"; import { spawn } from "node:child_process"; import { createHash, randomUUID } from "node:crypto";
import { FOTOS, apodo } from "./catalogo.mjs";
const SE_VE = new Set([".jpg", ".jpeg", ".png", ".webp"]), PLANTILLAS = new Set(["foto.html", "grano.html", "grano.js"]), CAMPOS = new Set(["archivo", "muestra", "zoom", "x", "y", "letrero"]);
const huella = (...x) => createHash("sha1").update(x.join("\0")).digest("hex"), texto = f => readFile(f, "utf8").catch(() => ""), objeto = x => !!x && typeof x === "object" && !Array.isArray(x);
const no = (c, error) => Object.assign(new Error(error), { c });

/* Qué dices en cada toma: los renglones con «>» de «## 3 · Título (25–41 s) · …». Lo que sigue de «(opcional)» va aparte. */
export function voces(guion) { const R = {}, sin = t => t.replace(/\[([^\]]+)\]\([^)]*\)/g, "$1").replace(/[*`]+/g, "").replace(/\s+/g, " ").trim();
  for (const x of guion.split(/^(?=## )/m)) { const m = /^## (\d+) · (.+)/.exec(x); if (!m) continue;
    const [voz, ...quiza] = x.split("\n").filter(l => /^>/.test(l)).map(l => l.replace(/^>\s?/, "")).join(" ").split(/\*\(opcional\)\*/).map(sin); R[m[1]] = { titulo: sin(m[2].replace(/ \([\d.]+\s*[–-]\s*[\d.]+ s\).*$/, "").replace(/ · modo .*$/, "")), voz, quiza: quiza.filter(Boolean) }; }
  return R; }

export function dias({ REPO, json, cuerpo, bytes }) {
  const VIDEO = join(REPO, ".claude/skills/guiones/video"), PY = existsSync("/usr/bin/python3") ? "/usr/bin/python3" : "python3";
  /* Los guiones y sus episodios viven en research/, que es otro repo y no está en los worktrees: entonces se usa el de la carpeta principal. */
  const serie = () => { if (process.env.SERIE) return process.env.SERIE; for (const d of [join(REPO, "research"), join(homedir(), "agua-gdl/research")]) { let l = []; try { l = readdirSync(d).filter(x => /^serie-dia-[\d-]+$/.test(x) && existsSync(join(d, x, "graficos"))).sort(); } catch {} if (l.length) return join(d, l.at(-1)); } return null; };

  /* Las mismas reglas que armar.py: qué bloque lleva foto, y si la que tiene la eligió él. La prueba compara las dos cuentas. */
  const lleva = (b, ep) => (b.fondo || ep.fondo) === "foto" && (b.modo || "yo") !== "yo" && b.mapa == null, clave = b => (objeto(b.foto) ? b.foto.archivo : b.foto) ?? null;
  const puesta = (b, e, fotos) => objeto(e) && (e.archivo != null ? existsSync(join(fotos, String(e.archivo))) : e.muestra != null && e.muestra === clave(b));
  async function estado(id) { const s = serie(); if (!s || !/^[a-z0-9-]+$/.test(id)) return null; const archivo = join(s, "graficos", id, "episodio.json"), crudo = await texto(archivo); if (!crudo) return null;
    const x = { id, archivo, dia: null, titulo: id, bloques: [], elegidas: {}, mal: "" }; let ep;
    try { ep = JSON.parse(crudo); x.bloques = ep.bloques.map((b, i) => ({ ...b, id: String(b.id || `bloque${i + 1}`) })); } catch { x.mal = "Su episodio.json no se puede leer."; ep = {}; }
    x.dia = ep.dia ?? null; x.titulo = ep.titulo || id; const t = String(ep.tomas || "tomas").replace(/^~(?=\/|$)/, homedir()); x.carpeta = join(dirname(resolve(dirname(archivo), t)), "fotos");
    const suyo = await texto(join(x.carpeta, "fotos.json")); if (suyo) try { x.elegidas = JSON.parse(suyo); if (!objeto(x.elegidas)) throw 0; } catch { x.elegidas = {}; x.mal ||= `No se puede leer ${join(x.carpeta, "fotos.json")}, donde está la foto de cada toma.`; }
    const g = (await readdir(s).catch(() => [])).find(f => f === `guion-${id}.md` || f.startsWith(`guion-${id}-`) && f.endsWith(".md")); x.guion = g ? await texto(join(s, g)) : ""; x.version = huella(crudo, suyo, x.guion).slice(0, 12);
    x.piden = x.bloques.filter(b => lleva(b, ep)); x.faltan = x.piden.filter(b => !puesta(b, x.elegidas[b.id], x.carpeta)).length; return x; }
  async function todos() { const s = serie(), l = s ? (await readdir(join(s, "graficos")).catch(() => [])).filter(x => /^[a-z0-9-]+$/.test(x)) : []; const D = (await Promise.all(l.map(estado))).filter(Boolean).sort((a, b) => (a.dia ?? 1e9) - (b.dia ?? 1e9) || a.id.localeCompare(b.id));
    return { dias: D.map(({ id, dia, titulo, mal, version, faltan, piden }) => ({ id, dia, titulo, mal, version, faltan, piden: piden.length })), falta: D.length ? "" : s ? "Todavía no hay ningún episodio en " + join(s, "graficos") : "No encuentro los guiones (research/serie-dia-…). Prende el taller diciéndole dónde están: SERIE=…" }; }

  /* De fuera del taller solo se sirve lo que nombró una ficha, y con un nombre que cambia si cambia el archivo. */
  const dados = new Map(), sal = randomUUID(), prestables = new Set();
  const da = async f => { const st = f && await stat(f).catch(() => null); if (!st?.isFile() || !SE_VE.has(extname(f).toLowerCase())) return null; const k = huella(sal, f, st.mtimeMs, st.size).slice(0, 24) + extname(f).toLowerCase(); dados.set(k, f); return "/dias/archivo/" + k; };
  const imagenes = async d => Promise.all((await readdir(d).catch(() => [])).filter(x => !x.startsWith(".") && SE_VE.has(extname(x).toLowerCase())).sort().map(async x => ({ nombre: x, url: await da(join(d, x)), f: join(d, x) })));
  async function archivo(ruta) { const [d, x, ...mas] = ruta.split("/"); if (mas.length) return {}; if (d === "plantillas" && PLANTILLAS.has(x)) return { f: join(VIDEO, "plantillas", x) }; return d === "archivo" && dados.has(x) ? { f: dados.get(x), fijo: true } : {}; }

  const arma = f => new Promise((si, mal) => { const h = spawn(PY, [join(VIDEO, "armar.py"), f, "--ficha"], { stdio: ["ignore", "pipe", "pipe"], timeout: 90000, env: { ...process.env, PYTHONDONTWRITEBYTECODE: "1" } }); let o = "", e = ""; h.stdout.setEncoding("utf8"); h.stderr.setEncoding("utf8"); h.stdout.on("data", d => { o += d; }); h.stderr.on("data", d => { e += d; });
    h.on("error", x => mal(no(500, `No pude lanzar ${PY} (${x.code}).`))); h.on("close", c => { try { if (c !== 0) throw 0; si(JSON.parse(o)); } catch { mal(no(500, e.trim().replace(/^Error: /, "").slice(0, 600) || `armar.py terminó con código ${c}.`)); } }); });
  async function ficha(s) { const d = await arma(s.archivo), V = voces(s.guion), suyas = {}; for (const x of await imagenes(s.carpeta)) suyas[x.nombre] = x.url;
    for (const b of d.bloques) { const v = V[/^\d+/.exec(b.id)?.[0]] || {}; b.numero = /^(\d+[a-z]?)-/.exec(b.id)?.[1] || ""; b.titulo = v.titulo || b.id.replace(/^\d+[a-z]?-/, "").replaceAll("-", " "); b.voz = v.voz || ""; b.quiza = v.quiza || [];
      for (const g of b.config.graficos) if (g.src) g.src = await da(fileURLToPath(g.src));
      if (b.mapas) b.mapas = await Promise.all(b.mapas.map(da)); if (b.muestra) b.muestra = { ...b.muestra, archivo: undefined, url: await da(b.muestra.archivo) };
      if (b.de === "suya") suyas[b.foto.nombre] ??= await da(b.foto.archivo); }   // una HEIC que él dejó ahí a mano: se enseña ya convertida
    const otras = []; for (const x of await imagenes(FOTOS)) otras.push({ ...x, de: "Fotos con grano" }); for (const o of (await todos()).dias) if (o.id !== s.id) for (const x of await imagenes((await estado(o.id)).carpeta)) otras.push({ ...x, de: o.dia == null ? o.titulo : "Día " + o.dia });
    for (const x of otras) prestables.add(x.f);
    return { id: s.id, dia: s.dia, titulo: s.titulo, version: s.version, faltan: s.faltan, piden: s.piden.length, carpeta: s.carpeta, sobran: d.sobran, bloques: d.bloques, elegidas: s.elegidas, suyas, otras: otras.map(({ nombre, url, de }) => ({ nombre, url, de })) }; }

  /* Nunca pisa una foto: si ya hay otra con ese nombre, le pone número; si es la misma, usa la que está. */
  async function guarda(s, nombre, ext, b) { const base = apodo(nombre); await mkdir(s.carpeta, { recursive: true });
    for (let i = 1; ; i++) { const x = `${base}${i > 1 ? "-" + i : ""}${ext}`, f = join(s.carpeta, x); try { await writeFile(f, b, { flag: "wx" }); return { archivo: x, url: await da(f) }; } catch (e) { if (e.code !== "EEXIST") throw e; if ((await readFile(f)).equals(b)) return { archivo: x, url: await da(f) }; } } }
  const entre = (v, a, z) => v === undefined || typeof v === "number" && v >= a && v <= z;
  function limpia(e, b, s) { if (!objeto(e) || Object.keys(e).some(k => !CAMPOS.has(k)) || !entre(e.zoom, 1, 20) || !entre(e.x, 0, 1) || !entre(e.y, 0, 1) || e.letrero !== undefined && (typeof e.letrero !== "string" || e.letrero.length > 200)) throw no(400, "Ese encuadre no se puede guardar.");
    if (e.muestra != null ? e.archivo != null || e.muestra !== clave(b) : typeof e.archivo !== "string" || basename(e.archivo) !== e.archivo || e.archivo.startsWith(".") || !existsSync(join(s.carpeta, e.archivo))) throw no(409, "Esa foto ya no está. Vuelve a abrir el Día.");
    return Object.fromEntries(Object.entries(e).filter(([, v]) => v != null)); }
  let fila = Promise.resolve();   // fotos.json se lee y se escribe un cambio a la vez, para que dos juntos no se borren
  const plana = e => JSON.stringify(Object.entries(e || {}).filter(([, v]) => v != null).sort());
  const pone = (id, bid, e, antes) => fila = fila.catch(() => {}).then(async () => { const s = await estado(id); if (s.mal) throw no(500, s.mal); const b = s.piden.find(b => b.id === bid), hay = s.elegidas[bid], toma = "la toma " + (/^(\d+[a-z]?)-/.exec(bid)?.[1] || bid); if (!b && (e || !hay)) throw no(409, `En el guion cambió ${toma}. Vuelve a abrir el Día.`);   // la de una toma que ya no lleva foto sí se puede quitar
    if (antes !== undefined && plana(hay) !== plana(antes) && plana(hay) !== plana(e)) throw no(409, `La foto de ${toma} cambió por fuera: vuelve a hacer tu cambio.`);
    const o = { ...s.elegidas }; if (e) o[bid] = limpia(e, b, s); else delete o[bid]; const orden = s.bloques.map(b => b.id), j = Object.fromEntries(Object.entries(o).sort(([p], [q]) => (orden.indexOf(p) + 1 || 1e9) - (orden.indexOf(q) + 1 || 1e9)));
    await mkdir(s.carpeta, { recursive: true }); const t = join(s.carpeta, `.${randomUUID()}.tmp`); try { await writeFile(t, JSON.stringify(j, null, 1) + "\n"); await rename(t, join(s.carpeta, "fotos.json")); } catch (x) { await unlink(t).catch(() => {}); throw x; }
    const n = await estado(id); return { antes: s.version, version: n.version, faltan: n.faltan }; });   // antes: con ella la ventana sabe si alguien más cambió el Día

  async function api(req, res, url) { const M = req.method; if (url === "/api/dias") return json(res, 200, await todos());
    const m = /^\/api\/dias\/([a-z0-9-]+)(?:\/(tomas|fotos|copia)(?:\/([^/]+))?)?$/.exec(url), s = m && await estado(m[1]); if (!s) return json(res, 404, { error: "No encuentro ese Día." }); let x = ""; try { x = decodeURIComponent(m[3] || ""); } catch {}
    try {
      if (!m[2] && M === "GET") return json(res, 200, await ficha(s)); if (s.mal) throw no(500, s.mal);   // sin su episodio no se sabe cuál es su carpeta
      if (m[2] === "fotos" && M === "PUT" && x) { const b = await bytes(req, 8e7); return b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff ? json(res, 200, await guarda(s, x, ".jpg", b)) : json(res, 415, { error: "Eso no es una foto." }); }
      if (m[2] === "copia" && M === "POST") { const f = dados.get(basename(String((await cuerpo(req)).url))), b = prestables.has(f) && await readFile(f).catch(() => null); if (!b) throw no(409, "Esa foto ya no está. Vuelve a abrir el Día."); return json(res, 200, await guarda(s, basename(f, extname(f)), extname(f).toLowerCase(), b)); }
      if (m[2] === "tomas" && x && (M === "PUT" || M === "DELETE")) { const { antes, ...e } = await cuerpo(req); return json(res, 200, await pone(s.id, x, M === "PUT" ? e : null, antes)); }
    } catch (e) { return json(res, e.c || 500, { error: String(e.message || e) }); }
    json(res, 404, { error: "no existe" }); }
  return { api, archivo }; }
