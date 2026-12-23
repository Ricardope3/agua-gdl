// Dibuja los gráficos de un bloque cuadro por cuadro con Chrome sin ventana.
// Uso: node capturar.mjs BLOQUE.json OUTDIR
// Escribe fNNNNNN.png solo cuando el cuadro cambia, lista.txt para el concat de ffmpeg e info.json.
// Si el bloque trae «vista», escribe solo ese cuadro quieto, ya con su fondo y una silueta (vista.jpg).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { abreChrome } from './chrome.mjs';

const FPS = 30;
const PLANTILLAS = path.join(path.dirname(fileURLToPath(import.meta.url)), 'plantillas');

const [bloqueArg, salidaArg] = process.argv.slice(2);
if (!bloqueArg || !salidaArg) {
  console.error('uso: node capturar.mjs BLOQUE.json OUTDIR');
  process.exit(2);
}

function escribeInfo(info) {
  // info.json marca el bloque como hecho: se escribe al final y de golpe, para que un fallo no quede en la caché.
  const tmp = path.join(salidaArg, '.info.json.tmp');
  fs.writeFileSync(tmp, JSON.stringify(info, null, 1));
  fs.renameSync(tmp, path.join(salidaArg, 'info.json'));
}

async function main() {
  const cfg = JSON.parse(fs.readFileSync(bloqueArg, 'utf8'));
  fs.mkdirSync(salidaArg, { recursive: true });
  for (const f of fs.readdirSync(salidaArg)) {
    if (/^f\d{6}\.png$/.test(f) || f === 'lista.txt' || f === 'info.json') fs.rmSync(path.join(salidaArg, f));
  }
  const conFoto = cfg.fondo === 'foto';
  const conAgua = !conFoto && (cfg.graficos || []).some(g => g.tipo === 'letrero' || g.relleno === 'agua');
  const nav = await abreChrome('capturar', conAgua ? ['--enable-webgl', '--ignore-gpu-blocklist', '--use-angle=metal', '--enable-gpu'] : []);
  const { P, errores, avisos } = nav;
  await nav.va(pathToFileURL(path.join(PLANTILLAS, conFoto ? 'foto.html' : 'plantilla.html')).href);
  const { duracion, transparente } = await nav.evalua(`preparar(${JSON.stringify(cfg)})`, 'la plantilla no aceptó el bloque');
  const foto = async opciones => Buffer.from((await P('Page.captureScreenshot',
    { fromSurface: true, captureBeyondViewport: false, ...opciones })).data, 'base64');

  if (cfg.vista) {
    await nav.evalua(`dibujar(${cfg.vista.t})`, `dibujar(${cfg.vista.t})`);
    fs.writeFileSync(path.join(salidaArg, 'vista.jpg'), await foto({ format: 'jpeg', quality: 92 }));
    await nav.cierra();
    if (errores.length) throw new Error(`errores en la página: ${errores.join(' | ')}`);
    for (const a of avisos) console.error(`aviso: ${a}`);
    escribeInfo({ vista: cfg.vista.t, avisos, errores });
    nav.limpia();
    console.log(`capturar: vista en ${cfg.vista.t} s`);
    return;
  }

  if (transparente) await P('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
  const N = Math.max(1, Math.round(duracion * FPS));
  const capturas = [];
  let tapadas = null;
  for (let i = 0; i < N; i++) {
    const { cambio } = await nav.evalua(`dibujar(${i / FPS})`, `dibujar(${(i / FPS).toFixed(3)})`);
    if (i === 0 || cambio) {
      const nombre = `f${String(capturas.length + 1).padStart(6, '0')}.png`;
      fs.writeFileSync(path.join(salidaArg, nombre), await foto({ format: 'png', optimizeForSpeed: true }));
      capturas.push({ nombre, desde: i });
      const tp = await nav.evalua('tapadas()', 'tapadas()');
      if (tp.cajas.length && (!tapadas || tp.opacidad > tapadas.opacidad)) tapadas = { captura: nombre, cuadro: i, ...tp };
    }
  }

  let lista = 'ffconcat version 1.0\n';
  capturas.forEach((c, k) => {
    const hasta = k + 1 < capturas.length ? capturas[k + 1].desde : N;
    lista += `file '${c.nombre}'\noption framerate ${FPS}\nduration ${((hasta - c.desde) / FPS).toFixed(6)}\n`;
  });
  lista += `file '${capturas[capturas.length - 1].nombre}'\noption framerate ${FPS}\n`;
  fs.writeFileSync(path.join(salidaArg, 'lista.txt'), lista);
  await nav.cierra();
  for (const a of avisos) console.error(`aviso: ${a}`);
  if (errores.length) throw new Error(`errores en la página: ${errores.join(' | ')}`);
  escribeInfo({ cuadros: N, capturas: capturas.length, duracion: N / FPS, transparente, tapadas, avisos, errores });
  nav.limpia();
  console.log(`capturar: ${N} cuadros, ${capturas.length} capturas, ${transparente ? 'transparente' : 'opaco'}`);
}

main().then(() => process.exit(0), e => {
  console.error(`capturar: ${e.message}`);
  process.exit(1);
});
