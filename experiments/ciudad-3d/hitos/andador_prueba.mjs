// Los paraguas del Andador Independencia salen de dos cuentas que deben dar lo mismo: la de la página (window.__paraguas, que los dibuja) y la de andador.py (paraguas(), que hornea su sombra). node andador_prueba.mjs
import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
const aqui = dirname(fileURLToPath(import.meta.url)), ventana = {};
new Function("window", readFileSync(join(aqui, "../../../web/guadalajara-3d-tlaquepaque.js"), "utf8"))(ventana);
const pagina = ventana.__paraguas();
// solo la función y lo que usa: el resto de andador.py pide Blender
const py = `import ast, json, sys
from math import hypot
a = ast.parse(open(sys.argv[1]).read()); q = {'hypot': hypot}
exec(compile(ast.Module([n for n in a.body if isinstance(n, ast.FunctionDef) and n.name == 'paraguas'], []), 'andador', 'exec'), q)
print(json.dumps(q['paraguas']()))`;
const horno = JSON.parse(execFileSync("python3", ["-c", py, join(aqui, "andador.py")], { encoding: "utf8" }));
let peor = 0, mal = pagina.length === horno.length ? 0 : 1;
pagina.forEach((p, i) => p.forEach((v, j) => { const d = Math.abs(v - (horno[i]?.[j] ?? Infinity)); peor = Math.max(peor, d); if (d > 1e-6) mal++; }));
if (!pagina.length || mal) { console.error(`no coinciden: ${pagina.length} en la página, ${horno.length} en andador.py, ${mal} datos distintos (el peor, por ${peor})`); process.exit(1); }
console.log(`${pagina.length} paraguas iguales en la página y en andador.py`);
