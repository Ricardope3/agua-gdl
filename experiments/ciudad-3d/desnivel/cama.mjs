// Lo que cama.py necesita del visor: los carriles de una calle y las demás líneas que se dibujan a su alrededor. node cama.mjs NOMBRE x0 x1 y0 y1
import { ciudad } from "../juego/pruebas/ciudad.mjs";
const [nombre, ...caja] = process.argv.slice(2), [x0, x1, y0, y1] = caja.map(Number), { C, V } = await ciudad({ guarda: 80 }), rutas = [], lineas = [], vistas = new Set();
for (const r of V.rutas) if (V.J.nombres[r.nombre] === nombre) rutas.push([...r.p]);
for (let x = x0; x < x1; x += 500) for (let y = y0; y < y1; y += 500) { const L = C.junto(x, y); if (!L || vistas.has(L)) continue; vistas.add(L); for (const l of L.c?.lineas || []) lineas.push([...l.p].map((q) => +q.toFixed(1))); }
process.stdout.write(JSON.stringify({ rutas, lineas }), () => process.exit(0));
