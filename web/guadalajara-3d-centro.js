// Las piezas del Centro de /guadalajara-3d que se bajan aparte, cada una en su archivo de capas-3d/centro/, cuando la cámara se acerca.
// Cada renglón: [nombre, x, y, a cuántos metros se baja, versión]. El archivo se anota en window.__centro[nombre] y recibe lo mismo que los demás de la calle (guadalajara-3d-vida.js)
(window.__vidaMas = window.__vidaMas || []).push((V) => {
  const PIEZAS = [["plaza-guadalajara", 95.95, 787.32, 900, 1], ["plaza-de-armas", 189.8, 692.9, 900, 3]], { C } = V, puestas = new Set();
  // el suelo lo dibujan sus piezas: las demás capas no ponen ahí árboles, faroles, bancas ni gente (C.libres). La Plaza Guadalajara y el andador hasta la Catedral:
  const g = 3.19 * Math.PI / 180, c = Math.cos(g), s = Math.sin(g);
  (C.libres ||= []).push([[-46.5, -57], [23.6, -57], [23.6, -66], [41, -66], [41, -46], [52, -46], [52, 28], [52.4, 41.4], [21.2, 41.4], [21.2, 48.5], [-46.5, 48.5]].map(([e, n]) => [95.95 + e * c - n * s, 787.32 + e * s + n * c]));
  // la Plaza de Armas y su tramo del Paseo Alcalde
  C.libres.push([[130.4, 645.6], [153.8, 644.8], [227.3, 649.5], [223.6, 739.6], [194.3, 738.2], [146.2, 736.4], [131.6, 736], [126.2, 725]]);
  const acerca = (ojo) => { for (const [n, x, y, r, v] of PIEZAS) if (!puestas.has(n) && Math.hypot(ojo[0] - x, ojo[1] - y, ojo[2] - C.altura(x, y)) < r) { puestas.add(n); C.trae(`/capas-3d/centro/${n}.js?v=${v}`).then(() => { window.__centro[n](V); C.sucia(); }).catch((e) => { console.warn(e.message); setTimeout(() => puestas.delete(n), 8000); }); } };
  C.capas.push({ avanza: () => false, pinta: ({ ojo }) => { if (puestas.size < PIEZAS.length) acerca(ojo); return false; } });
});
