// Lo que cama.py necesita del visor: los carriles de una calle y las demás calles que se dibujan a su alrededor, cada una con su clase por delante (de la 13 en adelante son ríos y van aparte). node cama.mjs NOMBRE x0 x1 y0 y1; una calle que cambia de nombre va como «UNO|OTRO»
import { ciudad } from "../juego/pruebas/ciudad.mjs";
const [nombre, ...caja] = process.argv.slice(2), [x0, x1, y0, y1] = caja.map(Number), { C, V } = await ciudad({ guarda: 80 }), rutas = [], lineas = [], vistas = new Set();
for (const r of V.rutas) if (nombre.split("|").includes(V.J.nombres[r.nombre])) rutas.push([...r.p]);
for (let x = x0; x < x1; x += 500) for (let y = y0; y < y1; y += 500) { const L = C.junto(x, y); if (!L || vistas.has(L)) continue; vistas.add(L); for (const l of L.c?.lineas || []) if (l.clase < 13) lineas.push([l.clase, ...[...l.p].map((q) => +q.toFixed(1))]); }
process.stdout.write(JSON.stringify({ rutas, lineas }), () => process.exit(0));
