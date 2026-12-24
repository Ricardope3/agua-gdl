// Que no se trabe: mide cada cuadro y dice cuánto tarda. Los niveles de calidad los escoge el mapa (C.nivel).
(window.__partes ||= {}).fluidez = (J) => {
  "use strict";
  const N = 600, d = new Float32Array(N); let n = 0, antes = 0;
  return { cuadro: () => { const t = performance.now(); if (antes) d[n++ % N] = t - antes; antes = t; }, entra: () => { n = 0; antes = 0; }, datos: () => { const q = [...d.subarray(0, Math.min(n, N))].sort((a, b) => a - b), en = (p) => +(q[Math.floor(q.length * p)] || 0).toFixed(1); return { cuadros: q.length, medio: en(.5), p95: en(.95), peor: en(.999) }; } };
};
