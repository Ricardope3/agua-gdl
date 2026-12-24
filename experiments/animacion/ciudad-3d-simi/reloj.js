// Entra antes que la página: mientras no se congela, todo corre como siempre; congelada, el tiempo sólo avanza con __reloj.paso(ms).
(() => {
  const real = performance.now.bind(performance), raf = window.requestAnimationFrame.bind(window);
  let fijo = false, V = 0, nace = 0, cola = [], id = 1;
  // dentro de un cuadro el reloj camina a la décima parte y nunca llega al siguiente: los ciclos con límite de milisegundos sí terminan
  performance.now = () => fijo ? V + Math.min(16, (real() - nace) * .1) : real();
  window.requestAnimationFrame = (f) => { cola.push([id, f]); if (!fijo) raf(corre); return id++; };
  window.cancelAnimationFrame = (n) => { cola = cola.filter((q) => q[0] !== n); };
  const corre = (t) => { if (fijo) return; const l = cola; cola = []; for (const [, f] of l) f(t); };
  window.__reloj = {
    congela: () => { V = real(); nace = real(); fijo = true; },
    paso: (ms) => { V += ms; nace = real(); const l = cola; cola = []; for (const [, f] of l) f(V); },
    get V() { return V; } };
  const pide = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (t, o) { return pide.call(this, t, t === "webgl2" && this.id === "lienzo" ? { ...o, preserveDrawingBuffer: true } : o); };
})();
