// Draws one frame of each loop named (1-based; none = all) outside the browser and fails if any throws.
// Why: a loop that throws leaves the last picture on the canvas and the shooter shoots it without complaint (5 Dec 2026:
// three loops came out as copies of the loop before them, numbers and all). gradientes.py runs this before it shoots.
// It runs the page's scripts in the page's order, the inline one included, in one shared scope as a browser does: a name declared
// at the top of two of them is a SyntaxError that kills the later script and nothing else (5 Dec 2026: the page's own
// `const q` against gradientes.js' `let q` left ?play, ?f and ?z dead for a day; the shots, which call renderAt, were not touched).
//   node herramientas/probar.cjs [numbers]
const vm = require("vm"), fs = require("fs"), path = require("path"), D = path.resolve(__dirname, "..");
const ctx = new Proxy({}, { get: (t, k) => k === "createImageData" ? (w, h) => ({ data: new Uint8ClampedArray(w * h * 4) }) : k === "createLinearGradient" ? () => ({ addColorStop() {} }) : () => {}, set: () => true });
const cv = () => ({ getContext: () => ctx, width: 0, height: 0 });
globalThis.window = globalThis; globalThis.document = { getElementById: cv, createElement: cv };
globalThis.location = { search: "?f=0" }; globalThis.stage = { style: {} };
const guiones = [...fs.readFileSync(path.join(D, "gradientes.html"), "utf8").matchAll(/<script(?: src="([^"]+)")?>([\s\S]*?)<\/script>/g)];
if (guiones.length < 3) { console.log("gradientes.html: expected two script files and the page's own script, found " + guiones.length); process.exit(1); }
for (const [, src, propio] of guiones) {
  try { vm.runInThisContext(src ? fs.readFileSync(path.join(D, src), "utf8") : propio, { filename: src || "gradientes.html (its own script)" }); }
  catch (e) { console.log((src || "gradientes.html (its own script)") + " does not run: " + e.message); process.exit(1); }
}
globalThis.CUALES = process.argv.slice(2).map(Number);
vm.runInThisContext(`let malos = 0; for (const n of (CUALES.length ? CUALES : G.map((g, i) => i + 1))) for (const t of [.3, 4.1]) { try { renderAt((n - 1) * LOOP + t); } catch (e) { malos++; console.log(n, G[n - 1] && G[n - 1].nombre, e.stack.split("\\n").slice(0, 3).join(" | ")); break; } }
console.log(G.length + " loops: " + G.map(g => g.nombre).join(" ")); if (malos) { console.log(malos + " loops throw"); process.exit(1); }`);
