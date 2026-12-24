// node fotos.mjs lista.json [carpeta]: una foto por renglón { n, noche, ...cámara }, para escoger encuadres.
import { abre } from "./chrome.mjs"; import { readFileSync, mkdirSync } from "node:fs"; import { spawn } from "node:child_process";
const [lista, dir = process.env.HOME + "/Movies/agua-gdl/ciudad-3d-video/fotos"] = process.argv.slice(2), F = JSON.parse(readFileSync(lista, "utf8")), W = 1920, H = 1080; mkdirSync(dir, { recursive: true });
const p = await abre({ dpr: +(process.env.DPR || 1) }); await p.ev("__reloj.congela();1");
for (const f of F) { const t = Date.now(); await p.ev(`__toma.noche(${f.noche || 0});1`); const n = await p.ev(`__toma.espera(${JSON.stringify(f)},${f.min || 100},700)`);
  await new Promise((ok) => { const g = spawn("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-i", "-", "-frames:v", "1", "-q:v", "3", `${dir}/${f.n}.jpg`], { stdio: ["pipe", "inherit", "inherit"] }); g.on("close", ok); p.recibe((b) => { g.stdin.end(b); }); p.ev(`__toma.manda(${W},${H})`); });
  console.log(f.n, n, "cuadros", ((Date.now() - t) / 1000).toFixed(1) + " s"); }
console.log(await p.ev("JSON.stringify(__ciudad.estado())")); if (p.errores.length) console.log([...new Set(p.errores)].slice(0, 8).join("\n")); await p.cierra(); process.exit(0);
