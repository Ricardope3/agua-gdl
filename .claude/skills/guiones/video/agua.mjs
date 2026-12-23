// Dibuja el fondo de agua: una vuelta exacta que se repite sin que se note. Una vez hecha sirve para todos los episodios.
// Uso: node agua.mjs OUTDIR [--linea 1010] [--horizonte 1400] [--cuadros 0,30,60] [--dur 10] [--w 2160]
// Escribe aNNNN.jpg e info.json (que marca la carpeta como terminada).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { abreChrome } from './chrome.mjs';

const FPS = 30;
const PLANTILLA = path.join(path.dirname(fileURLToPath(import.meta.url)), 'plantillas', 'agua.html');
const args = process.argv.slice(2);
const opcion = (n, d) => { const i = args.indexOf(n); return i < 0 ? d : args[i + 1]; };
const salida = args[0];
if (!salida || salida.startsWith('--')) { console.error('uso: node agua.mjs OUTDIR [--linea 1010] [--horizonte 1400] [--cuadros 0,30] [--dur 10] [--w 2160]'); process.exit(2); }

async function main() {
  const dur = Number(opcion('--dur', 10));
  const total = Math.round(dur * FPS);
  const pedidos = opcion('--cuadros', null);
  const cuadros = pedidos ? pedidos.split(',').map(Number) : Array.from({ length: total }, (_, i) => i);
  fs.mkdirSync(salida, { recursive: true });
  const nav = await abreChrome('agua', ['--enable-webgl', '--ignore-gpu-blocklist', '--use-angle=metal', '--enable-gpu']);
  await nav.va(`${pathToFileURL(PLANTILLA).href}?dur=${dur}&w=${opcion('--w', 2160)}&linea=${opcion('--linea', 1010)}&horizonte=${opcion('--horizonte', 1400)}`);
  if (nav.errores.length) throw new Error(`la página no arrancó: ${nav.errores.join(' | ')}`);
  const t0 = Date.now();
  for (const i of cuadros) {
    const b64 = await nav.evalua(`cuadro(${i / FPS})`, `cuadro ${i}`);
    fs.writeFileSync(path.join(salida, `a${String(i).padStart(4, '0')}.jpg`), Buffer.from(b64, 'base64'));
  }
  const seg = (Date.now() - t0) / 1000;
  const datos = await nav.evalua('agua', 'leer las medidas');
  await nav.cierra();
  if (nav.errores.length) throw new Error(`errores en la página: ${nav.errores.join(' | ')}`);
  if (!pedidos) {
    const tmp = path.join(salida, '.info.json.tmp');
    fs.writeFileSync(tmp, JSON.stringify({ cuadros: total, fps: FPS, ...datos }));
    fs.renameSync(tmp, path.join(salida, 'info.json'));
  }
  nav.limpia();
  console.log(`agua: ${cuadros.length} cuadros en ${seg.toFixed(1)} s`);
}

main().then(() => process.exit(0), e => { console.error(`agua: ${e.message}`); process.exit(1); });
