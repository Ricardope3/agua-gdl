// Cuántas salidas en coche acaban en choque con un coche de la ciudad en los primeros tres segundos: node experiments/ciudad-3d/juego/pruebas/salidas.mjs --base http://localhost:7100 --modo escritorio --solo simi,arena --vueltas 6
// Unos 9 s por salida. El 27 dic, sin despejar la salida (abre, en juego.js), 12 de 60; despejándola, 0 de 60. Alguna puede quedar: acelerar sin dar vuelta alcanza a los de más adelante. Falla si choca más de una de cada diez o si alguna avanza menos de 5 m.
import { abreChrome, MODOS, opciones, z } from "./chrome.mjs";
const O = opciones({ base: "http://localhost:7100", modo: "escritorio", solo: "tortas,simi,arena,sjdedios,minerva", vueltas: "5" }), base = O.base, lista = O.solo, vueltas = O.vueltas, X = await abreChrome(MODOS[O.modo]); X.tope(290);
let n=0, ch=0, corto=0, lento=0; const cual=[];
try { const { ev, ws } = X; await ws.q("Page.navigate", { url: base + "/guadalajara-3d" }); for (let i=0;i<300&&!await ev("!!(window.__ciudad&&document.querySelector('[data-vista]'))");i++) await z(100);
 const tecla=(type)=>ws.q("Input.dispatchKeyEvent",{type,key:"w",code:"KeyW",windowsVirtualKeyCode:87});
 await ev("window.__cuadros=0,(function f(){window.__cuadros++;requestAnimationFrame(f)})(),1"); let puesto=false;
 for (let k=0;k<+vueltas;k++) for (const v of lista.split(",")) { await ev(`location.hash="en-coche=${v}"`); await z(300); let ok=false; for(let s=0;s<250&&!ok;s++){ await z(100); ok=await ev("!!(window.__guia&&__guia.marcha&&!document.querySelector('#escena').classList.contains('espera'))"); } if(!ok) continue;
  if(!puesto){ puesto=true; await ev("window.__ch=0,__guia.oye('choque',(q)=>{if(q.que===4&&q.mia!==false)window.__ch++}),1"); }
  await z(1500); await ev("window.__ch=0"); const a=await ev("JSON.stringify([__guia.yo.x,__guia.yo.y,__cuadros])").then(JSON.parse); await tecla("keyDown"); await z(3000); await tecla("keyUp"); const b=await ev("JSON.stringify([__guia.yo.x,__guia.yo.y,__cuadros,__ch])").then(JSON.parse); const l=Math.hypot(b[0]-a[0],b[1]-a[1]); n++; if(b[2]-a[2]<45) lento++; if(b[3]) ch++; if(l<5) corto++; if(b[3]||l<5) cual.push(`${v} ${l.toFixed(1)} m${b[3]?" choque":""}`); }
 const e=X.avisos.filter((a)=>!/webgl/i.test(a)); console.log(base,`salidas ${n}, choques con coches ${ch}, cortas ${corto}, lentas ${lento}`,cual.join("; "),e.length?"AVISOS "+e.slice(0,2):""); } catch(e){ console.log("✗",String(e).slice(0,300),n,ch,corto,cual.join("; ")); } finally { await X.termina(); }
process.exit(!n || lento ? 3 : corto || ch > n / 10 ? 1 : 0);
