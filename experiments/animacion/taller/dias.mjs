/* dias.mjs: las tomas de cada Día de la serie, lo que se juntó para cada una y las fotos y los videos que Ricardo escoge para que salgan mientras habla.
   Cómo se ve una toma lo dice quien arma el video (armar.py --ficha); lo que dice Ricardo en ella sale del guion, y lo que se juntó, de material.json, que está junto a los guiones.
   Escribe nada más en la carpeta de cada historia, junto a las de los Días (~/Movies/agua-gdl/serie-dia/fotos/los-tanques; armar.py deja su «.cache» junto a las tomas): lo que escogió y fotos.json,
   {"3-necesidad": {"archivo": "foto.jpg", "zoom": 1, "x": 0.5, "y": 0.5, "letrero": "…"}, "4-cobran": [{"archivo": "a.mp4", "desde": 3}, {"archivo": "b.jpg", "entra": 0.5}]}. De ahí lo toma armar.py. */
import { readFile, writeFile, readdir, mkdir, unlink, rename, stat, copyFile, constants } from "node:fs/promises"; import { createReadStream, existsSync, readdirSync, rmSync } from "node:fs"; import { basename, dirname, extname, join, resolve } from "node:path"; import { fileURLToPath } from "node:url"; import { homedir, tmpdir } from "node:os"; import { spawn } from "node:child_process"; import { createHash, randomUUID } from "node:crypto";
import { FOTOS, apodo } from "./catalogo.mjs";
const FOTO = new Set([".jpg", ".jpeg", ".png", ".webp"]), VIDEO = new Set([".mp4", ".mov", ".m4v"]), PLANTILLAS = new Set(["foto.html", "grano.html", "grano.js"]), CAMPOS = new Set(["archivo", "muestra", "de", "zoom", "x", "y", "letrero", "desde", "entra", "sale"]);
const huella = (...x) => createHash("sha1").update(x.join("\0")).digest("hex"), texto = f => readFile(f, "utf8").catch(() => ""), objeto = x => !!x && typeof x === "object" && !Array.isArray(x), ext = f => extname(f).toLowerCase(), conCasa = r => String(r).replace(/^~(?=\/|$)/, homedir());
const no = (c, error) => Object.assign(new Error(error), { c });

/* Qué dices en cada toma: los renglones con «>» de «## 3 · Título (25–41 s) · modo `recorte`». Un renglón que dice «(opcional)» va aparte, como lo cuenta tiempos.py. */
export function voces(guion) { const R = {}, sin = t => t.replace(/\[([^\]]+)\]\([^)]*\)/g, "$1").replace(/[*`]+/g, "").replace(/\s+/g, " ").trim();
  for (const x of guion.split(/^(?=## )/m)) { const m = /^## (\d+) · (.+)/.exec(x); if (!m) continue; const s = / \(([\d.]+)\s*[–-]\s*([\d.]+) s\)/.exec(m[2]);
    const l = x.split("\n").filter(l => /^>/.test(l)).map(l => l.replace(/^>\s?/, "")), O = "*(opcional)*", voz = sin(l.filter(t => !t.includes(O)).join(" ")), quiza = l.filter(t => t.includes(O)).map(t => sin(t.replace(O, ""))); R[m[1]] = { titulo: sin(m[2].replace(/ \([\d.]+\s*[–-]\s*[\d.]+ s\).*$/, "").replace(/ · modo .*$/, "")), voz, quiza: quiza.filter(Boolean), segundos: s && s[2] - s[1] > 0 ? +(s[2] - s[1]).toFixed(1) : 10, modo: /modo\s+`?(yo|recorte|completo)/.exec(m[2])?.[1] || "recorte" }; }
  return R; }

/* Las mismas cuentas que armar.py (carga, reparte); la prueba compara las dos. Con qué nombre se guardó lo de cada toma: el suyo; si el guion cambió, el de la que se llama igual y, si no hay, el de la que lleva su número. */
export function reparte(puestas, ids) { const numero = i => /^\d*/.exec(i)[0], nombre = i => i.replace(/^\d+[a-z]?-/, ""), van = new Map(ids.filter(i => Object.hasOwn(puestas, i)).map(i => [i, i]));
  for (const igual of [(i, k) => nombre(i) === nombre(k), (i, k) => numero(k) && numero(i) === numero(k)]) for (const k of Object.keys(puestas)) { if ([...van.values()].includes(k)) continue; const i = ids.find(i => !van.has(i) && igual(i, k)); if (i) van.set(i, k); }
  return van; }

export function dias({ REPO, json, cuerpo, bytes }) {
  const ARMA = join(REPO, ".claude/skills/guiones/video"), PY = existsSync("/usr/bin/python3") ? "/usr/bin/python3" : "python3";
  /* Los guiones y sus episodios viven en research/, que es otro repo y no está en los worktrees: entonces se usa el de la carpeta principal. */
  const serie = () => { if (process.env.SERIE) return process.env.SERIE; for (const d of [join(REPO, "research"), join(homedir(), "agua-gdl/research")]) { let l = []; try { l = readdirSync(d).filter(x => /^serie-dia-[\d-]+$/.test(x) && existsSync(join(d, x, "graficos"))).sort(); } catch {} if (l.length) return join(d, l.at(-1)); } return null; };

  /* ---------- los Días: los que ya tienen episodio y los que todavía son solo guion ----------
     guion-dia-05-deuda.md es el Día 5 y guion-banco-la-valvula.md uno que espera su turno. Su historia («deuda», «la-valvula») no cambia aunque cambie su número: con ella van sus fotos y lo que se juntó. */
  async function ronda() { const s = serie(); if (!s) return null; const l = (await readdir(s).catch(() => [])).sort(), D = new Map(), suyas = new Set(l.flatMap(f => /^guion-dia-\d+-(.+)\.md$/.exec(f)?.[1] || []));
    for (const f of l) { const m = /^guion-((?:dia-\d+|banco)-([a-z0-9-]+))\.md$/.exec(f); if (!m) continue; const banco = m[1].startsWith("banco-"), id = banco ? m[1] : /^dia-\d+/.exec(m[1])[0], doble = banco && suyas.has(m[2]); if (!D.has(id)) D.set(id, { guion: f, historia: doble ? id : m[2], claves: banco ? doble ? [id] : [id, m[2]] : [m[2]] }); }
    let casa = ""; for (const id of (await readdir(join(s, "graficos")).catch(() => [])).sort()) { if (!/^[a-z0-9-]+$/.test(id) || !existsSync(join(s, "graficos", id, "episodio.json"))) continue; if (!D.has(id)) D.set(id, { guion: `guion-${id}.md`, historia: null, claves: [] }); if (!casa) try { const t = JSON.parse(await texto(join(s, "graficos", id, "episodio.json"))).tomas; if (t) casa = dirname(dirname(resolve(s, "graficos", id, conCasa(t)))); } catch {} }
    return { s, D, casa: casa || join(homedir(), "Movies/agua-gdl/serie-dia") }; }   // casa: donde están las carpetas de los Días, según los episodios que ya hay

  /* Qué bloque puede llevar fotos, y cuál las necesita: en los que sales tú y en los de mapa van encima un rato, y ahí nunca hacen falta. */
  const fondo = (b, ep) => (b.fondo || ep.fondo) === "foto", tapa = b => (b.modo || "yo") === "yo" || b.mapa != null, clave = b => (objeto(b.foto) ? b.foto.archivo : b.foto) ?? null, esta = (e, x) => e.archivo == null || existsSync(join(x.carpeta, String(e.archivo)));
  async function estado(id, R) { R ??= await ronda(); const g = R?.D.get(id); if (!g) return null; const { s } = R, x = { id, dia: null, titulo: id, bloques: [], puestas: {}, van: new Map(), mal: "", claves: g.claves, archivo: join(s, "graficos", id, "episodio.json") }, crudo = await texto(x.archivo); x.guion = await texto(join(s, g.guion)); x.voces = voces(x.guion); let ep;
    if (crudo) try { ep = JSON.parse(crudo); if (!Array.isArray(ep.bloques)) throw 0; } catch { x.mal = "Su episodio.json no se puede leer."; ep = {}; }
    else { const [, n, t] = /^# (?:Día (\d+)|Banco)\s*·\s*(.+)$/m.exec(x.guion) || []; x.archivo = null; ep = { dia: n ? +n : null, titulo: t?.trim() || id, fondo: "foto", tomas: join(R.casa, id, "tomas"), bloques: Object.entries(x.voces).map(([n, v]) => ({ id: `${n}-${apodo(v.titulo)}`, modo: v.modo, estimado: v.segundos, graficos: [] })) }; }   // sin episodio: sus tomas a secas, como las dice el guion
    if (ep.historia != null && ep.historia !== g.historia) x.mal ||= `Su episodio es de «${ep.historia}», y esa historia ya no lleva este número: hay que cambiarle el nombre a graficos/${id}.`;
    x.bloques = (ep.bloques || []).map((b, i) => ({ ...b, id: String(b.id || `bloque${i + 1}`) })); x.dia = ep.dia ?? null; x.titulo = ep.titulo || id; const base = join(s, "graficos", id), suya = dirname(resolve(base, conCasa(ep.tomas || "tomas")));
    x.carpeta = ep.fotos ? resolve(base, conCasa(ep.fotos)) : g.historia ? join(dirname(suya), "fotos", g.historia) : join(suya, "fotos"); if (!x.archivo) x.ep = { ...ep, fotos: x.carpeta };
    const suyo = await texto(join(x.carpeta, "fotos.json")); if (suyo) try { const j = JSON.parse(suyo); if (!objeto(j)) throw 0; for (const [k, v] of Object.entries(j)) { const l = Array.isArray(v) ? v : [v]; if (!l.every(objeto)) throw 0; x.puestas[k] = l; } } catch { x.puestas = {}; x.mal ||= `No se puede leer ${join(x.carpeta, "fotos.json")}, donde están las fotos de cada toma.`; }
    x.van = reparte(x.puestas, x.bloques.map(b => b.id)); x.version = huella(crudo, suyo, x.guion).slice(0, 12); x.llevan = x.bloques.filter(b => fondo(b, ep)); const de = b => (x.puestas[x.van.get(b.id)] || []).filter(e => e.archivo != null || !tapa(b) && e.muestra != null && e.muestra === clave(b)); x.piden = x.llevan.filter(b => !tapa(b)).length;
    x.faltan = x.llevan.filter(b => { const l = de(b); return !tapa(b) && !l.length || !l.every(e => esta(e, x)); }).length; return x; }
  async function todos() { const R = await ronda(), J = await junte(R), D = R ? (await Promise.all([...R.D.keys()].map(id => estado(id, R)))).filter(x => x && (x.bloques.length || x.mal)).sort((a, b) => (a.dia ?? 1e9) - (b.dia ?? 1e9) || a.id.localeCompare(b.id)) : [];
    return { dias: D.map(({ id, dia, titulo, mal, version, faltan, piden, claves, carpeta }) => ({ id, dia, titulo, mal, version, faltan, piden, carpeta, juntadas: J.piezas.filter(p => claves.some(k => p.tomas?.[k])).length })), junte: J.version, falta: D.length ? "" : R ? "Todavía no hay ningún guion en " + R.s : "No encuentro los guiones (research/serie-dia-…). Prende el taller diciéndole dónde están: SERIE=…" }; }

  /* De fuera del taller solo se sirve lo que nombró una ficha, y con un nombre que cambia si cambia el archivo. */
  const dados = new Map(), sal = randomUUID(), prestables = new Map();
  const da = async f => { const st = f && await stat(f).catch(() => null); if (!st?.isFile() || !FOTO.has(ext(f)) && !VIDEO.has(ext(f))) return null; const k = huella(sal, f, st.mtimeMs, st.size).slice(0, 24) + ext(f); dados.set(k, f); return "/dias/archivo/" + k; };
  const imagenes = async d => Promise.all((await readdir(d).catch(() => [])).filter(x => !x.startsWith(".") && (FOTO.has(ext(x)) || VIDEO.has(ext(x)))).sort().map(async x => ({ nombre: x, url: await da(join(d, x)), f: join(d, x) })));
  async function archivo(ruta) { const [d, x, ...mas] = ruta.split("/"); if (mas.length) return {}; if (d === "plantillas" && PLANTILLAS.has(x)) return { f: join(ARMA, "plantillas", x) }; return d === "archivo" && dados.has(x) ? { f: dados.get(x), fijo: true } : {}; }

  /* ---------- lo que se juntó para la serie: material.json, con las tomas donde queda cada foto y cada video ----------
     imagen: el mismo video, más nítido y sin sonido. «copia»: cómo se llama su archivo cuando se pone en una toma. */
  let leido = { base: null, version: "", piezas: [], mal: "", faltan: 0 };   // faltan: cuántas no tienen todavía su archivo; mientras haya una, se vuelve a buscar
  async function junte(R) { R ??= await ronda(); const f = R && join(R.s, "material.json"), st = f && await stat(f).catch(() => null), base = huella(sal, f || "", st?.mtimeMs ?? "", st?.size ?? ""); if (leido.base === base && !leido.faltan) return leido; const x = { base, version: "", piezas: [], mal: "", faltan: 0 };
    if (st) try { const j = JSON.parse(await readFile(f, "utf8")), casa = resolve(R.s, conCasa(j.carpeta || ".")), en = r => r ? resolve(/^\.\.?\//.test(r) ? R.s : casa, r) : null;
      x.piezas = await Promise.all(j.piezas.map(async ({ archivo, imagen, portada, ...p }) => { const bueno = en(imagen || archivo), ver = await da(bueno), copia = bueno && apodo(p.id) + ext(bueno); if (ver) prestables.set(bueno, copia); return { ...p, copia, ver, mini: await da(en(portada)) || (p.tipo === "foto" ? ver : null), ...(imagen ? { suena: await da(en(archivo)) } : {}) }; })); } catch { x.mal = `No se puede leer ${f}, donde está lo que se juntó.`; }
    x.faltan = x.piezas.filter(p => p.tipo !== "liga" && !p.ver).length; x.version = huella(base, x.mal, x.piezas.map(p => (p.ver || "") + (p.mini || "")).join()).slice(0, 12); return leido = x; }

  const arma = f => new Promise((si, mal) => { const h = spawn(PY, [join(ARMA, "armar.py"), f, "--ficha"], { stdio: ["ignore", "pipe", "pipe"], timeout: 90000, env: { ...process.env, PYTHONDONTWRITEBYTECODE: "1" } }); let o = "", e = ""; h.stdout.setEncoding("utf8"); h.stderr.setEncoding("utf8"); h.stdout.on("data", d => { o += d; }); h.stderr.on("data", d => { e += d; });
    h.on("error", x => mal(no(500, `No pude lanzar ${PY} (${x.code}).`))); h.on("close", c => { try { if (c !== 0) throw 0; si(JSON.parse(o)); } catch { mal(no(500, e.trim().replace(/^Error: /, "").slice(0, 600) || `armar.py terminó con código ${c}.`)); } }); });
  /* Un guion sin episodio se le pasa a armar.py en un archivo aparte, que se borra al apagar el taller: en la carpeta de los guiones no se escribe nada. */
  const APARTE = join(tmpdir(), `taller-guiones-${process.pid}`); process.on("exit", () => rmSync(APARTE, { recursive: true, force: true }));
  async function episodio(s) { if (s.archivo) return s.archivo; const f = join(APARTE, s.id, "episodio.json"), t = `${f}.${randomUUID()}`; await mkdir(dirname(f), { recursive: true }); await writeFile(t, JSON.stringify(s.ep)); await rename(t, f); return f; }
  async function ficha(s) { const [d, suyas, R, J] = [await arma(await episodio(s)), {}, await ronda(), await junte()]; for (const x of await imagenes(s.carpeta)) suyas[x.nombre] = x.url;
    for (const b of d.bloques) { const v = s.voces[/^\d+/.exec(b.id)?.[0]] || {}; b.numero = /^(\d+[a-z]?)-/.exec(b.id)?.[1] || ""; b.titulo = v.titulo || b.id.replace(/^\d+[a-z]?-/, "").replaceAll("-", " "); b.voz = v.voz || ""; b.quiza = v.quiza || [];
      for (const g of b.config.graficos) if (g.src) g.src = await da(fileURLToPath(g.src));
      if (b.mapas) b.mapas = await Promise.all(b.mapas.map(da)); if (b.muestra) b.muestra = { ...b.muestra, archivo: undefined, url: await da(b.muestra.archivo) };
      for (const f of b.fotos) if (f.de === "suya") suyas[f.nombre] ??= await da(f.archivo); }   // una HEIC que él dejó ahí a mano: se enseña ya convertida
    const otras = [], copias = new Set(J.piezas.map(p => p.copia)); for (const x of await imagenes(FOTOS)) otras.push({ ...x, de: "Fotos con grano" }); for (const id of R.D.keys()) if (id !== s.id) { const o = await estado(id, R); for (const x of await imagenes(o.carpeta)) if (!copias.has(x.nombre)) otras.push({ ...x, de: o.dia == null ? o.titulo : "Día " + o.dia }); }
    for (const x of otras) prestables.set(x.f, x.nombre);
    return { id: s.id, dia: s.dia, titulo: s.titulo, version: s.version, faltan: s.faltan, piden: s.piden, carpeta: s.carpeta, claves: s.claves, borrador: !s.archivo, sobran: d.sobran, bloques: d.bloques, elegidas: Object.fromEntries(s.llevan.flatMap(b => s.van.has(b.id) ? [[b.id, s.puestas[s.van.get(b.id)]]] : [])), suyas, otras: otras.map(({ nombre, url, de }) => ({ nombre, url, de })) }; }

  /* Nunca pisa un archivo: si ya hay otro con ese nombre, le pone número; si es el mismo, usa el que está. de: los bytes de una foto o la ruta de lo que se copia, que en un Mac no ocupa lugar dos veces. */
  const resumen = f => new Promise((si, mal) => { const h = createHash("sha1"); createReadStream(f).on("error", mal).on("data", d => h.update(d)).on("end", () => si(h.digest("hex"))); });
  const igual = async (f, de) => Buffer.isBuffer(de) ? (await readFile(f)).equals(de) : (await stat(f)).size === (await stat(de)).size && await resumen(f) === await resumen(de);
  async function guarda(s, nombre, fin, de) { const base = apodo(nombre); await mkdir(s.carpeta, { recursive: true });
    for (let i = 1; ; i++) { const x = `${base}${i > 1 ? "-" + i : ""}${fin}`, f = join(s.carpeta, x); try { await (Buffer.isBuffer(de) ? writeFile(f, de, { flag: "wx" }) : copyFile(de, f, constants.COPYFILE_EXCL | constants.COPYFILE_FICLONE)); return { archivo: x, url: await da(f) }; } catch (e) { if (e.code !== "EEXIST") throw e; if (await igual(f, de)) return { archivo: x, url: await da(f) }; } } }

  /* Lo que armar.py no aceptaría no se guarda. */
  const entre = (v, a, z) => v == null || typeof v === "number" && v >= a && v <= z, enOrden = l => l.every((v, i) => !i || v >= l[i - 1]);
  function limpia(l, b, s, hay) { if (!Array.isArray(l) || !l.length || l.length > 60 || !l.every(e => objeto(e) && Object.keys(e).every(k => CAMPOS.has(k)) && entre(e.zoom, 1, 20) && ["x", "y", "entra", "sale"].every(k => entre(e[k], 0, 1)) && entre(e.desde, 0, 86400) && ["letrero", "de"].every(k => e[k] == null || typeof e[k] === "string" && e[k].length <= 200))) throw no(400, "Eso no se puede guardar.");
    const entran = l.slice(tapa(b) ? 0 : 1).map(e => e.entra ?? null), pasan = (tapa(b) ? l.flatMap(e => [e.entra, e.sale]) : entran).filter(v => v != null); if (entran.includes(null) && entran.some(v => v !== null) || !enOrden(pasan)) throw no(400, "Esos tiempos no se pueden guardar.");
    for (const e of l) if (e.muestra != null ? e.archivo != null || tapa(b) || e.muestra !== clave(b) : typeof e.archivo !== "string" || basename(e.archivo) !== e.archivo || e.archivo.startsWith(".") || !esta(e, s) && !hay?.some(h => h.archivo === e.archivo)) throw no(409, "Esa foto ya no está. Vuelve a abrir el Día.");
    return l.map(e => Object.fromEntries(Object.entries(e).filter(([, v]) => v != null))); }
  let fila = Promise.resolve();   // fotos.json se lee y se escribe un cambio a la vez, para que dos juntos no se borren
  const suya = (s, carpeta) => { if (!carpeta) throw no(400, "Falta decir de qué historia es."); if (carpeta !== s.carpeta) throw no(409, "Ese número ya es de otro Día: vuelve a hacer tu cambio."); };
  const plana = l => JSON.stringify((l || []).map(e => Object.entries(e).filter(([, v]) => v != null).sort()));
  const pone = (id, bid, l, antes, carpeta) => fila = fila.catch(() => {}).then(async () => { const s = await estado(id); if (s.mal) throw no(500, s.mal); suya(s, carpeta); const b = s.llevan.find(b => b.id === bid), k = b && s.van.get(bid) || bid, hay = s.puestas[k] || null, toma = "la toma " + (/^(\d+[a-z]?)-/.exec(bid)?.[1] || bid); if (!b && (l || !hay)) throw no(409, `En el guion cambió ${toma}. Vuelve a abrir el Día.`);   // lo de una toma que ya no lleva fotos sí se puede quitar
    if (antes !== undefined && plana(hay) !== plana(antes) && plana(hay) !== plana(l)) throw no(409, `Lo que va en ${toma} cambió por fuera: vuelve a hacer tu cambio.`);
    const o = { ...s.puestas }, orden = s.bloques.map(b => b.id); delete o[k]; if (l) o[bid] = limpia(l, b, s, hay);
    for (const i of orden) if (i === bid ? !l : s.puestas[i]?.length === 0) { delete o[i]; if (reparte(o, orden).has(i)) o[i] = []; }   // la dejaste vacía: sin decirlo, le tocarían las de otra toma que ya no está
    const j = Object.fromEntries(Object.entries(o).sort(([p], [q]) => (orden.indexOf(p) + 1 || 1e9) - (orden.indexOf(q) + 1 || 1e9)).map(([k, l]) => [k, l.length === 1 && l[0].entra == null && l[0].sale == null ? l[0] : l]));
    await mkdir(s.carpeta, { recursive: true }); const t = join(s.carpeta, `.${randomUUID()}.tmp`); try { await writeFile(t, JSON.stringify(j, null, 1) + "\n"); await rename(t, join(s.carpeta, "fotos.json")); } catch (x) { await unlink(t).catch(() => {}); throw x; }
    const n = await estado(id); return { antes: s.version, version: n.version, faltan: n.faltan }; });   // antes: con ella la ventana sabe si alguien más cambió el Día

  async function api(req, res, url) { const M = req.method; if (url === "/api/dias") return json(res, 200, await todos()); if (url === "/api/dias/junte") { const { version, piezas, mal } = await junte(); return json(res, 200, { version, piezas, mal }); }
    const m = /^\/api\/dias\/([a-z0-9-]+)(?:\/(tomas|fotos|copia)(?:\/([^/]+))?)?$/.exec(url), s = m && await estado(m[1]); if (!s) return json(res, 404, { error: "No encuentro ese Día." }); let x = ""; try { x = decodeURIComponent(m[3] || ""); } catch {}
    try {
      if (!m[2] && M === "GET") return json(res, 200, await ficha(s)); if (s.mal) throw no(500, s.mal);   // sin su episodio no se sabe cuál es su carpeta
      if (m[2] === "fotos" && M === "PUT" && x) { suya(s, decodeURIComponent(req.headers["x-carpeta"] || "")); const b = await bytes(req, 8e7); return b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff ? json(res, 200, await guarda(s, x, ".jpg", b)) : json(res, 415, { error: "Eso no es una foto." }); }
      if (m[2] === "copia" && M === "POST") { const { url, carpeta } = await cuerpo(req); suya(s, carpeta); const f = dados.get(basename(String(url))), n = prestables.get(f); if (!n || !existsSync(f)) throw no(409, "Esa foto ya no está. Vuelve a abrir el Día."); return json(res, 200, await guarda(s, basename(n, extname(n)), ext(f), f)); }
      if (m[2] === "tomas" && x && (M === "PUT" || M === "DELETE")) { const { antes, fotos, carpeta } = await cuerpo(req); return json(res, 200, await pone(s.id, x, M === "PUT" ? fotos ?? [] : null, antes, carpeta)); }
    } catch (e) { return json(res, e.c || 500, { error: String(e.message || e) }); }
    json(res, 404, { error: "no existe" }); }
  return { api, archivo }; }
