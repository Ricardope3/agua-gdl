// El eje de las calles como las pinta el visor (web/ciudad/), para que eje.py ponga encima los carriles y los recorridos: x, y, x, y y clase de cada segmento de clase 7 a 11, en float32.
//   node trazos.mjs SALIDA
import { writeFileSync } from "node:fs"; import { ciudad } from "./juego/pruebas/ciudad.mjs";
const { C } = await ciudad({ guarda: 4 }), v = []; for (const L of C.losas) { if (!L.conC) continue; C.trae1(L); for (const l of L.c?.lineas || []) if (l.clase > 6 && l.clase < 12) for (let i = 0; i + 3 < l.p.length; i += 2) v.push(l.p[i], l.p[i + 1], l.p[i + 2], l.p[i + 3], l.clase); }
writeFileSync(process.argv[2], new Float32Array(v)); console.log(v.length / 5, "segmentos");
