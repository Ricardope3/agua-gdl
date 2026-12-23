// disenos.cjs <kit folder>: which marks each painted pot's and wall's blocks hold (the dice's throws), to see what a change to a mark touches.
const vm = require("vm"), fs = require("fs"), path = require("path"), D = path.resolve(process.argv[2]);
const ctx = new Proxy({}, { get: (t, k) => k === "createImageData" ? (w, h) => ({ data: new Uint8ClampedArray(w * h * 4) }) : k === "createLinearGradient" ? () => ({ addColorStop() {} }) : () => {}, set: () => true });
const cv = () => ({ getContext: () => ctx, width: 0, height: 0 });
globalThis.window = globalThis; globalThis.document = { getElementById: cv, createElement: cv }; globalThis.location = { search: "?f=0" }; globalThis.stage = { style: {} };
for (const [, src, propio] of fs.readFileSync(path.join(D, "gradientes.html"), "utf8").matchAll(/<script(?: src="([^"]+)")?>([\s\S]*?)<\/script>/g)) vm.runInThisContext(src ? fs.readFileSync(path.join(D, src), "utf8") : propio, { filename: src || "page" });
vm.runInThisContext(`
for (const g of G.filter(g => g.pinta)) { const est = g.est || 0, out = [];
  for (let lobe = 0; lobe < 2; lobe++) for (let row = 0; row < g.filas; row++) for (let cm = 0; cm < g.n; cm++) { const seed = g.sal + cm + g.n * row + 16 * lobe, d = diseno(seed, est);
    out.push(seed + ":" + d.P.map(p => (p.pr ? "P" : "a") + p.m + (p.m === 5 ? "(u=" + Math.min(p.h - (p.in || CAMPO), (p.w - (p.in || CAMPO)) / 1.41).toFixed(2) + ")" : "")).join(",") + (d.S.length ? " S" + d.S.length : "") + (d.halo ? " halo" : "")); }
  console.log(g.nombre + "\\n  " + out.join("\\n  ")); }
const w = []; for (const sal of [0, 40, 80]) for (let lobe = 0; lobe < 2; lobe++) for (let j = 0; j < 6; j++) for (let cm = 0; cm < 2; cm++) { const d = diseno(sal + cm + 2 * j + 16 * lobe, 0); for (const p of d.P) if (p.m === 5) w.push(sal + cm + 2 * j + 16 * lobe); }
console.log("walls: seeds whose block holds a head (mark 5; carved, so the simple one): " + (w.join(" ") || "none"));
`);
