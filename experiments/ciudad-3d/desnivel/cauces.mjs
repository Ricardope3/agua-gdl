// Lo que cauces.py necesita del visor: las calles que se dibujan en las losas de 500 m que recibe por la entrada, [[x, y], …], cada una con su medio ancho por delante. De la clase 13 en adelante son los propios ríos
import { readFileSync } from "node:fs"; import { ciudad, ANCHO } from "../juego/pruebas/ciudad.mjs";
const { C } = await ciudad({ guarda: 6 }), vistas = new Set(), lineas = [];
for (const [x, y] of JSON.parse(readFileSync(0, "utf8"))) { const L = C.junto(x, y); if (!L || vistas.has(L)) continue; vistas.add(L); for (const l of L.c?.lineas || []) if (l.clase < 13) lineas.push([ANCHO[l.clase], ...[...l.p].map((q) => +q.toFixed(1))]); }
process.stdout.write(JSON.stringify(lineas), () => process.exit(0));
