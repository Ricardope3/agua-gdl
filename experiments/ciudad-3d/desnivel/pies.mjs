// Los pies de rampa donde un carril o una vuelta cruza el pretil: los saca de lo que dice juego/pruebas/pisos.mjs y los agrega a pies.json, para que forma.py no ponga pretil ahí.
// node pisos.mjs > fallas.txt; node pies.mjs fallas.txt; python3 forma.py. Sólo donde el piso va a menos de 1.1 m del suelo; lo más alto es un muro de veras y se arregla de otro modo.
import { readFileSync, writeFileSync } from "node:fs";
import { juego } from "../juego/pruebas/juego.mjs";
const EN = new URL("./pies.json", import.meta.url), ya = JSON.parse(readFileSync(EN, "utf8")), H = Math.hypot;
await juego({ rutas: false, coches: 0 }); const C = window.__guia.C; let altos = 0;
for (const l of readFileSync(process.argv[2], "utf8").split("\n")) {
  const m = l.match(/^\s+muro en .* en \((-?\d+), (-?\d+)\): ([\d.]+) m/); if (!m) continue; const x = +m[1], y = +m[2], g = C.altura(x, y); let d = 0;
  for (let a = 0; a < 6.28; a += .4) for (const r of [0, 1, 2]) C.niveles.pisos(x + Math.cos(a) * r, y + Math.sin(a) * r, (z) => { if (Math.abs(z - g) > Math.abs(d)) d = z - g; }, .02);
  if (Math.abs(d) >= 1.1) { altos++; console.log("alto", d.toFixed(1), l.trim()); continue; } if (!ya.some((q) => H(q[0] - x, q[1] - y) < 1.2)) ya.push([x, y, 4]);
}
ya.sort((a, b) => a[0] - b[0] || a[1] - b[1]); writeFileSync(EN, "[\n" + ya.map((q) => JSON.stringify(q)).join(",\n") + "\n]\n"); console.log(ya.length, "pies sin pretil;", altos, "fallas con el piso más alto"); process.exit(0);
