// Textos del vuelo del canal, cuadro por cuadro, con fondo transparente. node textos.mjs CARPETA (lee cuadros.json, deja tNNNN.png)
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
import { abreChrome } from '../../../.claude/skills/guiones/video/chrome.mjs';
const F = process.argv[2], C = JSON.parse(fs.readFileSync(path.join(F, 'cuadros.json')));
const html = `<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1920px;overflow:hidden;background:transparent}body{position:relative;font-family:"Helvetica Neue";font-weight:500;color:#f5efdc;-webkit-font-smoothing:antialiased}
.s{position:absolute;inset:0;background:linear-gradient(180deg,#080c1c00 52%,#080c1ca8 80%)}.b{position:absolute;left:90px;width:800px;bottom:430px;opacity:0}.t{font-size:66px;line-height:1.14;letter-spacing:-.015em;text-wrap:balance}.t b{font-weight:500;font-variant-numeric:tabular-nums}
.p{font-size:24px;line-height:1.35;font-weight:400;margin-top:26px}.l{position:absolute;opacity:0;font-size:34px;line-height:1.2;white-space:nowrap;text-shadow:0 0 14px #080c1c,0 0 5px #080c1c,0 1px 3px #080c1c}.l small{display:block;font-size:29px}
.o{position:absolute;opacity:0;width:26px;height:26px;margin:-13px;border-radius:50%;background:#f5efdc;border:7px solid #0f2a72}</style><div class="s"></div>
<div class="o" id="o0"></div><div class="o" id="o1"></div><div class="o" id="o2"></div><div class="o" id="o4"></div>
<div class="l" id="l0" style="text-align:right">Presa Corona<small>20 de 20 análisis: contaminada</small></div><div class="l" id="l1">Presa La Calera</div><div class="l" id="l2">Las Pintas</div><div class="l" id="l3" style="font-size:44px">Guadalajara</div>
<div class="b" id="b0"><div class="t">Aquí empieza el camino de canales</div><div class="p">Análisis del río: CONAGUA, 2024 y 2025. Relieve: INEGI, alturas ×3.</div></div>
<div class="b" id="b1"><div class="t"><b id="n"></b> de canales a cielo abierto</div><div class="p">Camino: CEDHJ, Recomendación 10/2026. Trazo: © OpenStreetMap. Relieve: INEGI, alturas ×3. Colonias: SIAPA.</div></div>
<div class="b" id="b2"><div class="t">Octubre de 2026: cierran ese camino</div></div>
<div class="b" id="b3"><div class="t" style="font-size:58px">«que esa agua que llegue a Las Pintas sea de muy buena calidad»</div><div class="p" style="font-size:30px">El gobernador, 28 de octubre de 2026</div></div>
<script>const $=i=>document.getElementById(i),su=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},op=(t,a,b)=>su(a,a+.4,t)*(1-su(b-.3,b,t));
function dibujar(c,L){const t=c.t,p=c.p,dentro=q=>q[0]>40&&q[0]<1040&&q[1]>60&&q[1]<1400;
 const pon=(i,q,o)=>{const e=$('o'+i);if(e){e.style.left=q[0]+'px';e.style.top=q[1]+'px';e.style.opacity=o}};
 const a0=op(t,.2,3.2)+su(9.6,10,t),a1=op(t,6.2,9.6),a2=su(9.4,9.8,t);
 pon(0,p[0],dentro(p[0])?a0:0);pon(1,p[1],a1);pon(2,p[2],a2);pon(4,p[4],su(1.6,1.9,t)*(1-su(9.4,9.8,t)));
 let e=$('l0');e.style.right=1080-p[0][0]+30+'px';e.style.top=p[0][1]-22+'px';e.style.opacity=dentro(p[0])?a0:0;
 e=$('l1');e.style.left=p[1][0]+30+'px';e.style.top=p[1][1]-22+'px';e.style.opacity=a1;
 e=$('l2');e.style.left=p[2][0]+30+'px';e.style.top=p[2][1]-4+'px';e.style.opacity=a2;
 e=$('l3');e.style.left=p[3][0]+'px';e.style.top=Math.max(p[3][1],290)+'px';e.style.transform='translate(-50%,-50%)';e.style.opacity=su(8.8,9.3,t);
 $('n').textContent=(k=>k+(k===1?' kilómetro':' kilómetros'))(Math.round(c.km/L*55));
 $('b0').style.opacity=op(t,.15,2.3);$('b1').style.opacity=op(t,2.3,10.5);$('b2').style.opacity=op(t,10.5,13);$('b3').style.opacity=su(13,13.4,t);
 return ['b0','b1','b2','b3','l0','l1','l2','l3'].filter(i=>+$(i).style.opacity>.3).map(i=>{const r=$(i).getBoundingClientRect();return [i,r.left,r.top,r.right,r.bottom].map(v=>typeof v==='number'?Math.round(v):v)})}</script>`;
const pag = path.join(F, 'textos.html'); fs.writeFileSync(pag, html);
const nav = await abreChrome('textos'); await nav.va(pathToFileURL(pag).href); await nav.P('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
const L = Math.max(...C.map(c => c.km)), solo = process.argv.includes('--revisa'), mal = new Set(); let ult = '';
for (let i = 0; i < C.length; i++) {
  const cajas = await nav.evalua(`dibujar(${JSON.stringify(C[i])},${L})`, 'dibujar'); const t = C[i].t.toFixed(1);
  for (const [n, x0, y0, x1, y1] of cajas) if (x0 < 40 || x1 > 1050 || y0 < 260 || y1 > 1500) mal.add(`${n} fuera (${x0},${y0},${x1},${y1}) en ${t}`);
  for (let a = 0; a < cajas.length; a++) for (let b = a + 1; b < cajas.length; b++) { const p = cajas[a], q = cajas[b]; if (p[0][0] === 'b' && q[0][0] === 'b') continue; if (p[1] < q[3] && q[1] < p[3] && p[2] < q[4] && q[2] < p[4]) mal.add(`${p[0]} pisa ${q[0]} en ${t}`); }
  if (!solo) fs.writeFileSync(path.join(F, `t${String(i).padStart(4, '0')}.png`), Buffer.from((await nav.P('Page.captureScreenshot', { format: 'png', fromSurface: true, optimizeForSpeed: true })).data, 'base64'));
}
await nav.cierra(); nav.limpia(); console.log(`textos: ${C.length} cuadros, ${mal.size} avisos`); for (const m of [...mal].slice(0, 25)) console.log(' ', m);
