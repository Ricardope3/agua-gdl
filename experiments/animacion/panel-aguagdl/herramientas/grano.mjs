// grano.mjs <film.html> <salida.gray>: el #grain de la película (1920×1080, gris de 8 bits) sin abrir Chrome.
// Lee rnd() y el bucle de grano() del propio HTML y se niega si cambiaron: así no se separa de wrapped.js.
import { readFileSync, writeFileSync } from "node:fs";
const [html, out] = process.argv.slice(2); const s = readFileSync(html, "utf8");
const rndSrc = s.match(/function rnd\(seed\) \{[^\n]*\}/)?.[0];
const bucle = "im = x.createImageData(1920, 1080), r = rnd(42);\n  for (let i = 0; i < im.data.length; i += 4) { const v = 255 * r(); im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }";
if (!rndSrc || !s.includes(bucle) || !s.includes("c.width = 1920; c.height = 1080;")) { console.error("grano.mjs: el grano de " + html + " ya no es el que conozco; revisa wrapped.js"); process.exit(2); }
const rnd = new Function(rndSrc + "; return rnd;")();
const r = rnd(42), a = new Uint8ClampedArray(1920 * 1080);  // Uint8ClampedArray redondea como ImageData
for (let i = 0; i < a.length; i++) a[i] = 255 * r();
writeFileSync(out, a);
