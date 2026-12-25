// Cuántos metros de cada calle con coches quedan de lado: la altura a 2.5 m de cada lado del carril, cada 2 m, en las calles que recorren los coches. Solo informa. node ladeo.mjs
import { ciudad } from "./ciudad.mjs";
const { C, V } = await ciudad({ guarda: 40 }), T = {};
for (const r of V.rutas) {
  const n = V.J.nombres[r.nombre] || "(sin nombre)", o = (T[n] ??= { n, m20: 0, m30: 0, peor: 0, en: "" });
  for (let s = 1, i = 1; s < r.largo; s += 2) {
    while (i < r.s.length - 1 && r.s[i] < s) i++;
    const l = r.s[i] - r.s[i - 1] || 1, t = s - r.s[i - 1], ex = (r.p[2 * i] - r.p[2 * i - 2]) / l, ey = (r.p[2 * i + 1] - r.p[2 * i - 1]) / l, x = r.p[2 * i - 2] + ex * t, y = r.p[2 * i - 1] + ey * t, a = Math.abs(C.altura(x + ey * 2.5, y - ex * 2.5) - C.altura(x - ey * 2.5, y + ex * 2.5)) / 5;
    if (a > .2) o.m20 += 2; if (a > .3) o.m30 += 2; if (a > o.peor) o.peor = a, o.en = `${Math.round(x)},${Math.round(y)}`;
  }
}
const R = Object.values(T).filter((o) => o.m20).sort((a, b) => b.m20 - a.m20), suma = (k) => R.reduce((a, o) => a + o[k], 0);
console.log(`${R.length} calles, ${suma("m20")} m con más de 20 % de lado, ${suma("m30")} con más de 30`); for (const o of R) console.log(`${o.m20}\t${o.m30}\t${Math.round(o.peor * 100)} %\t${o.n}\t${o.en}`);
process.exit(0);
