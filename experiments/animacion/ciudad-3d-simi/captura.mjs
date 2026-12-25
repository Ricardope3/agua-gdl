// node captura.mjs [--dir CARPETA] [--dpr 2] [--ancho 1920 --alto 1080] [--paso N] [toma…]
// Graba cada toma en CARPETA/NOMBRE.mov (ProRes 4:2:2). Con --paso N sólo guarda un cuadro de cada N en NOMBRE-000.jpg, para revisar rápido.
import { abre } from "./chrome.mjs"; import { spawn } from "node:child_process"; import { mkdirSync, renameSync } from "node:fs";
const a = process.argv.slice(2), op = (k, d) => { const i = a.indexOf("--" + k); return i < 0 ? d : a.splice(i, 2)[1]; };
const dir = op("dir", process.env.HOME + "/Movies/agua-gdl/ciudad-3d-video/tomas"), dpr = +op("dpr", 2), W0 = +op("ancho", 1920), H = +op("alto", 1080), paso = +op("paso", 0); mkdirSync(dir, { recursive: true });

// La tarjeta de video a veces se le cae al navegador cuando hay varios abiertos: la toma se tira y se vuelve a grabar en uno nuevo
// las tomas que traen «col» son una columna: un tercio del ancho
const ancho = (col) => (col ? Math.round(W0 / 3) : W0); let p, van = 0, W = W0; for (const k of ["SIGALRM", "SIGTERM", "SIGINT"]) process.on(k, async () => { console.log("interrumpida"); await p?.cierra(); process.exit(1); }); const nuevo = async () => { if (p) await p.cierra(); p = await abre({ dpr, ancho: W, alto: H }); van = 0; await p.ev("__reloj.congela();1"); }; await nuevo();
const todas = await p.ev("__TOMAS.T.map((t)=>[t.n,Math.round((t.c+t.l)*150)-Math.round(t.c*150),t.col!==undefined])"), lista = a.length ? todas.filter(([n]) => a.includes(n)) : todas; if (!lista.length) { console.log("ninguna toma se llama así"); process.exit(1); }
const una = async (n, N) => { const t0 = Date.now(), v = await p.ev(`__toma.prepara("${n}")`), t1 = Date.now(), salida = paso ? `${dir}/${n}-%03d.jpg` : `${dir}/${n}.parte.mov`;
  const g = spawn("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-r", "60", "-i", "-", ...(paso ? ["-q:v", "3"] : ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]), salida], { stdio: ["pipe", "inherit", "inherit"] }), fin = new Promise((r) => g.on("close", r)); let k = 0;
  p.recibe((b) => { k++; return new Promise((r) => { g.stdin.write(b, r); }); });
  try { if (paso) { for (let i = 0; i < N; i += paso) await p.ev(`(async()=>{const t=__toma.toma("${n}");await __toma.graba("${n}",${i},${i + 1},${W},${H});for(let j=${i + 1};j<${Math.min(N, i + paso)};j++){if(t.coche)__toma.conduce(t,j);__toma.pon(__toma.cuadro(t,j));__toma.noche(t.no(j/${N}));__reloj.paso(1000/60)}return 1})()`); }
    else for (let i = 0; i < N; i += 50) await p.ev(`__toma.graba("${n}",${i},${Math.min(N, i + 50)},${W},${H})`);
    await p.ev("__toma.baja();1"); } finally { g.stdin.end(); await fin; }
  if (g.exitCode) throw new Error("ffmpeg falló"); if (!paso) { if (k !== N) throw new Error(`llegaron ${k} de ${N}`); renameSync(salida, `${dir}/${n}.mov`); }
  console.log(n, k, "cuadros,", v, "de espera,", ((t1 - t0) / 1000).toFixed(1), "+", ((Date.now() - t1) / 1000).toFixed(1), "s"); };
let mal = 0; for (const [n, N, col] of lista) { if (ancho(col) !== W || van >= 2) { W = ancho(col); await nuevo(); } van++; for (let x = 1; ; x++) { try { await una(n, N); break; } catch (e) { console.log(n, "intento", x, e.message.slice(0, 260)); await nuevo(); van = 1; if (x === 3) { mal++; break; } } } }
const e = await p.ev("JSON.stringify([__ciudad.estado().DPR,__ciudad.estado().error])"); console.log(mal ? `FALTAN ${mal}` : "todas", "· DPR y error", e); if (p.errores.length) console.log([...new Set(p.errores)].slice(0, 6).join("\n")); await p.cierra(); process.exit(mal ? 1 : 0);
