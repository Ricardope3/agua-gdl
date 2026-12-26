// Quien camina llega a cada lugar con sus dos piernas: brinca de un lado a otro de la ciudad, a pie, y ve cuadro por cuadro qué tan lejos queda cada pie de la cadera. Con un pie olvidado en el lugar anterior, la pierna se dibuja de kilómetros.
//   node experiments/ciudad-3d/juego/pruebas/piernas.mjs --base http://localhost:7100   --modo escritorio|telefono   (unos 20 s)
import { abreChrome, abreJuego, MODOS, opciones, z } from "./chrome.mjs";
const O = opciones({ base: "http://localhost:7100", modo: "escritorio" }), X = await abreChrome(MODOS[O.modo]), { ev, avisos } = X, TOPE = 1.25; let mal = 0;
try {
  await abreJuego(X, O.base); for (let i = 0; i < 80 && !await ev("!!__guia.jugador.cuerpo"); i++) await z(250);
  await ev(`(()=>{window.__m=[];const f=()=>{const c=__guia.jugador.cuerpo;if(c&&!__guia.yo.auto)__m.push(Math.max(...c.S.pies.map((p)=>p.largo)));requestAnimationFrame(f)};f()})()`);
  // el primero cae dentro de una casa, que lo saca
  for (const [x, y] of [[6500, 200], [6582, 307.5], [1016, -300], [6582, 307.5]]) {
    await ev(`(()=>{__m=[];__guia.entra({modo:"pie",x:${x},y:${y},r:0,fijo:true});window.__w=setInterval(()=>dispatchEvent(new KeyboardEvent("keydown",{code:"KeyW"})),100)})()`); await z(3000);
    const { n, largas, peor } = JSON.parse(await ev(`(()=>{clearInterval(__w);dispatchEvent(new KeyboardEvent("keyup",{code:"KeyW"}));return JSON.stringify({n:__m.length,largas:__m.filter((l)=>l>${TOPE}).length,peor:Math.max(0,...__m)})})()`)), bien = n > 20 && !largas; if (!bien) mal++;
    console.log(`${bien ? "  bien " : "✗ MAL  "} (${x}, ${y}): ${largas} de ${n} cuadros con una pierna de más de ${TOPE} m; la más larga, ${peor.toFixed(1)} m`);
  }
  if (avisos.length) { mal++; console.log("✗ avisos:", avisos.slice(0, 5).join("\n")); }
} finally { await X.termina(); }
console.log(mal ? `✗ ${mal} mal` : "✓ todo bien"); process.exit(mal ? 1 : 0);
