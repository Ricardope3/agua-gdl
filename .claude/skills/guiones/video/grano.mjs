// Encuadra una foto a 1080×1920 y le pone el filtro de grano «Talavera suave».
// Uso: node grano.mjs FOTO SALIDA.jpg ZOOM X Y
//      node grano.mjs FOTO CARPETA ZOOM X Y CUADROS DE A   (la foto se acerca de DE a A veces ese encuadre: g000000.jpg, g000001.jpg…)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { abreChrome } from './chrome.mjs';

const PAGINA = path.join(path.dirname(fileURLToPath(import.meta.url)), 'plantillas', 'grano.html');
const [foto, salida, zoom, x, y, cuadros, de, a] = process.argv.slice(2);

async function main() {
  const tipo = { '.png': 'png', '.webp': 'webp' }[path.extname(foto).toLowerCase()] || 'jpeg';
  // Va dentro del mensaje porque WebGL no deja leer una imagen de otro archivo.
  const src = `data:image/${tipo};base64,${fs.readFileSync(foto).toString('base64')}`;
  const nav = await abreChrome('grano', ['--enable-webgl', '--ignore-gpu-blocklist', '--use-angle=metal', '--enable-gpu']);
  await nav.va(pathToFileURL(PAGINA).href);
  const encuadre = { zoom: +zoom, x: +x, y: +y };
  await nav.evalua(`pinta(${JSON.stringify({ src, ...encuadre })})`, 'no pude pintar la foto');
  if (cuadros) {
    for (let i = 0; i < +cuadros; i++) {
      const acerca = +de + (a - de) * i / Math.max(1, cuadros - 1);
      const data = await nav.evalua(`cuadro(${JSON.stringify(encuadre)}, ${acerca}, ${i > 0})`, `cuadro ${i}`);
      fs.writeFileSync(path.join(salida, `g${String(i).padStart(6, '0')}.jpg`), Buffer.from(data, 'base64'));
    }
  } else {
    const { data } = await nav.P('Page.captureScreenshot', { fromSurface: true, captureBeyondViewport: false, format: 'jpeg', quality: 95 });
    fs.writeFileSync(salida, Buffer.from(data, 'base64'));
  }
  await nav.cierra();
  if (nav.errores.length) throw new Error(`errores en la página: ${nav.errores.join(' | ')}`);
  nav.limpia();
}

main().then(() => process.exit(0), e => { console.error(`grano: ${e.message}`); process.exit(1); });
